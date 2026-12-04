#!/usr/bin/env python3
"""S3 chapter 1 -- EPS requirements, margins and the EOSAT-1 power topology.

Produces the numbers of chapter 1:
  * power vs energy on EOSAT-1 (orbit-average load vs instantaneous peak)
  * the check values behind the eight top-level requirements of WE1.1
  * the same margin expressed in the ECSS-style ratio form and the GSFC form
  * over-current trip levels against line currents at the bus extremes
  * a keyword screen of the open failure catalogue of Jacklin (2019), Appendix A

Imports ch02_geometry for orbit and generation values (no number typed twice).
Run:  python3 books/S3-spacecraft-power-systems/analysis/ch01_requirements.py
Writes analysis/out/ch01_requirements.json.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

import ch02_geometry as g

HERE = Path(__file__).resolve().parent
eps, sim = g.eps, g.load("simulation.yaml")
aocs = g.load("subsystems/aocs.yaml")
modes = aocs["control"]["modes"]

# Simulator-derived loads recorded in NUMBERS.md (power_budget.py, O1 log)
LOAD_NOMINAL = 22.9          # W, H4.3
LOAD_NOMINAL_IMAGING = 26.5  # W, power_budget.py nominal_imaging (TOOLS.md, PLAN WE5.2)
TX_DUTY = 0.499              # H4.2
HTR_BAT_AVG_MAX = 0.64       # W, simulator orbit-average htr_bat upper value (PLAN WE7.3)
DOD_LIMIT = 0.35             # manual 01_eps.md: max 35 % DoD nominal ops
CELL_AREA_M2 = 30.18e-4      # EXT-S3-02 [ASSUMPTION]
CELLS_PER_STRING = 18        # EXT-S3-03

R: dict = {}


def rec(key, val, unit, note=""):
    R[key] = {"value": val, "unit": unit, "note": note}
    v = f"{val:.5g}" if not isinstance(val, str) else val
    print(f"{key:<46s} {v:>14s} {unit:<7s} {note}")


def main():
    # orbit cases (recomputed here, silently)
    yr = g.beta_year()
    betas = [b for _, b, _ in yr]
    fr = [g.eclipse_fraction_cyl(math.radians(b)) for b in betas]
    ab = [abs(b) for b in betas]
    bw, fw = betas[ab.index(max(ab))], fr[ab.index(max(ab))]
    be, fe = betas[fr.index(max(fr))], fr[fr.index(max(fr))]
    T_h = g.T_S / 3600

    # ---- power vs energy
    P_obc, P_rx = eps["obc_power_w"], eps["transponder_rx_power_w"]
    P_tx_hi = eps["transponder_hi_power_w"]
    P_pl_img, P_cool = eps["payload_power_w"], eps["fpa_cooler_power_w"]
    P_fine = modes["FINE_POINT"]["power_w"]
    P_htr = sim["eps"]["line_power_w"]["htr_bat"]
    peak = P_obc + P_rx + P_tx_hi + P_pl_img + P_cool + P_fine + P_htr
    rec("peak_bus_power_W", peak, "W", "OBC+RX+TX HIGH+payload imaging+cooler+AOCS FINE+bat heater")
    rec("peak_over_orbit_average", peak / LOAD_NOMINAL, "")
    rec("peak_current_at_24V_A", peak / eps["battery"]["soc_0_v"], "A")
    rec("peak_current_at_33.6V_A", peak / eps["battery"]["soc_100_v"], "A")
    E_orbit_load = LOAD_NOMINAL * T_h
    rec("energy_per_orbit_load_Wh", E_orbit_load, "Wh")
    t_ecl_h = fe * T_h
    E_ecl = LOAD_NOMINAL * t_ecl_h
    rec("eclipse_energy_Wh", E_ecl, "Wh", "22.9 W x longest eclipse")
    rec("eclipse_DoD", E_ecl / eps["battery"]["capacity_wh"], "")

    # ---- requirement check values (WE1.1)
    G_eol_w = g.gen_closed(bw, fw, g.K_EOL)["total"]
    G_eol_e = g.gen_closed(be, fe, g.K_EOL)["total"]
    A_string = CELLS_PER_STRING * CELL_AREA_M2
    rec("string_cell_area_m2", A_string, "m2")
    dG_string = g.K_EOL * A_string * math.cos(math.radians(bw)) * (1 - fw)
    G_one_string = G_eol_w - dG_string
    rec("G_EOL_worst_W", G_eol_w, "W")
    rec("G_EOL_maxecl_W", G_eol_e, "W")
    rec("dG_one_wing_string_W", dG_string, "W")
    rec("G_EOL_worst_one_string_lost_W", G_one_string, "W")
    rec("R1_ratio_nominal", G_one_string / LOAD_NOMINAL, "", "requirement >= 1.05")
    rec("R2_ratio_nominal_imaging", G_one_string / LOAD_NOMINAL_IMAGING, "", "requirement >= 1.05")
    # section (eps_basic 'string A') loss for contrast: +X,+Y,+Z and +Y wing (half wings)
    gsec = g.gen_closed(bw, fw, g.K_EOL, wings=0.5)
    # at negative beta +Y body is dark; string A carries +X, +Z: remove half of ram/wake (the +X share) and zenith
    G_secA_lost = gsec["wings"] + gsec["side"] + gsec["ram_wake"] / 2
    rec("G_EOL_worst_sectionA_lost_W", G_secA_lost, "W", "eps_basic string A (+X,+Y,+Z,+Y wing) failed")
    rec("ratio_sectionA_lost", G_secA_lost / LOAD_NOMINAL, "")
    # DoD and cycle life
    cyc = g.MM * 365.25 * eps["array_losses"]["design_life_years"]
    rec("cycles_3yr", cyc, "cycles")
    rec("DoD_margin_vs_limit", DOD_LIMIT / (E_ecl / eps["battery"]["capacity_wh"]), "", "limit/actual")
    N_life = 618.0 * (E_ecl / eps["battery"]["capacity_wh"]) ** -1.88   # D1 fit (Preger 2020)
    rec("cycle_life_screen", N_life, "cycles", "D1 fit N = 618 DoD^-1.88")
    # safe-mode load (bottom up, COARSE_SUN)
    safe = P_obc + P_rx + modes["COARSE_SUN"]["power_w"] + eps["transponder_power_w"] * TX_DUTY + HTR_BAT_AVG_MAX
    rec("safe_load_W", safe, "W", "OBC+RX+AOCS COARSE_SUN+TX LOW x duty+bat heater")
    # one-cell short (H7.2)
    bp = sim["eps"]["bus_protection"]
    v7 = 7 * eps["battery"]["soc_100_v"] / 8
    rec("bus_one_cell_short_full_V", v7, "V")
    rec("headroom_to_UV_V", v7 - bp["uv_v"], "V")
    soc_uv_7 = (bp["uv_v"] - 7 * eps["battery"]["soc_0_v"] / 8) / (7 * (eps["battery"]["soc_100_v"] - eps["battery"]["soc_0_v"]) / 8)
    rec("SoC_at_UV_with_7_cells", soc_uv_7, "", "linear OCV of 7 cells")
    # LEOP: tumbling body-only generation vs unswitched load
    tum = g.K_BOL * g.A_BODY / 4 * (1 - fw)
    rec("leop_tumble_gen_W", tum, "W")
    rec("leop_unswitched_W", P_obc + P_rx, "W")
    rec("leop_ratio", tum / (P_obc + P_rx), "")

    # ---- margin forms on the same numbers
    for nm, G in (("worst", G_eol_w), ("maxecl", G_eol_e)):
        rec(f"margin_GSFC_{nm}", (G - LOAD_NOMINAL) / G, "", "(available - required)/available")
        rec(f"margin_ratio_{nm}", G / LOAD_NOMINAL - 1, "", "available/required - 1")
        rec(f"energy_margin_Wh_{nm}", (G - LOAD_NOMINAL) * T_h, "Wh")
    rec("GSFC_5pct_equiv_ratio", 1 / (1 - 0.05), "", "G >= L/(1-0.05)")

    # ---- problem support
    rec("P_G_needed_5pct_ratio_form_W", 1.05 * LOAD_NOMINAL, "W")
    rec("P_G_needed_5pct_GSFC_form_W", LOAD_NOMINAL / 0.95, "W")
    rec("P_margin_GSFC_imaging_worst", (G_eol_w - LOAD_NOMINAL_IMAGING) / G_eol_w, "")
    rec("P_peak_10min_eclipse_Wh", peak * 10 / 60, "Wh")
    rec("P_peak_10min_eclipse_DoD", peak * 10 / 60 / eps["battery"]["capacity_wh"], "")
    E7 = E_ecl + (peak - LOAD_NOMINAL) * 10 / 60
    rec("P_eclipse_with_peak_Wh", E7, "Wh", "longest eclipse, 10 min of peak replacing nominal")
    rec("P_eclipse_with_peak_DoD", E7 / eps["battery"]["capacity_wh"], "")
    rec("P_obc_trip_power_W", 2.0 * eps["battery"]["voltage_nom"], "W", "2.0 A x 28.8 V")
    rec("P_obc_trip_150pct_at_24V_A", 1.5 * P_obc / eps["battery"]["soc_0_v"], "A")

    # ---- over-current trips vs line currents (manual 01_eps.md; eps_basic OC_THRESHOLDS)
    trips = {"obc": 2.0, "ttc_rx": 0.3, "ttc_tx": 1.0, "payload": 2.5, "fpa_cooler": 1.0,
             "htr_bat": 0.5, "htr_obc": 0.3, "aocs_wheels": 0.8, "prop": 0.8}
    pmax = {"obc": P_obc, "ttc_rx": P_rx, "ttc_tx": P_tx_hi, "payload": P_pl_img,
            "fpa_cooler": P_cool, "htr_bat": P_htr, "htr_obc": sim["eps"]["line_power_w"]["htr_obc"],
            "aocs_wheels": P_fine, "prop": sim["eps"]["line_power_w"]["prop"]}
    tab = {}
    for k in trips:
        i_lo = pmax[k] / eps["battery"]["soc_0_v"]
        i_hi = pmax[k] / eps["battery"]["soc_100_v"]
        tab[k] = {"P_max_W": pmax[k], "I_at_24V": i_lo, "I_at_33.6V": i_hi, "trip_A": trips[k],
                  "trip_over_I24": trips[k] / i_lo, "trip_over_I33": trips[k] / i_hi,
                  "trip_power_at_28.8V_W": trips[k] * eps["battery"]["voltage_nom"]}
        print(f"  OC {k:<12s} Pmax {pmax[k]:5.1f} W  I24 {i_lo:.3f} A  I33.6 {i_hi:.3f} A  "
              f"trip {trips[k]:.1f} A  ratio {trips[k]/i_lo:.2f}-{trips[k]/i_hi:.2f}")
    R["oc_table"] = tab

    # ---- Jacklin (2019) Appendix A keyword screen
    txt = (HERE / "data" / "jacklin2019_appendixA.txt").read_text(encoding="utf-8").split("\n")
    ents, cur = [], None
    for l in txt:
        m = re.match(r"^\s{0,8}(20[01]\d)\s{2,}(\S.*)", l)
        if m and ("kg" in l[:40] or re.search(r"\d+U\b", l[:40])):
            if cur:
                ents.append(cur)
            cur = [int(m.group(1)), l]
        elif cur is not None:
            cur.append(l)
    if cur:
        ents.append(cur)
    pw = re.compile(r"power system|power subsystem|electrical power|batter|solar (array|panel|cell)s?\b|"
                    r"low voltage|power consumption|power failure|lost power|loss of power|"
                    r"power problem|with the power|suspected\s+power|power budget", re.I)
    nocontact = re.compile(r"no signal|never|not received|no contact|presumed|no (post|papers)|"
                           r"no communication|not heard|no telemetry|no data|failed to contact|"
                           r"lack of", re.I)
    n_pw = n_nc = 0
    pw_list = []
    for e in ents:
        body = " ".join(" ".join(e[1:]).split())
        if pw.search(body):
            n_pw += 1
            pw_list.append(body[:110])
        elif nocontact.search(body):
            n_nc += 1
    n = len(ents)
    rec("jacklin_entries", n, "")
    rec("jacklin_power_keyword", n_pw, "", "entries mentioning power/battery/solar/charge/electrical")
    rec("jacklin_no_contact_unknown", n_nc, "", "of the rest: no signal / presumed failure")
    rec("jacklin_other", n - n_pw - n_nc, "")
    rec("jacklin_power_share_all", n_pw / n, "")
    rec("jacklin_power_share_of_known", n_pw / (n - n_nc), "", "excluding no-contact/unknown")
    R["_jacklin_power_entries"] = pw_list
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "ch01_requirements.json").write_text(json.dumps(R, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
