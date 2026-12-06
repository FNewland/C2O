"""The network's links and the node limits as numbers in the orbit result (additive, for the web view)."""
from pathlib import Path

import pytest

from c2o_thermnet import cases

EX = Path(__file__).resolve().parents[1] / "examples" / "eosat1"


def test_orbit_result_carries_links_and_limits():
    r = cases.run_case(str(EX / "eosat1_we63_nominal.yaml"))
    ln = r.data["links"]
    assert len(ln["conductive"]) == r.data["network"]["conductors"]
    assert len(ln["radiative"]) == r.data["network"]["radiative"]
    names = set(ln["nodes"])
    assert all(a in names and b in names and g > 0 for a, b, g in ln["conductive"])
    lim = r.data["limits_c"]["battery"]
    assert (lim["low"], lim["high"]) == pytest.approx((0.0, 40.0))
    assert min(lim["cold_margin_k"], lim["hot_margin_k"]) == pytest.approx(5.0, abs=0.05)
