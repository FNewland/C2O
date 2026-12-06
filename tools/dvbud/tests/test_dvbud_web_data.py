"""Perigee and apogee history of each decay in the disposal result (additive, for the web view)."""
from pathlib import Path

import pytest

from c2o_dvbud import cases

EX = Path(__file__).resolve().parents[1] / "examples" / "eosat1"


def test_disposal_carries_decay_histories():
    r = cases.run_case(str(EX / "eosat1_natural_decay.yaml"))
    nat = r.data["natural"]
    for k, life in nat["lifetime_yr"].items():
        h = nat["history"][k]
        assert h[0][0] == 0.0 and h[0][1] == pytest.approx(513.0, abs=0.01)
        assert h[-1][0] == pytest.approx(life, rel=1e-4) and h[-1][1] == pytest.approx(120.0, abs=0.5)
    assert nat["lifetime_yr"]["exp_mean"] == pytest.approx(4.9508, abs=1e-3)       # unchanged
    pr = r.data["propulsive"]["history"]["exp_mean"]
    assert pr[0][1] == pytest.approx(390.0, abs=0.01) and pr[0][2] == pytest.approx(513.0, abs=0.01)
