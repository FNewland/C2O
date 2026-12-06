"""Technical budgets and margins (D2 Appendix C cases C-1 to C-11) with independent routes."""
import math

import pytest

from se_trace_testutil import EXAMPLES
from c2o_core import margins as cm
from c2o_core.units import g0
from c2o_se_trace import budgets as bud

B = EXAMPLES / "budgets"


def _by(results, review=None, policy=None):
    return next(r for r in results if (review is None or r["review"] == review)
                and (policy is None or r["policy"] == policy))


@pytest.fixture(scope="module")
def mass(cfg):
    return bud.evaluate_budget(bud.load_budget(B / "eosat1_mass.yaml", cfg))


def test_c1_to_c4_mass_by_review(mass):
    want = {"SRR": (16.29, -35.7), "PDR": (14.96, -24.7), "CDR": (14.09, -17.4), "AR": (12.39, -3.2)}
    for rev, (wet, m) in want.items():
        r = _by(mass, rev)
        assert round(r["total"], 2) == wet and round(r["margin_pct"], 1) == m
        assert not r["passed"]
    assert round(_by(mass, "PDR")["allocation_for_zero_margin"], 2) == 14.96


def test_c5_equipment_allowance_and_limiting_cases(mass, cfg):
    r = _by(mass, "PDR")
    assert round(r["maturity_allowance_pct"], 1) == 10.4
    assert 5.0 < r["maturity_allowance_pct"] < 20.0             # bounded by all-A and all-D
    # node masses (X-01): sum 10.90 kg, unallocated 1.10 kg; iodine unit 1.2 kg wet - 0.378 kg = 0.822 kg
    cbe = {i["name"]: i["cbe"] for i in r["items"]}
    assert cbe["unallocated (X-01)"] == pytest.approx(1.098, abs=1e-3)
    assert cbe["propulsion unit dry"] == pytest.approx(0.822, abs=1e-9)
    # second route for the propulsion line: tcs.yaml prop (600 J/K) and reservoir (200 J/K) nodes
    c1 = cfg.raw("subsystems/tcs.yaml:network.nodes.prop.capacitance_j_per_k")
    c2 = cfg.raw("subsystems/tcs.yaml:network.nodes.thruster.capacitance_j_per_k")
    assert (c1 + c2 - 0.378 * 145) / 896 == pytest.approx(cbe["propulsion unit dry"], abs=0.02)
    # second route for the battery line: the tcs.yaml capacitance comment 0.5 kg x 900 + 0.1 kg x 896
    cap = cfg.raw("subsystems/tcs.yaml:network.nodes.battery.capacitance_j_per_k")
    assert abs(0.5 * 900 + 0.1 * 896 - cap) < 1.0
    # limiting cases: every item category A or D (D2 ch07 7A), system margin of Phase A
    for cat, k in (("A", 1.05), ("D", 1.20)):
        doc = {"budget": "mass", "policy": "d1_table_8_4", "allocation": "12.00 kg", "phase": "A",
               "propellant": {"value": "0.378 kg"},
               "items": [{"name": "all", "cbe": "12.0 kg", "category": cat}]}
        x = bud.evaluate_budget(bud.budget_from_dict(doc))[0]
        assert x["total"] == pytest.approx(12.0 * k * 1.20 + 0.378 * 1.02)


def test_margin_equals_core_helper(mass):
    """The tracker's margin is c2o_core.margins.margin_vs_allocation of the total (TOOL_MAP T1 form)."""
    for r in mass:
        assert r["margin_pct"] / 100 == pytest.approx(cm.margin_vs_allocation(12.0, r["total"], 0.0))


def test_core_margin_policy_check_is_the_zero_system_margin_case(tmp_path):
    """One item, no system margin, no propellant: the tracker equals MarginPolicy.check (M = (A - CBE(1+c))/A)."""
    p = tmp_path / "p.yaml"
    p.write_text("schema: c2o.margin_policy/1\nname: t\nsource: test\nbudgets:\n  mass:\n"
                 "    contingency: {C: 0.10}\n    system_margin: {B: 0.0}\n", encoding="utf-8")
    doc = {"budget": "mass", "policy": str(p), "allocation": "10 kg", "phase": "B",
           "items": [{"name": "x", "cbe": "8 kg", "category": "C"}]}
    x = bud.evaluate_budget(bud.budget_from_dict(doc))[0]
    assert x["margin_pct"] / 100 == pytest.approx(cm.MarginPolicy.from_yaml(p).check("mass", "B", "C", 10.0, 8.0).margin)


