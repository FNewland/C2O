"""Decay histories in the lifetime result (additive, for the web view's decay curve)."""
from pathlib import Path

import pytest

from c2o_compliance import cases

EX = Path(__file__).resolve().parents[1] / "examples" / "eosat1"


def test_lifetime_carries_decay_histories_ending_near_the_lifetime():
    r = cases.run_case(str(EX / "eosat1_lifetime.yaml"))
    for orbit, acts in r.data["lifetime_yr"].items():
        for act, life in acts.items():
            h = r.data["history"][orbit][act]
            assert h[0][0] == 0.0 and h[0][2] == pytest.approx(r.data["orbits"][orbit]["apogee_km"], abs=0.01)
            assert h[-1][0] == pytest.approx(life, rel=0.02)        # coarser grid than the lifetime solver
            assert h[-1][1] == pytest.approx(120.0, abs=1.0)
    assert r.data["lifetime_yr"]["natural"]["mean"] == pytest.approx(4.9508, abs=1e-3)
