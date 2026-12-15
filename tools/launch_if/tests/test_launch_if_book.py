"""EOSAT-1: the tool reproduces the numbers V2's analysis scripts compute (books/V2, read only).

Book result files are read as JSON; ch10_inhibits.py is imported read-only (it writes nothing on
import) so its brute-force cut-set search is the second route for the tool's trees. Where the tool
and the book differ, the test states which is right (README, 'Disagreements with V2').
"""
import math

import pytest
import yaml

from launch_if_testutil import EXAMPLES, V2, book_json, book_value, load_book_module
from c2o_launch_if.cases import run_case
from c2o_launch_if.dispensers import load_dispenser
from c2o_launch_if.faulttree import FaultTree, min_cut_sets


@pytest.fixture(scope="module")
def fit(repo):
    return run_case(EXAMPLES / "eosat1_fit_exopod_6uxl.yaml", repo / "sim" / "configs" / "eosat1")


@pytest.fixture(scope="module")
def mp(repo):
    return run_case(EXAMPLES / "eosat1_massprops.yaml", repo / "sim" / "configs" / "eosat1")


def test_h1_mass_margins(repo, fit):
    """V2 H1 / Table 4.2 (00_baseline_check.py, ch04_dispenser_fit.py), iodine baseline 12.378 kg.

    The J-SSOD W6U row is the 10.8 kg limit for a 366.0 mm W6U (JX-ESPC-101133-E 2.1.5(1), owner
    ruling 12 of 15 December 2026)."""
    c4 = book_json(repo, "ch04_results.json")
    m = fit.data["mass"]["mass_kg"]
    assert round(m, 3) == book_value(repo, "baseline_results.json", "H1.wet_mass") == c4["mass.wet"]["value"]
    want = {("cds-14.1", "6U"): "mass.margin[CDS 6U]", ("exopod-nova", "6U"): "mass.margin[EXOpod Nova 6U]",
            ("exopod-nova", "6UXL"): "mass.margin[EXOpod Nova 6UXL]",
            ("jssod", "W6U-366"): "mass.margin[J-SSOD W6U 366.0 mm]",
            ("jssod", "6U"): "mass.margin[J-SSOD in-line 6U, 1.33 kg/U x 6]"}
    got = {(x["dispenser"], x["slot"]): x for x in fit.data["mass_table"]}
    for k, key in want.items():
        assert got[k]["margin_kg"] == pytest.approx(c4[key]["value"], abs=0.0005), k
        pct = float(c4[key]["note"].split(" %")[0])
        assert got[k]["margin_pct_of_limit"] == pytest.approx(pct, abs=0.05), k
    w6u = got[("jssod", "W6U-366")]
    assert w6u["limit_kg"] == 10.8 and round(w6u["margin_kg"], 3) == -1.578
    # the 340.5 mm W6U row of the book against the data file (EOSAT-1 is 366.0 mm long)
    assert load_dispenser("jssod").mass_limit("W6U-340").value - m == pytest.approx(
        c4["mass.margin[J-SSOD W6U 340.5 mm]"]["value"], abs=0.0005)


def test_ch04_envelope_and_cg(repo, fit):
    c4 = book_json(repo, "ch04_results.json")
    assert fit.data["rail_length"]["diff_mm"] == pytest.approx(c4["env.Z_minus_6UXL_rail"]["value"], abs=0.05)
    z = fit.data["envelope_mm"][2]
    assert z - load_dispenser("exopod-nova").slot("6U", "rail_length_mm").value == pytest.approx(
        c4["env.Z_minus_6U_rail"]["value"], abs=0.05)
    assert fit.data["rail_width"]["x"]["diff_mm"] == pytest.approx(c4["env.Y_minus_rail_width"]["value"], abs=0.05)
    assert fit.data["rail_standoff_mm"]["x"] == pytest.approx(c4["env.rail_standoff_Y"]["value"])
    assert fit.data["rail_standoff_mm"]["y"] == pytest.approx(c4["env.rail_standoff_X"]["value"])
    w = fit.data["protrusions"][0]
    assert w["outer_mm"] == pytest.approx(c4["env.stowed_wing_outer_face"]["value"])
    assert w["beyond_rail_plane_mm"] == pytest.approx(c4["env.stowed_wing_beyond_rail_plane"]["value"], abs=0.005)
    assert w["spare_mm"] == pytest.approx(c4["env.wing_spare_vs_39.5"]["value"], abs=0.005)
    use = [round(fit.data["cg"]["use_pct"][a], 1) for a in "xyz"]
    assert use == c4["cg.utilisation"]["value"]
    assert fit.data["cg"]["box_mm_spacecraft_axes"] == c4["cg.box_EOSAT_axes"]["value"]


