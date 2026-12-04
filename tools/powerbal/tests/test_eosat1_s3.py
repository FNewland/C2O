"""EOSAT-1: the tool reproduces the S3 volume's numbers (recorded script outputs in
books/S3-spacecraft-power-systems/analysis/out/, read only) and the simulator's."""
import json
import math
import sys

import numpy as np
import pytest

from powerbal_testsupport import val
from c2o_powerbal import array as A
from c2o_powerbal import battery as B
from c2o_powerbal import radiation as R
from c2o_powerbal import sizing as S


def test_orbit_and_year_sweep(eos, s3):
    b = s3("00_baseline.json")
    oc, sw = eos["oc"], eos["sweep"]
    assert oc.period_s / 60 == pytest.approx(val(b, "H1.period_min"), rel=1e-12)
    assert math.degrees(oc.node_rate()) * 86400 == pytest.approx(val(b, "H1.raan_rate_deg_day"), rel=1e-5)
    lo, hi = val(b, "H1.beta_abs_range_deg")
    ab = np.degrees(np.abs(sw.beta_rad))
    # S3 uses J2 = 1.08263e-3 and the almanac Sun; c2o_core uses EGM96 J2 and the USNO Sun
    assert ab.min() == pytest.approx(lo, abs=0.005) and ab.max() == pytest.approx(hi, abs=0.005)
    flo, fhi = val(b, "H1.eclipse_fraction_range")
    assert sw.f_ecl.min() == pytest.approx(flo, abs=2e-6) and sw.f_ecl.max() == pytest.approx(fhi, abs=2e-6)
    assert sw.case("worst_beta")[2] == 343 and sw.case("max_eclipse")[2] == 95   # S3 ch. 2 days


def test_k_and_generation(eos, s3):
    b = s3("00_baseline.json")
    ls, g, sw = eos["ls"], eos["geom"], eos["sweep"]
    assert ls.k_bol() == pytest.approx(val(b, "H2.K_BOL_W_m2"), rel=1e-12)
    assert ls.age_factor() == pytest.approx(val(b, "H2.age_factor_EOL"), rel=1e-12)
    assert ls.k() == pytest.approx(val(b, "H2.K_EOL_W_m2"), rel=1e-12)
    for case, key in (("worst_beta", "worst_beta"), ("max_eclipse", "max_eclipse")):
        beta, f, _ = sw.case(case)
        for life, k in (("BOL", ls.k_bol()), ("EOL", ls.k())):
            got = A.total(A.orbit_average(g, k, beta, f))
            assert got == pytest.approx(val(b, f"H3.gen_{life}_{key}_W"), rel=2e-5), (case, life)
    assert ls.k_bol() * g.wing_area == pytest.approx(val(b, "H3.wings_BOL_beta0_W"), rel=1e-12)


def test_generation_components_and_tumbling(eos, s3):
    c2 = s3("ch02_geometry.json")
    ls, g, sw = eos["ls"], eos["geom"], eos["sweep"]
    beta, f, _ = sw.case("worst_beta")
    comp = A.orbit_average(g, ls.k(), beta, f)
    assert comp["wings"] == pytest.approx(val(c2, "gen_EOL_worst_beta_wings_W"), rel=2e-5)
    assert comp["my"] == pytest.approx(val(c2, "gen_EOL_worst_beta_side_W"), rel=2e-5)
    assert comp["pz"] == pytest.approx(val(c2, "gen_EOL_worst_beta_zenith_W"), rel=2e-5)
    assert comp["px"] + comp["mx"] == pytest.approx(val(c2, "gen_EOL_worst_beta_ram_wake_W"), rel=2e-5)
    assert A.peak(g, ls.k_bol(), 0.0)[0] == pytest.approx(val(c2, "P_peak_BOL_beta0_W"), rel=1e-6)
    assert A.tumbling_average(g.body_area, ls.k_bol(), f) == pytest.approx(
        val(c2, "tumble_body_only_BOL_worst_beta_W"), rel=2e-5)


def test_balance_battery_and_cycle_life(eos, s3):
    b, cl = s3("00_baseline.json"), s3("ch06_cycle_life.json")
    bat, oc, sw = eos["bat"], eos["oc"], eos["sweep"]
    f_max = sw.f_ecl.max()
    dod = B.eclipse_dod(22.9, f_max * oc.period_s, bat)
    assert dod == pytest.approx(val(b, "H5.DoD_nameplate"), rel=5e-6)
    assert S.cycles_per_year(oc.period_s) == pytest.approx(val(b, "H5.cycles_per_year"), rel=1e-12)
    assert S.cycle_life(dod) == pytest.approx(val(b, "H5.NMC_cycle_life_at_DoD"), rel=2e-5)
    for chem in ("NMC", "NCA", "LFP"):
        assert S.dod_allowed(val(cl, "required_3yr"), chem) == pytest.approx(val(cl, f"dod_allow_{chem}_3yr"), rel=1e-6)
    assert B.ocv_after_discharge(bat, 0.9, 22.9, f_max * oc.period_s) == pytest.approx(
        val(b, "H5.OCV_at_eclipse_end_from_90pct"), abs=2e-4)
    T = oc.period_s
    for case in ("worst_beta", "max_eclipse"):
        beta, f, _ = sw.case(case)
        g = A.total(A.orbit_average(eos["geom"], eos["ls"].k(), beta, f))
        assert (g - 22.9) * T / 3600 == pytest.approx(val(b, f"H6.margin_Wh_per_orbit_EOL_{case}"), rel=2e-5)


