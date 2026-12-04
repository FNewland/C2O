"""TVAC ranges, cycles and durations (books/V1 Ch. 3 Table 3.5, NUMBERS H3/H4, Ch. 10 M; S2 Ch. 13)."""
import pytest

from c2o_testlevels.thermal import (TempRange, campaign_duration_s, capped, cycle_duration_s,
                                    cycles, dwell, ecss_ranges, gevs_ranges, margins_to,
                                    tvac_profile)

C = TempRange.from_c
BAT, OBC = C(5.0, 22.0), C(-12.6, 33.0)


def c(r):
    return tuple(round(x, 6) for x in r.c)


def test_v1_table_3_5_gevs_and_ecss_agree():
    for pred, pf, acc in ((BAT, (-5.0, 32.0), (0.0, 27.0)), (OBC, (-22.6, 43.0), (-17.6, 38.0))):
        g = gevs_ranges(pred)
        e = ecss_ranges(pred)
        assert c(g["protoflight"]) == pf and c(g["acceptance"]) == acc
        assert c(e["protoflight"]) == pf and c(e["acceptance"]) == acc     # V1 Ch. 3: the routes agree
        assert g.confirmed and e.confirmed


def test_v1_margins_to_ratings_and_red_limits():
    pf = gevs_ranges(BAT)["protoflight"]
    assert margins_to(pf, C(0, 45)) == pytest.approx((-5.0, 13.0))          # V1 H3.1, H3.3
    pf = gevs_ranges(OBC)["protoflight"]
    assert margins_to(pf, C(-25, 85)) == pytest.approx((2.4, 42.0))         # V1 H3.2
    assert margins_to(pf, C(-20, 70))[0] == pytest.approx(-2.6)             # V1 H3.4


def test_v1_ch10_margin_chains_and_targets():
    assert c(gevs_ranges(OBC)["protoflight"]) == (-22.6, 43.0)                         # M.obc_x06
    g = gevs_ranges(OBC, aft_from="uncertainty")["protoflight"]
    assert c(g) == (-27.6, 48.0)                                                        # M.obc_gevs
    assert c(ecss_ranges(OBC, basis="calculated")["protoflight"]) == (-32.6, 53.0)     # M.obc_ecss
    tgt, short = capped(g, C(-25, 65))
    assert c(tgt) == (-25.0, 48.0) and short == pytest.approx((2.6, 0.0))              # M.obc_target
    gb = gevs_ranges(BAT, aft_from="uncertainty")["protoflight"]
    assert c(gb) == (-10.0, 37.0) and c(capped(gb, C(0, 45))[0]) == (0.0, 37.0)        # M.battery_*
    assert c(ecss_ranges(BAT, basis="calculated")["protoflight"]) == (-15.0, 42.0)
    assert c(gevs_ranges(OBC, aft_from="uncertainty")["qualification"]) == (-32.6, 53.0)


def test_v1_dr04_calculated_basis():
    # V1-DR-04: treated as calculated, the protoflight range becomes -15..+42 C and -32.6..+53 C
    assert c(ecss_ranges(BAT, basis="calculated")["qualification"]) == (-15.0, 42.0)
    assert c(ecss_ranges(OBC, basis="calculated", correlated=True)["protoflight"]) == (-27.6, 48.0)


def test_s2_heater_held_cold_end():
    sp = 5.0 + 273.15
    e = ecss_ranges(BAT, heater_setpoint=sp, sensor_accuracy=0.5)
    assert c(e["design"])[0] == 4.5 and c(e["acceptance"])[0] == -0.5 and c(e["qualification"])[0] == -5.5
    g = gevs_ranges(BAT, aft_from="uncertainty", heater_setpoint=sp, sensor_accuracy=0.5)
    assert c(g["aft"])[0] == 4.5 and c(g["protoflight"])[0] == -0.5                # S2 gevs_B_test cold
    assert c(g["protoflight"])[1] == 37.0


def test_cycle_and_campaign():
    span = 43.0 - (-22.6)
    t = cycle_duration_s(span, 1 / 60, 2 * 3600, 3 * 3600)
    assert span == pytest.approx(65.6) and t / 3600 == pytest.approx(12.19, abs=0.005)   # V1 H4.6, H4.7
    tot = campaign_duration_s(4, t, (24 + 8 + 24) * 3600)
    assert tot / 3600 == pytest.approx(104.7, abs=0.05) and tot / 86400 == pytest.approx(4.4, abs=0.05)  # H4.8


def test_cycles_and_dwell_from_standards():
    assert cycles("gevs", "total_minimum")[0] == 12
    n, r = cycles("gevs", "system")
    assert n == 4 and r.confirmed and 12 - n == cycles("gevs", "before_system")[0]
    n, r = cycles("ecss", "qualification")
    assert n == 8 and not r.confirmed                     # ECSS counts still to confirm
    assert dwell("gevs", "system")[0] == 24 * 3600


def test_profile_shape():
    pts = tvac_profile(C(43, 43).lo, C(-22.6, -22.6).lo, 2, 1 / 60, 3600, 3600, start=293.15)
    assert pts[0] == (0.0, 293.15) and pts[-1][1] == 293.15
    temps = [p[1] for p in pts]
    assert max(temps) == pytest.approx(316.15) and min(temps) == pytest.approx(250.55)
    # 2 cycles: 4 plateaus, each with a start and end point
    assert sum(1 for p in temps if abs(p - 316.15) < 1e-9) == 4


def test_range_validation():
    with pytest.raises(ValueError):
        TempRange(300.0, 290.0)
    with pytest.raises(ValueError):
        gevs_ranges()