def test_c6_power(cfg):
    res = bud.evaluate_budget(bud.load_budget(B / "eosat1_power.yaml", cfg))
    g = _by(res, policy="gsfc_std_1000_rev_i")
    assert round(g["margin_vs_capability_pct"], 1) == 41.2 and round(g["margin_over_demand_pct"], 1) == 70.2
    assert all(v["met"] for v in g["thresholds"].values()) and g["passed"]
    e = _by(res, policy="esa_sre_pa_2011_097")
    assert round(e["required"], 1) == 35.0 and e["passed"]
    assert e["required"] == pytest.approx(26.5 * 1.10 * 1.20)                 # by hand


def test_c7_c8_dv_two_policies(cfg):
    res = bud.evaluate_budget(bud.load_budget(B / "eosat1_dv.yaml", cfg))
    own = _by(res, policy="eosat1_prop_rule")
    esa = _by(res, policy="esa_sre_pa_2011_097")
    # iodine thruster (D2 revised 2026-12-04): both rules close (the former module gave +2.8 / -7.2 m/s)
    assert round(own["capability"], 1) == 354.3 and round(own["required"], 2) == 65.75
    assert round(own["margin"], 1) == 288.6 and own["passed"]
    assert round(esa["required"], 2) == 75.67 and round(esa["margin"], 1) == 278.7 and esa["passed"]
    # by hand: 40.20 x 1.05 + 16.73 x 2 ; 56.93 x 1.05 x 1.10 ; capability 1165 g0 ln(12.378/12)
    assert esa["required"] == pytest.approx(40.20 * 1.05 + 16.73 * 2.0)
    assert own["required"] == pytest.approx(56.93 * 1.05 * 1.10)
    assert own["capability"] == pytest.approx(1165 * g0 * math.log(12.378 / 12.0))
    # D2 Chapter 7: drag factor for zero dV margin 17.5 = (354.3/1.155 - 56.93)/15.11 + 1
    k = own["zero_margin_factor"]["drag make-up, 2 yr"]
    assert round(k, 1) == 17.5 and k == pytest.approx((own["capability"] / 1.155 - 56.93) / 15.11 + 1)


def test_zero_margin_factor_really_zeroes_the_margin(cfg):
    b = bud.load_budget(B / "eosat1_dv.yaml", cfg)
    b.policies = ["eosat1_prop_rule"]
    k = bud.evaluate_budget(b)[0]["zero_margin_factor"]["drag make-up, 2 yr"]
    for it in b.items:
        if it.name == "drag make-up, 2 yr":
            it.value *= k
    assert bud.evaluate_budget(b)[0]["margin"] == pytest.approx(0.0, abs=1e-9)


def test_c11_elr_reserve(cfg):
    r = bud.evaluate_budget(bud.load_budget(B / "eosat1_dv_elr_reserve.yaml", cfg))[0]
    assert round(r["remaining_before_reserve"], 1) == 333.0 and r["reserve"] == pytest.approx(40.0)
    assert round(r["zero_margin_factor"]["drag make-up, 2 yr"], 1) == 20.4 and r["passed"]


def test_unit_and_policy_errors():
    with pytest.raises(bud.BudgetError, match="give a unit"):
        bud.budget_from_dict({"budget": "mass", "policy": "d1_table_8_4", "allocation": 12, "phase": "A", "items": []})
    with pytest.raises(bud.BudgetError, match="no rules for the dv"):
        bud.evaluate_budget(bud.budget_from_dict({"budget": "dv", "policy": "d1_table_8_4", "capability": "1 m/s",
                                                  "items": [{"name": "x", "value": "1 m/s", "class": "calculated"}]}))
    with pytest.raises(bud.BudgetError, match="class"):
        bud.evaluate_budget(bud.budget_from_dict({"budget": "dv", "policy": "esa_sre_pa_2011_097", "capability": "1 m/s",
                                                  "items": [{"name": "x", "value": "1 m/s", "class": "magic"}]}))
    with pytest.raises(Exception):
        bud.load_policy("no_such_policy")


