"""Antenna patterns: numerical against closed form, patch design against S8, losses by two routes."""
import math

import numpy as np
import pytest

from c2o_sclink import antenna as A


def test_dipole_directivity_and_resistance_two_routes():
    assert A.directivity(lambda th: A.dipole(th, 0.5)) == pytest.approx(A.halfwave_directivity_closed(), rel=1e-6)
    assert A.halfwave_directivity_closed() == pytest.approx(1.6409, abs=1e-4)          # 4 / Cin(2 pi)
    assert A.dipole_radiation_resistance(0.5) == pytest.approx(A.halfwave_resistance_closed(), rel=1e-9)
    assert A.cin(2 * math.pi) == pytest.approx(2.4377, abs=1e-4)                       # S8 ch. 8
    assert A.directivity(A.short_dipole) == pytest.approx(1.5, rel=1e-6)
    # a very short wire tends to the Hertzian dipole: D -> 1.5, R -> 20 pi^2 (L/lambda)^2
    assert A.directivity(lambda th: A.dipole(th, 0.01)) == pytest.approx(1.5, rel=1e-3)
    assert A.dipole_input_resistance(0.01) == pytest.approx(20 * math.pi ** 2 * 0.01 ** 2, rel=1e-3)
    assert A.dipole_input_resistance(0.5) == pytest.approx(A.dipole_radiation_resistance(0.5), rel=1e-12)
    assert math.degrees(A.hpbw_numeric(lambda th: A.dipole(th, 0.5))) == pytest.approx(78.1, abs=0.05)
    assert math.degrees(A.hpbw_numeric(A.short_dipole)) == pytest.approx(90.0, abs=0.01)


def test_dipole_matches_s8_script(s8):
    d = s8("ch08_directivity")
    import numpy as _np
    half = lambda th: _np.nan_to_num((_np.cos(math.pi / 2 * _np.cos(th)) / _np.sin(th)) ** 2)
    assert d.directivity(half) == pytest.approx(A.directivity(lambda th: A.dipole(th, 0.5)), rel=1e-6)


def test_cosq_closed_form_and_limits():
    for q in (0.0, 0.581, 1.233, 4.82):
        assert A.directivity(lambda th, q=q: A.cosq(th, q)) == pytest.approx(2 * (q + 1), rel=1e-4)
        if q > 0:
            assert A.hpbw_numeric(lambda th, q=q: A.cosq(th, q)) == pytest.approx(A.cosq_hpbw(q), abs=1e-4)
    q = A.cosq_q(6.5)
    assert q == pytest.approx(1.2334, abs=1e-4)
    assert math.degrees(A.cosq_angle_for_gain(3.0, q)) == pytest.approx(58.65, abs=0.01)       # S8 N6 58.6
    g = A.cosq_gain_dbi(np.radians([60, 80]), q)
    assert g[0] == pytest.approx(2.8, abs=0.05) and g[1] == pytest.approx(-2.9, abs=0.05)        # S8 N6
    # the -10 dBi floor carries power. S8 ch. 8 puts the floor behind the ground plane only
    # (4.2476); the tool, like S8 ch. 3 and ch. 11, also floors the forward hemisphere near 90 deg.
    q123 = 1.23
    floor_rel = 10 ** (-1.0) / (2 * (q123 + 1))
    ch08 = lambda th: np.where(th <= math.pi / 2, np.cos(np.minimum(th, math.pi / 2)) ** q123, floor_rel)
    assert A.directivity(ch08) == pytest.approx(4.2476, abs=0.0005)
    assert A.directivity(lambda th: A.cosq(th, q123, -10.0)) == pytest.approx(4.2425, abs=0.0005)


def test_patch_design_and_resonance(s8):
    d = A.patch_design(2200e6, 3.55, 1.524e-3)
    assert d.width_m * 1e3 == pytest.approx(45.2, abs=0.05) and d.length_m * 1e3 == pytest.approx(35.8, abs=0.05)
    assert d.eps_eff == pytest.approx(3.35, abs=0.005)
    assert A.patch_resonance(d.width_m, d.length_m, 3.55, 1.524e-3) == pytest.approx(2200e6, rel=1e-12)
    # air limit: L -> lambda/2 less the fringing, eps_eff -> 1
    air = A.patch_design(2200e6, 1.0, 1.524e-3)
    assert air.eps_eff == pytest.approx(1.0) and air.length_m + 2 * air.delta_l_m == pytest.approx(A.C_LIGHT / 4.4e9)
    p = s8("ch10_patch_design")
    W, ee, dL, L = p.closed_form(2200e6)
    assert (W, ee, dL, L) == pytest.approx((d.width_m, d.eps_eff, d.delta_l_m, d.length_m), rel=1e-12)


