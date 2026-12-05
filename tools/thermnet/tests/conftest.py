import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thermnet_paths import BENCH, EXAMPLES, PKG, REPO, S2  # noqa: E402,F401
from c2o_core import eosat1  # noqa: E402


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def cfg(repo):
    return eosat1.load()


@pytest.fixture(scope="session")
def book(repo):
    """The S2 analysis outputs (JSON), read-only."""
    def load(name):
        return json.loads((S2 / name).read_text(encoding="utf-8"))
    return load


@pytest.fixture(scope="session")
def net(cfg):
    # the network books/S2 was computed with; tcs.yaml carries the iodine thruster since 2026-12-04
    from c2o_thermnet.network import s2_network
    return s2_network()
