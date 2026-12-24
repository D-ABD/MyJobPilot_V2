from __future__ import annotations

import fcntl
import hashlib
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from scripts.myjobpilot_v2_retention import RotationError, rotate_backups


class BackupRetentionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.backup_dir = self.root / "backups"
        self.state_dir = self.root / "state"
        self.backup_dir.mkdir(mode=0o700)
        self.state_dir.mkdir(mode=0o700)
        (self.state_dir / "backup.lock").write_bytes(b"")
        (self.state_dir / "backup.lock").chmod(0o600)
        self.now = datetime(2026, 12, 24, 3, 0, tzinfo=timezone.utc)
        self.uid = os.geteuid()
        self.gid = os.getegid()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def make_lot(self, timestamp: str, payload: bytes = b"encrypted archive") -> Path:
        lot = self.backup_dir / f"myjobpilot-v2_{timestamp}"
        lot.mkdir(mode=0o700)
        archive = lot / "myjobpilot-v2.dump.age"
        archive.write_bytes(payload)
        archive.chmod(0o600)
        digest = hashlib.sha256(payload).hexdigest()
        checksum = lot / "myjobpilot-v2.dump.age.sha256"
        checksum.write_text(f"{digest}  myjobpilot-v2.dump.age\n", encoding="ascii")
        checksum.chmod(0o600)
        return lot

    def rotate(self, *, dry_run: bool = False):
        return rotate_backups(
            self.backup_dir,
            self.state_dir,
            now=self.now,
            retention_days=30,
            dry_run=dry_run,
            expected_uid=self.uid,
            expected_gid=self.gid,
        )

    def test_removes_only_expired_valid_lot(self) -> None:
        expired = self.make_lot("20261120T020000Z")
        recent = self.make_lot("20261223T020000Z")
        today = self.make_lot("20261224T020000Z")
        unrelated = self.backup_dir / "notes"
        unrelated.mkdir()

        result = self.rotate()

        self.assertEqual(result.removed, (expired.name,))
        self.assertFalse(expired.exists())
        self.assertTrue(recent.is_dir())
        self.assertTrue(today.is_dir())
        self.assertTrue(unrelated.is_dir())

    def test_skips_when_no_backup_exists_for_today(self) -> None:
        expired = self.make_lot("20261120T020000Z")

        result = self.rotate()

        self.assertEqual(result.removed, ())
        self.assertIn("no valid backup for today", result.skipped or "")
        self.assertTrue(expired.is_dir())

    def test_dry_run_reports_without_removing(self) -> None:
        expired = self.make_lot("20261120T020000Z")
        self.make_lot("20261224T020000Z")

        result = self.rotate(dry_run=True)

        self.assertEqual(result.eligible, (expired.name,))
        self.assertEqual(result.removed, ())
        self.assertTrue(expired.is_dir())

    def test_bad_checksum_aborts_before_any_removal(self) -> None:
        expired = self.make_lot("20261120T020000Z")
        corrupt = self.make_lot("20261121T020000Z", payload=b"corrupt")
        (corrupt / "myjobpilot-v2.dump.age").write_bytes(b"changed")
        self.make_lot("20261224T020000Z")

        with self.assertRaisesRegex(RotationError, "checksum mismatch"):
            self.rotate()

        self.assertTrue(expired.is_dir())
        self.assertTrue(corrupt.is_dir())

    def test_lock_contention_skips_rotation(self) -> None:
        lock_path = self.state_dir / "backup.lock"
        descriptor = os.open(lock_path, os.O_RDWR)
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.make_lot("20261120T020000Z")
            self.make_lot("20261224T020000Z")

            result = self.rotate()

            self.assertIn("backup is running", result.skipped or "")
            self.assertEqual(result.removed, ())
        finally:
            os.close(descriptor)

    def test_symlink_named_as_lot_aborts(self) -> None:
        self.make_lot("20261224T020000Z")
        target = self.root / "target"
        target.mkdir()
        link = self.backup_dir / "myjobpilot-v2_20261120T020000Z"
        link.symlink_to(target, target_is_directory=True)

        with self.assertRaisesRegex(RotationError, "not a real directory"):
            self.rotate()


if __name__ == "__main__":
    unittest.main()
