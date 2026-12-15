#!/usr/bin/env python3
"""V2 Chapter 2 -- Reading a launch vehicle user's guide.

Builds the first 20 lines of EOSAT-1's launch compliance matrix against the
SpaceX Rideshare Payload User's Guide v11 [SXRPUG] (and two CDS flow-downs),
reading every EOSAT-1 value from sim/configs/eosat1/, and computes the numbers
the chapter quotes:
  - margins of the separation timer and wing deployment against the 120 s rule
  - the gap between NOMINAL declaration and the 7-day propulsion rule
  - transmitter turn-on delay for the 1 W UHF beacon at 1.5 m/s (Table 4-10)
  - spacing of the S-band downlink from the guide's restricted Bands 1-6
  - deployed hard-body radius (needed when an appendage deploys inside 24 h)
  - proof/burst pressures (reuses the H2 method of 00_baseline_check.py)
Run: python3 ch02_users_guide.py   (stdlib + PyYAML)
"""
import json
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from _former_prop import FORMER_PROP  # noqa: E402  former tank, held constants
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"


def load(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


sim, prop, ttc, eps, geom = (load("simulation.yaml"), load("subsystems/prop.yaml"),
                             load("subsystems/ttc.yaml"), load("subsystems/eps.yaml"),
                             load("geometry.yaml"))
R = {}


def rec(k, v, unit, note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


# --- timing rules [SXRPUG 3.3.4]
t_timer = sim["phases"]["separation_timer_s"]
rec("t.separation_timer", t_timer, "s", "simulation.yaml phases.separation_timer_s")
rec("t.antenna_margin_120s", t_timer - 120, "s", "antenna burn wire at timer expiry vs 120 s rule")
t_wing_min_h = 2.0     # manual 09_leop.md milestone table: wings T+2 to T+14 h
rec("t.wing_margin_120s", round(t_wing_min_h * 3600 - 120), "s", "earliest wing deployment T+2 h")
nominal_h = (48, 72)   # manual 09_leop.md: nominal transition T+48 to T+72 h
rule_h = 7 * 24
rec("t.prop_gap_to_7day", [rule_h - nominal_h[1], rule_h - nominal_h[0]], "h",
    "prop.yaml interlocks.min_phase = 6 (NOMINAL) reached at T+48-72 h; rule 168 h")
rec("t.first_RF", round((t_timer + 30 + 60 + 10) / 60, 2), "min", "H4b")

# --- transmitter delay, Table 4-10 rows at 1 W EIRP (30 dBm)
tab = [(0.3, 19), (0.5, 11), (1.0, 6), (2.0, 3), (5.0, 2)]
v = 1.5   # [ASSUMPTION A5]
for (v1, d1), (v2, d2) in zip(tab[:-1], tab[1:]):
    if v1 <= v <= v2:
        lin = d1 + (d2 - d1) * (v - v1) / (v2 - v1)
        break
rec("tx.delay_1W_1.5ms_interp", round(lin, 1), "s", "linear between the 1.0 and 2.0 m/s rows")
rec("tx.delay_1W_conservative", 6, "s", "use the 1.0 m/s row (next slower) as the bound")
# physical check: delay x velocity = distance; at 1 W the table implies ~5.7-6 m
rec("tx.check_distance_rows", [round(a * b, 1) for a, b in tab], "m", "v x delay for each row")
beacon_eirp_dbm = 10 * math.log10(ttc["beacon"]["rf_power_w"] * 1000) + ttc["beacon"].get("gain_dbi", 0.0)
rec("tx.uhf_eirp", round(beacon_eirp_dbm, 1), "dBm", "ttc.yaml beacon rf_power_w, 0 dBi dipole")
sb_eirp = 10 * math.log10(ttc["pa_max_power_w"] * 1000) + ttc["sc_gain_dbi"]
rec("tx.sband_eirp_max", round(sb_eirp, 1), "dBm", "pa_max_power_w 5 W + sc_gain_dbi 3 dBi")
rec("tx.first_RF_over_delay", round((t_timer + 100) / 6), "x", "first RF 1900 s against 6 s")

# --- restricted bands 1-6 (2206-2387.5 MHz)
f_dl = ttc["dl_freq_mhz"]
occ_bw_khz = 100.0     # ttc.yaml comment: occupied bandwidth at HIGH tier 100 kHz
top = f_dl + occ_bw_khz / 2 / 1000
rec("rf.sband_top_edge", round(top, 3), "MHz", "2200 MHz + half of 100 kHz")
rec("rf.gap_to_band1", round(2206.0 - top, 3), "MHz", "Band 1 lower edge 2206 MHz [SXRPUG Table 4-10 note]")

# --- deployed hard-body radius
bx, by, bz = geom["bus"]["size_m"]
w = geom["wings"][0]
span_y = by + 2 * w["panels"] * w["panel_size_m"][0]
xz = max(math.hypot(bx / 2, bz / 2), w["panel_size_m"][1] / 2)
r_hb = math.hypot(span_y / 2, xz)
rec("geo.deployed_span_y", round(span_y * 1000), "mm", "226 + 4 x 209")
rec("geo.hard_body_radius", round(r_hb * 1000), "mm", "about the geometric centre, any drive angle")
rec("geo.stowed_radius", round(math.sqrt((bx/2)**2+(by/2)**2+(bz/2)**2) * 1000), "mm", "bus half-diagonal")

lam = 299792458.0 / (ttc["beacon"]["dl_freq_mhz"] * 1e6)
rec("geo.uhf_half_wave_length", round(lam / 2 * 1000), "mm", "half-wave dipole at 437.5 MHz, tip to tip")
# problem: 1 W at 0.4 m/s
v2 = 0.4
for (v1, d1), (v3, d3) in zip(tab[:-1], tab[1:]):
    if v1 <= v2 <= v3:
        rec("prob.delay_1W_0.4ms", round(d1 + (d3 - d1) * (v2 - v1) / (v3 - v1), 1), "s", "linear between 0.3 and 0.5 m/s rows")
        rec("prob.standoff_0.4ms", round(v2 * (d1 + (d3 - d1) * (v2 - v1) / (v3 - v1)), 1), "m", "")
        break
# problem: one panel per wing deployed
span1 = by + 2 * 1 * w["panel_size_m"][0]
rec("prob.hard_body_one_panel", round(math.hypot(span1 / 2, xz) * 1000), "mm", "226 + 2 x 209 span")
rec("prob.max_carrier_HIGH_clear", round(2206.0 - occ_bw_khz / 2 / 1000, 3), "MHz", "")
# --- pressure (H2 numbers)
V_tank = FORMER_PROP["tank_volume_cm3"]   # former tank (worked example)
V_liq = FORMER_PROP["propellant_mass_kg"] / FORMER_PROP["propellant_density_kg_m3"] * 1e6
V_ull = V_tank - V_liq
T_load, T_hot, beta = 293.15, 323.15, 6e-4
V_ull_hot = V_tank - V_liq * (1 + beta * 30)
meop = FORMER_PROP["tank_pressure_bol_bar"] * V_ull / V_ull_hot * T_hot / T_load
rec("p.MEOP", round(meop, 2), "bar abs", "H2c")
rec("p.MEOP_barD", round(meop - 1.01325, 2), "bar diff", "against 6.9 barD (100 psid)")
rec("p.proof", round(1.5 * meop, 1), "bar", "Table 5-6")
rec("p.burst", round(2.0 * meop, 1), "bar", "Table 5-6")

# --- registration
rec("reg.lead", 60, "days", "X7: registration with 18 SDS by L-60 d = L-2 months")

# --- compliance matrix (20 lines)
M = [
 ("RPUG 3.3.2", "Separation velocity 0.3-1.0 m/s; containerised CubeSats may exceed", "1.5 m/s from the dispenser (A5)", "A", "Compliant by the containerised exception; value fixed in the dispenser ICD"),
 ("EXONOVA 2.5", "Tip-off below 10 deg/s per axis (dispenser expectation)", "aocs.yaml B-dot swept from 14 deg/s", "A", "Compliant: detumble analysed beyond the expected rate"),
 ("RPUG 3.3.4", "No appendage deployment before 120 s after separation", f"Antenna at {t_timer:.0f} s (simulation.yaml)", "T, I", f"Compliant, margin {t_timer-120:.0f} s; DITL test"),
 ("RPUG 3.3.4", "No attitude manoeuvre before 120 s", "AOCS off until commanded (LEOP-007)", "I, T", "Compliant: no actuator powered before first contact"),
 ("RPUG 3.3.4", "Hard-body radius if an appendage deploys within 24 h", "Wings T+2 to T+14 h (manual 09_leop)", "A", f"Supply {r_hb*1000:.0f} mm bounding radius"),
 ("RPUG 3.3.4", "No propulsive manoeuvre before 7 days", "prop.yaml interlocks.min_phase = 6; NOMINAL at T+48-72 h", "I, A", "Not compliant by design alone: needs a flight rule or a later gate (V2-DR-02)"),
 ("RPUG 1.2", "Register all deployed objects with 18 SDS by L-2 months", "X7 registration at L-60 d", "I", "Compliant if X7 holds"),
 ("RPUG Table 4-10", "Transmitter turn-on delay by EIRP and separation velocity", f"UHF {beacon_eirp_dbm:.0f} dBm EIRP, first RF at {t_timer+100:.0f} s", "A", "Compliant: table asks for about 6 s at 1 W"),
 ("RPUG Table 4-10", "No transmission in Bands 1-6 (2206-2387.5 MHz) before end of mission", f"S-band downlink {f_dl:.1f} MHz, top edge {top:.2f} MHz", "A, T", f"Compliant, {2206-top:.2f} MHz clear of Band 1"),
 ("RPUG 6.7.7", "Inhibits verified during random vibration, flight-like battery charge, RBF removed", "X2 three separation switches", "T", "Open: test planned (Ch 10, Ch 11)"),
 ("RPUG 6.7.7", "Power shut-off driven by the mechanical separation signal, not software", "X2 switches in power path", "I, T", "Compliant by architecture; verify by DITL"),
 ("RPUG Table 6-2", "Random vibration of a flown CubeSat not below the MPE, 1 min per axis", "Protoflight 8.19 grms planned (series baseline)", "T", "Compliant: test level above MPE 5.57 grms"),
 ("RPUG Table 4-1", "Quasi-static 10 g axial, 17 g lateral (dispenser assembly)", "12.378 kg at the CG", "A", "Compliant per S1 rail and structure margins (Ch 3)"),
 ("RPUG Table 4-2", "Sine MPE 1.4 g axial, 1.5 g lateral, 5-100 Hz", "First mode goal 100 Hz (S1 E-07)", "A, T", "Compliant if survey confirms first mode above 100 Hz"),
 ("RPUG Table 4-5", "Shock: LV environment and separation-system limit", "No system shock test; random-test spectrum as an equivalent SRS compared with the interface spectrum (S1 E-05); basis to be checked against RPUG 6.1", "T, A", "Open: dispenser shock data to be obtained; decision not to run the advised test to be put to the provider"),
 ("RPUG 4.1.8", "Fairing pressure decay 2.8 kPa/s nominal (4.5 kPa/s up to 5 s)", "Vent paths for internal volumes", "A", "Open: venting analysis (Ch 3)"),
 ("RPUG Table 4-12", "Processing 15-25 C, 30-65 % RH; pad 15-30 C, 0-65 % RH", "Battery and imager storage limits", "A, I", "Compliant: inside S2/S3 storage ranges (to confirm)"),
 ("RPUG Table 5-7", "Pressure vessel if > 20 000 J or MEOP > 6.9 barD", f"MEOP {meop:.2f} bar abs, energy 863 J (N2)", "A", "Pressure vessel by MEOP: full PV process applies (Ch 9)"),
 ("RPUG Table 5-6", "Proof 1.5 x MEOP, burst 2.0 x MEOP (non-DOT vessel)", f"Proof {1.5*meop:.1f} bar, burst {2*meop:.1f} bar", "T", "Open: tank qualification data needed"),
 ("RPUG 5.5.7 / CDS 2.4.5", "Propellant inhibits (two, or three if catastrophic); CDS: no RF before 45 min", f"X4 three inhibits; first RF {(t_timer+100)/60:.2f} min", "A, T", "Inhibits compliant; RF timing not compliant with CDS 2.4.5 (H4, V2-DR-16)"),
]
rec("matrix.lines", len(M), "-", "")
rec("matrix.open_or_noncompliant", sum(1 for m in M if m[4].startswith(("Open", "Not"))) +
    sum(1 for m in M if "not compliant" in m[4]), "-", "lines needing action")
(HERE / "ch02_results.json").write_text(json.dumps(R, indent=2))
wid = max(len(k) for k in R)
for k, val in R.items():
    print(f"{k:<{wid}}  {val['value']!s:>22} {val['unit']:<8} {val['note']}")
print("\n| No. | Source clause | Requirement (paraphrased) | EOSAT-1 value checked | Method | Status |")
print("|---|---|---|---|---|---|")
for i, m in enumerate(M, 1):
    print(f"| L-{i:02d} | {m[0]} | {m[1]} | {m[2]} | {m[3]} | {m[4]} |")
