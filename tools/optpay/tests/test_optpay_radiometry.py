"""Radiometry: signal routes, noise model against a seeded Monte Carlo, EMVA identities."""
import math

import numpy as np
import pytest

from c2o_optpay import radiometry as rad

H, C = 6.62607015e-34, 2.99792458e8
DET = rad.Detector(pitch_m=5.5e-6, n_px=8192, bits=12, read_noise_e=25.0, full_well_e=40000.0, dark_e_per_s=200.0)
B443 = rad.Band("443", 443e-9, 20e-9, 0.65, 0.45)
T = 1 / 244.0
L443 = 70.2e6          # 70.2 W m-2 um-1 sr-1 in SI


def test_etendue_route_equals_paraxial_route():
    for n in (2.0, 2.8, 5.6):
        a = rad.signal_electrons(L443, B443, n, DET, T, route="etendue", focal_m=84.5e-3)
        b = rad.signal_electrons(L443, B443, n, DET, T, route="paraxial")
        assert a == pytest.approx(b, rel=1e-12)


def test_cone_ratio_closed_form():
    for n in (1.0, 2.8, 8.0):
        r = (rad.signal_electrons(L443, B443, n, DET, T, route="cone")
             / rad.signal_electrons(L443, B443, n, DET, T, route="paraxial"))
        assert r == pytest.approx(4 * n * n / (1 + 4 * n * n), rel=1e-12)


def test_spectral_integral_of_flat_curves_equals_top_hat():
    a = rad.signal_electrons(L443, B443, 2.8, DET, T, route="spectral")
    b = rad.signal_electrons(L443, B443, 2.8, DET, T, route="paraxial")
    assert a == pytest.approx(b, rel=1e-9)


def test_spectral_integral_with_curves_against_hand_trapezoid():
    wl = [433e-9, 443e-9, 453e-9]
    band = rad.Band("443", 443e-9, 20e-9, spectral={"wavelength_m": wl, "radiance": [60e6, 70e6, 80e6],
                                                     "transmittance": [0.6, 0.65, 0.7], "qe": [0.4, 0.45, 0.5]})
    got = rad.signal_electrons(0.0, band, 2.8, DET, T, route="spectral")
    # independent route: a 200 001-point trapezoid of the piecewise-linear curves
    lam = np.array(wl)
    x = np.linspace(433e-9, 453e-9, 200001)
    L = np.interp(x, lam, [60e6, 70e6, 80e6]) * np.interp(x, lam, [0.6, 0.65, 0.7]) * np.interp(x, lam, [0.4, 0.45, 0.5])
    integral = float(np.sum((L * x)[1:] + (L * x)[:-1]) / 2 * (x[1] - x[0]))
    ref = math.pi / (4 * 2.8 ** 2) * DET.pitch_m ** 2 * T * integral / (H * C)
    assert got == pytest.approx(ref, rel=1e-6)


def test_p1_we62_hand_calculation():
    """P1 WE 6.2 at 443 nm written out step by step (analysis/ch06_radiometry.py R2 hand_443)."""
    l_band = 70.2 * 20e-3                       # W m-2 sr-1
    e = l_band * math.pi / (4 * 2.8 ** 2) * 0.65
    photons = e * (5.5e-6) ** 2 * T * 443e-9 / (H * C)
    assert rad.signal_electrons(L443, B443, 2.8, DET, T, route="paraxial") == pytest.approx(photons * 0.45, rel=1e-12)
    assert photons * 0.45 == pytest.approx(11374.42, abs=0.01)


def test_photons_emva_handy_units():
    """EMVA Eq. 4: mu_p = 50.34 A[um2] t[ms] lambda[um] E[uW/cm2] for arbitrary values."""
    a_um2, t_ms, wl_um, e_uw = 30.25, 4.1, 0.443, 12.0
    got = rad.photons_from_irradiance(e_uw * 1e-2, a_um2 * 1e-12, t_ms * 1e-3, wl_um * 1e-6)
    assert got == pytest.approx(50.34 * a_um2 * t_ms * wl_um * e_uw, rel=2e-4)


