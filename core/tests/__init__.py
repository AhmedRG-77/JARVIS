import logging

# Keep test runs quiet and make sure they never append to the real
# logs/jarvis.log. This runs before any J.A.R.V.I.S module is imported.
logging.disable(logging.CRITICAL)

# Snapshot the real database before any test runs (see real_db_guard.py).
from core.tests import real_db_guard  # noqa: E402,F401