def test_two_slot_pattern_against_s8():
    s = A.patch_summary(35.98e-3, 35.98e-3, 3.55, 1.524e-3, 2200e6)
    assert s["directivity_dbi"] == pytest.approx(6.25, abs=0.02)        # S8 ch. 10: 6.25 dBi
    assert s["hpbw_e_deg"] == pytest.approx(131.0, abs=1.0) and s["hpbw_h_deg"] == pytest.approx(83.8, abs=1.0)
    # route 2: power on a finer grid
    th, ph, d = A.patch_two_slot_pattern(35.98e-3, 35.98e-3, 3.55, 1.524e-3, 2200e6, 1801, 1441)
    assert 10 * math.log10(d.max()) == pytest.approx(s["directivity_dbi"], abs=0.005)


def test_losses_two_routes():
    for ar1, ar2, same, tau in ((math.inf, 0.0, True, 0.3), (3.0, 1.0, True, math.pi / 2), (6.0, 1.0, False, 0.4),
                                (1.0, 1.0, True, 0.0), (math.inf, math.inf, True, math.radians(35.3))):
        assert A.polarisation_loss_db(ar1, ar2, same, tau) == pytest.approx(A.polarisation_loss_jones(ar1, ar2, same, tau),
                                                                            abs=1e-9)
    assert A.polarisation_loss_db(math.inf, math.inf, True, math.radians(35.3)) == pytest.approx(1.77, abs=0.01)  # Faraday
    assert A.polarisation_loss_db(3.0, 1.0, True, 0.0) == pytest.approx(0.055, abs=0.001)    # S8 best tilt
    assert A.vswr_for_mismatch_loss(A.mismatch_loss_db(1.7)) == pytest.approx(1.7)
    assert A.mismatch_loss_db(1.5) == pytest.approx(0.177, abs=0.001) and A.return_loss_db(2.0) == pytest.approx(9.54, abs=0.005)
    assert float(A.pointing_loss_db(math.radians(1), math.radians(10))) == pytest.approx(0.12)
    assert A.effective_aperture_m2(3.0, 2200e6) * 1e4 == pytest.approx(29.48, abs=0.01)        # S8 ch. 8
    assert A.dish_gain_dbi(9.0, 2025e6, 0.55) == pytest.approx(43.02, abs=0.005)                 # S8 WE 3.6


def test_switched_and_split_pair():
    q = A.cosq_q(6.5)
    g = lambda th: A.cosq(th, q, -10.0)
    ants = [A.BodyAntenna("z", (0, 0, 1), g), A.BodyAntenna("n", (0, 0, -1), g)]
    th = np.linspace(0, math.pi, 3601)
    dirs = np.stack([np.sin(th), 0 * th, np.cos(th)], axis=-1)
    sw = A.combined_gain_dbi(ants, dirs, "switch")
    sp = A.combined_gain_dbi(ants, dirs, "splitter")
    assert sw.max() == pytest.approx(6.5, abs=1e-6) and sw.min() == pytest.approx(-10.0, abs=1e-6)
    w = np.sin(th) / np.sin(th).sum()
    # energy: the split pair radiates the mean of the two elements (S8 ch. 11 ratio 1.001)
    assert np.sum(w * 10 ** (sp / 10)) == pytest.approx(np.sum(w * g(th)), rel=2e-3)
    hi, lo = A.splitter_envelope_dbi(ants, dirs)
    i90 = len(th) // 2
    assert hi[i90] == pytest.approx(-10 + 20 * math.log10(2) - 10 * math.log10(2), abs=1e-6)   # equal amplitudes
    assert np.all(hi >= sp - 1e-9) and np.all(lo <= sp + 1e-9)
    st = A.sphere_statistics(lambda t: A.combined_gain_dbi(ants, np.stack([np.sin(t), 0 * t, np.cos(t)], -1)),
                             [3.0, 0.0])
    assert st["fraction_below"][3.0] == pytest.approx(0.521, abs=0.001)
    assert st["fraction_below"][0.0] == pytest.approx(0.297, abs=0.001)
