"""Helpers that prove the tests never touch the real J.A.R.V.I.S database.

Everything here is read-only: it never creates, opens for writing, or
connects to database/jarvis_memory.db.
"""

import hashlib
from pathlib import Path


REAL_DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "database"
    / "jarvis_memory.db"
)


def snapshot_file(path):
    """Return (exists, size, mtime_ns, sha256_hex) for a file.

    A missing file is represented as (False, None, None, None).
    """

    path = Path(path)

    if not path.exists():
        return (False, None, None, None)

    digest = hashlib.sha256()

    with open(path, "rb") as handle:

        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)

    stat = path.stat()

    return (True, stat.st_size, stat.st_mtime_ns, digest.hexdigest())


# Captured when the test package is first imported, which happens
# before any test runs.
REAL_DB_BEFORE = snapshot_file(REAL_DB_PATH)
