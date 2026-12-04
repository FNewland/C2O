"""S8 Ch 11: which patch sees the station, and the margin that results.

(1) Downlink margin rebuilt from ttc.yaml / ground_stations.yaml as in NUMBERS N2
    (checked: 26.0 dB HIGH at Troll at 5 deg with 3.0 dBi), with the spacecraft
    gain taken from the two-patch model instead of 3.0 dBi.
(2) Nominal nadir attitude: the station's off-nadir angle at each elevation;
    gain of the nadir patch (switch) and of the splitter (worst over azimuth).
(3) An overhead pass and a 10 deg maximum-elevation pass, spherical Earth,
    no Earth rotation: elevation, gain and HIGH margin against time.
(4) Coarse-Sun safe mode (+X to the Sun, rotating about X; aocs.yaml COARSE_SUN):
    gain statistics over the rotation for a station at angle psi from +X.
(5) Uniform tumble: probability that each rung closes at Troll, 5 deg.
"""
import json
from pathlib import Path
import numpy as np
import ch11_two_patch as tp

RE, H = 6371.0, 513.0
F = 2200e6; C = 299792458.0
EIRP_PORT = 3.0                     # ttc.yaml eirp_dbw at 2.0 W
RUNGS = {'SAFE': (1000, 7.5), 'LOW': (16000, 7.5), 'HIGH': (128000, 6.0)}
GT_TROLL = 18.5                     # planning/ground_stations.yaml


def slant(e):
    e = np.radians(e); return np.sqrt((RE + H) ** 2 - (RE * np.cos(e)) ** 2) - RE * np.sin(e)


def margin(e, g_dbi, rung='HIGH', gt=GT_TROLL):
    bps, cg = RUNGS[rung]
    d = slant(e) * 1e3
    fspl = 20 * np.log10(4 * np.pi * d * F / C)
    atm = 0.5 if e >= 30 else 0.5 * 0.5 / np.sin(np.radians(e))
    der = 1.5 if e < 10 else (0.5 if e < 30 else 0.0)
    cn0 = EIRP_PORT + g_dbi - fspl - atm - 0.3 - 2.0 + gt - der + 228.6
    return cn0 - 10 * np.log10(bps) - (9.6 - cg)


def off_nadir(e):
    return np.degrees(np.arcsin(RE * np.cos(np.radians(e)) / (RE + H)))