def test_ch04_mass_properties(repo, mp):
    c4 = book_json(repo, "ch04_results.json")
    v = lambda k: c4[k]["value"]          # noqa: E731
    assert mp.data["moves"][0]["shift_mm"] == pytest.approx(v("prob.cg_shift_battery_30mm"), abs=0.005)
    assert mp.data["moves"][0]["cg_mm"][1] == pytest.approx(v("prob.battery_moved_cg_y"), abs=0.005)
    assert round(mp.data["cg_box"]["battery moved 30 mm in -Y (Problem 4.2)"]["y"], 1) == v("prob.battery_moved_util")
    assert [round(x, 3) for x in mp.data["box_inertia_kgm2"]] == v("I.uniform_box")
    assert [round(x, 2) for x in mp.data["inertia_diag_kgm2"]] == v("I.config_diag")
    t = mp.data["tipoff"]
    assert round(t["momentum_kg_m_s"], 1) == v("ej.momentum") and round(t["kinetic_energy_j"], 2) == v("ej.kinetic_energy")
    assert round(t["closed_form_about_x_deg_s"], 1) == v("tip.unguided_bound")
    assert round(t["guided_fraction"], 2) == v("tip.guided_fraction_for_10dps")
    assert round(t["h_at_limit_x_nms"], 4) == v("tip.H_at_10dps_about_X")
    assert round(t["h_over_wheel_capacity"], 1) == v("tip.H_vs_wheel_axis_capacity")
    oy, ox = t["offsets"]
    assert (round(oy["rate_deg_s"], 1), round(ox["rate_deg_s"], 1)) == (v("prob.tip_5mm_unguided"), v("prob.tip_5mm_unguided_aboutY"))
    assert (round(oy["guided_fraction"], 2), round(ox["guided_fraction"], 2)) == (v("prob.guided_frac_5mm_X"), v("prob.guided_frac_5mm_Y"))


def test_ch04_disagreements(repo, mp):
    """Two small differences, both explained (README 'Disagreements with V2').

    1. Dry-CG shift: V2 computes -m_p z_p / m_dry = -1.638 mm with the 0.378 kg iodine load at
       z = 52 mm measured from the geometric centre, but the wet CG is at z = +0.4 mm, so the
       lever arm is 51.6 mm and the shift is -1.625 mm. The tool is right; both round to -1.6 mm.
    2. Tip-off bound: V2 uses I_xx alone; aocs.yaml's inertia has products of inertia, and the
       full-tensor solve differs by 0.1 deg/s. The closed form reproduces V2 exactly.
    """
    c4 = book_json(repo, "ch04_results.json")
    shift_z = mp.data["removed"][0]["shift_mm"][2]
    assert shift_z == pytest.approx(-0.378 * (52.0 - 0.4) / 12.0, rel=1e-12)
    assert c4["cg.dry_z_shift"]["value"] == pytest.approx(-0.378 * 52.0 / 12.0, abs=0.005)
    assert round(shift_z, 1) == round(c4["cg.dry_z_shift"]["value"], 1) == -1.6
    assert [round(c, 1) for c in mp.data["removed"][0]["cg_mm"]] == [0.0, -5.3, -1.2]
    t = mp.data["tipoff"]
    assert t["unguided_rate_deg_s"] == pytest.approx(t["closed_form_about_x_deg_s"], rel=0.01)
    assert round(t["closed_form_about_x_deg_s"], 1) == c4["tip.unguided_bound"]["value"]


def test_ch05_icd_register(repo):
    c5 = book_json(repo, "ch05_results.json")
    r = run_case(EXAMPLES / "eosat1_icd.yaml", repo / "sim" / "configs" / "eosat1")
    assert (r.data["rows"], r.data["tbd"], r.data["tbc"], r.data["non_compliant"]) == (
        c5["ICD.rows"]["value"], c5["ICD.TBD"]["value"], c5["ICD.TBC"]["value"], c5["ICD.non_compliant"]["value"])
    assert round(r.data["closure_rate_per_month"], 2) == c5["TBD.closure_rate"]["value"]
    rows = r.tables[0][2]
    assert rows[0][2] == f"{c5['ICD.mass']['value']:.2f}" and rows[19][2] == "1800"


