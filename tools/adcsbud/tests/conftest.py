import pytest

from adcsbud_helpers import REPO, eosat1  # noqa: F401  (also puts src/ on sys.path)


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def cfg(repo):
    return eosat1.load()
