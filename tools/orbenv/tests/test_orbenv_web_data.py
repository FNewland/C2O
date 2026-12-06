"""Altitude history of each lifetime run in the result data (additive, for the web view's decay curve)."""
from pathlib import Path

import pytest

from c2o_orbenv import cases

EX = Path(__file__).resolve().parents[1] / "examples" / "eosat1"


def test_lifetime_runs_carry_their_altitude_history():
    r = cases.run_case(str(EX / "eosat1_lifetime.yaml"))
    for d in r.data["lifetimes"].values():
        h = d["history"]
        assert 2 <= len(h) <= 310
        assert h[0][0] == 0.0 and h[-1][0] == pytest.approx(d["lifetime_yr"], rel=1e-4)
        assert all(a[1] >= b[1] for a, b in zip(h, h[1:]))
