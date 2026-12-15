"""Validation des fichiers et noms de téléchargement des documents."""
import re
import unicodedata
import uuid
from io import BytesIO
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
from zlib import crc32, error as ZlibError

from django.core.exceptions import ValidationError


MIME_BY_EXTENSION = {
    "pdf": "application/pdf",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "doc": "application/msword",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "odt": "application/vnd.oasis.opendocument.text",
}
OLE_SIGNATURE = bytes.fromhex("d0cf11e0a1b11ae1")
PNG_SIGNATURE = bytes.fromhex("89504e470d0a1a0a")
PNG_END = bytes.fromhex("0000000049454e44ae426082")
DOCX_MAIN_TYPE = (
    "application/vnd.openxmlformats-officedocument."
    "wordprocessingml.document.main+xml"
)


def sanitize_filename(name):
    """Refuse les chemins et caractères de contrôle, puis assainit le nom."""
    name = unicodedata.normalize("NFKC", str(name)).strip()
    if (
        not name
        or name.startswith(".")
        or ".." in name
        or "/" in name
        or "\\" in name
        or any(unicodedata.category(char).startswith("C") for char in name)
    ):
        raise ValidationError("Le nom du fichier est invalide.")
    name = "".join(char if char.isalnum() or char in " ._()-" else "_" for char in name)
    name = name.rstrip(" .")
    if not name or name.startswith(".") or ".." in name:
        raise ValidationError("Le nom du fichier est invalide.")
    return name


def _is_word_ole(data):
    if not data.startswith(OLE_SIGNATURE) or len(data) < 512:
        return False

    def uint(offset, length):
        return int.from_bytes(data[offset:offset + length], "little")

    major, byte_order, shift = uint(26, 2), uint(28, 2), uint(30, 2)
    if byte_order != 0xFFFE or (major, shift) not in {(3, 9), (4, 12)}:
        return False
    sector_size = 1 << shift
    if len(data) < sector_size or len(data) % sector_size:
        return False
    sector_count = len(data) // sector_size - 1
    fat_count, directory = uint(44, 4), uint(48, 4)
    if not 0 < fat_count <= 109 or directory >= sector_count:
        return False

    def sector(number):
        if number >= sector_count:
            raise ValueError("Secteur CFB invalide.")
        start = (number + 1) * sector_size
        return data[start:start + sector_size]

    try:
        fat_sectors = [uint(76 + 4 * index, 4) for index in range(fat_count)]
        fat = b"".join(sector(number) for number in fat_sectors)
        marker = "WordDocument\0".encode("utf-16le")
        visited = set()
        while directory != 0xFFFFFFFE:
            if directory in visited or directory * 4 + 4 > len(fat):
                return False
            visited.add(directory)
            entries = sector(directory)
            for offset in range(0, sector_size, 128):
                entry = entries[offset:offset + 128]
                name_size = int.from_bytes(entry[64:66], "little")
                if entry[66] == 2 and name_size == len(marker) and entry[:name_size] == marker:
                    return True
            directory = int.from_bytes(fat[directory * 4:directory * 4 + 4], "little")
    except ValueError:
        return False
    return False


def _zip_member_small(archive, name, maximum):
    info = archive.getinfo(name)
    if info.file_size > maximum or info.flag_bits & 1:
        raise ValueError("Entrée ZIP trop grande ou chiffrée.")
    with archive.open(info) as member:
        data = member.read(maximum + 1)
    if len(data) > maximum:
        raise ValueError("Entrée ZIP trop grande.")
    return data


