"""G/S/O coverage and duration: V1 C8.11-C8.14, P8.6 and C13.24-C13.26, with second routes."""
import importlib.util
import sys

import pytest

from aitk_common import EXAMPLES, PROCS, V1, line_scan
from c2o_ait_kit import card, coverage
from c2o_ait_kit.cases import run_coverage


def test_cpt_numbers():
    r = run_coverage(EXAMPLES / "cpt_commissioning_coverage.yaml")
    t = r.data["totals"]
    b = t["by_class"]
    assert t["steps"] == 112                                                         # V1 C8.11
    assert (b["G"]["steps"], b["S"]["steps"], b["O"]["steps"]) == (76, 28, 8)        # C8.12
    assert (b["G"]["tc"] + b["S"]["tc"], b["G"]["verify"] + b["S"]["verify"]) == (215, 275)   # C8.13
    assert (b["O"]["tc"], b["O"]["verify"]) == (12, 17)                              # C8.13 check column
    d = r.data["duration"]
    assert round(d["hours"], 1) == 6.9 and d["label"] == "engineering estimate"      # C8.14
    assert round(d["per_minute_verify_increase_h"] * 0.5, 1) == 2.3                  # C8.14b
    assert r.passed


def test_cpt_counts_by_line_scan():
    """Second route: totals from the independent line scan of the 13 files."""
    import yaml
    case = yaml.safe_load((EXAMPLES / "cpt_commissioning_coverage.yaml").read_text(encoding="utf-8"))
    tot = {"steps": 0, "tc": 0, "verify": 0}
    for e in case["cards"]:
        s = line_scan((PROCS / e["card"]).read_text(encoding="utf-8"))
        for k in tot:
            tot[k] += s[k]
        assert len(e["classification"]) == s["steps"]
    assert tot == {"steps": 112, "tc": 227, "verify": 292}


def test_leop_numbers():
    r = run_coverage(EXAMPLES / "leop_svt_coverage.yaml")
    t = r.data["totals"]
    assert (t["steps"], t["tc"], t["verify"]) == (50, 63, 119)                       # V1 C13.24
    b = t["by_class"]
    assert (b["G"]["steps"], b["S"]["steps"], b["O"]["steps"]) == (30, 17, 3)        # C13.25
    assert [round(t["share_pct"][k]) for k in "GSO"] == [60, 34, 6]
    v = r.data["variants"][0]
    assert v["moved"] == 6 and v["by_class"]["O"]["steps"] == 9 and round(v["share_pct"]["O"]) == 18   # C13.26
    assert t["tc_outside_steps"] == 0 and t["verify_outside_steps"] == 0
    assert r.passed


def _load_book_module(path, name):
    sys.dont_write_bytecode = True                 # do not write __pycache__ into the book folder
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = False


def test_matches_book_leop_script(repo):
    """The V1 script's own parsers (stdlib only, imported read-only) and the tool agree card by card."""
    v1 = _load_book_module(V1 / "analysis" / "ch13_svt_coverage.py", "_v1ch13")
    r = run_coverage(EXAMPLES / "leop_svt_coverage.yaml")
    for (cid, fn), mine in zip(v1.CARDS, r.data["cards"]):
        text = (v1.LEOP / fn).read_text(encoding="utf-8")
        steps, n_tc, n_ver = v1.parse(text)
        assert (cid, len(steps), n_tc, n_ver) == (mine["card"], mine["steps"], mine["tc"], mine["verify"])
        assert {k: v[0] for k, v in v1.CLASS[cid].items()} == {k: v[0] for k, v in mine["classification"].items()}


def test_duration_closed_form_and_p8_6():
    assert coverage.duration_h(20, 30, 30.0) == pytest.approx((30 + 20 + 15) / 60)   # V1 P8.6 1.08 h
    assert coverage.duration_h(0, 0, 60.0) == 1.0
    with pytest.raises(ValueError):
        coverage.duration_h(-1, 0)


def test_variant_and_classification_errors(cat):
    c = card.load(PROCS / "commissioning" / "eps_checkout.md")
    cov = coverage.card_coverage(c, {str(i): ["G", "why"] for i in range(1, 8)})
    assert cov.by_class["G"] == {"steps": 7, "tc": 10, "verify": 14}
    v = coverage.variant([cov], [{"card": "COM-001", "steps": ["3", "4"], "to": "S"}])
    assert v["by_class"]["S"]["steps"] == 2 and v["moved"] == 2
    with pytest.raises(ValueError):
        coverage.variant([cov], [{"card": "COM-999", "steps": ["1"], "to": "O"}])
    with pytest.raises(ValueError):
        coverage.card_coverage(c, {"1": "G"})
