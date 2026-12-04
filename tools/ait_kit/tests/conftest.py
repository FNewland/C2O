import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE.parent.parent / "c2o_core" / "src"))

from aitk_common import REPO  # noqa: E402


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def cat(repo):
    from c2o_ait_kit import catalog
    return catalog.load(repo / "sim" / "configs" / "eosat1")
