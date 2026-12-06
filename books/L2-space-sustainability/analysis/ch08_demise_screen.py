#!/usr/bin/env python3
"""L2 Chapter 8 -- re-entry demise screening and casualty risk for EOSAT-1.

Screening model (object-oriented, in the spirit of DAS/DRAMA-SARA, much simpler):
  * Parent: uncontrolled decay from 120 km, speed = local circular speed, flight-path angle
    from the circular decay rate dh/dt = -rho sqrt(mu a)/B with the tumbling B = 25.5 kg/m2
    (NUMBERS.md S1b). Break-up at 78 km (ESSB-HB-U-003 Phase-0 assumption).
  * Fragments: planar point-mass entry over a spherical, non-rotating Earth, CIRA-72
    exponential atmosphere (00_baseline_check.py table), tumbling C_D = 1.0 on the mean
    projected area S/4 (Cauchy, convex bodies).
  * Heating: stagnation-point convective flux q_s = k sqrt(rho/R_n) v^3 (Sutton-Graves form,
    k = 1.7415e-4 kg^0.5 m^-1 for air [E]) with a hot-wall factor; total heat rate =
    q_s x S/4 [ASSUMPTION: surface-averaged flux of a tumbling body = q_s over the projected
    area, +/-40 % sensitivity]; re-radiation eps sigma T^4 over S. Lumped temperature; after
    the melt temperature the heat goes into fusion; demise when the fused fraction reaches 1.
  * Survivors: impact energy at sea-level terminal speed; counted if >= 15 J (ESSB-ST-U-004).
  * Casualty area A_c = sum (0.6 + sqrt(A_i))^2; casualty expectation E_c = A_c x population
    density [ASSUMPTION: world mean, 8.2e9 people / 5.10e8 km2], with the ground-track
    latitude dwell for i = 97.39 deg shown separately.
Material properties are rounded handbook values [E]; they are listed in NUMBERS_ch08.md.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch05to08_common import base, dump, show, HERE, load  # noqa: E402

MU, RE = base.MU, base.RE
SIG = 5.670374e-8
K_SG = 1.7415e-4
CP_AIR = 1004.0
T0 = 300.0
G_SL = 9.80665
RHO_SL = 1.225
H_BREAK = 78e3
B_PARENT = 25.5

MAT = {  # rho kg/m3, cp J/kgK, T_melt K, h_fus J/kg, emissivity  [E] rounded handbook values
    "Al alloy":        (2700.0, 960.0, 855.0, 390e3, 0.30),
    "stainless steel": (7900.0, 500.0, 1700.0, 270e3, 0.35),
    "Ti-6Al-4V":       (4430.0, 560.0, 1900.0, 390e3, 0.30),
    "optical glass":   (2500.0, 840.0, 1500.0, 0.0, 0.85),
    "soft iron":       (7870.0, 450.0, 1810.0, 250e3, 0.35),
}


def comp(name, mat, m, S, Rn, n=1, cp=None, hf=None, Tm=None):
    rho, cp0, Tm0, hf0, eps = MAT[mat]
    return {"name": name, "mat": mat, "m": m, "S": S, "Rn": Rn, "n": n,
            "cp": cp if cp else cp0, "hf": hf0 if hf is None else hf, "Tm": Tm if Tm else Tm0,
            "eps": eps}


def parent_state_at_breakup():
    h0 = 120e3
    r0 = RE + h0
    v0 = math.sqrt(MU / r0)
    hdot = -float(base.rho(h0)) * math.sqrt(MU * r0) / B_PARENT
    g0 = math.asin(hdot / v0)

    def f(t, y):
        v, g, h = y
        r = RE + h
        rho = float(base.rho(h))
        grav = MU / r ** 2
        return [-rho * v * v / (2 * B_PARENT) - grav * math.sin(g),
                (v / r - grav / v) * math.cos(g), v * math.sin(g)]

    def hit(t, y):
        return y[2] - H_BREAK
    hit.terminal, hit.direction = True, -1
    s = solve_ivp(f, (0, 5e4), [v0, g0, h0], events=hit, rtol=1e-8, max_step=5.0)
    v, g, h = s.y_events[0][0]
    return {"v0_m_s": v0, "gamma0_deg": math.degrees(g0), "v_break_m_s": v,
            "gamma_break_deg": math.degrees(g), "t_120_to_78_s": s.t_events[0][0]}


def entry(c, state, heat_factor=1.0):
    A = c["S"] / 4.0
    beta = c["m"] / (1.0 * A)
    m, cp, Tm, hf, eps, S, Rn = c["m"], c["cp"], c["Tm"], c["hf"], c["eps"], c["S"], c["Rn"]
    Q_melt = m * cp * (Tm - T0)
    Q_dem = Q_melt + m * hf

    def f(t, y):
        v, g, h, Q = y
        r = RE + h
        hh = max(h, 0.0)
        rho = float(base.rho(hh))
        grav = MU / r ** 2
        T = T0 + min(Q, Q_melt) / (m * cp)
        h0tot = 0.5 * v * v + CP_AIR * 250.0
        hw = max(0.0, 1.0 - CP_AIR * T / h0tot)
        qs = K_SG * math.sqrt(rho / Rn) * v ** 3 * hw
        qin = heat_factor * qs * A
        qout = eps * SIG * (T ** 4 - 250.0 ** 4) * S
        return [-rho * v * v / (2 * beta) - grav * math.sin(g),
                (v / r - grav / v) * math.cos(g), v * math.sin(g), max(qin - qout, -1e9)]

    def ground(t, y):
        return y[2]
    ground.terminal, ground.direction = True, -1

    def demised(t, y):
        return y[3] - Q_dem
    demised.terminal, demised.direction = True, 1
    y0 = [state["v_break_m_s"], math.radians(state["gamma_break_deg"]), H_BREAK, 0.0]
    s = solve_ivp(f, (0, 4e3), y0, events=[ground, demised], rtol=1e-7, max_step=0.5)
    Qmax = float(np.max(s.y[3]))
    out = {"beta_kg_m2": round(beta, 2), "Q_demise_kJ": round(Q_dem / 1e3, 2),
           "Q_absorbed_peak_kJ": round(Qmax / 1e3, 2), "demise_ratio": round(Qmax / Q_dem, 2)}
    if s.t_events[1].size:
        out.update({"demised": True, "demise_alt_km": round(s.y_events[1][0][2] / 1e3, 1),
                    "melt_reached": True})
    else:
        vt = math.sqrt(2 * m * G_SL / (RHO_SL * 1.0 * A))
        ke = 0.5 * m * vt * vt
        out.update({"demised": False, "melt_reached": Qmax >= Q_melt,
                    "impact_speed_m_s": round(vt, 1), "impact_KE_J": round(ke, 1),
                    "counts_15J": ke >= 15.0, "A_proj_m2": round(A, 5),
                    "casualty_area_m2": round(c["n"] * (0.6 + math.sqrt(A)) ** 2, 4)
                    if ke >= 15.0 else 0.0})
    return out


def sphere_shell(name, mat, m, r):
    return comp(name, mat, m, 4 * math.pi * r * r, r)


def disc(name, mat, m, r, n=1):
    rho = MAT[mat][0]
    t = m / (rho * math.pi * r * r)
    return comp(name, mat, m, 2 * math.pi * r * r + 2 * math.pi * r * t, r, n), t


def cylinder(name, mat, m, r, L, n=1, **kw):
    return comp(name, mat, m, 2 * math.pi * r * r + 2 * math.pi * r * L, r, n, **kw)


def components():
    prop, aocs = load("subsystems/prop.yaml"), load("subsystems/aocs.yaml")
    # The iodine baseline has no propellant tank. The former 560 cm3 Al tank (held constant,
    # _prop_baselines.FORMER_MONOPROP) is kept only for Worked example 8.3 (Al vs Ti tank).
    from _prop_baselines import FORMER_MONOPROP as FM
    V = FM["tank_volume_cm3"] * 1e-6
    r_tank = (3 * V / (4 * math.pi)) ** (1 / 3)
    I = aocs["reaction_wheels"]["rotor_inertia_kgm2"]
    m_fw = 0.10                                    # X-5
    r_fw = math.sqrt(2 * I / m_fw)
    fw, t_fw = disc("Reaction-wheel flywheel (steel, X-5)", "stainless steel", m_fw, r_fw,
                    n=aocs["num_wheels"])
    lens, t_lens = disc("Optical element (glass, X-4: 3 x 0.10 kg)", "optical glass", 0.10,
                        0.025, n=3)
    r_mtq, m_mtq = 0.004, 0.03
    L_mtq = m_mtq / (MAT["soft iron"][0] * math.pi * r_mtq ** 2)
    cl = [
        fw, lens,
        cylinder("Magnetorquer core (3, assumed 0.03 kg)", "soft iron", m_mtq, r_mtq, L_mtq, n=3),
        cylinder("18650 cell (8, assumed 0.045 kg, steel can)", "stainless steel", 0.045,
                 0.0092, 0.065, n=8, cp=1000.0, hf=0.008 * 270e3 / 0.045),
        comp("Structure rail (Al, 0.20 kg)", "Al alloy", 0.20, 2 * (0.008 * 0.366) * 2 + 0.0002, 0.004),
    ]
    geo = {"r_tank_m": round(r_tank, 4), "Al_tank_wall_mm": round(0.18 / (2700 * 4 * math.pi * r_tank ** 2) * 1e3, 2),
           "r_flywheel_m": round(r_fw, 4), "t_flywheel_mm": round(t_fw * 1e3, 2),
           "check_I_disc_kgm2": float(f"{0.5 * m_fw * r_fw ** 2:.3e}"),
           "t_lens_mm": round(t_lens * 1e3, 1), "L_mtq_mm": round(L_mtq * 1e3, 1)}
    return cl, geo, r_tank


def main():
    st = parent_state_at_breakup()
    res = {"breakup_state": {k: round(v, 3) for k, v in st.items()}}
    cl, geo, r_tank = components()
    res["geometry"] = geo
    scr = {}
    for c in cl:
        scr[c["name"]] = entry(c, st)
        scr[c["name"]]["n"] = c["n"]
        scr[c["name"]]["mass_each_kg"] = c["m"]
    res["screen"] = scr
    # heat-factor sensitivity (+/-40 %)
    sens, sens_cas = {}, {}
    for hfac in (0.6, 1.0, 1.4):
        ee = {c["name"]: (c, entry(c, st, hfac)) for c in cl}
        sens[f"x{hfac}"] = {k: v[1]["demise_ratio"] for k, v in ee.items()}
        acs = sum(v[1].get("casualty_area_m2", 0.0) for v in ee.values())
        sens_cas[f"x{hfac}"] = {"survivors": {k: {"n": v[0]["n"], "KE_J": v[1].get("impact_KE_J"),
                                                  "A_c_m2": v[1].get("casualty_area_m2")}
                                              for k, v in ee.items() if not v[1]["demised"]},
                                "A_c_m2": round(acs, 4),
                                "E_c": float(f"{acs * 8.2e9 / 5.10e8 * 1e-6:.2e}")}
    res["heat_factor_sensitivity_demise_ratio"] = sens
    res["heat_factor_sensitivity_casualty"] = sens_cas
    Ac = sum(v.get("casualty_area_m2", 0.0) for v in scr.values())
    pop = 8.2e9 / 5.10e8
    res["casualty"] = {"A_c_m2": round(Ac, 4), "pop_density_per_km2": round(pop, 2),
                       "E_c": float(f"{Ac * pop * 1e-6:.2e}"),
                       "limit": 1e-4}
    # WE 8.3: titanium tank of the same volume [ASSUMPTION: 1.0 mm wall]
    t_ti = 1.0e-3
    m_ti = MAT["Ti-6Al-4V"][0] * 4 * math.pi * r_tank ** 2 * t_ti
    ti = sphere_shell("Propellant tank (Ti-6Al-4V, 1.0 mm wall)", "Ti-6Al-4V", m_ti, r_tank)
    al = sphere_shell("Former propellant tank (Al, X-3)", "Al alloy", 0.18, r_tank)
    res["WE8_3"] = {"basis": "former 560 cm3 tank (worked example; not in the iodine baseline)",
                    "m_ti_kg": round(m_ti, 3), "Ti": entry(ti, st), "Al": entry(al, st)}
    # heavier Ti tank (2 mm wall, mass-equivalent sizing)
    ti2 = sphere_shell("Ti tank 2 mm", "Ti-6Al-4V", MAT["Ti-6Al-4V"][0] * 4 * math.pi * r_tank ** 2 * 2e-3, r_tank)
    res["WE8_3"]["Ti_2mm"] = entry(ti2, st)
    res["WE8_3"]["m_ti_2mm_kg"] = round(ti2["m"], 3)
    res["WE8_3"]["E_c_Ti_1mm"] = float(f"{res['WE8_3']['Ti']['casualty_area_m2'] * pop * 1e-6:.2e}")
    res["WE8_3"]["E_c_Ti_2mm"] = float(f"{res['WE8_3']['Ti_2mm']['casualty_area_m2'] * pop * 1e-6:.2e}")
    # benchmark: steel flywheel mass at which the screen first predicts survival
    bench = []
    for m in (0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0):
        r = 0.0322 * (m / 0.1) ** (1 / 3)              # geometrically similar discs
        cdisc, _ = disc(f"fw{m}", "stainless steel", m, r)
        e = entry(cdisc, st)
        bench.append({"m_kg": m, "demised": e["demised"], "ratio": e["demise_ratio"]})
    res["benchmark_steel_flywheel"] = bench
    # benchmark: solid spheres (Fig 8.1 data) -- demise altitude vs diameter
    sph = {}
    for mat in ("Al alloy", "stainless steel", "Ti-6Al-4V"):
        rows = []
        for d_cm in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30):
            r = d_cm / 200.0
            m = MAT[mat][0] * 4 / 3 * math.pi * r ** 3
            e = entry(comp("s", mat, m, 4 * math.pi * r * r, r), st)
            rows.append({"d_cm": d_cm, "m_kg": round(m, 3), "demised": e["demised"],
                         "alt_km": e.get("demise_alt_km"), "ratio": e["demise_ratio"]})
        sph[mat] = rows
    res["spheres"] = sph
    # WE 8.1 illustrative three-fragment set
    frag = [0.010, 0.050, 0.200]
    res["WE8_1"] = {"areas_m2": frag,
                    "A_c_m2": round(sum((0.6 + math.sqrt(a)) ** 2 for a in frag), 3),
                    "A_c_sum_of_areas_plus_0p36_naive_m2": round(sum(frag) + 0.36, 3),
                    "single_fragment_limit_A_to_0_m2": 0.36,
                    "single_fragment_0p2_m2": round((0.6 + math.sqrt(0.2)) ** 2, 3)}
    # Problem 6 (1000 kg, 20 % surviving): [ASSUMPTION] 40 fragments of 5 kg, 0.05 m2 each
    res["P8_6"] = {"A_c_m2": round(40 * (0.6 + math.sqrt(0.05)) ** 2, 2),
                   "E_c": float(f"{40 * (0.6 + math.sqrt(0.05)) ** 2 * pop * 1e-6:.2e}")}
    # Problem 1: 1 kg steel flywheel surviving whole, disc r from similarity
    r1 = 0.0322 * (1.0 / 0.1) ** (1 / 3)
    t1 = 1.0 / (7900 * math.pi * r1 ** 2)
    S1 = 2 * math.pi * r1 ** 2 + 2 * math.pi * r1 * t1
    res["P8_1"] = {"r_m": round(r1, 4), "t_mm": round(t1 * 1e3, 1), "A_proj_m2": round(S1 / 4, 4),
                   "A_c_m2": round((0.6 + math.sqrt(S1 / 4)) ** 2, 3)}
    # latitude dwell for i = 97.39 deg
    inc = math.radians(97.39)
    imax = math.pi - inc
    phis = np.linspace(-imax + 1e-6, imax - 1e-6, 20001)
    pdf = np.cos(phis) / (math.pi * np.sqrt(np.sin(inc) ** 2 - np.sin(phis) ** 2))
    norm = np.trapezoid(pdf, phis)
    hi = np.abs(phis) >= math.radians(60)
    res["latitude"] = {"max_lat_deg": round(math.degrees(imax), 2),
                       "pdf_norm_check": round(float(norm), 4),
                       "time_frac_poleward_60": round(float(np.trapezoid(pdf * hi, phis) / norm), 3),
                       "area_frac_poleward_60": round(1 - math.sin(math.radians(60)), 3),
                       "time_frac_within_30": round(float(np.trapezoid(pdf * (np.abs(phis) <= math.radians(30)), phis) / norm), 3),
                       "area_frac_within_30": round(math.sin(math.radians(30)), 3)}
    r120 = RE + 120e3
    Aclim = 1e-4 / (pop * 1e-6)
    band = np.abs(phis) >= math.radians(30)
    band &= np.abs(phis) < math.radians(60)
    res["text_checks"] = {
        "sink_rate_120km_m_s": round(float(base.rho(120e3)) * math.sqrt(MU * r120) / B_PARENT, 1),
        "rho_120km": float(f"{float(base.rho(120e3)):.2e}"),
        "A_c_limit_1e-4_m2": round(Aclim, 2),
        "A_c_limit_1e-6_m2": round(Aclim / 100, 4),
        "n_point_fragments_at_1e-4": round(Aclim / 0.36, 1),
        "Ti_Ec_fraction_of_1e-4": round(res["WE8_3"]["E_c_Ti_1mm"] / 1e-4, 3),
        "Ti_Ec_over_1e-6": round(res["WE8_3"]["E_c_Ti_1mm"] / 1e-6, 2),
        "flywheel_x0p6_Ec_fraction_of_limit": round(2.66e-5 / 1e-4, 3),
        "P8_1_surface_m2": round(2 * math.pi * r1 ** 2 + 2 * math.pi * r1 * t1, 4),
        "time_frac_30_60": round(float(np.trapezoid(pdf * band, phis) / norm), 3),
        "area_frac_30_60": round(math.sin(math.radians(60)) - math.sin(math.radians(30)), 3),
    }
    # alumina upper bound from demised aluminium [ASSUMPTION: ~4 kg Al in structure, panels, housings]
    res["alumina_upper_bound_kg_per_4kg_Al"] = round(4.0 * (2 * 26.98 + 3 * 16.00) / (2 * 26.98), 2)
    show({k: v for k, v in res.items() if k not in ("spheres",)})
    for mat, rows in sph.items():
        print(mat, [(r["d_cm"], r["alt_km"] if r["demised"] else "S") for r in rows])
    dump(res, HERE / "ch08_demise_screen.out.json")


if __name__ == "__main__":
    main()
