import pytest

from gnc_lab_testutil import REPO  # noqa: F401  (also puts src/ on sys.path)


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO
