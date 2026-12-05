"""The tool reproduces the numbers D2's analysis scripts compute for EOSAT-1.

The scripts run as separate processes with their JSON written to a temporary folder (and bytecode
writing off), so nothing is written into books/. Scripts that always write into books/ are not run;
their committed results files are read instead (ch07_results.json).
"""
import json
import os
import re
import subprocess
import sys

import pytest
import yaml

from se_trace_testutil import D2, EXAMPLES, book_json, run_book_script
from c2o_se_trace import budgets as bud
from c2o_se_trace import cases, graph, model, quality, trace, vcd


def _book_module_text(name):
    return (D2 / "analysis" / name).read_text(encoding="utf-8")


D2_PROP_PENDING = pytest.mark.xfail(
    strict=False,
    reason="books/D2 analysis script reads prop.yaml keys or values of the former LMP-103S module "
           "(isp_bol_s, isp_eol_s, 0.400 kg); prop.yaml carries the iodine thruster since 2026-12-04 "
           "(docs/compliance/EOSAT1_IODINE_BASELINE.md). Remove when D2 is revised.")


def test_seed_example_equals_the_book_seed_set(seed):
    """examples/eosat1/requirements is the book's SEED, field by field."""
    if D2 is None:
        pytest.skip("books/D2 not found")
    src = _book_module_text("ch02_requirements_metrics.py")
    book = yaml.safe_load(re.search(r'SEED = r"""(.*?)"""', src, re.S).group(1))
    lv = {"MR": "mission", "SR": "system", "SSR": "subsystem", "IR": "interface", "OR": "operations"}
    assert [r["id"] for r in book] == [r.id for r in seed]
    for b, r in zip(book, seed):
        assert (r.text, r.level, r.parent, r.method, r.owner) == (b["text"], lv[b["lvl"]], b["parent"], b["method"], b["owner"])
        tb = [(t.kind, t.closed_at or "open") for t in r.tbx]
        assert tb == ([(b["tbd"], b["tbd_close"])] if b.get("tbd") else [])
        kind = b["trace"]["kind"]
        ours = r.config[0].kind if r.config else "none"
        assert ours == {"config": "config", "computed": "derived", "number": "number", "manual": "manual",
                        "consistency": "keys", "range": "keys", "none": "none"}[kind], r.id


@D2_PROP_PENDING
def test_chapter_2_metrics_script(seed, cfg, tmp_path):
    b = run_book_script("ch02_requirements_metrics.py", [], tmp_path)
    s = graph.structure(seed)
    assert b["n"] == s.n and b["levels"] == {model.LEVEL_CODES[k]: v for k, v in s.by_level.items()}
    assert b["up_cov"] == pytest.approx(s.upward_pct) and b["orphans"] == s.orphans
    assert b["down_cov"] == pytest.approx(s.downward_pct) and b["childless"] == s.widows
    assert b["meth_cov"] == pytest.approx(s.method_pct) and b["no_method"] == s.no_method
    assert b["burn"] == graph.tbx_register(seed)["open_at"]
    assert b["quality"] == quality.by_requirement(quality.check_all(seed, "d2"))
    res = trace.evaluate_requirements(seed, cfg)
    st = trace.requirement_status(res)
    assert b["n_traced"] == sum(1 for r in seed if r.config)
    assert b["n_auto"] == sum(1 for v in st.values() if v in ("PASS", "FAIL"))
    assert b["n_pass"] == sum(1 for v in st.values() if v == "PASS") and b["fails"] == ["SR-MASS-001"]
    by = {r.requirement: r for r in res}
    for rid, (status, val, _src) in b["eval"].items():
        if status in ("PASS", "FAIL"):
            assert by[rid].status == status, rid
            ours = by[rid].value
            if isinstance(val, (int, float)) and not isinstance(ours, list):
                # the book compares raw values; the tool compares SI when the threshold has a unit
                disp = by[rid].value_display
                assert disp == pytest.approx(val, rel=1e-3, abs=1e-4) or ours == pytest.approx(val, rel=1e-3), rid
            elif isinstance(val, list) and isinstance(by[rid].value_display, list):
                assert by[rid].value_display == pytest.approx(val), rid
            elif isinstance(val, list):          # all_equal consistency trace: one value for every key
                assert all(by[rid].value_display == pytest.approx(x) for x in val), rid
        else:
            assert by[rid].status == ("MANUAL" if status == "MANUAL" else "NONE"), rid


