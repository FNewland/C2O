"""EOSAT-1: the tool against the D4 analysis scripts (imported read-only), the D4 number log,
and the SpaceCDF Phase A limiting case."""
import ast
import math

import pytest

from dependability_testutil import EXAMPLES, T3Y, load_book_module
from c2o_dependability import life as L
from c2o_dependability import rbd as RB
from c2o_dependability.cases import run_case

D4 = "books/D4-product-assurance-reliability/analysis"


@pytest.fixture(scope="module")
def ch03(repo):
    return load_book_module(repo / D4 / "ch03_rbd_eosat1.py", "_d4ch03")


@pytest.fixture(scope="module")
def mission(repo):
    return run_case(EXAMPLES / "eosat1_rbd_mission.yaml")


@pytest.mark.parametrize("name", sorted(p.name for p in EXAMPLES.glob("*.yaml")))
def test_example_cases_reproduce_d4(repo, name):
    """Every example's expect rows pass; only the derating case fails, on the INA226-Q1 stress."""
    res = run_case(EXAMPLES / name)
    failed = [c for c in res.checks if not c.passed]
    if name == "eosat1_derating.yaml":
        assert [c.name for c in failed] == ["INA226-Q1 voltage within its derating limit"]
    else:
        assert not failed, [(c.name, c.detail) for c in failed]


def test_mission_rbd_against_ch03(repo, ch03, mission):
    assert ch03.T == pytest.approx(T3Y / 3600, rel=1e-15)
    n = mission.data["numbers"]
    assert n["R@3 yr"] == pytest.approx(ch03.system_r()[0], abs=1e-13)
    assert n["R@1 yr"] == pytest.approx(ch03.system_r(t=ch03.HPY)[0], abs=1e-13)
    assert n["R_single_string@3 yr"] == pytest.approx(ch03.system_r(redundant=False)[0], abs=1e-13)
    for nm, r in ch03.system_r()[1]:
        assert n[f"block:{nm}@3 yr"] == pytest.approx(r, abs=1e-13), nm
    # t = 0 limit: only the one-shots remain (D4 3.3: 0.98 x (1 - 0.01^2))
    import yaml
    from c2o_dependability import RateTable
    spec = yaml.safe_load((EXAMPLES / "eosat1_rbd_mission.yaml").read_text(encoding="utf-8"))["root"]
    for b in spec["blocks"]:
        if isinstance(b.get("n"), dict):
            b["n"] = ch03.N_WHEELS
    root = RB.build(spec, RateTable.load(repo / "design/configs/reliability_rates.yaml"))
    assert RB.R(root, 0.0) == pytest.approx(0.979902, abs=5e-7)


def test_cold_pair_and_coverage_against_ch03(ch03, repo):
    res = run_case(EXAMPLES / "eosat1_rbd_obc_pair.yaml")
    n = res.data["numbers"]
    f = ch03.FIT["obc"]
    assert n["R@3 yr"] == pytest.approx(ch03.r_cold(f), abs=1e-14)
    assert n["R@3 yr"] == pytest.approx(ch03.r_cold_quad(f), abs=1e-11)          # book quadrature route
    for c in (0.90, 0.95, 0.99):
        assert n[f"variant:coverage {c:.2f}@3 yr"] == pytest.approx(ch03.r_cold(f, c=c), abs=1e-14)
    assert n["variant:dormant ratio 0@3 yr"] == pytest.approx(ch03.r_cold(f, d=0.0), abs=1e-14)
    # break-even coverage against a half-rate single unit (D4 3.15: 0.506) by the tool's API
    from scipy import optimize
    lam = L.fit_to_lambda(f)
    cstar = optimize.brentq(lambda c: L.r_cold_pair(lam, T3Y, 0.1, c) - math.exp(-lam / 2 * T3Y), 0, 1)
    assert cstar == pytest.approx(0.506, abs=5e-4)