def test_trend_burn_rate():
    """D2 problem 7.8: least squares through (0, 30) (4, 27) (8, 24.5) (12, 21)."""
    tr = bud.trend([0, 4, 8, 12], [30.0, 27.0, 24.5, 21.0])
    assert tr["slope"] == pytest.approx(-0.7375) and tr["at"](14) == pytest.approx(19.725)
    assert tr["reaches"](10) == pytest.approx(27.186, abs=1e-3)


def test_spacecdf_phase_a_limiting_case(repo, cfg):
    """TOOL_MAP §0 rule: the Phase B tracker at SpaceCDF's Phase A limiting case. SpaceCDF's margin
    engine (services/margin_policy.py, no gate: ESA 20 % system, 5 % harness, 2 % residual) and the
    tracker under the ESA SRE-PA policy give the same wet mass for the EOSAT-1 items."""
    import sys
    for pkg in ("spacecdf-server", "spacecdf-common"):
        sys.path.append(str(repo / "design" / "packages" / pkg / "src"))
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True         # write nothing into design/
    try:
        from spacecdf_server.services import margin_policy as mp
    except Exception as e:  # noqa: BLE001
        sys.dont_write_bytecode = old
        pytest.skip(f"SpaceCDF not importable: {e}")
    sys.dont_write_bytecode = old
    b = bud.load_budget(B / "eosat1_mass.yaml", cfg)
    b.policies = ["esa_sre_pa_2011_097"]
    b.snapshots = [bud.Snapshot("SRR", "A")]
    ours = bud.evaluate_budget(b)[0]
    els = [{"id": f"e{i}", "name": it.name, "type": "component", "mass_kg": it.value,
            "performance": {"maturity_category": it.category_at("A")}} for i, it in enumerate(b.items)]
    theirs = mp.evaluate_margins(els, {"propulsion.propellant_mass_kg": b.propellant}, mass_limit_kg=12.0)["mass"]
    assert ours["total"] == pytest.approx(theirs["total_wet_kg"], abs=2e-3)      # SpaceCDF rounds to 1 g
    # and the policy numbers are the same file values
    import yaml
    sc = yaml.safe_load((repo / "design" / "configs" / "margin_policy.yaml").read_text(encoding="utf-8"))
    pol = bud.load_policy("esa_sre_pa_2011_097").budgets
    for c, node in sc["maturity_margins"]["categories"].items():
        assert pol["mass"]["contingency"][c] == pytest.approx(node["percent"] / 100)
    assert pol["dv"]["classes"]["calculated"] == pytest.approx(sc["delta_v"]["calculated_manoeuvre_percent"]["value"] / 100)
    assert pol["dv"]["classes"]["maintenance"] == pytest.approx(sc["delta_v"]["orbit_maintenance_percent"]["value"] / 100)
    d1 = bud.load_policy("d1_table_8_4").budgets["mass"]["system_margin"]
    lad = sc["system_margin_ladder"]["by_gate"]
    assert d1["A"] * 100 == lad["mdr"]["value"] and d1["B"] * 100 == lad["pdr"]["value"]
    assert d1["C"] * 100 == lad["cdr"]["value"]


def test_appendix_c_input_forms(cfg):
    """The forms D2 Appendix C.3 prints: {value: 12.00, unit: kg}, tcs.yaml#... shorthand, one category."""
    doc = {"budget": "mass", "phase": "B", "review": "PDR", "policy": "d1_table_8_4",
           "allocation": {"value": 12.00, "unit": "kg", "source": "CDS Rev 14.1 Table 1 (SR-MASS-001)"},
           "items": [{"name": "primary structure", "cbe": {"eosat1": "tcs.yaml#network.nodes.structure.mass_kg"},
                      "category": "C"},
                     {"name": "unallocated (X-01)", "cbe": "1.10 kg", "category": "D"}],
           "propellant": {"value": {"eosat1": "prop.yaml#propellant_mass_kg"}, "residual": 0.02}}
    b = bud.budget_from_dict(doc, cfg)
    r = bud.evaluate_budget(b)[0]
    assert b.allocation == 12.0 and b.allocation_source.startswith("CDS")
    mp = cfg.get("subsystems/prop.yaml:propellant_mass_kg").v      # live: 0.378 kg iodine since 2026-12
    assert r["total"] == pytest.approx((3.2 * 1.10 + 1.10 * 1.20) * 1.10 + mp * 1.02)
