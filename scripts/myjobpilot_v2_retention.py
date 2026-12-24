#!/usr/bin/env python3
"""Safely prune expired MyJobPilot V2 encrypted PostgreSQL backup lots."""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import os
import re
import shutil
import stat
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

BACKUP_DIR = Path("/var/backups/myjobpilot-v2")
STATE_DIR = Path("/var/lib/myjobpilot-v2-backup")
LOCK_FILE = STATE_DIR / "backup.lock"
RETENTION_DAYS = 30
PREFIX = "myjobpilot-v2_"
ARCHIVE_NAME = "myjobpilot-v2.dump.age"
CHECKSUM_NAME = f"{ARCHIVE_NAME}.sha256"
LOT_NAME = re.compile(r"myjobpilot-v2_(\d{8}T\d{6}Z)\Z")
CHECKSUM_LINE = re.compile(r"([0-9a-f]{64})  " + re.escape(ARCHIVE_NAME) + r"\n?\Z")


class RotationError(RuntimeError):
    """Raised when the backup store cannot be safely rotated."""


@dataclass(frozen=True)
class RotationResult:
    eligible: tuple[str, ...] = ()
    removed: tuple[str, ...] = ()
    skipped: str | None = None


def _check_directory(path: Path, uid: int, gid: int, mode: int) -> None:
    try:
        info = path.lstat()
    except OSError as exc:
        raise RotationError(f"cannot inspect directory {path}") from exc
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != uid or info.st_gid != gid:
        raise RotationError(f"directory type or ownership is invalid: {path}")
    if stat.S_IMODE(info.st_mode) != mode:
        raise RotationError(f"directory permissions are invalid: {path}")


def _check_regular_file(path: Path, uid: int, gid: int, mode: int) -> os.stat_result:
    try:
        info = path.lstat()
    except OSError as exc:
        raise RotationError(f"cannot inspect file {path}") from exc
    if not stat.S_ISREG(info.st_mode) or info.st_uid != uid or info.st_gid != gid:
        raise RotationError(f"file type or ownership is invalid: {path}")
    if stat.S_IMODE(info.st_mode) != mode or info.st_size <= 0:
        raise RotationError(f"file permissions or size are invalid: {path}")
    return info


def _parse_lot_time(name: str) -> datetime:
    match = LOT_NAME.fullmatch(name)
    if match is None:
        raise RotationError(f"invalid backup lot name: {name}")
    try:
        return datetime.strptime(match.group(1), "%Y%m%dT%H%M%SZ").replace(
            tzinfo=timezone.utc
        )
    except ValueError as exc:
        raise RotationError(f"invalid backup timestamp: {name}") from exc


def _validate_lot(directory: Path, uid: int, gid: int) -> datetime:
    created_at = _parse_lot_time(directory.name)
    _check_directory(directory, uid, gid, 0o700)

    try:
        children = {entry.name for entry in directory.iterdir()}
    except OSError as exc:
        raise RotationError(f"cannot list backup lot {directory}") from exc
    expected = {ARCHIVE_NAME, CHECKSUM_NAME}
    if children != expected:
        raise RotationError(f"unexpected contents in backup lot: {directory.name}")

    archive = directory / ARCHIVE_NAME
    checksum = directory / CHECKSUM_NAME
    _check_regular_file(archive, uid, gid, 0o600)
    _check_regular_file(checksum, uid, gid, 0o600)

    try:
        checksum_text = checksum.read_text(encoding="ascii")
    except (OSError, UnicodeError) as exc:
        raise RotationError(f"cannot read checksum for {directory.name}") from exc
    match = CHECKSUM_LINE.fullmatch(checksum_text)
    if match is None:
        raise RotationError(f"checksum file format is invalid: {directory.name}")

    digest = hashlib.sha256()
    try:
        with archive.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as exc:
        raise RotationError(f"cannot read archive for {directory.name}") from exc
    if digest.hexdigest() != match.group(1):
        raise RotationError(f"archive checksum mismatch: {directory.name}")
    return created_at