@D2_PROP_PENDING
def test_chapter_2_dv_trace_script(repo):
    """Worked example 2C: 66.9 m/s pass on the live configuration, 63.6 m/s fail on the copy."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, str(D2 / "analysis" / "ch02_dv_trace.py")], capture_output=True, text=True,
                       env=env, timeout=300)
    assert p.returncode == 0, p.stderr[-2000:]
    live, pert = re.findall(r"dV = .*?= ([\d.]+) m/s -> (PASS|FAIL)|dV = ([\d.]+) m/s -> (PASS|FAIL)", p.stdout)[:2]
    assert (live[0] or live[2], live[1] or live[3]) == ("66.9", "PASS")
    assert (pert[0] or pert[2], pert[1] or pert[3]) == ("63.6", "FAIL")
    m = re.search(r"propellant for exactly 64.1 m/s = ([\d.]+) kg", p.stdout)
    import math
    from c2o_core.units import g0
    assert float(m.group(1)) == pytest.approx(12.0 * (math.exp(64.1 / (208 * g0)) - 1), abs=5e-5)


@D2_PROP_PENDING
def test_baseline_check_h1_to_h3(cfg, tmp_path):
    b = run_book_script("00_baseline_check.py", [], tmp_path)
    mass = bud.evaluate_budget(bud.load_budget(EXAMPLES / "budgets" / "eosat1_mass.yaml", cfg))
    for ph, r in zip(b["H1"]["phases"], mass):
        assert r["phase"] == ph["phase"]
        assert r["total"] == pytest.approx(ph["wet"], abs=1e-9) and r["margin_pct"] == pytest.approx(ph["margin_pct"])
    assert mass[0]["maturity_allowance_pct"] == pytest.approx(b["H1"]["equipment_allowance_pct"])
    assert mass[0]["items"][-1]["cbe"] == pytest.approx(b["H1"]["unallocated"])
    pw = bud.evaluate_budget(bud.load_budget(EXAMPLES / "budgets" / "eosat1_power.yaml", cfg))
    g = next(r for r in pw if r["policy"] == "gsfc_std_1000_rev_i")
    e = next(r for r in pw if r["policy"] == "esa_sre_pa_2011_097")
    assert g["margin_vs_capability_pct"] == pytest.approx(b["H2"]["margin_vs_capability_pct"])
    assert g["margin_over_demand_pct"] == pytest.approx(b["H2"]["margin_over_load_pct"])
    assert e["required"] == pytest.approx(b["H2"]["esa_required_gen"])
    dv = bud.evaluate_budget(bud.load_budget(EXAMPLES / "budgets" / "eosat1_dv.yaml", cfg))
    own = next(r for r in dv if r["policy"] == "eosat1_prop_rule")
    esa = next(r for r in dv if r["policy"] == "esa_sre_pa_2011_097")
    assert own["capability"] == pytest.approx(b["H3"]["capability"])
    assert own["demand"] == pytest.approx(b["H3"]["deterministic"])
    assert own["required"] == pytest.approx(b["H3"]["req_eosat"]) and esa["required"] == pytest.approx(b["H3"]["req_esa"])


def test_chapter_7_results(cfg):
    """Committed analysis/ch07_results.json (7A, 7C, problem 7.8)."""
    c7 = book_json("ch07_results.json")
    mass = bud.evaluate_budget(bud.load_budget(EXAMPLES / "budgets" / "eosat1_mass.yaml", cfg))
    for r, b in zip(mass, c7["7A"]["rows"]):
        assert (r["review"], r["phase"]) == (b["review"], b["phase"])
        assert r["mev"] == pytest.approx(b["mev"]) and r["total"] == pytest.approx(b["wet"])
        assert r["allowance_pct"] == pytest.approx(b["allowance_pct"])
    assert mass[2]["total"] / 0.90 == pytest.approx(c7["7A"]["alloc10"])
    dv = bud.evaluate_budget(bud.load_budget(EXAMPLES / "budgets" / "eosat1_dv.yaml", cfg))
    own = next(r for r in dv if r["policy"] == "eosat1_prop_rule")
    assert own["zero_margin_factor"]["drag make-up, 2 yr"] == pytest.approx(c7["7C"]["f0"])
    assert own["required"] == pytest.approx(c7["7C"]["req_e"])
    tr = bud.trend([0, 4, 8, 12], [30.0, 27.0, 24.5, 21.0])
    assert tr["slope"] == pytest.approx(c7["problems"]["P8"]["slope"]) and tr["reaches"](10) == pytest.approx(c7["problems"]["P8"]["t10"])


@D2_PROP_PENDING
def test_chapter_13_script(cfg, tmp_path):
    """13A VCD roll-up, 13C timers (B-4, B-5), 13E delta-V."""
    if not (D2 / "analysis" / "ch13_power_budget_run.json").is_file():
        pytest.skip("cached power_budget run not present")
    b = run_book_script("ch13_verification.py", ["--cached", str(D2 / "analysis" / "ch13_power_budget_run.json")], tmp_path)
    lines, hdr = model.load_vcd(EXAMPLES / "vcd" / "eosat1_vcd_ar_sample.yaml")
    src = _book_module_text("ch13_verification.py")
    import ast
    book_lines = ast.literal_eval("[" + re.search(r"^VCD = \[(.*?)^\]", src, re.S | re.M).group(1) + "]")
    assert [(ln.id, ln.method, ln.status) for ln in lines] == \
        [(x[0], x[2].split(","), x[4].lower()) for x in book_lines]
    r = vcd.rollup(lines, hdr["stages"], "AR")
    v = b["vcd"]
    assert (r["n"], r["due_by_at"], r["closed_by_at"]) == (v["n"], v["planned_by_AR"], v["closed_by_AR"])
    assert r["closed_by_at_pct"] == pytest.approx(v["closed_by_AR_pct"])
    assert r["planned_per_stage"] == v["planned_per_stage"] and r["achieved_cum"] == v["achieved_cum_to_AR"]
    assert r["methods_lines"] == v["methods_lines"] and r["multi_method_lines"] == v["multi_method_lines"]
    assert r["open_ncr"] == v["open_ncr_ids"] and r["open_iov"] == v["open_iov_ids"]
    assert r["closed_rfd"] == v["closed_special"]["closed-RFD"] and r["closed_ops"] == v["closed_special"]["closed-OPS"]
    tm = cases.run_trace(EXAMPLES / "timers", cfg=cfg).data
    vals = {t["requirement"]: t["value_display"] for t in tm["traces"]}
    assert vals["OR-001"] == b["ops"]["separation_timer_s"] and vals["OR-002"] == b["ops"]["cmd_loss_timeout_s"]
    assert tm["flowdown"][0]["shortfall"] == pytest.approx(-b["ops"]["sep_minus_cds_s"])
    seed = model.load_requirements(EXAMPLES / "requirements")
    dv = next(x for x in trace.evaluate_requirements(seed, cfg) if x.requirement == "SR-DV-001")
    assert dv.value == pytest.approx(b["dv"]["cap_mean"]) and dv.margin == pytest.approx(b["dv"]["margin"])
    assert sum(1 for _ in cfg.raw("procedures/procedure_index.yaml:procedures")) == b["ops"]["procedures"]


@D2_PROP_PENDING
def test_chapter_14_reserve(cfg, tmp_path):
    b = run_book_script("ch14_operations_eol.py", [], tmp_path)["dv"]
    r = bud.evaluate_budget(bud.load_budget(EXAMPLES / "budgets" / "eosat1_dv_elr_reserve.yaml", cfg))[0]
    assert r["remaining_before_reserve"] == pytest.approx(b["remaining_at_ELR"])
    assert r["margin"] == pytest.approx(b["reserve_margin_at_ELR"])
    assert r["zero_margin_factor"]["drag make-up, 2 yr"] == pytest.approx(b["k_break"])


def test_appendix_tables_quote_the_same_numbers():
    """Appendix B Table B.1 and Appendix C Table C.1 (text) against the tool's example outputs."""
    if D2 is None:
        pytest.skip("books/D2 not found")
    b = (D2 / "chapters" / "92_appendix_b_se_trace.md").read_text(encoding="utf-8")
    c = (D2 / "chapters" / "93_appendix_c_margins.md").read_text(encoding="utf-8")
    for s in ("capability 66.9 m/s ≥ 64.1 m/s", "capability 63.6 m/s < 64.1 m/s", "1800 s and 86 400 s",
              "fails by 900 s", "20 due by AR, 14 closed (70.0 %)"):
        assert s in b
    for s in ("wet 16.27 kg; margin −35.6 %", "wet 14.95 kg; margin −24.6 %", "wet 14.06 kg; margin −17.2 %",
              "wet 12.41 kg; margin −3.4 %", "10.1 % over CBE", "41.2 % against capability; 70.2 % over load",
              "required 64.1 m/s; margin +2.8 m/s", "required 74.0 m/s; margin −7.2 m/s",
              "margin 11.7 % against 6.00 kg", "margin 25.3 %", "45.7 m/s at ELR; reserve met to 1.51 × design drag"):
        assert s in c
