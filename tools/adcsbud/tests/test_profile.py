"""Torques along the orbit and wheel momentum (books/S4 WE4.3), with closed-form limiting cases."""
import math
from datetime import datetime, timezone

import numpy as np
import pytest

from adcsbud_helpers import I_CFG, R_513
from c2o_adcsbud import env, profile as PR

DIP = [0.008, -0.005, 0.006]
N513 = env.orbit_rate(R_513)


@pytest.fixture(scope="module")
def track(cfg):
    o = cfg.orbit
    return PR.track_tle(o.tle1, o.tle2, 3 * 86400 / 15.24, 10.0)


@pytest.mark.parametrize("preset,expected", [
    ("sim", {"gg": (0.0626, 0.1878), "srp": (0.3600, 1.0787), "mag": (0.3471, 1.0385), "total": (0.5827, 1.7529)}),
    ("worst", {"gg": (0.0626, 0.1878), "aero": (1.3012, 3.9014), "srp": (0.0945, 0.2828),
               "mag": (0.2332, 0.7122), "total": (1.3899, 3.8860)}),
])
def test_books_s4_we43(track, preset, expected):
    m = PR.model_preset(preset, I_CFG, DIP, 2e-12, 2.2, 0.06, 0.03, 0.34, 1.5, 0.05, year=2026.634)
    s = PR.momentum_summary(PR.torques_along(track, m, N513))
    for k, (h1, h3) in expected.items():
        assert s.per_source[k]["h_1orbit_Nms"] * 1e3 == pytest.approx(h1, abs=2e-4), k
        assert s.per_source[k]["h_end_Nms"] * 1e3 == pytest.approx(h3, abs=2e-4), k


def test_pitch_torque_accumulates_linearly():
    """Constant body torque about the orbit normal: h = T t exactly (no exchange about Y)."""
    t = np.arange(0.0, 3 * 5669.3 + 1e-9, 10.0)
    h = PR.wheel_momentum(t, np.tile([0, 1e-7, 0], (len(t), 1)), [0, N513, 0])
    assert np.linalg.norm(h[-1]) == pytest.approx(1e-7 * t[-1], rel=1e-12)


def test_roll_torque_is_bounded_by_2T_over_n():
    """Constant body torque about roll: momentum exchanges with yaw, |h| <= 2 T / n."""
    t = np.arange(0.0, 3 * 2 * math.pi / N513, 10.0)
    h = PR.wheel_momentum(t, np.tile([1e-7, 0, 0], (len(t), 1)), [0, N513, 0])
    assert np.linalg.norm(h, axis=1).max() == pytest.approx(2e-7 / N513, rel=2e-3)


def test_worst_aero_pitch_equals_T_times_t(track):
    m = PR.model_preset("worst", I_CFG, DIP, 2e-12, 2.2, 0.06, 0.03, 0.34, 1.5, 0.05, year=2026.634)
    hist = PR.torques_along(track, m, N513)
    h = PR.wheel_momentum(track.t, hist.torques["aero"], hist.omega_body)
    T = 0.5 * 2e-12 * env.orbital_speed(R_513) ** 2 * 2.2 * 0.06 * 0.03
    assert h[-1, 1] == pytest.approx(T * track.t[-1], rel=3e-3)    # |h_y| as books/S4 (0.14 %); sign: tau_y < 0


def test_circular_track_and_eclipse_fraction():
    from c2o_core import orbit as core
    start = datetime(2026, 3, 20, 12, tzinfo=timezone.utc)
    raan = core.raan_from_ltan(12.0, start)                    # noon-midnight orbit, beta ~ 0
    tr = PR.track_circular(513e3, math.radians(97.39), raan, start, 5700.0, 1.0)
    assert tr.period == pytest.approx(2 * math.pi / N513)
    assert np.allclose(np.linalg.norm(tr.r, axis=1), R_513)
    m = PR.model_preset("sim", I_CFG, DIP, 2e-12, 2.2, 0.06, 0.03, 0.34, 1.5)
    hist = PR.torques_along(tr, m)
    beta = core.beta_angle(raan, math.radians(97.39), start)
    f = core.eclipse_fraction(513e3, beta)
    assert hist.eclipse[: int(tr.period)].mean() == pytest.approx(f, abs=0.01)


def test_nominal_frame_rate_direction():
    """EOSAT-1 body: +Y = orbit normal, so the nominal frame turns at +n about body Y."""
    tr = PR.track_circular(513e3, 1.7, 0.3, datetime(2026, 1, 1, tzinfo=timezone.utc), 100.0, 10.0)
    m = PR.model_preset("sim", I_CFG, DIP, 0.0, 2.2, 0.06, 0.03, 0.34, 1.5)
    hist = PR.torques_along(tr, m)
    assert np.allclose(hist.omega_body, [0, 2 * math.pi / tr.period, 0])
