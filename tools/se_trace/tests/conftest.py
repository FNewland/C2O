import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))   # se_trace_testutil
from se_trace_testutil import EXAMPLES, REPO, eosat1  # noqa: E402


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def cfg(repo):
    return eosat1.load(repo / "sim" / "configs" / "eosat1")


@pytest.fixture(scope="session")
def seed():
    from c2o_se_trace import model
    return model.load_requirements(EXAMPLES / "requirements")
