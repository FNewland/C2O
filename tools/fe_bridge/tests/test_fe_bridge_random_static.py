"""Random response by modal superposition and quasi-static stress combination (no solver needed)."""
import math

import numpy as np
import pytest

from c2o_fe_bridge import bench_cases as bc
from c2o_fe_bridge import closed_form as cf
from c2o_fe_bridge.frame import base_random, limit_von_mises
from c2o_fe_bridge.results import von_mises


def test_one_oscillator_white_noise_closed_form():
    g = bc.sdof_random(300.0, 10.0, 0.04, 1e-3, 1e6)
    assert g == pytest.approx(math.sqrt(math.pi / 2 * 300 * 10 * 0.04) * math.sqrt(1 + 1 / 100), rel=1e-4)
    from c2o_struct.randvib import white_noise_sdof_grms
    assert g == pytest.approx(white_noise_sdof_grms(300.0, 10.0, 0.04), rel=1e-4)


def test_one_oscillator_matches_t3_direct_integral():
    """In-band: the modal route and c2o_struct's direct SDOF integral on the S1 E-03 envelope."""
    from c2o_struct.randvib import Envelope, PSD, sdof_grms
    env = Envelope([PSD.from_points([[20, .01], [50, .015], [700, .015], [800, .03], [925, .03], [2000, .00644]],
                                    factor=2.0),
                    PSD.from_points([[20, 0.010047545726038321], [80, .04], [500, .04], [2000, 0.010047545726038321]])])
    r = base_random(bc._sdof_run(300.0, 10.0, 1.1), 1, 0, env, 10.0, (20.0, 2000.0), 200001)
    assert r["grms"] == pytest.approx(sdof_grms(env, 300.0, 10.0), rel=1e-4)
    assert r["dominant_mode"] == 1 and r["f_dominant_Hz"] == 300.0


def test_peak_transmissibility():
    assert bc.sdof_peak_h(300.0, 10.0) == pytest.approx(10.0622, abs=1e-3)
    assert cf.sdof_peak_transmissibility(10.0) == pytest.approx(10.05, abs=0.005)        # S1 F10.48 value
    assert bc.sdof_peak_h(300.0, 10.0) > cf.sdof_peak_transmissibility(10.0)


def test_rigid_unit_returns_the_input():
    assert bc.rigid_random([[20, 0.04], [2000, 0.04]]) == pytest.approx(math.sqrt(0.04 * 1980), rel=1e-5)
    assert bc.rigid_random([[20, 0.010047545726038321], [80, 0.04], [500, 0.04],
                            [2000, 0.010047545726038321]]) == pytest.approx(6.789, abs=0.001)   # GEVS 6.8


def test_limit_von_mises_superposition():
    rng = np.random.default_rng(1)
    S = [rng.normal(size=(50, 6)) * 1e6 for _ in range(3)]
    # axial alone
    assert limit_von_mises(S, axial_g=10.0) == pytest.approx(von_mises(10 * S[2]).max())
    # lateral swept: brute force on a fine grid is never above the 5-degree sweep by more than the grid error
    fine = max(von_mises(17 * (math.cos(a) * S[0] + math.sin(a) * S[1])).max()
               for a in np.radians(np.arange(0, 180, 0.25)))
    coarse = limit_von_mises(S, lateral_g=17.0, sweep_deg=5.0)
    assert coarse <= fine * (1 + 1e-12) and coarse > 0.99 * fine
    both = limit_von_mises(S, axial_g=10.0, lateral_g=17.0)
    assert both >= limit_von_mises(S, axial_g=10.0) * 0.999


def test_rib_recovery_s1_f10_19m():
    r = cf.ribbed_plate(30e-3, 1.5e-3, 1.5e-3, 10.5e-3, 68.9e9, 0.33,
                        cf.bending_equivalent_thickness(1316.0, 68.9e9, 0.33))
    assert 1e3 * r["neutral_axis_m"] == pytest.approx(2.31, abs=0.005)
    assert r["Iw_m3"] * 1e9 == pytest.approx(19.1, abs=0.05)
    assert 1e3 * r["c_m"] == pytest.approx(9.69, abs=0.005)
    assert r["factor"] == pytest.approx(2.93, abs=0.005)
    assert r["D_ribbed_Nm"] == pytest.approx(1477, abs=0.5)
    # hand: strip 30 mm, skin 1.5, rib 1.5 x 10.5 (mm)
    A1, A2 = 30 * 1.5, 1.5 * 10.5
    yb = (A1 * 0.75 + A2 * (1.5 + 5.25)) / (A1 + A2)
    assert 1e3 * r["neutral_axis_m"] == pytest.approx(yb, rel=1e-12)


def test_margins_through_t3():
    from c2o_struct.loads import element_margins, factor_set
    fs = factor_set("ecss", "test", km="early")
    em = element_margins("dm", "lateral", 2.93 * 5.42e6, 241e6, 290e6, fs)
    assert em.mos_yield == pytest.approx(241 / (1.65 * 2.93 * 5.42) - 1)                   # F10.50 route
    assert round(em.mos_yield, 1) == 8.2
