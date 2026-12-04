"""Cost roll-up: D2's published numbers by two routes, moments against Monte Carlo, copula,
and the SpaceCDF Phase A limiting case."""
import json
import math
import pytest

from c2o_mfg.cases import run_cost
from c2o_mfg.cost import CostLine, moments, rollup
from c2o_mfg.dist import Dist
from mfg_testutil import EXAMPLES, copy_examples, edit_yaml


def test_two_routes_reproduce_d2_exactly(repo):
    wbs = run_cost(EXAMPLES / "eosat1_cost_d2_wbs.yaml").data
    bom = run_cost(EXAMPLES / "eosat1_cost.yaml").data
    d2 = json.loads((repo / "books" / "D2-space-systems-engineering" / "analysis" /
                     "baseline_results.json").read_text())["H4"]
    for route in (wbs, bom):
        assert route["percentiles"]["P50"] == pytest.approx(d2["p50"], abs=1e-9)
        assert route["percentiles"]["P70"] == pytest.approx(d2["p70"], abs=1e-9)
        assert route["percentiles"]["P80"] == pytest.approx(d2["p80"], abs=1e-9)
        assert route["mean_moments"] == pytest.approx(d2["mom_mean"], abs=1e-9)
        assert route["sd_moments"] == pytest.approx(d2["mom_sigma"], abs=1e-9)
        assert route["point"] == pytest.approx(d2["total"]) and route["point_percentile"] == pytest.approx(
            d2["point_percentile"])


def test_monte_carlo_against_moments():
    r = run_cost(EXAMPLES / "eosat1_cost_d2_wbs.yaml").data
    # standard error of the mean with 200 000 draws is 158/sqrt(2e5) = 0.35 kCAD
    assert r["mc_mean"] == pytest.approx(r["mean_moments"], abs=4 * 158 / math.sqrt(2e5))
    assert r["mc_sd"] == pytest.approx(r["sd_moments"], rel=0.01)
    # the two lognormal lines skew the sum: the normal approximation sits above the MC median
    assert r["normal_approx"]["P50"] > r["percentiles"]["P50"]


def test_copula_correlation_against_analytic_sd():
    lines = [CostLine("a", Dist.parse({"est": 100, "sigma": 0.2})),
             CostLine("b", Dist.parse({"est": 200, "sigma": 0.1})),
             CostLine("c", Dist.parse({"est": 50, "sigma": 0.3}))]
    for rho in (0.0, 0.3, 0.8):
        r = rollup(lines, 200_000, 11, rho)
        assert r.mc_sd == pytest.approx(moments(lines, rho)[1], rel=0.01)
    # all-normal lines: P80 by the normal approximation is exact
    r = rollup(lines, 200_000, 11, 0.3)
    assert r.percentiles[80] == pytest.approx(r.normal_percentiles[80], rel=0.002)


def test_budget_check(tmp_path):
    d = copy_examples(tmp_path)
    edit_yaml(d / "eosat1_cost.yaml", lambda doc: doc["checks"].update({"budget": 2200}))
    res = run_cost(d / "eosat1_cost.yaml")
    assert not res.passed


def test_spacecdf_phase_a_limiting_case(repo, monkeypatch):
    """SpaceCDF's cost_engine.monte_carlo draws a lognormal per WBS leaf with its median at the
    total and log-sigma s. The same lines in this tool (sigma as a fraction of the estimate,
    sigma_frac = sqrt(e^(s^2) (e^(s^2) - 1))) give the same percentiles within Monte Carlo error."""
    monkeypatch.syspath_prepend(str(repo / "design" / "packages" / "spacecdf-server" / "src"))
    monkeypatch.syspath_prepend(str(repo / "design" / "packages" / "spacecdf-common" / "src"))
    try:
        from spacecdf_server.services.cost_engine import WBSElement, monte_carlo
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"SpaceCDF cost engine not importable: {e}")
    totals = [20, 110, 38, 185, 71, 8, 12, 300, 200]
    s = 0.25
    ref = monte_carlo([WBSElement(str(i), str(i), total_keur=t) for i, t in enumerate(totals)], n=200_000,
                      seed=3, sigma=s)
    frac = math.sqrt(math.exp(s * s) * (math.exp(s * s) - 1))
    r = rollup([CostLine(str(t), Dist.parse({"est": t, "dist": "lognormal", "sigma": frac})) for t in totals],
               200_000, 3)
    assert r.percentiles[50] == pytest.approx(ref["p50"], rel=0.003)
    assert r.percentiles[80] == pytest.approx(ref["p80"], rel=0.003)
    assert r.mean == pytest.approx(ref["mean"], rel=0.003)