def test_snr_against_monte_carlo():
    """Seeded simulation: Poisson signal and dark, Gaussian read noise, 12-bit floor ADC."""
    rng = np.random.default_rng(20261204)
    n = 400_000
    for s_mean in (300.0, 2000.0, 15000.0):
        dark = DET.dark_e_per_s * T
        e = rng.poisson(s_mean, n) + rng.poisson(dark, n) + rng.normal(0.0, DET.read_noise_e, n)
        dn = np.floor(np.clip(e, 0, None) / DET.gain)
        sig = (dn.mean() + 0.5) * DET.gain - dark          # mid-tread reconstruction of the mean
        snr_mc = sig / (dn.std() * DET.gain)
        assert snr_mc == pytest.approx(rad.snr(s_mean, DET, T), rel=0.01)


def test_aggregation_against_simulation():
    rng = np.random.default_rng(7)
    s, n_agg, trials = 2044.0, 81, 20000
    noise = rad.total_noise(s, DET, T)
    samples = s + rng.normal(0, noise, (trials, n_agg))
    snr_mc = s / samples.mean(axis=1).std()
    assert snr_mc == pytest.approx(rad.snr_aggregate(rad.snr(s, DET, T), n_agg), rel=0.02)


def test_limits_threshold_and_full_well():
    clean = rad.Detector(pitch_m=5.5e-6, n_px=1, bits=12, gain_e_per_dn=0.0)
    assert rad.snr(11374.0, clean, T) == pytest.approx(math.sqrt(11374.0))
    s_min = rad.threshold_electrons(DET, T)
    assert rad.snr(s_min, DET, T) == pytest.approx(1.0, rel=1e-12)
    assert rad.snr_max(clean.__class__(5.5e-6, 1, 12, full_well_e=40000.0, gain_e_per_dn=0.0)) == pytest.approx(200.0)
    assert rad.dynamic_range(DET, T) == pytest.approx(DET.full_well_e / s_min)


def test_saturation_and_fill_time():
    s_per_l = rad.signal_electrons(1.0, B443, 2.8, DET, T, route="paraxial")
    lsat = rad.saturation_radiance(s_per_l, DET)
    assert rad.signal_electrons(lsat, B443, 2.8, DET, T, route="paraxial") == pytest.approx(DET.full_well_e)
    t90 = rad.integration_for_fill(0.9, 664e6, s_per_l / T, DET)
    assert rad.signal_electrons(664e6, B443, 2.8, DET, t90, route="paraxial") == pytest.approx(0.9 * 40000.0)


def test_radiance_units_ioccg_and_pace():
    """IOCCG-13 and PACE SDT give the same Ltyp in different units (P1 TOOLS.md benchmark 3)."""
    from c2o_optpay.qty import parse
    assert parse("70.2 W/m2/um/sr", "spectral_radiance") == pytest.approx(parse("7.02 mW/cm2/um/sr", "spectral_radiance"))
    assert parse("70.2 W m-2 um-1 sr-1", "spectral_radiance") == pytest.approx(70.2e6)
    assert parse("0.0702 W/m2/nm/sr", "spectral_radiance") == pytest.approx(70.2e6)
    with pytest.raises(ValueError):
        parse(70.2, "spectral_radiance")
    assert parse("4 MiB", "data") == 4 * 2 ** 20 * 8


def test_example_radiances_equal_the_shipped_ioccg_table(eosat1_inst):
    ref = rad.reference_radiances()
    near = {443: 443, 560: 555, 665: 665, 865: 865}      # 560 nm uses the 555 nm row (P1 X-06)
    for b in eosat1_inst.bands:
        row = ref[near[round(b.centre_m * 1e9)]]
        for lvl, v in b.radiance.items():
            assert v == pytest.approx(row[lvl], rel=1e-12)
        assert b.snr_spec == row["snr_spec_1km"]
