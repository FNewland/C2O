#!/usr/bin/env python3
"""D3 Chapter 9: plasma and spacecraft charging numbers for EOSAT-1.

Computes, along one day of the EOSAT-1 TLE track (2026-08-20T12:00Z, 30 s):

  9a  Electron density from IRI (PyIRI, Forsythe et al. 2024) at F10.7 = 70/140/200,
      split by sunlit/umbra; Debye length by two routes (SI formula and the
      NASA-HDBK-4006A engineering form 743 sqrt(Te/n) cm).
  9b  Floating potential of an all-conductive EOSAT-1 body from current balance
      (ram ions, thermal electrons, optional photoemission), with the
      stationary-sphere limiting case.
  9c  Floating potential of the structure with a negatively grounded array
      (exposed interconnects spread uniformly in potential over the array
      voltage); closed-form ~ve/(v+ve) rule vs full numerical solution; sweep
      over the ratio of exposed structure to exposed interconnect area.
  9d  Auroral-zone and polar-cap crossings from IRBEM McIlwain L (IGRF):
      passes per day, time fraction, passes in umbra.
  9e  Grounding-resistance limits for external surfaces (NASA-HDBK-4002B Eq. 11).
  9f  Internal charging: AE-8 MAX electron current density behind Al shields
      of 0.5-5 mm (ESTAR CSDA penetration energy), orbit average, peak and
      worst 10-h mean, against 0.1 and 0.01 pA/cm^2; dielectric time constants.

Run:   python3 analysis/ch09_charging.py   (writes analysis/ch09_charging.out.json)
Needs: numpy, scipy, pyyaml, sgp4, spacepy (IRBEM), PyIRI.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import brentq

import ch09_12_orbitlib as ol

HERE = Path(__file__).resolve().parent
E_CH = 1.602176634e-19
K_B = 1.380649e-23
M_E = 9.1093837e-31
AMU = 1.66053907e-27
EPS0 = 8.8541878128e-12

TE_EV = 0.2          # [ASSUMPTION] electron temperature, top of NASA-HDBK-4006A 0.1-0.2 eV range
TE_RANGE_EV = (0.1, 0.3)
TI_EV = 0.1          # [ASSUMPTION] ion temperature for the stationary limiting case
M_ION = 16.0 * AMU   # O+ dominant at ~500 km
J_PH = 2.0e-5        # [ASSUMPTION] photoelectron current density, A/m^2 (order of magnitude)
A_SUN_PROJ = 0.10    # [ASSUMPTION] Sun-projected conductive area, m^2, for the photoemission term
ARC_THRESHOLD_V = -75.0      # NASA-HDBK-4006A s6.1.1(a): inception can be as low as -75 V
SNAPOVER_V = 80.0            # NASA-STD-4005A SCR 3: snapover measured as low as 80 V
STD4005_SCOPE_V = 55.0       # NASA-STD-4005A s1.1: power systems > 55 V
J_INT_GUIDE = 0.1            # pA/cm^2, NASA-HDBK-4002B s4.1.7
J_INT_BODEAU = 0.01          # pA/cm^2, NASA-HDBK-4002B s5.2.3.2.2 (Bodeau recommendation)
FLUENCE_10H = 2.0e10         # e/cm^2 in 10 h, NASA-HDBK-4002B s4.1.7
AL_RHO = 2.70                # g/cm^3 (structural Al alloy; ESTAR uses 2.6989 for pure Al)
EPS_R = 3.0                  # [ASSUMPTION] relative permittivity of a typical polymer dielectric


def load_yaml(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------- 9a plasma
def iri_track(trk, f107s=(70.0, 140.0, 200.0)):
    import PyIRI
    import PyIRI.main_library as ml
    t0 = trk[0][0]
    days = sorted({(r[0].year, r[0].month, r[0].day) for r in trk})
    lon = np.arange(-180.0, 181.0, 5.0)
    lat = np.arange(-90.0, 90.1, 2.5)
    LO, LA = np.meshgrid(lon, lat)
    alts = np.array([490.0, 500.0, 510.0, 520.0, 530.0])
    ut = np.arange(0.0, 24.0, 0.5)
    res = {}
    for f in f107s:
        cube = []
        tabs = []
        for (y, m, d) in days:
            *_, edp = ml.IRI_density_1day(y, m, d, ut, LO.ravel(), LA.ravel(), alts, f,
                                          PyIRI.coeff_dir, ccir_or_ursi=0)
            # edp: (time, alt, grid) -> (time, alt, lat, lon)
            cube.append(edp.reshape(len(ut), len(alts), len(lat), len(lon)))
            day0 = datetime(y, m, d, tzinfo=timezone.utc)
            tabs.append([(day0 - t0).total_seconds() / 3600.0 + u for u in ut])
        C = np.concatenate(cube, axis=0)
        T = np.concatenate(tabs)
        interp = RegularGridInterpolator((T, alts, lat, lon), np.log(C), bounds_error=False,
                                         fill_value=None)
        pts = np.array([((r[0] - t0).total_seconds() / 3600.0, r[3], r[1],
                         ((r[2] + 180.0) % 360.0) - 180.0) for r in trk])
        res[f] = np.exp(interp(pts))
    return res


def debye_m(ne_m3, te_ev):
    return math.sqrt(EPS0 * te_ev * E_CH / (ne_m3 * E_CH ** 2))


def debye_hdbk_m(ne_m3, te_ev):
    return 743.0 * math.sqrt(te_ev / (ne_m3 * 1e-6)) * 1e-2


# ---------------------------------------------------------------- 9b/9c current balance
def v_e_flux(te_ev):
    """One-sided random electron flux speed sqrt(kTe / 2 pi me) [m/s]."""
    return math.sqrt(te_ev * E_CH / (2 * math.pi * M_E))


def body_current(phi, n, te, v_ram, a_ram, a_tot, j_ph=0.0, a_ph=0.0):
    """Net current INTO a conductive body at potential phi (A, positive = net ions in)."""
    i_ion = E_CH * n * v_ram * a_ram                              # ram-limited ions
    ve = v_e_flux(te)
    if phi <= 0:
        i_e = E_CH * n * ve * a_tot * math.exp(phi / te)           # retarded electrons
        i_ph = j_ph * a_ph
    else:
        i_e = E_CH * n * ve * a_tot                                 # thin-sheath saturation
        i_ph = j_ph * a_ph * math.exp(-phi / 2.0)                   # photoelectrons ~2 eV return
    return i_ion + i_ph - i_e


def float_body(n, te, v_ram, a_ram, a_tot, j_ph=0.0, a_ph=0.0):
    return brentq(lambda p: body_current(p, n, te, v_ram, a_ram, a_tot, j_ph, a_ph), -50, 5)


def array_net_current(phi_s, V, n, te, v_ram, a_struct_ram, a_struct_tot, a_ic, k=400):
    """Structure at phi_s; exposed interconnects (area a_ic, ram-facing) spread
    uniformly in potential from phi_s (negative end, grounded) to phi_s + V."""
    i = body_current(phi_s, n, te, v_ram, a_struct_ram, a_struct_tot)
    da = a_ic / k
    ve = v_e_flux(te)
    for j in range(k):
        p = phi_s + V * (j + 0.5) / k
        ion = E_CH * n * v_ram * da if p < 0 else 0.0
        ele = E_CH * n * ve * da * (math.exp(p / te) if p < 0 else 1.0)
        i += ion - ele
    return i


def float_array(V, n, te, v_ram, a_struct_ram, a_struct_tot, a_ic):
    return brentq(lambda p: array_net_current(p, V, n, te, v_ram, a_struct_ram,
                                              a_struct_tot, a_ic), -V - 20, 5)


# ---------------------------------------------------------------- 9f internal charging
def estar_table():
    rows = []
    for line in (HERE / "data" / "ch09_estar_aluminium.txt").read_text().splitlines():
        p = line.split()
        if len(p) >= 5:
            rows.append((float(p[0]), float(p[4])))     # MeV, CSDA range g/cm^2
    return np.array(rows)


def penetration_energy_mev(t_mm, tab):
    areal = AL_RHO * t_mm / 10.0
    return float(np.exp(np.interp(np.log(areal), np.log(tab[:, 1]), np.log(tab[:, 0]))))


def main():
    inp = ol.inputs()
    eps = load_yaml(ol.CFG / "subsystems" / "eps.yaml")
    tcs = load_yaml(ol.CFG / "subsystems" / "tcs.yaml")
    v_lo, v_hi = float(eps["battery"]["soc_0_v"]), float(eps["battery"]["soc_100_v"])
    sp = eps["solar_panels"]
    cell_area = sum(float(v) for k, v in sp.items() if k.endswith("_area_m2"))

    trk = ol.track(24.0, 30.0)
    times = [r[0] for r in trk]
    lat = np.array([r[1] for r in trk]); lon = np.array([r[2] for r in trk])
    alt = np.array([r[3] for r in trk]); vrel = np.array([r[6] for r in trk]) * 1e3
    shadow = np.array([ol.shadow_fraction(r[4], *ol.sun_eci(r[0])) for r in trk])
    umbra = shadow > 0.5
    out = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "inputs": {"bus_v_min": v_lo, "bus_v_max": v_hi, "cell_area_m2": cell_area,
                      "Te_eV": TE_EV, "Ti_eV": TI_EV, "j_ph_A_m2": J_PH,
                      "track_points": len(trk), "umbra_fraction": float(umbra.mean())}}
    v_ram = float(vrel.mean())

    # 9a ------------------------------------------------------------------
    ne = iri_track(trk)
    pa = {}
    for f, arr in ne.items():
        pa[f"F{int(f)}"] = {
            "ne_min_m3": float(arr.min()), "ne_median_m3": float(np.median(arr)),
            "ne_max_m3": float(arr.max()), "ne_mean_m3": float(arr.mean()),
            "ne_median_sunlit_m3": float(np.median(arr[~umbra])),
            "ne_median_umbra_m3": float(np.median(arr[umbra]))}
    out["9a_plasma"] = pa
    deb = {}
    for label, n_ in (("F140_min", pa["F140"]["ne_min_m3"]), ("F140_median", pa["F140"]["ne_median_m3"]),
                      ("F140_max", pa["F140"]["ne_max_m3"])):
        deb[label] = {"ne_m3": n_, "lambda_D_mm_SI": debye_m(n_, TE_EV) * 1e3,
                      "lambda_D_mm_HDBK": debye_hdbk_m(n_, TE_EV) * 1e3,
                      "lambda_D_mm_Te0p1": debye_m(n_, 0.1) * 1e3,
                      "lambda_D_mm_Te0p3": debye_m(n_, 0.3) * 1e3}
    out["9a_debye"] = deb
    np.save(HERE / "data" / "ch09_track_ne.npy", np.column_stack([
        [(t - times[0]).total_seconds() / 60.0 for t in times], lat, lon, alt, shadow,
        ne[70.0], ne[140.0], ne[200.0]]))

    # 9b ------------------------------------------------------------------
    bus = [0.100, 0.226, 0.366]
    a_px = bus[1] * bus[2]; a_py = bus[0] * bus[2]; a_pz = bus[0] * bus[1]
    a_tot_body = 2 * (a_px + a_py + a_pz)
    a_ram_body = a_px
    fb = {}
    for label, n_ in (("min", pa["F140"]["ne_min_m3"]), ("median", pa["F140"]["ne_median_m3"]),
                      ("max", pa["F140"]["ne_max_m3"])):
        fb[label] = {
            "ne_m3": n_,
            "phi_dark_V": float_body(n_, TE_EV, v_ram, a_ram_body, a_tot_body),
            "phi_sunlit_V": float_body(n_, TE_EV, v_ram, a_ram_body, a_tot_body, J_PH, A_SUN_PROJ),
            "phi_closed_form_V": TE_EV * math.log(v_ram * a_ram_body / (v_e_flux(TE_EV) * a_tot_body)),
        }
    fb["face_areas_m2"] = {"px": a_px, "py": a_py, "pz": a_pz, "total": a_tot_body}
    fb["ram_to_total_ratio"] = a_ram_body / a_tot_body
    fb["v_e_flux_m_s"] = v_e_flux(TE_EV)
    fb["v_ram_m_s"] = v_ram
    # limiting case: stationary sphere, thermal O+ ions, Te = Ti
    fb["limit_stationary_sphere_Te_eq_Ti_V"] = -(TE_EV / 2.0) * math.log(M_ION / M_E)
    v_i_th = math.sqrt(TE_EV * E_CH / (2 * math.pi * M_ION))
    fb["limit_numeric_check_V"] = brentq(
        lambda p: E_CH * v_i_th - E_CH * v_e_flux(TE_EV) * math.exp(p / TE_EV), -20, 0)
    # I-V curve for the figure (median density, dark)
    phis = np.linspace(-3.0, 1.0, 401)
    ivs = [body_current(p, pa["F140"]["ne_median_m3"], TE_EV, v_ram, a_ram_body, a_tot_body) for p in phis]
    np.save(HERE / "data" / "ch09_iv.npy", np.column_stack([phis, ivs]))
    out["9b_body_float"] = fb

    # 9c ------------------------------------------------------------------
    n_med = pa["F140"]["ne_median_m3"]
    f_closed = v_e_flux(TE_EV) / (v_e_flux(TE_EV) + v_ram)
    arr = {"closed_form_fraction": f_closed,
           "hdbk_rule_fraction": 0.90,
           "fraction_Te0p1": v_e_flux(0.1) / (v_e_flux(0.1) + v_ram),
           "fraction_Te0p3": v_e_flux(0.3) / (v_e_flux(0.3) + v_ram)}
    a_ic = 0.005 * cell_area                     # [ASSUMPTION] 0.5 % of cell area is exposed conductor
    sweep = {}
    for ratio in (0.0, 0.3, 1.0, 3.0, 10.0, 100.0):
        a_s = ratio * a_ic
        phi = float_array(v_hi, n_med, TE_EV, v_ram, a_s, max(a_s, 1e-12) * (a_tot_body / a_ram_body), a_ic)
        sweep[str(ratio)] = {"phi_struct_V": phi, "fraction_of_V": -phi / v_hi}
    arr["sweep_struct_to_ic_area_ratio_at_33p6V"] = sweep
    arr["a_ic_m2_assumed"] = a_ic
    arr["phi_struct_numeric_ratio0_V"] = sweep["0.0"]["phi_struct_V"]
    arr["phi_struct_closed_form_V"] = -f_closed * v_hi
    arr["phi_struct_at_24V_closed_V"] = -f_closed * v_lo
    arr["string_voltage_limit_for_arc_threshold_V"] = -ARC_THRESHOLD_V / f_closed
    arr["margin_factor_vs_arc_threshold"] = -ARC_THRESHOLD_V / (f_closed * v_hi)
    arr["below_STD4005_scope"] = v_hi < STD4005_SCOPE_V
    arr["below_snapover"] = v_hi < SNAPOVER_V
    out["9c_array_float"] = arr

    # 9d ------------------------------------------------------------------
    lm = ol.lm_track(times, alt, lat, lon)
    inv = np.degrees(np.arccos(np.sqrt(np.clip(1.0 / lm, 0, 1))))
    aur = (inv >= 60.0) & (inv < 75.0)
    cap = inv >= 75.0
    hi = inv >= 60.0

    def segments(mask):
        segs, start = [], None
        for i, m in enumerate(mask):
            if m and start is None:
                start = i
            if (not m) and start is not None:
                segs.append((start, i - 1)); start = None
        if start is not None:
            segs.append((start, len(mask) - 1))
        return segs
    segs = segments(aur)
    seg_umbra = [s for s in segs if umbra[s[0]:s[1] + 1].mean() > 0.5]
    dur = [(s[1] - s[0] + 1) * 0.5 for s in segs]
    out["9d_auroral"] = {
        "auroral_zone_def_deg": [60.0, 75.0],
        "auroral_crossings_per_day": len(segs),
        "auroral_crossings_in_umbra": len(seg_umbra),
        "auroral_time_fraction": float(aur.mean()),
        "polar_cap_time_fraction": float(cap.mean()),
        "above_60_time_fraction": float(hi.mean()),
        "auroral_crossing_duration_min_mean": float(np.mean(dur)),
        "auroral_crossing_duration_min_max": float(np.max(dur)),
        "auroral_minutes_in_umbra_per_day": float((aur & umbra).sum() * 0.5),
        "orbits_per_day": inp["n_rev_day"],
        "check_crossings_expected_4_per_orbit": 4 * inp["n_rev_day"],
        "inv_lat_max_deg": float(inv.max()),
    }
    np.save(HERE / "data" / "ch09_track_invlat.npy", inv)

    # 9e ------------------------------------------------------------------
    gr = {}
    for s in tcs["network"]["surfaces"]:
        name = s["node"] + ("_" + s["side"] if "side" in s else "")
        coats = s.get("coatings", [{"fraction": 1.0, "alpha": s.get("alpha"), "epsilon": s.get("epsilon")}])
        for c in coats:
            a_cm2 = c["fraction"] * s["area_m2"] * 1e4
            gr[f"{name}_a{c['alpha']}"] = {"area_cm2": a_cm2, "R_max_ohm": 2e9 / a_cm2}
    out["9e_grounding"] = gr

    # 9f ------------------------------------------------------------------
    tab = estar_table()
    thick = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.3, 4.0, 5.0]
    epen = [penetration_energy_mev(t, tab) for t in thick]
    flux = ol.aep8_track(times, alt, lat, lon, epen, "emax")          # omni, cm^-2 s^-1
    flux_min = ol.aep8_track(times, alt, lat, lon, epen, "emin")
    win = int(10 * 3600 / 30)
    ic = {}
    for k, t in enumerate(thick):
        f = flux[:, k]
        j_planar = f / 4.0                                            # isotropic, one face
        j_pa = j_planar * E_CH * 1e12                                 # pA/cm^2
        # worst 10-h window: day track repeated (periodic)
        ff = np.concatenate([j_planar, j_planar])
        csum = np.cumsum(ff)
        w10 = max((csum[i + win] - csum[i]) / win for i in range(len(j_planar)))
        ic[f"{t}mm"] = {
            "E_pen_MeV": epen[k], "areal_g_cm2": AL_RHO * t / 10.0,
            "omni_flux_mean_cm2_s": float(f.mean()), "omni_flux_peak_cm2_s": float(f.max()),
            "J_mean_pA_cm2": float(j_pa.mean()), "J_peak_pA_cm2": float(j_pa.max()),
            "J_worst10h_pA_cm2": float(w10 * E_CH * 1e12),
            "fluence_worst10h_e_cm2": float(w10 * 36000.0),
            "J_mean_AE8MIN_pA_cm2": float((flux_min[:, k] / 4.0 * E_CH * 1e12).mean()),
            "time_fraction_flux_gt0": float((f > 0).mean()),
        }
    out["9f_internal"] = ic
    # check: ESTAR value at 1 MeV reproduced exactly
    out["9f_check_estar_1MeV_g_cm2"] = float(tab[np.isclose(tab[:, 0], 1.0), 1][0])
    out["9f_tau_dielectric_s"] = {f"rho_1e{e}": EPS0 * EPS_R * 10.0 ** e * 1e-2
                                  for e in (12, 14, 16, 18)}
    out["9f_guides_pA_cm2"] = {"guideline": J_INT_GUIDE, "bodeau": J_INT_BODEAU,
                              "fluence_10h": FLUENCE_10H,
                              "flux_equiv_guideline_e_cm2_s": J_INT_GUIDE * 1e-12 / E_CH}
    i25 = ic["2.5mm"]
    out["9f_derived"] = {
        "ratio_guideline_to_mean_2p5mm": J_INT_GUIDE / i25["J_mean_pA_cm2"],
        "ratio_guideline_to_peak_2p5mm": J_INT_GUIDE / i25["J_peak_pA_cm2"],
        "ratio_guideline_to_worst10h_2p5mm": J_INT_GUIDE / i25["J_worst10h_pA_cm2"],
        "ratio_fluence10h_criterion_to_worst_2p5mm": FLUENCE_10H / i25["fluence_worst10h_e_cm2"],
        "tau_1e16_min": EPS0 * EPS_R * 1e16 * 1e-2 / 60.0,
        "tau_1e18_h": EPS0 * EPS_R * 1e18 * 1e-2 / 3600.0,
        "orbit_period_min": 1440.0 / inp["n_rev_day"],
    }
    np.save(HERE / "data" / "ch09_internal.npy", np.column_stack([
        thick, epen, [ic[f"{t}mm"]["J_mean_pA_cm2"] for t in thick],
        [ic[f"{t}mm"]["J_peak_pA_cm2"] for t in thick],
        [ic[f"{t}mm"]["J_worst10h_pA_cm2"] for t in thick],
        [ic[f"{t}mm"]["J_mean_AE8MIN_pA_cm2"] for t in thick]]))
    np.save(HERE / "data" / "ch09_track_flux2p5.npy", flux[:, thick.index(2.5)])

    txt = json.dumps(out, indent=2, default=float)
    (HERE / "ch09_charging.out.json").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
