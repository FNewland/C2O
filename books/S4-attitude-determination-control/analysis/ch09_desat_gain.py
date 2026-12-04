#!/usr/bin/env python3
"""Chapter 9: cross-product momentum dumping, m = k (h x B)/|B|^2.

1. Planar closed form: field direction rotating at constant w_B in a plane
   containing h.  Decay rate of |h| = k/2 for k <= 2 w_B (free running) and
   (k/2)(1 - sqrt(1 - (2 w_B/k)^2)) for k > 2 w_B (locked; -> w_B^2/k).
   Optimum k = 2 w_B, decay rate w_B.
2. Independent numerical model: body held inertially at the nadir attitude
   of the start epoch (as DESAT holds its entry attitude), tilted dipole of
   smo_common.attitude, circular 97.39 deg orbit at 513 km, rods clipped
   uniformly to 1.6 A m2, h0 = 20 mN m s along body X, Y and Z, four start
   phases. Time to 5 and to 1 mN m s against k; bang-bang variant.
3. Field sweep rate statistics |d b_hat/dt| along the orbit (inertial).
Writes out/ch09_desat.json.
"""
import json, math
import numpy as np
import ch09_bdot as c

N, P = c.N, c.P
MMAX = c.MMAX
K_CFG = float(c.aocs["magnetorquers"]["desaturation"]["gain_per_s"])
H0 = 0.020


def planar_rate(k, wB):
    if k <= 2 * wB:
        return k / 2
    return (k / 2) * (1 - math.sqrt(1 - (2 * wB / k) ** 2))


def nadir_axes(t):
    ph = N * t
    r = np.array([math.cos(ph), math.sin(ph)*math.cos(c.INC), math.sin(ph)*math.sin(c.INC)])
    v = np.array([-math.sin(ph), math.cos(ph)*math.cos(c.INC), math.cos(ph)*math.sin(c.INC)])
    z = r                                  # +Z zenith
    y = np.cross(r, v); y /= np.linalg.norm(y)   # +Y orbit normal
    x = np.cross(y, z)
    return np.vstack([x, y, z])            # rows: body axes in ECI (C_bi)


def dump(k, axis, t0, bang=False, dt=1.0, tmax=3*P):
    C = nadir_axes(t0)
    h = H0 * C[axis]                       # inertial momentum vector (ECI)
    t, t5, t1, mrods = t0, None, None, []
    while t - t0 < tmax:
        B = c.B_eci(t)
        B2 = B @ B
        hb = C @ h
        Bb = C @ B
        m = k * np.cross(hb, Bb) / B2
        mx = np.abs(m).max()
        if mx > MMAX or (bang and mx > 1e-12):
            m *= MMAX / mx
        mrods.append(np.abs(m).max())
        tau_b = np.cross(m, Bb)
        h = h + (C.T @ tau_b) * dt
        t += dt
        hn = np.linalg.norm(h)
        if t5 is None and hn <= 0.005:
            t5 = t - t0
        if hn <= 0.001:
            t1 = t - t0
            break
    return t5, t1, float(np.mean(mrods))


def main():
    res = {}
    # field sweep rate
    ts = np.linspace(0, P, 5670)
    bh = np.array([c.B_eci(t) / np.linalg.norm(c.B_eci(t)) for t in ts])
    rate = np.linalg.norm(np.diff(bh, axis=0), axis=1) / np.diff(ts)
    wB = float(np.mean(rate))
    print(f"inertial field-direction sweep rate: mean {wB:.3e} rad/s "
          f"({wB/N:.2f} n), min {rate.min():.2e}, max {rate.max():.2e}; 2n = {2*N:.3e}")
    res["wB_mean"], res["wB_min"], res["wB_max"] = wB, float(rate.min()), float(rate.max())
    for lab, w in (("2n", 2 * N), ("measured", wB)):
        kopt = 2 * w
        r_cfg = planar_rate(K_CFG, w)
        print(f"planar [{lab}]: k_opt = {kopt:.2e} 1/s (e-fold {1/w:.0f} s); "
              f"config k = {K_CFG}: rate {r_cfg:.2e} 1/s, 20->5 {math.log(4)/r_cfg:.0f} s, "
              f"20->1 {math.log(20)/r_cfg:.0f} s; k/2n = {K_CFG/(2*N):.2f}")
        res[f"planar_{lab}"] = dict(kopt=kopt, rate_cfg=r_cfg, t5=math.log(4)/r_cfg,
                                    t1=math.log(20)/r_cfg)
    # minimum time with saturated rods at 30 uT
    print(f"instantaneous-torque bound 20 mN m s at 30 uT: {H0/(MMAX*30e-6):.0f} s")
    # numerical sweep
    gains = [2.5e-4, 5e-4, 1e-3, 2e-3, 3e-3, 4.4e-3, 7e-3, 1e-2, 3e-2, 1e-1, 1.0]
    sweep = {}
    starts = [0.0, P/4, P/2, 3*P/4]
    for k in gains:
        t5s, t1s, ms = [], [], []
        for ax in (0, 1, 2):
            for t0 in starts:
                t5, t1, mm = dump(k, ax, t0)
                t5s.append(t5); t1s.append(t1); ms.append(mm)
        f5 = [x for x in t5s if x is not None]; f1 = [x for x in t1s if x is not None]
        sweep[str(k)] = dict(t5_mean=float(np.mean(f5)) if f5 else None,
                             t5_max=max(f5) if f5 else None,
                             t1_mean=float(np.mean(f1)) if len(f1) == len(t1s) else None,
                             n1=len(f1), n5=len(f5), m_mean=float(np.mean(ms)),
                             planar=math.log(4) / planar_rate(k, 2 * N))
        print(f"k {k:.1e} (k/2n {k/(2*N):6.2f}): 20->5 mean {sweep[str(k)]['t5_mean']} s, "
              f"({len(f5)}/12 reached 5), 20->1 mean {sweep[str(k)]['t1_mean']} ({len(f1)}/12 reached), "
              f"mean max-rod {np.mean(ms):.2f} A m2; planar 20->5 {sweep[str(k)]['planar']:.0f} s")
    res["sweep"] = sweep
    # bang-bang at the configured gain and at k = 1
    for k in (K_CFG, 1.0):
        t5s, t1s = [], []
        for ax in (0, 1, 2):
            for t0 in starts:
                t5, t1, _ = dump(k, ax, t0, bang=True)
                t5s.append(t5); t1s.append(t1)
        n5 = sum(x is not None for x in t5s)
        print(f"bang-bang k {k}: reached 5 mN m s in {n5}/12 cases within 3 orbits; "
              f"t5 values {[None if x is None else int(x) for x in t5s]}")
        res[f"bang_{k}"] = dict(t5=t5s, t1=t1s)
    json.dump(res, open(c.HERE / "out" / "ch09_desat.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
