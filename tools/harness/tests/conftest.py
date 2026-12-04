import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE.parent.parent / "c2o_core" / "src"))

from harness_testutil import REPO  # noqa: E402


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def eosat1_run(repo):
    """The EOSAT-1 harness example, run once."""
    from c2o_harness.cases import run_harness
    from harness_testutil import EXAMPLES
    return run_harness(EXAMPLES / "eosat1_harness.yaml", repo / "sim" / "configs" / "eosat1")
