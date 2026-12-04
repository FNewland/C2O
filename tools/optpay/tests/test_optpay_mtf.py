"""MTF components: closed forms against numerical routes."""
import math

import numpy as np
import pytest
from scipy import integrate

from c2o_optpay import mtf as m


@pytest.mark.parametrize("wl", [443e-9, 560e-9, 665e-9, 865e-9])
def test_diffraction_closed_form_against_pupil_autocorrelation(wl):
    nu = m.nyquist(5.5e-6)
    cf = m.diffraction(nu, wl, 2.8)
    assert m.diffraction_numeric(nu, wl, 2.8, n=512) == pytest.approx(cf, abs=2e-3)
    assert m.diffraction_numeric(nu, wl, 2.8, n=1024) == pytest.approx(cf, abs=5e-4)


def test_diffraction_limits_and_airy():
    assert m.diffraction(0.0, 500e-9, 4.0) == pytest.approx(1.0)
    assert m.diffraction(m.cutoff(500e-9, 4.0), 500e-9, 4.0) == pytest.approx(0.0, abs=1e-12)
    assert m.diffraction(2 * m.cutoff(500e-9, 4.0), 500e-9, 4.0) == 0.0
    # first zero of the Airy pattern: J1(pi D r / lambda f) = 0 at 3.8317
    from scipy.special import jn_zeros
    assert m.airy_diameter(1.0, 1.0) == pytest.approx(2 * jn_zeros(1, 1)[0] / math.pi, rel=1e-8)


def _otf_numeric(kernel, x_lo, x_hi, nu):
    """|integral kernel(x) exp(2 pi i nu x) dx| / integral kernel(x) dx by quadrature."""
    re = integrate.quad(lambda x: kernel(x) * math.cos(2 * math.pi * nu * x), x_lo, x_hi, limit=200)[0]
    im = integrate.quad(lambda x: kernel(x) * math.sin(2 * math.pi * nu * x), x_lo, x_hi, limit=200)[0]
    norm = integrate.quad(kernel, x_lo, x_hi)[0]
    return math.hypot(re, im) / norm


@pytest.mark.parametrize("nu", [0.1, 0.25, 0.5, 0.8])
def test_detector_and_smear_are_fourier_transforms_of_a_rect(nu):
    assert m.detector(nu) == pytest.approx(_otf_numeric(lambda x: 1.0, -0.5, 0.5, nu), abs=1e-10)
    d = 0.8643746636675164
    assert abs(m.smear(nu, d)) == pytest.approx(_otf_numeric(lambda x: 1.0, 0.0, d, nu), abs=1e-10)
    assert m.detector(nu, fill_factor=0.64) == pytest.approx(_otf_numeric(lambda x: 1.0, -0.4, 0.4, nu), abs=1e-10)


@pytest.mark.parametrize("sigma", [0.05, 0.1, 0.2])
def test_gaussian_jitter_is_characteristic_function(sigma):
    g = lambda x: math.exp(-x * x / (2 * sigma * sigma))   # noqa: E731
    assert m.jitter(0.5, sigma) == pytest.approx(_otf_numeric(g, -10 * sigma, 10 * sigma, 0.5), abs=1e-9)


def test_sinusoidal_jitter_time_average_tends_to_j0():
    """P1 ch07 M4 method: average the OTF over a dwell containing many vibration periods."""
    amp, nu, f_hz, t_int = 0.2, 0.5, 5000.0, 1 / 244.0
    t = np.linspace(0.0, t_int, 20001)
    vals = []
    for ph in np.linspace(0, 2 * np.pi, 181, endpoint=False):
        x = amp * np.sin(2 * np.pi * f_hz * t + ph)
        z = np.exp(2j * np.pi * nu * x)
        vals.append(abs(np.sum((z[1:] + z[:-1]) / 2 * np.diff(t)) / t_int))
    assert float(np.mean(vals)) == pytest.approx(m.jitter_sine(nu, amp), abs=2e-3)


def test_inverse_helpers():
    s = m.sigma_for_jitter_mtf(0.95)
    assert m.jitter(0.5, s) == pytest.approx(0.95)
    assert s == pytest.approx(0.10195192298590063, rel=1e-12)       # P1 ch07 M4 sigma_for_mtf_0p95
    d = m.smear_for_mtf(0.3 / 0.3281025183764874)
    assert d == pytest.approx(0.4624407630685424, abs=1e-6)          # P1 ch07 M6 smear_needed_px


def test_aberration_allocation_shape():
    assert m.aberration(0.5, 0.75) == pytest.approx(0.75)
    assert m.aberration(0.0, 0.75) == 1.0
    with pytest.raises(ValueError):
        m.aberration(0.5, 0.0)
