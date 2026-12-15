"""Petits fichiers synthétiques utilisés par les tests de documents."""
from struct import pack, pack_into
from zlib import compress, crc32

from documents.validation import PNG_SIGNATURE


_PDF_BODY = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n"
PDF_MINIMAL = (
    _PDF_BODY
    + b"xref\n0 2\n0000000000 65535 f \n0000000009 00000 n \n"
    + b"trailer\n<< /Size 2 /Root 1 0 R >>\nstartxref\n"
    + str(len(_PDF_BODY)).encode("ascii")
    + b"\n%%EOF\n"
)


def png_chunk(kind, payload):
    return (
        len(payload).to_bytes(4, "big") + kind + payload
        + (crc32(kind + payload) & 0xFFFFFFFF).to_bytes(4, "big")
    )


def png_image():
    return (
        PNG_SIGNATURE
        + png_chunk(b"IHDR", pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
        + png_chunk(b"IDAT", compress(b"\x00\x00\x00\x00"))
        + png_chunk(b"IEND", b"")
    )


JPEG_IMAGE = (
    b"\xff\xd8\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00"
    + b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00\x00\xff\xd9"
)


def word_document():
    header = bytearray(512)
    header[:8] = bytes.fromhex("d0cf11e0a1b11ae1")
    pack_into("<HHHH", header, 24, 0x003E, 3, 0xFFFE, 9)
    pack_into("<H", header, 32, 6)
    pack_into("<II", header, 44, 1, 1)
    pack_into("<I", header, 56, 4096)
    pack_into("<IIII", header, 60, 0xFFFFFFFE, 0, 0xFFFFFFFE, 0)
    for index in range(109):
        pack_into("<I", header, 76 + 4 * index, 0 if index == 0 else 0xFFFFFFFF)
    fat = bytearray(b"\xff" * 512)
    pack_into("<III", fat, 0, 0xFFFFFFFD, 0xFFFFFFFE, 0xFFFFFFFE)
    directory = bytearray(512)
    marker = "WordDocument\0".encode("utf-16le")
    directory[128:128 + len(marker)] = marker
    pack_into("<H", directory, 128 + 64, len(marker))
    directory[128 + 66] = 2
    pack_into("<I", directory, 128 + 116, 2)
    pack_into("<Q", directory, 128 + 120, 4096)
    return bytes(header + fat + directory + bytearray(512))