def _is_office_zip(data, extension):
    if not data.startswith(b"PK\x03\x04"):
        return False
    try:
        with ZipFile(BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > 4096:
                return False
            names = [entry.filename for entry in entries]
            if len(set(names)) != len(names) or any(
                entry.flag_bits & 1
                or entry.filename.startswith("/")
                or "\\" in entry.filename
                or ".." in entry.filename.split("/")
                for entry in entries
            ):
                return False
            if extension == "docx":
                if "word/vbaProject.bin" in names or "word/document.xml" not in names:
                    return False
                if archive.getinfo("word/document.xml").file_size == 0:
                    return False
                types = ElementTree.fromstring(
                    _zip_member_small(archive, "[Content_Types].xml", 65536)
                )
                return any(
                    node.attrib.get("PartName") == "/word/document.xml"
                    and node.attrib.get("ContentType") == DOCX_MAIN_TYPE
                    for node in types
                )
            return (
                "content.xml" in names
                and archive.getinfo("content.xml").file_size > 0
                and _zip_member_small(archive, "mimetype", 100)
                == b"application/vnd.oasis.opendocument.text"
            )
    except (BadZipFile, KeyError, ValueError, OSError, RuntimeError,
            NotImplementedError, EOFError, ElementTree.ParseError, ZlibError):
        return False


def _is_pdf(data):
    if not re.match(rb"%PDF-[12]\.[0-9](?:\r|\n|[ \t])", data):
        return False
    trailer = re.search(rb"startxref\s+(\d{1,10})\s+%%EOF\s*\Z", data)
    if not trailer:
        return False
    offset = int(trailer.group(1))
    if offset >= len(data):
        return False
    return data[offset:offset + 4] == b"xref" or bool(
        re.match(rb"\d+\s+\d+\s+obj\b", data[offset:offset + 64])
    )


def _is_png(data):
    if not data.startswith(PNG_SIGNATURE):
        return False
    offset = len(PNG_SIGNATURE)
    seen_header = seen_data = False
    while offset + 12 <= len(data):
        size = int.from_bytes(data[offset:offset + 4], "big")
        end = offset + 12 + size
        if end > len(data):
            return False
        kind = data[offset + 4:offset + 8]
        payload = data[offset + 8:offset + 8 + size]
        checksum = int.from_bytes(data[offset + 8 + size:end], "big")
        if crc32(kind + payload) & 0xFFFFFFFF != checksum:
            return False
        if not seen_header:
            if kind != b"IHDR" or size != 13:
                return False
            if not int.from_bytes(payload[:4], "big") or not int.from_bytes(payload[4:8], "big"):
                return False
            seen_header = True
        elif kind == b"IHDR":
            return False
        if kind == b"IDAT" and size:
            seen_data = True
        if kind == b"IEND":
            return size == 0 and seen_data and end == len(data)
        offset = end
    return False


def _is_jpeg(data):
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        return False
    offset = 2
    seen_frame = False
    while offset < len(data) - 2:
        if data[offset] != 0xFF:
            return False
        while offset < len(data) and data[offset] == 0xFF:
            offset += 1
        if offset + 3 > len(data):
            return False
        marker = data[offset]
        offset += 1
        size = int.from_bytes(data[offset:offset + 2], "big")
        if size < 2 or offset + size > len(data):
            return False
        if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
            if size < 8:
                return False
            seen_frame = True
        if marker == 0xDA:
            return seen_frame and size >= 6 and offset + size < len(data) - 2
        offset += size
    return False


def _matches_format(data, extension):
    if extension == "pdf":
        return _is_pdf(data)
    if extension in {"jpg", "jpeg"}:
        return _is_jpeg(data)
    if extension == "png":
        return _is_png(data)
    if extension == "doc":
        return _is_word_ole(data)
    if extension in {"docx", "odt"}:
        return _is_office_zip(data, extension)
    return False


def validate_upload(upload):
    """Vérifie extension et signature sans utiliser le MIME fourni par le client."""
    name = sanitize_filename(upload.name)
    extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if extension not in MIME_BY_EXTENSION:
        raise ValidationError("Format non autorisé. Utilisez PDF, JPG, PNG, DOC, DOCX ou ODT.")
    try:
        upload.seek(0)
        data = upload.read()
    finally:
        upload.seek(0)
    if not data or not _matches_format(data, extension):
        raise ValidationError("Le contenu du fichier ne correspond pas au format annoncé.")
    return extension


def download_filename(name, content_type, document_pk):
    """Produit un nom stable et unique de 100 caractères au plus."""
    try:
        name = sanitize_filename(name)
    except ValidationError:
        name = "document"
    extensions = [ext for ext, mime in MIME_BY_EXTENSION.items() if mime == content_type]
    if extensions and not any(name.lower().endswith("." + ext) for ext in extensions):
        name += "." + extensions[0]
    prefix = uuid.uuid5(uuid.NAMESPACE_URL, f"myjobpilot:document:{document_pk}").hex + "_"
    limit = 100 - len(prefix)
    stem, dot, suffix = name.rpartition(".")
    if dot and stem and len(suffix) <= 5:
        ending = dot + suffix
        name = stem[:limit - len(ending)].rstrip(" .") + ending
    else:
        name = name[:limit].rstrip(" .") or "document"
    return prefix + name