def dirs_on_cone_from(axis, ang_deg, n=360):
    a = np.radians(ang_deg); az = np.linspace(0, 2 * np.pi, n, endpoint=False)
    axis = np.asarray(axis, float); axis /= np.linalg.norm(axis)
    tmp = np.array([0, 0, 1.0]) if abs(axis[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(axis, tmp); u /= np.linalg.norm(u); v = np.cross(axis, u)
    return (np.cos(a) * axis[None, :] + np.sin(a) * (np.cos(az)[:, None] * u + np.sin(az)[:, None] * v))


def gains_dbi(r):
    Gz, Gn, Gsw, Gsp, _ = tp.gains(r)
    return 10 * np.log10(Gsw), 10 * np.log10(np.maximum(Gsp, 1e-15)), 10 * np.log10(Gn), 10 * np.log10(Gz)


if __name__ == '__main__':
    out = {}
    out['check_margin_5deg_3dBi'] = {k: margin(5, 3.0, k) for k in RUNGS}
    els = [5, 10, 15, 20, 22.7, 30, 45, 60, 90]
    tab = {}
    for e in els:
        eta = off_nadir(e)
        r = dirs_on_cone_from([0, 0, -1], eta)
        gsw, gsp, gn, gz = gains_dbi(r)
        tab[e] = dict(off_nadir_deg=eta, switch_min_dBi=gsw.min(), nadir_patch_dBi=gn.min(),
                      zenith_patch_max_dBi=gz.max(), splitter_min_dBi=gsp.min(), splitter_max_dBi=gsp.max(),
                      margin_budget=margin(e, 3.0), margin_switch=margin(e, gsw.min()),
                      margin_splitter=margin(e, gsp.min()))
    out['nadir_table'] = tab
    # elevation at which the nadir patch gain equals 3.0 dBi (58.6 deg off boresight)
    th3 = np.degrees(np.arccos((10 ** 0.3 / tp.G0) ** (1 / tp.Q)))
    out['cone_3dBi_deg'] = th3
    out['elev_at_cone_edge_deg'] = np.degrees(np.arccos(np.sin(np.radians(th3)) * (RE + H) / RE))
    # passes: overhead and max elevation 10 deg
    mu = 398600.4418; n = np.sqrt(mu / (RE + H) ** 3)
    def pass_profile(beta_deg):
        b = np.radians(beta_deg)
        st = RE * np.array([np.cos(b), 0, np.sin(b)])        # station, orbit plane = x-z? use x-y plane
        st = RE * np.array([np.cos(b), 0.0, 0.0]) + RE * np.array([0.0, 0.0, np.sin(b)])
        t = np.linspace(-600, 600, 1201); res = []
        for ti in t:
            nu = n * ti
            rs = (RE + H) * np.array([np.cos(nu), np.sin(nu), 0.0])
            vs = np.array([-np.sin(nu), np.cos(nu), 0.0])
            zb = rs / np.linalg.norm(rs)                    # +Z zenith
            yb = np.array([0, 0, 1.0])                      # +Y orbit normal
            xb = np.cross(yb, zb)                           # +X along velocity
            los = st - rs; rng = np.linalg.norm(los); los /= rng
            up = st / RE; el = np.degrees(np.arcsin(np.dot(-los, up) * -1)) if False else np.degrees(np.arcsin(np.dot(los * -1, -up)))
            el = np.degrees(np.arcsin(np.dot(-los, -up) * -1))
            el = np.degrees(np.arcsin(np.dot((rs - st) / rng, up)))
            rb = np.array([np.dot(los, xb), np.dot(los, yb), np.dot(los, zb)])
            res.append((ti, el, rb))
        return res
    passes = {}
    for name, beta in (('overhead', 0.0), ('max10', None)):
        if beta is None:
            # find beta giving 10 deg maximum elevation
            from scipy.optimize import brentq
            f = lambda b: max(p[1] for p in pass_profile(b)) - 10.0
            beta = brentq(f, 1.0, 20.0)
        prof = pass_profile(beta)
        vis = [p for p in prof if p[1] >= 5.0]
        rb = np.array([p[2] for p in vis]); el = np.array([p[1] for p in vis]); t = np.array([p[0] for p in vis])
        gsw, gsp, gn, gz = gains_dbi(rb)
        m_sw = np.array([margin(e, g) for e, g in zip(el, gsw)])
        m_sp = np.array([margin(e, g) for e, g in zip(el, gsp)])
        m_bu = np.array([margin(e, 3.0) for e in el])
        passes[name] = dict(beta_deg=beta, duration_s=float(t.max() - t.min()), max_el=float(el.max()),
                            zenith_patch_max_dBi=float(gz.max()), nadir_patch_min_dBi=float(gn.min()),
                            min_margin_switch=float(m_sw.min()), min_margin_splitter=float(m_sp.min()),
                            min_margin_budget=float(m_bu.min()),
                            splitter_ripple_pp_dB=float((gsp - gsw).max() - (gsp - gsw).min()))
        np.savez(Path(__file__).with_name(f'ch11_pass_{name}.npz'), t=t, el=el, gsw=gsw, gsp=gsp, msw=m_sw, msp=m_sp, mbu=m_bu)
    out['passes'] = passes
    # coarse-Sun safe mode: rotation about +X; station at psi from +X
    safe = {}
    for psi in (0, 15, 30, 45, 60, 75, 90):
        r = dirs_on_cone_from([1, 0, 0], max(psi, 1e-3), 720)
        gsw, gsp, gn, gz = gains_dbi(r)
        safe[psi] = dict(switch_min=float(gsw.min()), switch_mean_dB=float(10 * np.log10(np.mean(10 ** (gsw / 10)))),
                         splitter_min=float(gsp.min()),
                         frac_high_closes_5deg_switch=float(np.mean(margin(5, gsw) >= 0)),
                         frac_high_closes_5deg_splitter=float(np.mean(margin(5, gsp) >= 0)),
                         frac_ge_3dBi_switch=float(np.mean(gsw >= 3.0)))
    out['coarse_sun'] = safe
    # uniform tumble: thresholds from margins at 5 deg, Troll
    j = json.loads(Path(__file__).with_name('ch11_two_patch.json').read_text())
    thr = {k: 3.0 - margin(5, 3.0, k) for k in RUNGS}
    out['tumble_thresholds_dBi'] = thr
    TH, PH, r = tp.grid(361, 720)
    gsw, gsp, gn, gz = gains_dbi(r)
    w = np.sin(TH)
    out['tumble_p_close'] = {k: dict(switch=float((w * (gsw >= v - 1e-6)).sum() / w.sum()),
                                     splitter=float((w * (gsp >= v)).sum() / w.sum()))
                             for k, v in thr.items()}
    Path(__file__).with_name('ch11_pass_switching.json').write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
