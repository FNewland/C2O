"""Owner rulings of 14 December 2026 on the design logic (logic audit P1 to P4, P14, P18 to P20).

One "mass with margins" at a gate (the harness allowance less the harness already modelled, then
the system margin in force); the gate lines apply the larger of the ladder step and the study's
own hold; the MDR feasibility line passes at a margin of zero or more; the mission simulation
reads an orbit-average array figure as the Modes balance does. The figures of the worked cases
are recomputed here by hand, with no SpaceCDF arithmetic."""
from __future__ import annotations

import pytest

from spacecdf_server.services import margin_policy as mp
from spacecdf_server.services import rollup
from spacecdf_server.services.gate_evaluator import EVIDENCE_KEYS, evaluate_gate

SC = {"id": "sc", "element_type": "system", "name": "Sat", "segment": "space", "parent_id": None, "study_id": "s"}


def _unit(i, name, mass, parent="sc", category="A", **kw):
    return {"id": i, "element_type": "component", "name": name, "segment": "space", "parent_id": parent,
            "study_id": "s", "mass_kg": mass, "quantity": 1, "performance": {"maturity_category": category}, **kw}


def _tree(harness_kg=0.0):
    els = [dict(SC), _unit("a", "Camera", 2.0), _unit("b", "Computer", 1.0, category="D")]
    if harness_kg:
        els.append(_unit("h", "Power harness", harness_kg))
    return els


HOLD = {"study_override": {"percent": 20, "through_gate": "pdr", "resources": ["mass", "power"], "rationale": "test"}}


# ── P1: one figure, harness allowance less the harness modelled ─────────────────

def test_the_harness_allowance_is_reduced_by_the_harness_already_in_the_tree():
    # by hand: 2.0 x 1.05 + 1.0 x 1.20 = 3.30 kg with maturity margins; allowance 5 % = 0.165 kg
    m = mp.evaluate_margins(_tree(), {}, gate="mdr")["mass"]
    assert m["with_maturity_kg"] == pytest.approx(3.30)
    assert m["harness_allowance_kg"] == pytest.approx(0.165) and m["harness_modelled_kg"] == 0
    assert m["harness_kg"] == pytest.approx(0.165)
    assert m["total_dry_kg"] == pytest.approx((3.30 + 0.165) * 1.20, abs=1e-3)          # 4.158 kg

    # 0.10 kg of harness as a unit (5 % maturity: 0.105 kg): with maturity 3.405 kg, allowance
    # 0.17025 kg, of which 0.105 kg is modelled, so 0.06525 kg is still to add
    m = mp.evaluate_margins(_tree(0.10), {}, gate="mdr")["mass"]
    assert m["harness_modelled_kg"] == pytest.approx(0.105)
    assert m["harness_kg"] == pytest.approx(0.065, abs=1e-3)
    assert m["total_dry_kg"] == pytest.approx((3.405 + 0.06525) * 1.20, abs=1e-3)       # 4.164 kg

    # more harness modelled than the allowance: nothing is added, and nothing is taken away
    m = mp.evaluate_margins(_tree(0.50), {}, gate="mdr")["mass"]
    assert m["harness_kg"] == 0 and m["nominal_dry_kg"] == m["with_maturity_kg"]


def test_what_counts_as_harness():
    idx = {"hs": {"id": "hs", "subsystem_domain": "harness", "parent_id": None}}
    assert mp.is_harness({"name": "RF cable assembly"})
    assert mp.is_harness({"name": "Câble de données"}) and mp.is_harness({"name": "Harnais charge utile"})
    assert mp.is_harness({"name": "Loom", "parent_id": "hs"}, idx)
    assert mp.is_harness({"name": "Connector set", "kb_component_id": "hrn-pc104-stack-01"})
    assert not mp.is_harness({"name": "Camera"})


def test_the_roll_up_quotes_the_one_figure_under_both_of_its_names():
    ru = rollup.rollup_elements(_tree(0.10), gate="mdr").mass
    assert ru.with_system_margin_kg == ru.total_dry_kg == pytest.approx(4.164, abs=1e-3)
    assert ru.nominal_dry_kg == pytest.approx(3.470, abs=1e-3)
    # the ladder is the same figure at each gate's own step
    assert ru.ladder["cdr"] == pytest.approx(3.47025 * 1.05, abs=1e-3)


