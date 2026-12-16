"""Suite-wide test settings.

The rule-based interface proposer runs automatically after every element
create/update/delete (routers/elements.py ``_auto_propose``). Most tests pin the
exact links they create themselves, so the automatic run is off by default in
the suite; the proposer's own tests (tests/test_api/test_interface_proposer_api.py)
switch it back on with ``monkeypatch.setenv("SPACECDF_AUTO_PROPOSE", "1")``.
populate-subsystems and POST /interfaces/propose always run the proposer.
"""
from __future__ import annotations

import os

os.environ.setdefault("SPACECDF_AUTO_PROPOSE", "0")
# Interface requirements generated from accepted links (services/interface_requirements.py):
# off by default for the same reason; tests/test_api/test_electrical_api.py switches it on.
os.environ.setdefault("SPACECDF_AUTO_IRD", "0")
# The parameter register samples its computed values a moment after every design change
# (services/parameter_register.py ``note_mutation``): a background task per study. Off by default
# in the suite for the same reason; tests/test_api/test_parameter_register.py switches it on.
os.environ.setdefault("SPACECDF_REGISTER_AUTOSAMPLE", "0")

# --- Test database -----------------------------------------------------------------------
# The server reads DATABASE_URL when ``spacecdf_server.db.engine`` is imported and defaults to
# ``./spacecdf.db``: the working database of whoever runs the suite. Several test modules build
# ``TestClient(app)`` without entering the application lifespan, so ``init_db`` never runs for them:
# they then pass or fail with the age of that file (an older file lacks tables or columns the code
# writes), and they leave their test studies in it. Unless the caller has chosen a database, the
# suite therefore runs on a fresh SQLite file in a temporary folder, with every table created here
# from the current models. A test that enters the lifespan runs ``init_db`` on the same file, which
# is idempotent.
import atexit as _atexit
import shutil as _shutil
import tempfile as _tempfile
from pathlib import Path as _Path

if "DATABASE_URL" not in os.environ:
    _db_dir = _Path(_tempfile.mkdtemp(prefix="spacecdf-test-db-"))
    _db_file = _db_dir / "spacecdf_test.db"
    os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_db_file}"
    _atexit.register(_shutil.rmtree, _db_dir, True)

    def _create_test_schema() -> None:
        from sqlalchemy import create_engine

        from spacecdf_server.db.models import Base

        engine = create_engine(f"sqlite:///{_db_file}")
        try:
            Base.metadata.create_all(engine)
        finally:
            engine.dispose()

    _create_test_schema()