def test_beta_factor_against_ch03(ch03):
    ft, fst = ch03.FIT["transceiver"], ch03.FIT["star_tracker"]
    for b in (0.0, 0.01, 0.05, 0.10):
        blk = RB.build({"name": "x", "type": "standby", "n": 2, "fit": ft, "dormant_ratio": 0.1, "beta": b})
        assert RB.R(blk, T3Y) == pytest.approx(ch03.r_exp(b * ft) * ch03.r_cold((1 - b) * ft), abs=1e-14)
    for b in (0.0, 0.05, 0.10):
        blk = RB.build({"name": "x", "type": "parallel", "n": 2, "fit": fst, "beta": b})
        ri = ch03.r_exp((1 - b) * fst)
        assert RB.R(blk, T3Y) == pytest.approx(ch03.r_exp(b * fst) * (1 - (1 - ri) ** 2), abs=1e-14)


def test_wheels_against_ch03(ch03):
    res = run_case(EXAMPLES / "eosat1_rbd_wheels.yaml")
    n = res.data["numbers"]
    for y in (1, 3, 5):
        r1 = ch03.r_exp(ch03.FIT["reaction_wheel"], y * ch03.HPY)
        assert n[f"R@{y} yr"] == pytest.approx(ch03.r_k_of_n(r1, 3, 4), abs=1e-14)
        assert n[f"R_single_string@{y} yr"] == pytest.approx(r1 ** 3, abs=1e-14)
    q = res.data["numbers"]["variant:beta 0.10@3 yr"]
    assert (1 - q) / (1 - n["R@3 yr"]) == pytest.approx(1.276, abs=5e-4)          # D4 ch. 6: x 1.276


def test_fmeca_against_ch05(repo, capsys):
    ch05 = load_book_module(repo / D4 / "ch05_fmeca.py", "_d4ch05")
    capsys.readouterr()
    res = run_case(EXAMPLES / "eosat1_fmeca.yaml")
    n = res.data["numbers"]
    for t in ch05.table:
        assert n[f"P:{t['id']}"] == pytest.approx(t["P"], abs=1e-15), t["id"]
        assert n[f"CN:{t['id']}"] == t["CN"], t["id"]
        assert n[f"RPN:{t['id']}"] == t["RPN"], t["id"]
    assert n["critical"] == ch05.critical_ids
    assert n["critical[tailored]"] == ch05.crit_t_ids
    assert n["spearman_CN_RPN"] == pytest.approx(ch05.spearman, abs=1e-12)
    assert n["fdir_rules_not_cited"] == [f"{p} {t:g}" for p, t in ch05.fdir_uncovered]
    assert n["n_fdir_rules"] == ch05.n_fdir_rules
    assert n["critical_not_rpn"] == ch05.ecss_only and n["rpn_not_critical"] == ch05.rpn_only


def test_derating_against_ch10(repo):
    ch10 = load_book_module(repo / D4 / "ch10_derating.py", "_d4ch10").R
    n = run_case(EXAMPLES / "eosat1_derating.yaml").data["numbers"]
    assert n["env:bus_v_max"] == ch10["bus_v_max"]
    assert n["selected:bus ceramic (EEE-INST-002)"] == ch10["cap_selected_V"]
    assert n["min_rating:bus ceramic (EEE-INST-002)"] == pytest.approx(ch10["cap_min_rating_eee_V"], abs=0.05)
    for tc in (95, 105):
        assert n[f"allowed:bus ceramic (ECSS {tc} C case)"] == pytest.approx(ch10[f"cap_ecss_ratio_{tc}C"], abs=1e-9)
        assert n[f"selected:bus ceramic (ECSS {tc} C case)"] == ch10[f"cap_ecss_selected_{tc}C_V"]
    assert n["min_rating:bus tantalum at OBC alarm (EEE-INST-002)"] == pytest.approx(ch10["tantalum_min_rating_V"], abs=0.05)
    for k in ("INA226-Q1", "INA228-Q1", "INA901-SP"):
        assert n[f"ratio:{k}:voltage"] == pytest.approx(ch10[f"{k}_cm_stress"], abs=5e-4)
    assert n["tj:GR712RC"] == ch10["tj_at_obc_alarm_C"]
    assert n["tj_limit:GR712RC"] == ch10["tj_limit_eee_C"]
    assert n["theta_max:GR712RC"] == pytest.approx(ch10["theta_max_allowed_K_per_W"], abs=0.05)
    assert n["ratio:CSD19534Q5A heater switch:vds"] == pytest.approx(ch10["mosfet_vds_stress"], abs=5e-3)


