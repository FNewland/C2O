"""Derating rules and the PDM part stress analysis against the D4 script run as a process."""
import json
import subprocess
import sys

import pytest

from pcb_testutil import EXAMPLES
from c2o_pcb import derating as D
from c2o_pcb.cases import run_case


def test_rule_curves():
    ecss, eee = D.load_standard("ecss"), D.load_standard("eee-inst-002")
    r = ecss.rule("capacitor_ceramic", "voltage")
    assert [D.load_ratio(r, t) for t in (25, 85, 95, 105, 110, 111)] == pytest.approx([0.6, 0.6, 0.52, 0.44, 0.4, 0.0])
    tant = eee.rule("capacitor_tantalum_solid", "voltage")
    assert D.load_ratio(tant, 60) == 0.5 and D.load_ratio(tant, 90) == pytest.approx(0.4)
    res = eee.rule("resistor_chip", "power")
    assert D.load_ratio(res, 94) == pytest.approx(0.3)
    assert D.tj_limit(ecss.rule("ic_digital", "tj"), 150) == 110
    assert D.tj_limit(ecss.rule("ic_digital", "tj"), 125) == 85             # D4 problem 10.7
    assert D.tj_limit(eee.rule("ic_digital", "tj"), 125) == 85


def test_pdm_example():
    r = run_case(EXAMPLES / "pdm_derating.yaml")
    assert r.passed and not r.data["overstressed"]
    s = {(d["ref"], d["parameter"]): d["stress"] for d in r.data["rows"]}
    assert s[("C1-C20", "voltage")] == pytest.approx(34 / 63)
    assert s[("U9-U17", "input_cm")] == pytest.approx(34 / 65)


def test_alternatives_fail_on_purpose():
    r = run_case(EXAMPLES / "pdm_monitor_alternatives.yaml")
    assert not r.passed
    assert r.data["overstressed"] == ["INA226-Q1 input_cm"]


def test_matches_d4_script(repo):
    """D4's own prototype, run as a separate process (it reads the configs at import)."""
    script = repo / "books" / "D4-product-assurance-reliability" / "analysis" / "ch10_derating.py"
    if not script.is_file():
        pytest.skip("D4 analysis script not present")
    out = subprocess.run([sys.executable, "-B", str(script), "--json"], capture_output=True, text=True,
                         timeout=120, cwd=script.parent)
    d4 = json.loads(out.stdout)
    eee = D.load_standard("eee-inst-002")
    ecss = D.load_standard("ecss")
    need, pick = D.min_rating(d4["bus_v_max"], eee.rule("capacitor_ceramic", "voltage"), 60.0,
                              [6.3, 10, 16, 25, 35, 50, 63, 100, 200, 250, 500])
    assert need == pytest.approx(d4["cap_min_rating_eee_V"], abs=0.05) and pick == d4["cap_selected_V"]
    for tc in (60, 85, 95, 105):
        assert D.load_ratio(ecss.rule("capacitor_ceramic", "voltage"), tc) == pytest.approx(
            d4[f"cap_ecss_ratio_{tc}C"], abs=1e-3)
    for k, vr in (("INA226-Q1", 36.0), ("INA228-Q1", 85.0), ("INA901-SP", 65.0)):
        rows = D.stress_rows({"ref": k, "family": "ic_linear", "ratings": {"input_cm": vr},
                              "applied": {"input_cm": d4["bus_v_max"]}}, [eee])
        assert rows[0].stress == pytest.approx(d4[f"{k}_cm_stress"], abs=1e-3)
        assert rows[0].passes["eee-inst-002"] == d4[f"{k}_pass"]
    assert D.tj_limit(ecss.rule("ic_digital", "tj"), 150) == d4["tj_limit_ecss_C"]
    assert D.tj_limit(eee.rule("ic_digital", "tj"), 150) == d4["tj_limit_eee_C"]


def test_unknown_family_refused():
    with pytest.raises(D.DeratingError, match="none of the standards"):
        D.stress_rows({"ref": "X", "family": "relay", "ratings": {}, "applied": {}}, [D.load_standard("ecss")])
