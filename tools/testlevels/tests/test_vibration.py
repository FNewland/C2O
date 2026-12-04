"""Random test levels: EOSAT-1 (books/V1 H1, Ch. 9; S1 Ch. 2, 13) and helpers."""
import math

import numpy as np
import pytest

from c2o_testlevels.psd import PSD
from c2o_testlevels.standards import load_standard
from c2o_testlevels.vibration import (equivalent_duration, margin_factor, p95_50, random_level,
                                      random_levels, random_notch, runup_levels, tolerance_band,
                                      workmanship)


def test_eosat1_protoflight_envelope(spx):
    lvl = random_level(spx, "protoflight", "gevs")
    assert lvl.workmanship_floor and lvl.confirmed
    assert lvl.grms == pytest.approx(8.19, abs=0.005)                 # V1 H1.5, S1 E-03
    assert lvl.grms == pytest.approx(8.189, abs=0.0005)               # V1 closed form on dense envelope
    (lo, hi), = lvl.workmanship_bands_hz
    assert lo == pytest.approx(59.9, abs=0.05) and hi == pytest.approx(667, abs=0.5)   # V1 H1.6
    assert lvl.duration_s == 60
    # bounds of an envelope: larger parent and RSS of parents (V1 H1.5 check [7.87, 10.40])
    g3, gw = spx.grms() * math.sqrt(2), workmanship().grms()
    assert max(g3, gw) < lvl.grms < math.hypot(g3, gw)
    assert (round(max(g3, gw), 2), round(math.hypot(g3, gw), 2)) == (7.87, 10.40)


def test_eosat1_derived_quantities(spx):
    lvl = random_level(spx, "protoflight", "gevs")
    p = lvl.psd
    assert p.displacement_rms() * 1e3 == pytest.approx(0.245, abs=0.0005)     # V1 R.input_disp_rms_mm
    assert 6 * p.displacement_rms() * 1e3 == pytest.approx(1.47, abs=0.005)
    assert 25 * 3 * lvl.grms * 9.80665 / 1e3 == pytest.approx(6.02, abs=0.005)  # V1 R.shaker_force_random_kN
    assert 3 * lvl.grms == pytest.approx(24.6, abs=0.05)                      # V1 H1.8
    # band share of the mean square where workmanship governs (V1 R.wm_band_share_pct 35 %)
    (lo, hi), = lvl.workmanship_bands_hz
    assert round(100 * p.mean_square(lo, hi) / p.mean_square()) == 35
    for f, v in ((100, 0.04), (300, 0.04), (2000, 0.0129)):                  # V1 R.env_asd_*
        assert p.value_at(f) == pytest.approx(v, abs=5e-5)


def test_ecss_and_lsp_levels(spx):
    lv = random_levels(spx, "ecss", workmanship_floor=False)
    assert lv["protoflight"].grms == pytest.approx(5.57 * math.sqrt(2), abs=0.01)   # 7.87, S1 Ch. 13
    assert lv["acceptance"].grms == pytest.approx(spx.grms())
    assert lv["qualification"].duration_s == 120 and not lv["qualification"].confirmed
    lsp = random_level(spx, "protoflight", "lsp-317", workmanship_floor=False)
    assert lsp.duration_s == 120 and lsp.grms == pytest.approx(7.87, abs=0.005)


def test_three_db_convention(spx):
    assert margin_factor(3.0) == 2.0 and margin_factor(6.0) == 4.0
    exact = random_level(spx, "protoflight", "ecss", workmanship_floor=False, three_db_as_two=False)
    assert exact.grms / random_level(spx, "protoflight", "ecss", workmanship_floor=False).grms \
        == pytest.approx(10 ** 0.15 / math.sqrt(2))


def test_workmanship_default_follows_status(spx):
    # GEVS applies_to: protoflight V -> floor on; acceptance C -> not applied unless asked
    assert random_level(spx, "protoflight", "gevs").workmanship_floor
    assert not random_level(spx, "acceptance", "gevs").workmanship_floor
    assert random_level(spx, "acceptance", "gevs", workmanship_floor=True).grms == pytest.approx(
        random_level(spx, "protoflight", "gevs", margin_db=0.0).grms)


def test_tolerance_bands(spx):
    lvl = random_level(spx, "protoflight", "gevs")
    t = tolerance_band(lvl.psd, "gevs")
    assert t["grms_overall_min"] == pytest.approx(7.37, abs=0.005)     # V1 R.tol_grms_lo
    assert t["grms_overall_max"] == pytest.approx(9.01, abs=0.005)
    assert t["grms_upper_curve"] == pytest.approx(lvl.grms * 10 ** 0.15)
    e = tolerance_band(lvl.psd, "ecss")       # -1/+3 dB to 1000 Hz, +-3 dB above (Table 4-1)
    f = np.geomspace(20, 2000, 200_001)
    v = lvl.psd.value_at(f) * np.where(f <= 1000, 10 ** -0.1, 10 ** -0.3)
    assert e["grms_lower_curve"] == pytest.approx(math.sqrt(np.trapezoid(v, f)), rel=1e-5)


def test_runup_and_equivalence():
    r = dict(runup_levels(8.19))
    assert round(r[-12.0], 2) == 2.06 and round(r[-6.0], 2) == 4.10 and round(r[-3.0], 2) == 5.80
    # 1 min at +3 dB equals 2^(b/2) min at MPE (V1 Ch. 3 part C)
    for b in (4, 6, 8):
        assert equivalent_duration(60, math.sqrt(2), 1.0, b) == pytest.approx(60 * 2 ** (b / 2))


def test_p95_50_small_sample():
    s = p95_50([0.010, 0.014, 0.018])
    assert s["k"] == pytest.approx(1.938, abs=0.002)     # non-central t, n = 3, 50 % confidence
    big = p95_50(np.exp(np.random.default_rng(1).normal(0, 0.1, 5000)))
    assert big["k"] == pytest.approx(big["z_p"], abs=0.01)     # k -> z_p as n grows


def test_random_notch(spx):
    lvl = random_level(spx, "protoflight", "gevs")
    n = random_notch(lvl.psd, 300.0, 25.0, limit_grms=15.0)
    assert n["depth_db"] < 0
    assert n["miles_after"] == pytest.approx(15.0, rel=1e-9)
    assert n["sdof_after"] > 15.0 and n["grms_notched"] < lvl.grms


def test_standard_rows_carry_clause_and_status():
    for sid in ("gevs", "ecss", "nasa-std-7003", "lsp-317"):
        std = load_standard(sid)
        for kind in ("random", "sine", "shock", "quasi_static"):
            if std.has(kind, "models"):
                for m, row in std.section(kind, "models").items():
                    assert row.get("clause") and row.get("status") in ("V", "C", "project"), (sid, kind, m)