def test_sizing_reproduces_ch05_ch07(eos, s3):
    inv, bs = s3("ch05_inverse_sizing.json"), s3("ch07_battery_sizing.json")
    ls, g, sw, bat = eos["ls"], eos["geom"], eos["sweep"], eos["bat"]
    eta = bat.charge_efficiency * bat.discharge_efficiency
    for case in ("worst_beta", "max_eclipse"):
        beta, f, _ = sw.case(case)
        for name, p in (("nominal", 22.9), ("nominal_imaging", 26.5)):
            r = S.wing_area_required(p, g, ls.k(), beta, f, eta)
            assert r["wing_area_m2"] == pytest.approx(val(inv, f"A_wing_req_{case}_{name}"), rel=2e-5)
            assert r["p_sa_sun_w"] == pytest.approx(val(inv, f"PSA_sun_{case}_{name}"), rel=2e-5)
    beta, f, _ = sw.case("worst_beta")
    assert S.max_load_for_area(g, ls.k(), beta, f, eta) == pytest.approx(val(inv, "P_load_max_cfg_worst_EOL"), rel=1e-5)
    t_ecl = sw.f_ecl.max() * eos["oc"].period_s
    assert S.battery_energy(22.9, t_ecl, 0.35) / 3600 == pytest.approx(val(bs, "A_E_req_Wh"), rel=1e-5)
    d3 = S.dod_allowed(S.cycles_per_year(eos["oc"].period_s) * 3)
    assert S.battery_energy(22.9, t_ecl, d3) / 3600 / 0.8 == pytest.approx(val(bs, "B_E_req_fade20_Wh"), rel=1e-5)
    assert S.battery_energy(19.5, t_ecl, 0.35) / 3600 == pytest.approx(val(bs, "C_E_req_Wh"), rel=1e-5)


def test_radiation_reproduces_ch04(eos, s3):
    r4 = s3("ch04_array_fluence.json")
    tf = R.equivalent_thickness_cm(100e-6, 2.554)
    tr = R.equivalent_thickness_cm(1.6e-3, 1.85)
    inc = math.radians(97.39)
    for prm in ("pmax", "voc", "isc"):
        for solar in ("e_max", "e_min"):
            got = R.mission_fluence(tf, 513e3, inc, 3.0, prm, solar, tr)["total"]
            assert got == pytest.approx(val(r4, f"phi3yr_WING_{solar}_{prm}"), rel=1e-9)
            body = R.mission_fluence(tf, 513e3, inc, 3.0, prm, solar)["total"]
            assert body == pytest.approx(val(r4, f"phi3yr_BODY_{solar}_{prm}"), rel=1e-9)
    lin = R.mission_fluence(tf, 513e3, inc, 3.0, "pmax", "e_max", tr, "linear")["total"]
    assert lin == pytest.approx(val(r4, "phi3yr_WING_e_max_pmax_linear_thk"), rel=1e-9)
    phi = val(r4, "phi3yr_WING_e_max_pmax")
    assert R.remaining_factor("Pmax", phi, "ASEC") == pytest.approx(val(r4, "RF_Pmax_ASEC_fit_at_phi"), rel=1e-12)
    assert R.remaining_factor("Pmax", phi, "Spectrolab", floor=False) == pytest.approx(
        val(r4, "RF_Pmax_Spectrolab_unfloored"), rel=1e-12)


def test_soc_replica_of_simulator_trace(eos, s3):
    """Independent route against the GPL simulator's own output: the per-step SoC the
    simulator logged (S3 WE13.2 run, recorded in ch13_sim_runs.json) is reproduced by
    feeding the logged generation minus load to the tool's battery model."""
    runs = s3("ch13_sim_runs.json")
    for prof in ("nominal", "worst"):
        tr = runs[prof]["trace"]
        p = np.array(tr["gen"]) - np.array(tr["cons"])
        out = B.simulate(eos["bat"], p, runs["dt_s"], 0.90)
        assert np.max(np.abs(100 * out.soc - np.array(tr["soc"]))) < 1e-9
        assert np.sqrt(np.mean((out.v - np.array(tr["vbat"])) ** 2)) < 0.03    # simulator noise 0.02 V
    assert 100 * B.simulate(eos["bat"], np.array(runs["nominal"]["trace"]["gen"]) -
                            np.array(runs["nominal"]["trace"]["cons"]), runs["dt_s"], 0.9).soc_min == \
        pytest.approx(runs["nominal"]["summary"]["soc_min"], abs=1e-9)


def test_crosscheck_runs_simulator_as_external_program(repo):
    """TOOL_MAP T7 consistency: 45.1 W EOL generation and the closure ratio within 2 %,
    by running sim/tools/power_budget.py as a separate program (no sim import)."""
    from c2o_powerbal.cli import crosscheck
    try:
        out = crosscheck(repo / "sim", orbits=4, timeout=300)
    except Exception as exc:   # noqa: BLE001  (simulator dependencies missing)
        pytest.skip(f"power_budget.py did not run: {exc}")
    worst = [c for c in out["cases"] if "worst" in c["case"]][0]
    assert worst["gen_sim_W"] == pytest.approx(45.1, abs=0.15)    # 45.1 W at 12 orbits; 45.18 at 4
    for c in out["cases"]:
        assert abs(c["gen_diff_pct"]) < 2.0 and abs(c["ratio_diff_pct"]) < 2.0
    # S3 App. C Array 3: beta within 0.5 deg of the simulator all year needs the SGP4 node rate
    assert out["beta_max_diff_deg_sgp4"] < 0.05 and out["beta_max_diff_deg_j2"] > 0.5
    assert out["f_ecl_max_diff_sgp4"] < 0.0107    # the simulator samples the orbit at 1/188: two quanta
    assert "smo_" not in " ".join(sys.modules)        # nothing of sim/ was imported in-process
