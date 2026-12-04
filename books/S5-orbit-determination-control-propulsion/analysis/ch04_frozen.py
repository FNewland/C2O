#!/usr/bin/env python3
"""S5 Ch 4 numbers: frozen eccentricity and EOSAT-1's eccentricity vector.

Analytic: mean-element J2/J3 theory gives a frozen point at omega = 90 deg with
e_f = -(J3 / (2 J2)) (R/a) sin i, around which the mean eccentricity vector
circulates at the J2 apsidal rate. Numerical checks: (1) Cowell J2-J4
integration for 210 days from the SGP4 state at t0, orbit-averaged osculating
eccentricity vector; (2) SGP4 itself over the same span (SGP4 carries the J3
long-period terms). Also the altitude excursion a*e and the delta-v to move the
eccentricity vector by a given amount (two tangential burns, dv = v de / 2).
Run: python3 -I ch04_frozen.py   (writes ch04_frozen.json and ch04_frozen_series.npz)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
import ch03_forces as Fz  # noqa: E402


def evec_node_frame(R, V):
    """Eccentricity vector components (e cos w, e sin w) for arrays of states (N,3)."""
    rn = np.linalg.norm(R, axis=1)[:, None]
    vn2 = (V * V).sum(1)[:, None]
    ev = ((vn2 - A.MU / rn) * R - (R * V).sum(1)[:, None] * V) / A.MU
    h = np.cross(R, V)
    nvec = np.cross(np.array([0, 0, 1.0])[None, :].repeat(len(R), 0), h)
    nhat = nvec / np.linalg.norm(nvec, axis=1)[:, None]
    hhat = h / np.linalg.norm(h, axis=1)[:, None]
    mhat = np.cross(hhat, nhat)
    return np.c_[(ev * nhat).sum(1), (ev * mhat).sum(1)]


def main():
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg); tf = A.tle_fields(cfg)
    i = math.radians(tf["inc_deg"])
    a_k = A.a_kepler(tf["n_rev_day"]); a_b = sat.a * sat.radiusearthkm
    out = {}
    for tag, a in (("kepler", a_k), ("brouwer", a_b)):
        out[f"e_frozen_{tag}"] = -(A.J3 / (2 * A.J2)) * (A.RE / a) * math.sin(i)
    out["tle_e"] = tf["ecc"]; out["tle_argp_deg"] = tf["argp_deg"]
    T = 86400 / tf["n_rev_day"]
    days = 210
    te = np.arange(0, days * 86400, 120.0)
    r, v = A.teme_state(sat, t0)
    sol = Fz.propagate(Fz.Model(t0=t0, j2=True, j3=True, j4=True), np.concatenate([r, v]),
                       te[-1], t_eval=te, rtol=1e-10, atol=1e-9)
    E = evec_node_frame(sol.y[:3].T, sol.y[3:].T)
    tm, em = Fz.orbit_mean(E, sol.t, T)
    # SGP4 over the same span
    Rs, Vs = [], []
    for s in te:
        rr, vv = A.teme_state(sat, t0 + timedelta(seconds=float(s)))
        Rs.append(rr); Vs.append(vv)
    Es = evec_node_frame(np.array(Rs), np.array(Vs))
    tms, ems = Fz.orbit_mean(Es, te, T)
    # circle fit (centre, radius) by linear least squares
    def circle(p):
        Am = np.c_[2 * p[:, 0], 2 * p[:, 1], np.ones(len(p))]
        b = (p**2).sum(1)
        cx, cy, c = np.linalg.lstsq(Am, b, rcond=None)[0]
        return cx, cy, math.sqrt(c + cx**2 + cy**2)
    for tag, p in (("cowell", em), ("sgp4", ems)):
        cx, cy, rad = circle(p)
        out[f"{tag}_centre_ex"] = cx; out[f"{tag}_centre_ey"] = cy; out[f"{tag}_radius"] = rad
        ang = np.unwrap(np.arctan2(p[:, 1] - cy, p[:, 0] - cx))
        rate = np.polyfit(tm if tag == "cowell" else tms, ang, 1)[0]
        out[f"{tag}_circulation_period_day"] = abs(2 * math.pi / rate) / 86400
        out[f"{tag}_e_min"] = float(np.linalg.norm(p, axis=1).min())
        out[f"{tag}_e_max"] = float(np.linalg.norm(p, axis=1).max())
    v_ms = math.sqrt(A.MU / a_k) * 1e3
    out["alt_excursion_frozen_km"] = a_k * out["e_frozen_kepler"]
    out["dv_to_remove_tle_e_m_s"] = v_ms * tf["ecc"] / 2
    out["dv_per_1e-4_m_s"] = v_ms * 1e-4 / 2
    out["v_m_s"] = v_ms
    np.savez(HERE / "ch04_frozen_series.npz", tm=tm, em=em, tms=tms, ems=ems)
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch04_frozen.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
