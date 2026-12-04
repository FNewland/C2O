"""Link budget: geometry and path loss by two routes, EOSAT-1 margins against S8 and the simulator,
SpaceCDF Phase A limiting case."""
import math
import sys

import numpy as np
import pytest

from c2o_sclink import budget as B
from c2o_sclink import eosat1io as E

R6371 = 6371e3
H = 513e3


def test_slant_range_two_routes_and_limits():
    el = np.radians(np.linspace(0, 90, 181))
    d1 = B.slant_range(el, H, R6371)
    d2 = B.slant_range_law_of_cosines(el, H, R6371)
    assert np.allclose(d1, d2, rtol=1e-12)
    assert B.slant_range(math.pi / 2, H, R6371) == pytest.approx(H, rel=1e-12)
    assert B.slant_range(0.0, H, R6371) == pytest.approx(math.sqrt((R6371 + H) ** 2 - R6371 ** 2), rel=1e-12)
    # nadir angle and its inverse; at 0 deg elevation the nadir angle is the Earth's angular radius
    eta = B.nadir_angle(el, H, R6371)
    assert np.allclose(B.elevation_from_nadir(eta, H, R6371), el, atol=1e-9)
    assert float(B.nadir_angle(0.0, H, R6371)) == pytest.approx(math.asin(R6371 / (R6371 + H)))
    assert math.degrees(float(B.nadir_angle(math.radians(5), H, R6371))) == pytest.approx(67.21, abs=0.005)  # S8 WE 3.3


def test_fspl_two_formulas():
    d, f = 2110.8e3, 2200e6
    exact = float(B.fspl_db(d, f))
    handbook = 32.4478 + 20 * math.log10(f / 1e6) + 20 * math.log10(d / 1e3)   # 20 log(4 pi 1e9 / c)
    assert exact == pytest.approx(handbook, abs=1e-4)
    assert exact == pytest.approx(165.79, abs=0.005)                           # S8 N1
    assert float(B.fspl_db_p525(d, f)) == pytest.approx(exact - 0.0478, abs=1e-3)
    assert float(B.fspl_db(H, f)) == pytest.approx(153.50, abs=0.005)           # rfsim.yaml nadir value


def test_atmosphere_and_derate_laws():
    atm = B.Atmosphere("cosec", 0.5, math.radians(30))
    assert float(atm.loss_db(math.radians(5), 2.2e9)) == pytest.approx(0.5 * 0.5 / math.sin(math.radians(5)))
    assert float(atm.loss_db(math.radians(30), 2.2e9)) == 0.5
    assert float(atm.loss_db(math.radians(60), 2.2e9)) == 0.5
    plain = B.Atmosphere("cosec", 0.5, math.pi / 2)          # pure cosecant law
    assert float(plain.loss_db(math.radians(30), 2.2e9)) == pytest.approx(1.0)
    der = B.GtDerate(((math.radians(10), 1.5), (math.radians(30), 0.5)))
    assert [float(der.derate_db(math.radians(e))) for e in (5, 9.99, 10, 29.9, 30, 80)] == [1.5, 1.5, 0.5, 0.5, 0, 0]


def test_cn0_route_equals_ebn0_route(cfg):
    link = E.downlink(cfg, 18.5)
    for t in E.tiers(cfg):
        r = B.evaluate(link, np.radians([5, 10, 30, 90]), t)
        assert np.allclose(r["margin_db"], r["margin_cn0_route_db"], atol=1e-12)


def test_rung_steps_and_pa_scaling(cfg):
    link = E.downlink(cfg, 20.0)
    t = {x.name: x for x in E.tiers(cfg)}
    el = math.radians(5)
    m = {k: float(B.margin_db(link, el, v)) for k, v in t.items()}
    # rate steps 10 log 16 and 10 log 8, less the coding-gain change of HIGH (7.5 -> 6.0 dB)
    assert m["SAFE"] - m["LOW"] == pytest.approx(10 * math.log10(16), abs=1e-9)
    assert m["LOW"] - m["HIGH"] == pytest.approx(10 * math.log10(8) + 1.5, abs=1e-9)    # S8: 10.53 dB
    hi = E.downlink(cfg, 20.0, tx_power_w=5.0)
    lo = E.downlink(cfg, 20.0, tx_power_w=1.0)
    assert float(B.margin_db(hi, el, t["HIGH"])) - m["HIGH"] == pytest.approx(10 * math.log10(2.5))   # +3.98 dB
    assert float(B.margin_db(lo, el, t["HIGH"])) - m["HIGH"] == pytest.approx(-10 * math.log10(2))    # -3.01 dB