# ── P2: the larger of the ladder and the study hold ──────────────────────────────

def test_applied_system_margin_is_the_larger_of_ladder_and_hold():
    assert mp.applied_system_margin("pdr", "mass") == {"percent": 10.0, "source": "ladder", "ladder_percent": 10.0}
    held = mp.applied_system_margin("pdr", "mass", HOLD)
    assert held == {"percent": 20.0, "source": "study_hold", "ladder_percent": 10.0}
    # after the gate the hold runs through, and where the ladder is not below it, the ladder applies
    assert mp.applied_system_margin("cdr", "mass", HOLD)["source"] == "ladder"
    assert mp.applied_system_margin("mdr", "mass", HOLD)["source"] == "ladder"
    low = {"study_override": {"percent": 5}}
    assert mp.applied_system_margin("pdr", "mass", low)["percent"] == 10.0      # a hold never lowers the margin


def test_mp_mass_01_and_the_roll_up_apply_the_hold():
    m = mp.evaluate_margins(_tree(), {}, gate="pdr", mass_limit_kg=6.0, study_policy=HOLD)
    assert m["mass"]["system_margin_percent"] == 20.0 and m["mass"]["system_margin_source"] == "study_hold"
    chk = next(c for c in m["checks"] if c["id"] == "MP-MASS-01")
    assert "study hold" in chk["detail"]["en"] and "marge retenue" in chk["detail"]["fr"]
    assert chk["value"] == pytest.approx(4.158, abs=1e-3)
    ru = rollup.rollup_elements(_tree(), gate="pdr", margin_policy=HOLD)
    assert ru.mass.with_system_margin_kg == pytest.approx(4.158, abs=1e-3) and ru.mass.ladder_percent == 10.0


def _gate(gate, rollup_dict, hold=None, eol=12.0, **kw):
    res = evaluate_gate(gate, design_params={"power.sa_power_eol_w": eol}, rollup=rollup_dict,
                        margin_policy=hold, **kw)
    return {c["id"]: c for c in res["criteria"]}


def _ru(nominal_dry, limit=6.0, avg=4.0):
    return {"mass": {"nominal_dry_kg": nominal_dry, "with_maturity_kg": nominal_dry, "limit_kg": limit},
            "power": {"orbit_average_w": avg, "orbit_average_with_maturity_w": avg}}


def test_pdr_ec_03_uses_the_study_hold_and_says_so():
    c = _gate("pdr", _ru(5.2))["PDR-EC-03"]                      # ladder 10 %: 5.72 kg
    assert c["status"] == "pass" and c["evidence_params"]["total"] == "5.72"
    assert "study hold" not in c["evidence_key"]
    c = _gate("pdr", _ru(5.2), hold=HOLD)["PDR-EC-03"]           # hold 20 %: 6.24 kg > 6 kg
    assert c["status"] == "fail" and c["evidence_params"]["total"] == "6.24"
    assert c["evidence_params"]["margin"] == "20" and c["evidence_params"]["ladder"] == "10"
    assert "study hold" in c["evidence_key"] and c["evidence_key"] in EVIDENCE_KEYS
    # power: 4.0 W x 1.2 = 4.80 W
    assert c["evidence_params"]["ptotal"] == "4.80" and c["evidence_params"]["pmargin"] == "20"
    # CDR is past the hold: the ladder's 5 %
    c = _gate("cdr", _ru(5.2), hold=HOLD)["CDR-EC-10"]
    assert c["evidence_params"]["margin"] == "5" and c["evidence_params"]["total"] == "5.46"


# ── P3: MDR passes at zero margin or better ───────────────────────────────────────

@pytest.mark.parametrize("nominal, status, wording", [
    (4.0, "pass", "mass margin"),               # 4.8 kg of 6: +20 %
    (5.0, "pass", "mass margin"),               # 6.0 kg of 6: exactly zero
    (5.3, "fail", "does not close yet"),        # 6.36 kg: -6 %
    (7.45, "fail", "mass margin"),              # 8.94 kg: -49 %, which passed before the ruling
])
def test_mdr_ec_07_passes_at_zero_margin_or_better(nominal, status, wording):
    c = _gate("mdr", _ru(nominal))["MDR-EC-07"]
    assert c["status"] == status, c["evidence_found"]
    assert wording in c["evidence_found"] and c["evidence_key"] in EVIDENCE_KEYS
    assert "{{" not in c["evidence_found"]


