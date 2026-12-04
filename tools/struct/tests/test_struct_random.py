"""Random response: break-point ASD, Miles, direct SDOF integral (S1 Ch. 9, NUMBERS H3, H5, R9)."""
import math
import sys

import numpy as np
import pytest

from struct_testutil import PKG, SPX, WM, book_out, examples  # noqa: F401
from c2o_struct import randvib as R


def test_segment_integral_against_trapezoid():
    for pts in (SPX, WM, [(20, 0.04), (2000, 0.04)], [(100, 0.04), (1000, 0.004)]):
        p = R.PSD.from_points(pts)
        f = np.geomspace(p.f[0], p.f[-1], 400001)
        assert p.area() == pytest.approx(np.trapezoid(p.value_at(f), f), rel=1e-7)
    assert R.PSD.from_points([(20, 0.04), (2000, 0.04)]).grms() == pytest.approx(math.sqrt(79.2))


def test_spectra_reproduce_h3():
    assert round(R.PSD.from_points(SPX).grms(), 3) == 5.568                                 # H3.1
    assert round(R.PSD.from_points(SPX, factor=2).grms(), 3) == 7.874                       # H3.2
    assert round(R.PSD.from_points(WM).grms(), 3) == 6.789                                  # H3.3
    env = R.Envelope([R.PSD.from_points(SPX, factor=2), R.PSD.from_points(WM)])
    assert round(env.grms(), 3) == 8.189 and env.value_at(300) == pytest.approx(0.04)        # H3.5, H3.6


def test_miles_is_the_white_noise_limit():
    fn, q, w = 300.0, 10.0, 0.04
    flat = R.PSD.from_points([(1.0, w), (60000.0, w)])
    exact = R.white_noise_sdof_grms(fn, q, w)
    assert R.sdof_grms(flat, fn, q, n=800001) == pytest.approx(exact, rel=2e-4)
    assert exact / R.miles_grms(fn, q, w) == pytest.approx(math.sqrt(1.01))
    assert round(exact, 2) == 13.80                                                         # P9.1 infinite band


def test_against_testlevels_implementation():
    """Second, separate implementation in tools/testlevels (T5): same numbers."""
    sys.path.insert(0, str(PKG.parent / "testlevels" / "src"))
    try:
        from c2o_testlevels import PSD as TPSD, miles as tmiles, sdof_grms as tsdof
    finally:
        sys.path.pop(0)
    for pts in (SPX, WM):
        assert R.PSD.from_points(pts).grms() == pytest.approx(TPSD.from_points(pts).grms(), rel=1e-12)
    p = R.PSD.from_points(SPX)
    tp = TPSD.from_points(SPX)
    for fn, q in ((100, 10), (300, 10), (804, 10), (600, 25)):
        assert R.miles(p, fn, q) == pytest.approx(tmiles(tp, fn, q), rel=1e-12)
        assert R.sdof_grms(p, fn, q) == pytest.approx(tsdof(tp, fn, q), rel=1e-5)


def test_eosat1_random_example(examples, book_out):
    r = examples("eosat1_random_imager.yaml")
    i = r.data["responses"]["imager (E-13)"]
    assert (round(i["miles_grms"], 2), round(i["direct_grms"], 2), round(i["peak_g"], 1),
            round(i["force_N"])) == (13.73, 13.74, 41.2, 444)                               # H5.2-H5.4
    b = r.data["responses"]["imager at the Ch. 8 bracket allocation"]
    assert (round(b["miles_grms"], 2), round(b["direct_grms"], 2), round(b["peak_g"], 1), round(b["force_N"])) == (15.55, 15.56, 46.6, 503)  # R9.9
    q25 = r.data["responses"]["imager Q 25"]
    assert (round(q25["miles_grms"], 2), round(q25["direct_grms"], 2)) == (21.71, 21.69)  # R9.8
    assert round(r.data["input_grms"], 2) == 8.19
    # MPE alone (R9.6)
    assert round(R.miles(R.PSD.from_points(SPX), 300, 10), 2) == 8.41
    b9 = book_out("ch09_random_response")
    assert i["miles_grms"] == pytest.approx(b9["we91"]["grms_miles"], rel=1e-9)
    assert i["direct_grms"] == pytest.approx(b9["we91"]["grms_exact"], rel=1e-5)
    assert R.miles(R.PSD.from_points(SPX), 300, 10) == pytest.approx(b9["we91_mpe_only"]["grms_miles"], rel=1e-9)
    # off the plateau (600 Hz, on the -3 dB/oct workmanship slope) Miles is 2.8 % low: R9.8
    env = R.Envelope([R.PSD.from_points(SPX, factor=2), R.PSD.from_points(WM)])
    s600 = [x for x in b9["we91_sensitivity"] if x["fn_Hz"] == 600.0 and x["Q"] == 10.0][0]
    assert R.miles(env, 600, 10) == pytest.approx(s600["grms_miles"], rel=1e-6)
    assert R.sdof_grms(env, 600, 10) == pytest.approx(s600["grms_exact"], rel=1e-4)
