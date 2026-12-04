"""Plate rigidity and frequencies (S1 Ch. 6, NUMBERS H4 and N6)."""
import math

import pytest

from struct_testutil import book_out, examples  # noqa: F401
from c2o_struct import plate as P


def test_rigidity_and_sandwich():
    assert P.rigidity(20e9, 1.6e-3, 0.13) == pytest.approx(6.94, abs=0.005)                  # H4.4
    assert P.sandwich_rigidity(68.9e9, 0.33, 0.3e-3, 5e-3) == pytest.approx(325.8, abs=0.05)  # N6.23
    assert P.sandwich_rigidity(68.9e9, 0.33, 0.5e-3, 8e-3) == pytest.approx(1397, abs=0.5)    # N6.40
    # limiting case: two faces of the sandwich bent about their own mid-planes add little when
    # t_f << t_c; the exact two-face sum E t_f (d^2/2 + t_f^2/6)/(1 - nu^2) tends to the thin-face form
    E, nu, tf, tc = 68.9e9, 0.33, 0.01e-3, 8e-3
    exact = E * tf * ((tc + tf) ** 2 / 2 + tf ** 2 / 6) / (1 - nu ** 2)
    assert P.sandwich_rigidity(E, nu, tf, tc) == pytest.approx(exact, rel=1e-5)


def test_ssss_closed_form_against_fd():
    a, b, D, rh = 0.209, 0.342, 6.944, 0.535 / (0.209 * 0.342)
    f = P.ssss_frequency(a, b, D, rh)
    st = P.fd_study(a, b, D, rh, "SSSS")
    assert round(f, 2) == 47.57                                                             # H4.5, N6.2
    assert [round(x, 2) for x in st["f"]] == [47.50, 47.55, 47.57]
    assert st["richardson"] == pytest.approx(f, rel=2e-5)
    # second mode (1, 2) by both routes
    f2 = P.fd_frequency(a, b, D, rh, 60, "SSSS", k=2)[1]
    assert f2 == pytest.approx(P.ssss_frequency(a, b, D, rh, 1, 2), rel=2e-3)
    assert f / 40 - 1 == pytest.approx(0.19, abs=0.005)                                     # H4.6


def test_leissa_parameters():
    assert P.bench_frequency_parameter("SSSS") == pytest.approx(2 * math.pi ** 2, rel=1e-4)
    assert P.bench_frequency_parameter("CCCC") == pytest.approx(35.99, rel=2e-3)              # Leissa SP-160
    # CCCC / SSSS ratio of the 200 x 300 x 2 mm 6061 plate (S1 P6.1)
    D = P.rigidity(68.9e9, 2e-3, 0.33)
    st = P.fd_study(0.2, 0.3, D, 5.4, "CCCC")
    assert P.ssss_frequency(0.2, 0.3, D, 5.4) == pytest.approx(175.3, abs=0.05)
    assert [round(x, 1) for x in st["f"]] == [329.0, 331.2, 331.8] and round(st["richardson"], 1) == 332.0
    with pytest.raises(ValueError):
        P.fd_frequency(1, 1, 1, 1, 10, "CFFF")


def test_eosat1_plate_example(examples, book_out):
    r = examples("eosat1_plate_panels.yaml")
    w = r.data["panels"]["stowed wing panel (SSSS idealisation)"]
    assert w["rho_h_kg_m2"] == pytest.approx(7.48, abs=0.005) and w["margin_pct"] == pytest.approx(18.9, abs=0.1)
    b6 = book_out("ch06_plates")["wing"]
    assert w["f1_hz"] == pytest.approx(b6["f_ssss_closed"], rel=1e-12)
    assert w["fd"]["richardson"] == pytest.approx(b6["fd"]["richardson"], rel=1e-9)
    assert r.passed


def test_sandwich_core_shear_limits():
    a, b, D, rh = 0.21, 0.092, 1396.6, 3.42
    S = P.sandwich_shear_stiffness(0.15e9, 0.5e-3, 8e-3)
    assert S == pytest.approx(0.15e9 * 8.5e-3 ** 2 / 8e-3)                                   # S1 6.3.1 form
    assert P.ssss_frequency_with_shear(a, b, D, 1e18, rh) == pytest.approx(P.ssss_frequency(a, b, D, rh), rel=1e-9)
    # pure shear limit (D -> inf): a membrane -S lap w = rho h omega^2 w, solved by finite differences
    import numpy as np
    from scipy.sparse import diags, identity, kron
    from scipy.sparse.linalg import eigsh
    n = 120
    nx, ny = n, int(round(n * b / a))
    hx, hy = a / (nx + 1), b / (ny + 1)
    d2 = lambda m, h: diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(m, m)) / h ** 2
    L = -(kron(identity(ny), d2(nx, hx)) + kron(d2(ny, hy), identity(nx)))
    lam = eigsh(L.tocsc(), k=1, sigma=0, which="LM", return_eigenvectors=False)[0]
    f_mem = np.sqrt(S * lam / rh) / (2 * np.pi)
    assert P.ssss_frequency_with_shear(a, b, 1e18 * D, S, rh) == pytest.approx(f_mem, rel=2e-4)
