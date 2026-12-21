# The "zz" in the file name makes unittest load this module last, so its
# final check runs after every other test in the suite.

import os
import tempfile
import unittest
from pathlib import Path

from core.tests.real_db_guard import (
    REAL_DB_BEFORE,
    REAL_DB_PATH,
    snapshot_file
)
from database.performance import DEFAULT_DB_PATH


class SnapshotHelperTests(unittest.TestCase):

    def make_file(self, content):

        folder = self.enterContext(tempfile.TemporaryDirectory())
        path = Path(folder) / "sample.db"
        path.write_bytes(content)

        return path

    def test_missing_file_is_reported_as_missing(self):

        folder = self.enterContext(tempfile.TemporaryDirectory())

        self.assertEqual(
            snapshot_file(Path(folder) / "nothing.db"),
            (False, None, None, None)
        )

    def test_unchanged_file_gives_identical_snapshots(self):

        path = self.make_file(b"jarvis")

        self.assertEqual(snapshot_file(path), snapshot_file(path))

    def test_hash_catches_a_change_that_keeps_size_and_mtime(self):

        path = self.make_file(b"aaaa")
        fixed_time = 1_700_000_000_000_000_000

        os.utime(path, ns=(fixed_time, fixed_time))
        before = snapshot_file(path)

        path.write_bytes(b"bbbb")
        os.utime(path, ns=(fixed_time, fixed_time))
        after = snapshot_file(path)

        self.assertEqual(before[1], after[1])
        self.assertEqual(before[2], after[2])
        self.assertNotEqual(before[3], after[3])
        self.assertNotEqual(before, after)


class RealDatabaseUntouchedTests(unittest.TestCase):

    def test_guard_points_at_the_real_database(self):

        self.assertEqual(REAL_DB_PATH, DEFAULT_DB_PATH)

    def test_real_database_is_byte_for_byte_unchanged(self):

        # Compares existence, size, modification time and SHA-256
        # against the snapshot taken before the suite started.
        self.assertEqual(
            snapshot_file(REAL_DB_PATH),
            REAL_DB_BEFORE,
            "database/jarvis_memory.db changed while the tests ran."
        )


if __name__ == "__main__":
    unittest.main()