def test_ch10_timeline(repo):
    c10 = book_json(repo, "ch10_inhibits.json")
    v = lambda k: c10[k]["value"]          # noqa: E731
    r = run_case(EXAMPLES / "eosat1_timeline.yaml", repo / "sim" / "configs" / "eosat1")
    d = r.data
    assert round(d["configured"]["first_rf_min"], 2) == v("t_first_RF") == book_value(repo, "baseline_results.json", "H4.first_RF")
    assert round(d["rf_shortfall_min"], 2) == v("RF_shortfall")
    assert d["single_timer_for_rf_s"] == v("timer_for_RF_compliance")
    assert round(d["X8"]["extra_silence_min"], 2) == v("X8_extra_silence")
    assert round(d["X8b"]["deploy_tol_covered_pct"], 2) == v("X8b_deploy_margin_frac")
    assert round(d["X8b"]["rf_tol_covered_pct"], 2) == v("X8b_TX_margin_frac")
    for key, t in d["tolerances"].items():
        assert round(t["deploy_nominal_s"], 1) == v(f"min_deploy_timer_nominal[tol={key}]")
        assert round(t["rf_nominal_s"], 1) == v(f"min_TX_timer_nominal[tol={key}]")
        assert round(t["fast_deploy_at_baseline_min"], 2) == v(f"early_deploy_at_1800[tol={key}]")


def test_ch10_cut_sets_against_book_brute_force(repo):
    """Second route: V2's own exhaustive search (ch10_inhibits.min_cut_sets) on the tool's trees."""
    mod = load_book_module(repo / V2 / "analysis" / "ch10_inhibits.py", "_v2ch10")
    c10 = book_json(repo, "ch10_inhibits.json")
    doc = yaml.safe_load((EXAMPLES / "eosat1_inhibits.yaml").read_text(encoding="utf-8"))
    book_name = {"rf_as_written": "RF_as_written", "rf_corrected": "RF_corrected",
                 "deploy_corrected": "DEPLOY_corrected_withFET", "prop_activation": "PROP_activation",
                 "prop_with_seats": "PROP_with_seats", "prop_single_command": "PROP_single_command_variant"}
    for name, p in doc["paths"].items():
        t = FaultTree.from_dict(p, name)
        ours = {frozenset(c) for c in min_cut_sets(t)}
        theirs = {frozenset(c) for c in mod.min_cut_sets(t.events(), t.occurs)}
        assert ours == theirs, name
        b = book_name[name]
        assert min(len(c) for c in ours) == c10[f"cut[{b}].min_order"]["value"], name
        assert len(ours) == c10[f"cut[{b}].n_min_cuts"]["value"], name
    # the CDS count (software switch taken as commanded) for both RF architectures and deployment
    for name, b in (("rf_as_written", "RF_as_written_CDScount"), ("rf_corrected", "RF_corrected_CDScount"),
                    ("deploy_corrected", "DEPLOY_corrected_CDScount")):
        p = doc["paths"][name]
        t = FaultTree.from_dict(p, name)
        n = min(len(c) for c in min_cut_sets(t, set(p["not_credited"])))
        assert n == c10[f"cut[{b}].min_order"]["value"], name


def test_handover_reproduces_ch03_protoflight(repo, fit):
    assert round(fit.data["test_levels"]["grms"]["protoflight"], 2) == book_value(repo, "ch03_results.json",
                                                                               "rv.grms_PF_envelope")


def test_spacecdf_phase_a_limiting_case(repo, fit):
    """SpaceCDF's Phase A check_cds_compliance() gives the same CDS 6U margin and verdict."""
    import sys
    sys.path.insert(0, str(repo / "design/packages/spacecdf-common/src"))
    try:
        from spacecdf_common.models.cubesat_standards import check_cds_compliance
    except ImportError:
        pytest.skip("spacecdf-common not importable")
    sc = check_cds_compliance("6U", fit.data["mass"]["mass_kg"])
    row = next(x for x in fit.data["mass_table"] if x["dispenser"] == "cds-14.1")
    assert sc["mass_percent" if "mass_percent" in sc else "mass_margin_percent"] == pytest.approx(row["margin_pct_of_limit"])
    assert sc["compliant"] is False and row["margin_kg"] < 0
    assert sc["cds_max_mass_kg"] == load_dispenser("cds-14.1").mass_limit("6U").value
    assert math.isclose(sc["cds_dimensions_mm"][2], load_dispenser("cds-14.1").slot("6U", "envelope_mm").value["z"])
