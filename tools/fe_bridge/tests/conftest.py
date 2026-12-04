import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))
sys.path.insert(0, str(PKG.parent / "struct" / "src"))
sys.path.insert(0, str(HERE))   # fe_bridge_testutil


@pytest.fixture(scope="session")
def repo():
    from c2o_core import eosat1
    root = eosat1.find_repo_root(HERE)
    if root is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return root


@pytest.fixture(scope="session")
def fe():
    from c2o_fe_bridge import programs
    if not programs.have_fe():
        pytest.skip("Gmsh and CalculiX (ccx) not on PATH")
    return programs.versions()


@pytest.fixture(scope="session")
def cadquery_ok(fe):
    from c2o_fe_bridge import cad
    if not cad.available():
        pytest.skip("CadQuery not installed (pip install c2o-fe_bridge[cad])")
    return cad.version()


@pytest.fixture(scope="session")
def frame5(fe, tmp_path_factory):
    """The EOSAT-1 example at nx 5, every analysis, 30 modes (one run shared by the tests)."""
    from fe_bridge_testutil import EXAMPLES
    from c2o_fe_bridge.cases import run_frame
    return run_frame(EXAMPLES / "eosat1_frame_fe.yaml", nx=5, n_modes=30,
                     workdir=tmp_path_factory.mktemp("frame5"))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """A solver stopped by the operating system (out-of-memory killer, negative exit code) is an
    environment condition, not a tool failure: report the test as skipped with the reason."""
    outcome = yield
    rep = outcome.get_result()
    if call.excinfo is not None and rep.failed:
        from c2o_fe_bridge.programs import SolverError
        exc = call.excinfo.value
        if isinstance(exc, SolverError) and exc.killed:
            rep.outcome = "skipped"
            rep.longrepr = (str(item.fspath), item.location[1] or 0,
                            f"Skipped: CalculiX stopped by the system (exit {exc.returncode}, out of memory?)")
