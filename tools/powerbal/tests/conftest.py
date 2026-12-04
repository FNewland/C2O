import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from powerbal_testsupport import REPO, S3_OUT  # noqa: E402


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def s3(repo):
    """The S3 volume's recorded script outputs (read only)."""
    if not S3_OUT.is_dir():
        pytest.skip("books/S3 analysis outputs not found")

    def load(name):
        d = json.loads((S3_OUT / name).read_text(encoding="utf-8"))
        return d.get("numbers", d)

    return load


@pytest.fixture(scope="session")
def eos(repo):
    """EOSAT-1 loss stack, geometry, battery, orbit case and year sweep from the loader."""
    from c2o_powerbal import eosat1io
    from c2o_powerbal.geometry import OrbitCase, year_sweep
    cfg = eosat1io.load()
    ls, _ = eosat1io.loss_stack(cfg)
    oc = OrbitCase.from_spec(cfg.orbit)
    return {"cfg": cfg, "ls": ls, "geom": eosat1io.geometry(cfg), "bat": eosat1io.battery(cfg),
            "oc": oc, "sweep": year_sweep(oc)}
