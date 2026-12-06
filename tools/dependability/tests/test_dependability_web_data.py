"""The additive data the web view draws: R(t) curves of an RBD case and the gate structure of a fault tree."""
from pathlib import Path

import pytest

from c2o_dependability import cases

EX = Path(__file__).resolve().parents[1] / "examples" / "eosat1"


def test_rbd_carries_r_of_t_for_the_system_and_its_blocks():
    r = cases.run_case(str(EX / "eosat1_rbd_mission.yaml"))
    c = r.data["r_of_t"]
    assert len(c["t_h"]) == len(c["R"]) == 41 and c["t_h"][0] == 0.0 and 0.9 < c["R"][0] <= 1.0          # one-shot items (release) below 1 at t = 0
    assert all(a >= b - 1e-12 for a, b in zip(c["R"], c["R"][1:]))           # never rises
    i = min(range(41), key=lambda k: abs(c["t_h"][k] - r.data["mission_time_h"]))
    assert c["R"][i] == pytest.approx(r.data["numbers"]["R@3 yr"], abs=0.01)
    assert "magnetometer" in c["blocks"] and len(c["blocks"]["magnetometer"]) == 41
    assert r.data["requirement"]["R_min"] == 0.8
    assert r.data["numbers"]["R@3 yr"] == pytest.approx(0.830295, abs=1e-6)  # existing numbers unchanged


def test_fta_carries_its_gates():
    r = cases.run_case(str(EX / "eosat1_fta_command_link.yaml"))
    t = r.data["tree"]
    assert t["top"] in t["gates"]
    events = {x for g in t["gates"].values() for x in g["inputs"] if x not in t["gates"]}
    assert events == set(r.data["q"])