def test_mdr_ec_07_without_a_roll_up_uses_the_design_loop_margins_the_same_way():
    def run(mass, power):
        res = evaluate_gate("mdr", design_params={"systems.mass_margin_percent": mass,
                                                   "systems.power_margin_percent": power}, target_mass_kg=6.0)
        return next(c for c in res["criteria"] if c["id"] == "MDR-EC-07")
    assert run(0.0, 0.0)["status"] == "pass"
    assert run(-5.0, 10.0)["status"] == "fail" and "does not close yet" in run(-5.0, 10.0)["evidence_found"]
    assert run(-49.0, 10.0)["status"] == "fail"
    assert run(10.0, -1.0)["status"] == "fail"


@pytest.mark.parametrize("cost, status", [(0.80, "pass"), (0.81, "fail"), (0.95, "fail")])
def test_mdr_ec_08_has_no_allowance_above_the_target(cost, status):
    res = evaluate_gate("mdr", design_params={"cost.total_meur": cost}, target_cost_meur=0.8)
    c = next(c for c in res["criteria"] if c["id"] == "MDR-EC-08")
    assert c["status"] == status


# ── P14: one Earth radius ────────────────────────────────────────────────────────

def test_one_earth_radius_everywhere():
    import math

    from spacecdf_common.physics import aocs, constants, link_budget, orbit
    from spacecdf_server.services import ground_scheduler, link_cases, orbit_season, thermal_transient
    assert constants.R_EARTH_KM == 6378.137
    for value in (orbit.R_EARTH / 1000, aocs.R_EARTH / 1000, link_budget.R_EARTH_KM, ground_scheduler.R_EARTH_KM,
                  link_cases.R_EARTH_KM, orbit_season.RE, thermal_transient.EARTH_RADIUS_KM):
        assert value == pytest.approx(6378.137)
    # by hand: T = 2 pi sqrt(a^3 / mu) at 590 km = 5788.8 s (96.48 min), the textbook's figure
    a = (6378.137 + 590.0) * 1000.0
    assert 2 * math.pi * math.sqrt(a ** 3 / 3.986004418e14) == pytest.approx(5788.77, abs=0.05)
    assert orbit.BODIES["earth"]["radius"] == pytest.approx(6378137.0)


# ── P18, P20 ─────────────────────────────────────────────────────────────────────

def test_the_roll_up_names_the_worst_mode_as_the_simultaneous_peak():
    energy = {"modes": [{"mode_id": "n", "name": "Nominal", "power_cbe_w": 2.87, "power_with_maturity_w": 3.1},
                        {"mode_id": "i", "name": "Imaging", "power_cbe_w": 15.68, "power_with_maturity_w": 17.0}]}
    w = rollup._worst_mode_from(energy)
    assert w == {"name": "Imaging", "w": 15.68, "with_maturity_w": 17.0}
    assert rollup._worst_mode_from({"modes": []}) is None and rollup._worst_mode_from(None) is None
    ru = rollup.rollup_elements(_tree(), gate="mdr", worst_mode=w)
    assert ru.power.worst_mode_w == 15.68 and ru.power.worst_mode_name == "Imaging"


def test_a_short_mode_row_gives_no_verdict():
    from types import SimpleNamespace as NS

    from spacecdf_server.services import mode_model as mm
    els = [dict(SC), {**_unit("cam", "Camera", 0.2), "power_avg_w": 15.0}]
    modes = [NS(id="n", name="Nominal", kind="nominal", phase="nominal", pointing="nadir", sunlit_only=False,
                orbit_fraction=0.9, members=[{"element_id": "cam", "power_state": "off", "duty": 0.0}]),
             NS(id="i", name="Imaging", kind="imaging", phase="nominal", pointing="nadir", sunlit_only=False,
                orbit_fraction=0.1, members=[{"element_id": "cam", "power_state": "on", "duty": 1.0}])]
    res = mm.energy_balance(modes, els, period_s=5788.8, eclipse_fraction=0.368, sa_power_eol_w=2.0, battery_wh=43.0,
                            system_margin_percent=20.0, sa_basis="orbit_average")
    row = {r["mode_id"]: r for r in res["modes"]}["i"]
    assert row["held_full_orbit"] is False
    assert row["status"] == "not_evaluated" and row["if_held_full_orbit"] in ("pass", "fail")
    assert {r["mode_id"]: r for r in res["modes"]}["n"]["status"] in ("pass", "fail")


