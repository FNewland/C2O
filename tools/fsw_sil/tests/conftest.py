import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE.parent.parent / "c2o_core" / "src"))

from fsw_sil_testutil import REPO  # noqa: E402


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def db(repo):
    from c2o_fsw_sil.database import load
    return load(repo / "sim" / "configs" / "eosat1")


@pytest.fixture(scope="session")
def sim(repo):
    from fsw_sil_testutil import sim_ok
    ok, why = sim_ok()
    if not ok:
        pytest.skip(f"simulator not runnable here: {why}")
    return repo / "sim"
