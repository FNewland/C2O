"""Sine response (S1 Ch. 8, 9, 13)."""
import math

import numpy as np
import pytest

from struct_testutil import examples  # noqa: F401
from c2o_struct import sine as S


@pytest.mark.parametrize("q,peak,r", [(5, 5.12, 0.9903), (10, 10.06, 0.9975), (25, 25.02, 0.9996)])
def test_peak_closed_form_against_numerical_argmax(q, peak, r):
    rr = np.linspace(0.5, 1.5, 2000001)
    T = S.transmissibility(rr, q)
    i = int(np.argmax(T))
    hp, rp = S.peak(q)
    assert hp == pytest.approx(T[i], rel=1e-10) and rp == pytest.approx(rr[i], abs=1e-6)
    assert (round(hp, 2), round(rp, 4)) == (peak, r)                                        # N8.1


def test_values_of_s1():
    assert [round(S.transmissibility(1.0, q), 2) for q in (5, 10, 25)] == [5.10, 10.05, 25.02]  # N8.2
    assert round(S.transmissibility(2.0, 10), 2) == 0.34 and round(S.transmissibility(1 / 3, 10), 3) == 1.125
    sw = S.sweep_through(80, 25, 4)
    assert (round(sw["t_halfpower_s"], 2), round(sw["cycles_halfpower"]), round(sw["eta"], 3)) == (0.87, 69, 0.361)  # R9.40
    # hand route for eta (S1 R9.40): 625 x 0.0667 x 0.693 / 80
    assert sw["eta"] == pytest.approx(25 ** 2 * (4 / 60) * math.log(2) / 80)
    assert round(S.burst_max_frequency(122.5, 0.05), 1) == 26.7                             # 13.17
    assert round(S.transmissibility(25 / 122.5, 10), 3) == 1.043                           # 13.16
    assert S.displacement(1.4, 5.0) * 1e3 == pytest.approx(13.91, abs=0.005)                # Ch. 2 WE 2.2
    # undamped limit of the burst rule: |H| at f_max is exactly 1 + overshoot
    f = S.burst_max_frequency(100.0, 0.05)
    assert 1 / (1 - (f / 100) ** 2) == pytest.approx(1.05)


def test_notches_hold_the_limit():
    n = S.notch_for_response(1.75, 100, 10, 10.0)
    assert n["notched_input_g"] * S.transmissibility(1.0, 10) == pytest.approx(10.0)
    assert n["depth_db"] == pytest.approx(20 * math.log10(10.0 / (1.75 * S.transmissibility(1.0, 10))))
    f = S.notch_for_force(1.875, 10, 3.157, 500.0)
    assert 3.157 * S.transmissibility(1.0, 10) * f["notched_input_g"] * 9.80665 == pytest.approx(500.0)
    assert S.notch_for_response(0.1, 100, 10, 10.0)["depth_db"] == 0.0


def test_eosat1_sine_example(examples):
    r = examples("eosat1_sine.yaml")
    m = r.data["modes"]
    assert round(m["imager signature survey"]["steady_response_g"], 2) == 2.51               # R9.37
    assert round(m["imager signature survey"]["cycles_halfpower"]) == 1300
    assert round(m["spacecraft mode protoflight sine"]["steady_response_g"], 2) == 17.59    # R9.38
    assert round(m["spacecraft mode Q 25"]["steady_response_g"], 1) == 43.8                 # R9.39
    assert round(m["imager under 100 Hz sine"]["response_at_g"], 2) == 1.69                 # R9.41
    assert r.method_status == "engineering estimate"