# ── P19 ──────────────────────────────────────────────────────────────────────────

def test_each_link_direction_names_its_own_design_case():
    from spacecdf_server.routers.link_budgets import design_link_patch
    base = {"band": "UHF", "frequency_mhz": 401.5, "data_rate_bps": 9600, "tx_power_w": 1.0, "tx_antenna_gain_dbi": 0.0,
            "tx_losses_db": 1.0, "rx_antenna_gain_dbi": 13.0, "system_noise_temp_k": 700.0, "required_ebn0_db": 8.0,
            "margin_db": 0.36}
    dl = design_link_patch({**base, "direction": "downlink", "name": "DL 1 W, 700 K"})
    ul = design_link_patch({**base, "direction": "uplink", "name": "UL 25 W, spacecraft 600 K"})
    assert dl["source"] == "link_case:DL 1 W, 700 K"
    assert "source" not in ul and "tx_power_w" not in ul      # an uplink case never relabels the downlink values
    assert ul["uplink_rate_bps"] == 9600 and "downlink_rate_bps" not in ul


# ── small corrections carried over from the API audit ───────────────────────────

def test_steady_state_radiator_matches_the_closed_form():
    """``thermal_network`` once computed a q_rad it never used; the linearised solution it does
    use is checked against sigma eps A (T^4 - Ts^4) = Q for one radiating node."""
    from spacecdf_server.services import thermal_network as tn
    node = tn.ThermalNode(id="r", name="radiator", mass_kg=1.0, specific_heat_j_kg_k=900.0, temperature_c=20.0,
                          power_dissipation_w=5.0, emissivity=0.85, area_m2=0.03, is_radiator=True)
    out = tn.solve_steady_state([node], [])
    t_c = out.node_temps["r"]
    expect_k = (5.0 / (0.85 * tn.STEFAN_BOLTZMANN * 0.03) + tn.SPACE_SINK_TEMP_K ** 4) ** 0.25
    assert t_c + 273.15 == pytest.approx(expect_k, abs=0.5)
    # the same node tied to a second, non-radiating one: both settle at the radiator's temperature
    b = tn.ThermalNode(id="b", name="box", mass_kg=1.0, specific_heat_j_kg_k=900.0, power_dissipation_w=0.0)
    out2 = tn.solve_steady_state([node, b], [tn.ThermalConductance(node_a_id="r", node_b_id="b", conductance_w_k=0.5)])
    assert out2.node_temps["b"] == pytest.approx(out2.node_temps["r"], abs=0.5)
    assert out2.node_temps["r"] + 273.15 == pytest.approx(expect_k, abs=1.0)


def test_conops_french_labels_keep_type_for_scenarios_and_nature_for_modes():
    import inspect

    from spacecdf_server.services.docx import conops
    table = next(v for v in vars(conops).values() if isinstance(v, dict) and "fr" in v and isinstance(v["fr"], dict)
                 and "scenario_kind" in v["fr"])
    assert table["fr"]["scenario_kind"] == "Type" and table["fr"]["kind"] == "Nature"
    assert table["en"]["scenario_kind"] == table["en"]["kind"] == "Kind"
    assert 't["scenario_kind"]' in inspect.getsource(conops)


def test_the_power_reason_does_not_cite_the_launch_capacity():
    from spacecdf_server.services import budget_levels as bl
    mission = {"id": "m", "element_type": "mission", "parent_id": None}
    idx = {"m": mission}
    for kind in ("power", "power_peak", "delta_v"):
        r = bl.reason(kind, mission, idx)
        assert "launch capacity" not in r["en"] and "capacité de lancement" not in r["fr"]
        assert "on board" in r["en"] and "à bord" in r["fr"]
    for kind in ("mass", "volume"):
        assert "launch capacity" in bl.reason(kind, mission, idx)["en"]