def _acquire_lock(lock_file: Path, uid: int, gid: int) -> int | None:
    flags = os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(lock_file, flags)
    except OSError as exc:
        raise RotationError(f"cannot open backup lock {lock_file}") from exc

    info = os.fstat(descriptor)
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_uid != uid
        or info.st_gid != gid
        or stat.S_IMODE(info.st_mode) != 0o600
    ):
        os.close(descriptor)
        raise RotationError("backup lock type, ownership, or permissions are invalid")
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(descriptor)
        return None
    return descriptor


def rotate_backups(
    backup_dir: Path,
    state_dir: Path,
    *,
    now: datetime | None = None,
    retention_days: int = RETENTION_DAYS,
    dry_run: bool = False,
    expected_uid: int | None = None,
    expected_gid: int | None = None,
) -> RotationResult:
    """Remove only complete, checksum-valid lots older than the retention window."""
    if retention_days < 1:
        raise ValueError("retention_days must be at least 1")
    if now is None:
        now = datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")

    uid = os.geteuid() if expected_uid is None else expected_uid
    gid = os.getegid() if expected_gid is None else expected_gid
    _check_directory(backup_dir, uid, gid, 0o700)
    _check_directory(state_dir, uid, gid, 0o700)

    lock_descriptor = _acquire_lock(state_dir / "backup.lock", uid, gid)
    if lock_descriptor is None:
        return RotationResult(skipped="backup is running; rotation skipped")

    try:
        current = now.astimezone(timezone.utc)
        try:
            entries = list(backup_dir.iterdir())
        except OSError as exc:
            raise RotationError(f"cannot list backup directory {backup_dir}") from exc

        lots: list[tuple[Path, datetime]] = []
        for entry in entries:
            if not entry.name.startswith(PREFIX):
                continue
            try:
                info = entry.lstat()
            except OSError as exc:
                raise RotationError(f"cannot inspect backup lot {entry.name}") from exc
            if not stat.S_ISDIR(info.st_mode):
                raise RotationError(f"backup lot is not a real directory: {entry.name}")
            lots.append((entry, _validate_lot(entry, uid, gid)))

        if not any(created_at.date() == current.date() for _, created_at in lots):
            return RotationResult(skipped="no valid backup for today; rotation skipped")

        cutoff = current - timedelta(days=retention_days)
        eligible = tuple(
            sorted(
                (directory for directory, created_at in lots if created_at < cutoff),
                key=lambda directory: directory.name,
            )
        )
        if dry_run:
            return RotationResult(eligible=tuple(path.name for path in eligible))

        for directory in eligible:
            _check_directory(directory, uid, gid, 0o700)
            shutil.rmtree(directory)
        return RotationResult(
            eligible=tuple(path.name for path in eligible),
            removed=tuple(path.name for path in eligible),
        )
    finally:
        os.close(lock_descriptor)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show expired lots without deleting them",
    )
    args = parser.parse_args(argv)
    if os.geteuid() != 0:
        print("myjobpilot-v2-retention: execution reserved for root", file=sys.stderr)
        return 77

    try:
        _check_directory(BACKUP_DIR, 0, 0, 0o700)
        _check_directory(STATE_DIR, 0, 0, 0o700)
        result = rotate_backups(
            BACKUP_DIR,
            STATE_DIR,
            dry_run=args.dry_run,
            expected_uid=0,
            expected_gid=0,
        )
    except RotationError as exc:
        print(f"myjobpilot-v2-retention: {exc}", file=sys.stderr)
        return 1

    if result.skipped:
        print(f"myjobpilot-v2-retention: {result.skipped}")
        return 0
    if not result.eligible:
        print("myjobpilot-v2-retention: no expired backup lots")
        return 0
    action = "would remove" if args.dry_run else "removed"
    for name in result.eligible:
        print(f"myjobpilot-v2-retention: {action} {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