def test_eosat1_margins_match_s8_scripts(cfg, s8):
    """Every margin of S8 ch03_downlink_budget.py (5 stations x 3 rungs x 4 elevations) by the tool."""
    dl = s8("ch03_downlink_budget")
    book = dl.main()
    gts = E.station_gt(cfg)
    tiers = {x.name: x for x in E.tiers(cfg)}
    n = 0
    for el, stations in book["margins"].items():
        for st, rungs in stations.items():
            link = E.downlink(cfg, gts[st])
            for tn, m in rungs.items():
                # the book uses k = -228.6 dBW/(K Hz); the tool the exact -228.5991
                assert float(B.margin_db(link, math.radians(float(el)), tiers[tn])) == pytest.approx(m, abs=0.001)
                n += 1
    assert n == 60
    dct = B.evaluate(E.downlink(cfg, gts["Troll"]), math.radians(5), tiers["HIGH"])
    for k in ("eirp_dbw", "range_km", "fspl_db", "atm_db", "gt_dbk", "ebn0_db"):
        assert dct[k] == pytest.approx(book["dct_high_troll_5"][k], abs=1e-9 if k != "ebn0_db" else 0.001)
    assert dct["required_ebn0_db"] == pytest.approx(book["dct_high_troll_5"]["req_db"], abs=1e-12)
    e, mmin = B.minimum_over_elevation(E.downlink(cfg, gts["Troll"]), tiers["HIGH"], math.radians(5))
    assert math.degrees(e) == pytest.approx(book["min_margin_high_troll"]["elevation_deg"])
    assert mmin == pytest.approx(25.97, abs=0.005)
    b = E.beacon(cfg)
    assert float(B.margin_db(b[0], math.radians(5), b[1])) == pytest.approx(book["beacon_5"]["margin_db"], abs=0.001)


def test_uplink_matches_s8(cfg, s8):
    ul = s8("ch03_uplink_budget").main()
    link, tc = E.uplink(cfg, 53.0, 800.0)
    r = B.evaluate(link, math.radians(5), tc)
    assert r["margin_db"] == pytest.approx(ul["ul_5_800K"]["margin_db"], abs=0.001)
    assert r["received_power_dbm"] == pytest.approx(ul["ul_5_800K"]["prx_port_dbm"], abs=1e-9)
    assert r["received_power_with_impl_dbm"] == pytest.approx(-84.23, abs=0.005)   # S8 N3, ch. 6
    assert float(B.margin_db(link, math.pi / 2, tc)) == pytest.approx(ul["ul_90_800K"]["margin_db"], abs=0.001)


def test_max_rate_inverts_margin(cfg):
    link = E.downlink(cfg, 18.5)
    r = B.max_rate_bps(link, math.radians(5), 6.0, margin_required_db=3.0)
    assert float(B.margin_db(link, math.radians(5), B.Tier("x", r, 6.0))) == pytest.approx(3.0, abs=1e-9)
    # HIGH at 128 kbit/s has 25.97 dB, so the 3 dB rate is 128 kbit/s x 10^(22.97/10)
    assert r == pytest.approx(128e3 * 10 ** ((25.9733 - 3.0) / 10), rel=1e-4)


def test_spacecdf_phase_a_limiting_case(repo):
    """SpaceCDF's compute_link_budget at its own inputs equals the tool with the same losses
    (TOOL_MAP section 0: one test at the Phase A limiting case)."""
    lb = B.spacecdf_link_budget()
    kw = dict(altitude_km=550.0, min_elevation_deg=10.0, tx_power_w=2.0, tx_antenna_gain_dbi=6.0,
              tx_line_loss_db=1.0, frequency_ghz=8.2, gs_antenna_diameter_m=3.7, gs_antenna_efficiency=0.55,
              gs_system_noise_temp_k=200.0, rain_rate_mm_hr=20.0, polarisation_mismatch_loss_db=0.5,
              pointing_loss_db=1.0, required_eb_n0_db=10.0, implementation_loss_db=2.0, coding_rate=0.5,
              protocol_overhead=0.10, required_data_rate_bps=5e6)
    sc = lb.compute_link_budget(**kw)
    from c2o_sclink import antenna as A
    f = 8.2e9
    gt = A.dish_gain_dbi(3.7, f, 0.55) - 10 * math.log10(200.0)
    link = B.Link("phaseA", f, 10 * math.log10(2.0), 6.0, B.Receiver(g_t_dbk=gt), 550e3, lb.R_EARTH_KM * 1e3,
                  tx_loss_db=1.0, atmosphere=B.Atmosphere("itu", rain_rate_mm_h=20.0), pol_loss_db=0.5,
                  pointing_loss_db=1.0, impl_loss_db=2.0, required_ebn0_db=10.0)
    info_rate = 5e6 / (0.5 * 0.9)
    r = B.evaluate(link, math.radians(10.0), B.Tier("op", info_rate))
    assert r["fspl_db"] == pytest.approx(sc.free_space_loss_db, abs=1e-9)
    assert r["atm_db"] == pytest.approx(sc.atmos_gas_loss_db + sc.atmos_rain_loss_db, abs=1e-9)
    # SpaceCDF uses k = -228.6: the only difference
    assert r["margin_db"] == pytest.approx(sc.downlink_margin_db - (B.K_DBW + 228.6), abs=1e-9)


def test_crosscheck_against_simulator_ladder(repo):
    """sim/tools/link_budget_ladder.py run as a separate program (GPL boundary): all 60 printed
    margins agree within the 0.05 dB printing resolution at the simulator's Earth radius."""
    sim = repo / "sim"
    if not (sim / "tools" / "link_budget_ladder.py").is_file():
        pytest.skip("sim/tools/link_budget_ladder.py not present")
    from c2o_sclink.cli import crosscheck
    try:
        r = crosscheck(sim)
    except RuntimeError as exc:   # simulator dependencies missing in this environment
        pytest.skip(str(exc))
    assert len(r["rows"]) == 60 and r["passed"], r["max_abs_diff_db"]
    assert r["max_abs_diff_db"] <= 0.05
    assert not any(k.startswith("smo_") for k in sys.modules)   # nothing of the simulator imported in-process