def test_weibull_against_ch02(repo, capsys):
    ch02 = load_book_module(repo / D4 / "ch02_distributions.py", "_d4ch02")
    w = RB.build({"name": "cubesat", "weibull": {"beta": ch02.BETA, "eta": f"{ch02.ETA} d"}})
    for d in (30, 365.25, 1000):
        assert RB.R(w, d * 86400) == pytest.approx(ch02.weib_R(d), abs=1e-14)
    assert L.weibull_median(ch02.BETA, ch02.ETA) == pytest.approx(ch02.ETA * math.log(2) ** (1 / ch02.BETA))


def test_command_link_dynamic_and_static(repo):
    r = run_case(EXAMPLES / "eosat1_rbd_command_link.yaml").data["numbers"]
    f = run_case(EXAMPLES / "eosat1_fta_command_link.yaml").data["numbers"]
    assert r["Q_static_exact"] == pytest.approx(f["Q_exact"], abs=1e-15)            # RBD -> tree = explicit tree
    assert f["Q_exact"] / r["Q_dynamic"] == pytest.approx(1.79, abs=0.005)            # D4: static / dynamic 1.79
    # D4: beta 0.10 with c = 1 equals c = 0.90 with beta 0 to 3 digits
    q1 = 1 - r["variant:beta 0.10, c 1.00@3 yr"]
    q2 = 1 - r["variant:beta 0.00, c 0.90@3 yr"]
    assert round(q1, 3) == round(q2, 3)


def _spacecdf_block_reliability(repo):
    """SpaceCDF's block_reliability (MIT), read from its source without importing the server."""
    src = (repo / "design/packages/spacecdf-server/src/spacecdf_server/services/reliability_model.py").read_text(
        encoding="utf-8")
    tree = ast.parse(src)
    fns = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("_num", "block_reliability")]
    ns = {"math": math, "Any": object}
    exec(compile(ast.Module(body=fns, type_ignores=[]), "spacecdf_reliability_model", "exec"), ns)
    return ns["block_reliability"]


def test_spacecdf_phase_a_limiting_case(repo):
    """Phase A (SpaceCDF) and the tool agree on k-of-n blocks with duty cycles, and on one-shots
    when k = n; with a one-shot inside k < n SpaceCDF is the more optimistic (VALIDATION.md 5.4)."""
    br = _spacecdf_block_reliability(repo)
    h = T3Y / 3600
    for fit, n, k, duty in ((1500, 4, 3, None), (2000, 2, 1, 0.25), (400, 3, 3, None), (100, 1, 1, 0.5)):
        sc = br({"failure_rate_fit": fit, "n": n, "k": k, "duty_cycle": duty}, h, 0.1)
        spec = {"name": "b", "type": "k_of_n", "k": k, "n": n, "fit": fit, "dormant_ratio": 0.1}
        if duty is not None:
            spec["duty"] = duty
        if n == 1:
            spec = {kk: v for kk, v in spec.items() if kk not in ("type", "k", "n")}
        assert RB.R(RB.build(spec), T3Y) == pytest.approx(sc, abs=1e-12)
    # one-shot with k = n: identical
    sc = br({"failure_rate_fit": 400, "n": 2, "k": 2, "data_json": {"one_shot": 0.99}}, h, 0.1)
    tool = RB.R(RB.build({"name": "w", "type": "k_of_n", "k": 2, "n": 2, "fit": 400, "one_shot": 0.99}), T3Y)
    assert tool == pytest.approx(sc, abs=1e-12)
    # one-shot with k < n: SpaceCDF separates life and deployment
    sc = br({"failure_rate_fit": 400, "n": 2, "k": 1, "data_json": {"one_shot": 0.99}}, h, 0.1)
    tool = RB.R(RB.build({"name": "w", "type": "k_of_n", "k": 1, "n": 2, "fit": 400, "one_shot": 0.99}), T3Y)
    assert sc == pytest.approx(0.99979, abs=5e-6) and tool == pytest.approx(0.99959, abs=5e-6) and sc > tool
