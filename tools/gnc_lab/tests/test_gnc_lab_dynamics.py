"""Closed-loop simulator: rigid body, environment through adcsbud, PD hold, detumble."""
import math

import numpy as np
import pytest

import gnc_lab_testutil  # noqa: F401
from gnc_lab_testutil import I_CFG
from c2o_gnc_lab import control as C
from c2o_gnc_lab import dynamics as D
from c2o_gnc_lab import quat as Q

DEG = Q.DEG


def test_rigid_body_invariants():
    """Torque-free body with spinning wheels keeps its inertial angular momentum; a constant
    torque about a principal axis from rest gives omega = T t / I."""
    I = np.array(I_CFG)
    sc = D.Spacecraft(I, wheel_axes=D.eosat1_pyramid(30), wheel_bias=6.53e-3 * np.array([1, -1, 1, -1]))
    q, w, hw = np.array([0, 0, 0, 1.0]), np.array([0.02, -0.01, 0.03]), sc.wheel_bias.copy()

    def H_inertial(q, w, hw):
        return Q.dcm(q).T @ (I @ w + sc.wheel_axes @ hw)
    H0 = H_inertial(q, w, hw)
    for _ in range(2000):
        q, w, hw = D._rk4(q, w, hw, 0.5, sc, np.zeros(3), np.zeros(4))
    assert H_inertial(q, w, hw) == pytest.approx(H0, rel=1e-9, abs=1e-15)
    sc2 = D.Spacecraft(np.diag([0.18, 0.15, 0.06]))
    q, w = np.array([0, 0, 0, 1.0]), np.zeros(3)
    for _ in range(200):
        q, w, _ = D._rk4(q, w, np.zeros(0), 0.5, sc2, np.array([0, 1e-5, 0]), np.zeros(0))
    assert w[1] == pytest.approx(1e-5 * 100.0 / 0.15, rel=1e-6)
    assert Q.angle_between(q, Q.from_axis_angle([0, 1, 0], 0.5 * 1e-5 / 0.15 * 100.0 ** 2)) < 1e-9


def test_disturbances_match_adcsbud_profile():
    """gnc_lab's environment at the nadir attitude equals adcsbud's torques_along for the same
    circular orbit, Earth rotation angle and 'sim' model (gravity gradient, aero, magnetic)."""
    from c2o_adcsbud import env as aenv, profile as ap
    jd0 = 2461273.0
    orb = D.CircularOrbit(513e3, math.radians(97.39), raan=math.radians(120), gmst0=aenv.gmst(jd0))
    kw = dict(rho=2e-12, cd=2.2, drag_area=0.06, cp_offset=0.03, srp_area=0.34, cr=1.5,
              residual_dipole=(0.008, -0.005, 0.006))
    env = D.Environment(orb, disturbances="sim", include=("gg", "aero", "mag"), **kw)
    t = np.arange(0.0, 600.0, 60.0)
    r = np.array([orb.state(x)[0] for x in t])
    v = np.array([orb.state(x)[1] for x in t])
    track = ap.Track(t, r, v, jd0 + t / 86400.0, orb.period, "circular")
    model = ap.model_preset("sim", I_CFG, kw["residual_dipole"], kw["rho"], kw["cd"], kw["drag_area"],
                            kw["cp_offset"], kw["srp_area"], kw["cr"])
    hist = ap.torques_along(track, model)
    ref = hist.torques["gg"] + hist.torques["aero"] + hist.torques["mag"]
    for i, x in enumerate(t):
        Cb = Q.dcm(Q.nadir_attitude(r[i], v[i]))
        assert env.torque(x, Cb, np.array(I_CFG)) == pytest.approx(ref[i], rel=1e-6, abs=1e-13)


def test_closed_loop_offset_matches_design():
    """PD hold (truth attitude, inertial reference, no feed-forward needed) under a constant
    body torque settles at the loop-design offset T / Kp."""
    T = 6.48e-7
    orb = D.CircularOrbit(513e3, math.radians(97.39))
    env = D.Environment(orb, constant_torque=(0.0, T, 0.0))
    sc = D.Spacecraft(np.diag([0.18, 0.15, 0.06]), wheel_axes=D.eosat1_pyramid(30))
    ms = D.ModeSettings(mode="point", omega_n=0.04, zeta=0.7, reference="inertial")
    r = D.simulate(sc, env, ms, q0=[0, 0, 0, 1.0], duration=600, h=0.5, ctrl_dt=0.5, seed=1)
    offset = C.loop_axis("Y", 0.15, 0.04, 0.7, disturbance=T).disturbance_offset_rad
    assert r.pointing_error[-1, 1] == pytest.approx(offset, rel=0.02)
    # the integral term (simulator form: Ki = Kp wn / 8, clamped so that |Ki integ| <= Kp x 0.05 deg)
    # removes at most a 0.05 deg offset; this torque needs 0.077 deg, so 0.027 deg remain
    ms_i = D.ModeSettings(mode="point", omega_n=0.04, zeta=0.7, reference="inertial", integral=True)
    ri = D.simulate(sc, env, ms_i, q0=[0, 0, 0, 1.0], duration=1500, h=0.5, ctrl_dt=0.5, seed=1)
    assert ri.pointing_error[-1, 1] == pytest.approx(offset - 0.05 * DEG, rel=0.03)


def test_detumble_reproduces_s4_rigid_body_run():
    """books/S4 H6: ideal B-dot from 14 deg/s split over the axes exits in 4086 s, rods 0.44 A m2."""
    orb = D.CircularOrbit(513e3, math.radians(97.39))
    ms = D.ModeSettings(mode="detumble", bdot_gain=5e5)
    r = D.simulate(D.Spacecraft(I_CFG), D.Environment(orb), ms, D.Sensors(mag_period=0.5), q0=[0, 0, 0, 1.0],
                   omega0=14 * DEG * np.ones(3) / math.sqrt(3), duration=6 * 3600, h=0.5, ctrl_dt=0.5,
                   record_every=20)
    assert r.exit_time == pytest.approx(4086, abs=1)
    assert float(np.linalg.norm(r.dipole, axis=1).mean()) == pytest.approx(0.44, abs=0.01)
    cf = C.bdot_closed_form(I_CFG, 5e5, 1.6, 30e-6, 14 * DEG, 0.5 * DEG)
    assert cf["t_total_s"] < r.exit_time          # the closed form is an optimistic bound
