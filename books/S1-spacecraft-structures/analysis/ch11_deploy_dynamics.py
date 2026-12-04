#!/usr/bin/env python3
"""S1 Ch. 11 -- WE 11.3: deployment dynamics of one EOSAT-1 wing (two panels, Z-fold).

Planar two-link model with the spacecraft body held fixed [ASSUMPTION: body inertia not
coupled; see text]. Panels are uniform plates rotating about hinge lines along their 342 mm
edge: mass 0.535 kg, length 0.209 m (NUMBERS H4). Generalised coordinates: q1 = inner-panel
angle (0 stowed -> 90 deg deployed), psi = outer fold angle (180 deg stowed -> 0 deployed).
Spring torques from ch11_spring_sizing (two springs per line); Coulomb friction FR and
harness HA (smoothed with tanh) resist motion. Each joint latches at end of travel.
Independent check: energy balance (spring work - friction work = kinetic energy at latch)
and the single-panel closed form for the no-friction inner joint.
Writes analysis/out/ch11_deploy_dynamics.json.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp

from ch09_psd import save
import ch11_spring_sizing as sp

DEG = math.pi / 180
m, L = sp.M_PANEL, sp.L_PANEL
I1h = m * L**2 / 3          # inner panel about its hinge
I2c = m * L**2 / 12         # outer panel about its centre
a, b = L, L / 2
K_LATCH = 5.0               # latched hinge-line stiffness assumed in Chapter 8 (WE 8.4), N m/rad
K_LATCH_SENS = 50.0         # [ASSUMPTION] stiffer end stop for the sensitivity


def spring_T(line, angle_travelled):
    p = sp.SPRINGS[line]
    k1 = sp.E_W * p["d"]**4 / (64 * p["D"] * p["N"])
    return 2 * k1 * (p["pre_deg"] * DEG + sp.TRAVEL[line] * DEG - angle_travelled)


def M11_of(psi):
    return I1h + m * a**2 + I2c + m * b**2 + 2 * m * a * b * math.cos(psi)


def M12_of(psi):
    return I2c + m * b**2 + m * a * b * math.cos(psi)


def kinetic(y):
    q1, psi, w1, w2 = y
    M22 = I2c + m * b**2
    return 0.5 * (M11_of(psi) * w1**2 + 2 * M12_of(psi) * w1 * w2 + M22 * w2**2)


def simulate(friction=True, t_end=5.0):
    fr1 = (sp.FR + sp.HA_INNER) if friction else 0.0
    fr2 = (sp.FR + sp.HA_OUTER) if friction else 0.0
    eps = 0.05

    def rhs(t, y, lock1, lock2):
        q1, psi, w1, w2 = y
        T1 = 0.0 if lock1 else spring_T("inner", q1) - fr1 * math.tanh(w1 / eps)
        T2 = 0.0 if lock2 else -spring_T("outer", math.pi - psi) - fr2 * math.tanh(w2 / eps)
        c, s = math.cos(psi), math.sin(psi)
        M11 = I1h + m * a**2 + I2c + m * b**2 + 2 * m * a * b * c
        M12 = I2c + m * b**2 + m * a * b * c
        M22 = I2c + m * b**2
        h = m * a * b * s
        f1 = T1 + h * (2 * w1 * w2 + w2**2)
        f2 = T2 - h * w1**2
        if lock1 and lock2:
            return [0, 0, 0, 0]
        if lock1:
            return [0.0, w2, 0.0, f2 / M22]
        if lock2:
            return [w1, 0.0, f1 / M11, 0.0]
        det = M11 * M22 - M12**2
        return [w1, w2, (M22 * f1 - M12 * f2) / det, (M11 * f2 - M12 * f1) / det]

    y = [0.0, math.pi, 0.0, 0.0]
    t0, lock1, lock2 = 0.0, False, False
    T, Y = [0.0], [y]
    E0 = None
    latch = {}
    while not (lock1 and lock2) and t0 < t_end:
        ev1 = lambda t, y, *a_: y[0] - math.pi / 2
        ev1.terminal, ev1.direction = True, 1
        ev2 = lambda t, y, *a_: y[1]
        ev2.terminal, ev2.direction = True, -1
        evs = ([] if lock1 else [ev1]) + ([] if lock2 else [ev2])
        sol = solve_ivp(rhs, (t0, t_end), y, args=(lock1, lock2), events=evs, max_step=1e-3, rtol=1e-9, atol=1e-11)
        T += sol.t[1:].tolist()
        Y += sol.y.T[1:].tolist()
        y = sol.y[:, -1].tolist()
        t0 = sol.t[-1]
        hit = [k for k, e in enumerate(sol.t_events) if len(e)]
        if not hit:
            break
        names = (["inner"] if not lock1 else []) + (["outer"] if not lock2 else [])
        for k in hit:
            nm = names[k]
            ke0 = kinetic(y)
            if nm == "inner":
                # hinge 1 stops against the body; panel 2 keeps its angular momentum about hinge 2
                c = math.cos(y[1])
                M12 = I2c + m * b**2 + m * a * b * c
                M22 = I2c + m * b**2
                w2n = 0.0 if lock2 else (M12 * y[2] + M22 * y[3]) / M22
                latch["inner"] = {"t_s": t0, "omega_rad_s": y[2], "omega_rel_rad_s": y[2]}
                lock1 = True
                y[0], y[2], y[3] = math.pi / 2, 0.0, w2n
            else:
                # outer fold locks; if hinge 1 is free, angular momentum about hinge 1 is conserved
                M11s = I1h + m * a**2 + I2c + m * b**2 + 2 * m * a * b
                M12s = I2c + m * b**2 + m * a * b
                w1n = 0.0 if lock1 else (M11_of(y[1]) * y[2] + M12_of(y[1]) * y[3]) / M11s
                latch["outer"] = {"t_s": t0, "omega_rad_s": y[3], "omega_rel_rad_s": y[3]}
                lock2 = True
                y[1], y[2], y[3] = 0.0, w1n, 0.0
            latch[nm]["dE_J"] = ke0 - kinetic(y)
    Y = np.array(Y)
    return np.array(T), Y, latch


def energy_check():
    """No-friction inner panel alone (outer held folded is not physical; instead check the
    single rigid panel with inner spring): omega_end^2 = 2 W_spring / I."""
    p = sp.SPRINGS["inner"]
    k1 = sp.E_W * p["d"]**4 / (64 * p["D"] * p["N"])
    th0, th1 = (p["pre_deg"] + 90) * DEG, p["pre_deg"] * DEG
    W = 2 * k1 * (th0**2 - th1**2) / 2
    I = 2 * m * L**2 / 3 + 0.0     # both panels folded together approx. as one 2m plate about hinge
    w = math.sqrt(2 * W / I)
    # numerical: same single-DOF system
    def f(t, y):
        return [y[1], 2 * k1 * (th0 - y[0]) / I]
    ev = lambda t, y: y[0] - math.pi / 2
    ev.terminal = True
    s = solve_ivp(f, (0, 5), [0, 0], events=ev, max_step=1e-4, rtol=1e-10)
    # closed form time for linear spring: theta(t) = th0_rel(1 - cos wn t) with offset
    wn = math.sqrt(2 * k1 / I)
    A = th0                          # spring torque = 2k(th0 - theta)
    t_cf = math.acos(1 - (math.pi / 2) / A) / wn
    return {"W_spring_J": W, "omega_end_cf": w, "omega_end_num": float(s.y[1, -1]),
            "t_end_cf": t_cf, "t_end_num": float(s.t[-1])}


def main():
    res = {}
    for case in (True, False):
        T, Y, latch = simulate(case)
        key = "friction" if case else "no_friction"
        # end-of-travel impact
        for nm, d in latch.items():
            # energy absorbed elastically by the latch/end stop: T_peak = sqrt(2 dE k), theta = sqrt(2 dE / k)
            d["T_peak_latch_Nm"] = math.sqrt(2 * d["dE_J"] * K_LATCH)
            d["theta_overtravel_deg"] = math.sqrt(2 * d["dE_J"] / K_LATCH) / DEG
            d["T_peak_latch_stiff_Nm"] = math.sqrt(2 * d["dE_J"] * K_LATCH_SENS)
            d["theta_overtravel_stiff_deg"] = math.sqrt(2 * d["dE_J"] / K_LATCH_SENS) / DEG
        res[key] = {"latch": latch, "t_deployed_s": max(d["t_s"] for d in latch.values()),
                    "t": T[::10].tolist(), "q1_deg": (Y[::10, 0] / DEG).tolist(),
                    "psi_deg": (Y[::10, 1] / DEG).tolist()}
    res["energy_check"] = energy_check()
    res["K_latch"] = K_LATCH
    res["K_latch_sens"] = K_LATCH_SENS
    # total spring energy released over the travel (both lines) and its fate
    import ch11_spring_sizing as sp_
    W = 0.0
    for line in ("inner", "outer"):
        p = sp_.SPRINGS[line]
        k1 = sp_.E_W * p["d"]**4 / (64 * p["D"] * p["N"])
        a0, a1 = (p["pre_deg"] + sp_.TRAVEL[line]) * DEG, p["pre_deg"] * DEG
        W += 2 * k1 * (a0**2 - a1**2) / 2
    res["spring_work_J"] = W
    lat = res["friction"]["latch"]
    res["energy_absorbed_latches_J"] = lat["inner"]["dE_J"] + lat["outer"]["dE_J"]
    res["friction_work_J"] = (sp_.FR + sp_.HA_INNER) * math.pi / 2 + (sp_.FR + sp_.HA_OUTER) * math.pi
    res["energy_balance_residual_J"] = res["spring_work_J"] - res["friction_work_J"] - res["energy_absorbed_latches_J"]
    save("ch11_deploy_dynamics", res)
    return res


if __name__ == "__main__":
    r = main()
    for k in ("friction", "no_friction"):
        print(k, r[k]["t_deployed_s"], r[k]["latch"])
    print(r["energy_check"])
