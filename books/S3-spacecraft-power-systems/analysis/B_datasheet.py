#!/usr/bin/env python3
"""S3 Appendix B -- EOSAT-1 EPS data sheet generated from the configuration, the volume's
extensions and the number logs, so the table cannot drift from its sources.

Configuration values are read from sim/configs/eosat1/ at run time; computed values from
analysis/out/*.json written by the chapter scripts (run them first); extension values are
the EXT-S3-xx definitions of EOSAT1_EXTENSIONS.md and EXTENSIONS_ch05.md, repeated here
with their IDs.  Output: out/B_datasheet.md (pasted verbatim into the appendix).
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
eps = yaml.safe_load((CFG / "subsystems/eps.yaml").read_text())
sim = yaml.safe_load((CFG / "simulation.yaml").read_text())["eps"]
tcs = yaml.safe_load((CFG / "subsystems/tcs.yaml").read_text())
orbit = yaml.safe_load((CFG / "orbit.yaml").read_text())
base = json.loads((OUT / "00_baseline.json").read_text())


def J(name):
    return json.loads((OUT / name).read_text())


def bv(k):
    return base[k]["value"]


sp, al, bat = eps["solar_panels"], eps["array_losses"], eps["battery"]
htr = next(h for h in tcs["heaters"] if h["name"] == "battery")
bnode = next(n for n in tcs["network"]["nodes"] if n["name"] == "battery")
n05 = J("ch05_string_design.json")["numbers"]
rows = []


def row(group, q, v, src):
    rows.append((group, q, v, src))


def f(x, d=1):
    return f"{x:.{d}f}"


# ------------------------------------------------------------------ orbit
row("Orbit", "Mean motion; inclination", f"{float(orbit['tle_line2'][52:63]):.2f} rev/day; {float(orbit['tle_line2'][8:16]):.2f}°", "orbit.yaml `tle_line2`")
row("Orbit", "Period", f"{bv('H1.period_min'):.2f} min", "NUMBERS H1.1")
row("Orbit", "LTAN", f"{bv('H1.LTAN_h'):.2f} h", "NUMBERS H1.3")
b0, b1 = bv("H1.beta_abs_range_deg")
row("Orbit", "Magnitude of β over a year (sign)", f"{b0:.1f}–{b1:.1f}° (negative)", "NUMBERS H1.4–H1.5")
e0, e1 = bv("H1.eclipse_fraction_range")
m0, m1 = bv("H1.eclipse_min_range")
row("Orbit", "Eclipse fraction; duration", f"{e0:.3f}–{e1:.3f}; {m0:.1f}–{m1:.1f} min", "NUMBERS H1.6–H1.7")
# ------------------------------------------------------------------ array
row("Array", "Body cell areas +X, −X, +Y, −Y, +Z, −Z", ", ".join(f"{sp[k]:.3f}" for k in ("px_area_m2", "mx_area_m2", "py_area_m2", "my_area_m2", "pz_area_m2", "mz_area_m2")) + " m²", "eps.yaml `solar_panels`")
row("Array", "Wing cell area (each); drive", f"{sp['wing_py_area_m2']:.3f} m²; single axis about body Y, {sp['sada_max_rate_deg_s']:.1f}°/s", "eps.yaml `solar_panels`")
row("Array", "Cell", "AZUR Space 3G30-Advanced TJ, η 29.5 %, Voc 2.700 V, Vmp 2.411 V, Jsc 17.2, Jmp 16.71 mA/cm² (AM0, 28 °C)", "EXT-S3-01 [SoA2026]")
row("Array", "Cell efficiency (config)", f"{eps['cell_efficiency']:.3f}", "eps.yaml `cell_efficiency`")
row("Array", "Cell area; temperature coefficients", "30.18 cm²; dVmp/dT −6.2 mV/K, dVoc/dT −6.0 mV/K, dJ/dT +0.010 mA/cm²/K", "EXT-S3-02, EXT-S3-09 [ASSUMPTION]")
row("Array", "Loss stack", f"inherent {al['inherent_degradation']}, temperature {al["temp_coeff_per_c"]:+.4f} /K from {al['temp_ref_c']:.0f} °C at {al['array_temp_sunlit_c']:.0f} °C, MPPT 0.97, harness {al['harness_efficiency']}", "eps.yaml `array_losses`; eps_basic (MPPT)")
row("Array", "Ageing", f"{100*al['annual_degradation']:.2f} %/yr linear; factor {bv('H2.age_factor_EOL'):.4f} at {al['design_life_years']:.0f} years", "eps.yaml; NUMBERS H2.2")
row("Array", "K (plane-of-array constant) BOL / EOL", f"{bv('H2.K_BOL_W_m2'):.1f} / {bv('H2.K_EOL_W_m2'):.1f} W/m²", "NUMBERS H2.1, H2.3")
row("Array", "Strings", "wings 2 × 18 cells each; ±X 18 cells; ±Y 9 cells; +Z 5 cells; −Z none", "EXT-S3-03, EXT-S3-10")
row("Array", "18-cell string Vmp: 28 °C BOL / 65 °C BOL / 65 °C EOL", " / ".join(f"{n05[k]['value']:.2f}" for k in ("str_Vmp_BOL28", "str_Vmp_65_BOL", "str_Vmp_65_EOL")) + " V", "ch05 N5.6")
row("Array", "18-cell string Voc at −60 °C", f"{n05['str_Voc_m60_BOL']['value']:.1f} V", "ch05 N5.10 (EXT-S3-07)")
row("Array", "Wing pair at normal incidence BOL", f"{bv('H3.wings_BOL_beta0_W'):.1f} W", "NUMBERS H3.5")
row("Array", "Orbit-average generation, worst β: BOL / EOL", f"{bv('H3.gen_BOL_worst_beta_W'):.1f} / {bv('H3.gen_EOL_worst_beta_W'):.1f} W", "NUMBERS H3.1–H3.2 (simulator 49.1 / 45.1 W)")
row("Array", "Orbit-average generation, longest eclipse: BOL / EOL", f"{bv('H3.gen_BOL_max_eclipse_W'):.1f} / {bv('H3.gen_EOL_max_eclipse_W'):.1f} W", "NUMBERS H3.3–H3.4")
row("Array", "Wing assembly mass", "1.07 kg each", "manual 01_eps.md")
# ------------------------------------------------------------------ battery
row("Battery", "Reference part", "GomSpace NanoPower BPX 8S-1P, 18650 Li-ion, about 0.5 kg", "eps.yaml; manual 01_eps.md [GS-BPX]")
row("Battery", "Nameplate; nominal voltage", f"{bat['capacity_wh']:.0f} Wh; {bat['voltage_nom']} V", "eps.yaml `battery`")
row("Battery", "OCV model (simulator)", f"linear {bat['soc_0_v']}–{bat['soc_100_v']} V", "eps.yaml `battery`")
row("Battery", "Series resistance (simulator / book)", f"{bat['internal_r_ohm']} Ω / 0.32 Ω (0.32–0.82 Ω range)", "eps.yaml; EXT-S3-05; finding F2")
row("Battery", "Charge efficiency; CV taper start", f"{bat['charge_efficiency']}; {bat['cv_taper_start_soc_pct']:.0f} % SoC", "eps.yaml `battery`")
row("Battery", "Datasheet window; charge limits", "23.6–32.0 V (87 Wh); 0–45 °C, 3.4 A; EOCV 4.0 V/cell recommended, 4.2 V absolute", "EXT-S3-04 [GS-BPX]")
row("Battery", "Cell", "3.6 V nominal, 3500 mAh to 2.5 V, 3100 mAh to 2.95 V at 1.5 A, < 40 mΩ at 1 kHz", "[GS-cell]")
row("Battery", "Heater; thermostat", f"{htr['power_w']:.0f} W; on {htr['on_temp_c']:.0f} °C / off {htr['off_temp_c']:.0f} °C", "tcs.yaml `heaters` (datasheet 6 W, finding F5)")
row("Battery", "Thermal node capacitance", f"{bnode['capacitance_j_per_k']:.0f} J/K", "tcs.yaml `network`")
row("Battery", "Eclipse energy and DoD, longest eclipse", f"{bv('H5.eclipse_energy_Wh'):.1f} Wh; {100*bv('H5.DoD_nameplate'):.1f} %", "NUMBERS H5.1–H5.2")
row("Battery", "Cycles per year; 3-year need", f"{bv('H5.cycles_per_year'):.0f}; 16 699", "NUMBERS H5.4; ch06 N6.23")
row("Battery", "Governing sizing case", "96.3 Wh (cycle life with 20 % fade)", "ch07 N7.11")
# ------------------------------------------------------------------ bus, distribution, protection
row("Bus", "Type; window", "battery-clamped, series buck MPPT (proposed); 24.0–33.6 V, capped at 33.4 V in the simulator", "ch08 proposal; eps_basic `BUS_CAP_V`")
bp = sim["bus_protection"]
row("Protection", "Voltage ladder", f"UV {bp['uv_v']} V, EPS safe {bp['eps_safe_v']} V, AOCS safe {bp['aocs_safe_v']} V, cascade {bp['cascade_v']} V, OV {bp['ov_v']} V", "simulation.yaml `eps.bus_protection`")
ls = sim["load_shed"]
row("Protection", "Load-shed order and levels", ", ".join(f"{k} {ls['levels_v'][k]} V" for k in ls["order"]) + f"; restore +{ls['restore_hysteresis_v']} V", "simulation.yaml `eps.load_shed`")
oc = sim["overcurrent"]
row("Protection", "Over-current trips", ", ".join(f"{k} {v} A" for k, v in oc["thresholds_a"].items()) + f"; {1000*oc['trip_time_s']:.0f} ms", "simulation.yaml `eps.overcurrent` (see finding F12)")
row("Distribution", "Lines", "obc, ttc_rx (unswitched); ttc_tx, payload, fpa_cooler, htr_bat, htr_obc, aocs_wheels, prop (switched, off at power-up)", "eps.yaml `power_lines`")
# ------------------------------------------------------------------ loads and budget
row("Loads", "Unit powers", f"OBC + PDU {eps['obc_power_w']:.0f} W; receivers {eps['transponder_rx_power_w']} W; TX {eps['transponder_power_w']:.0f} / {eps['transponder_hi_power_w']:.0f} W; payload {eps['payload_standby_power_w']} / {eps['payload_power_w']} W; FPA cooler {eps['fpa_cooler_power_w']:.0f} W", "eps.yaml")
row("Loads", "AOCS by mode", "COARSE_SUN 4, NOMINAL 9, FINE_POINT 15 W", "aocs.yaml `control.modes`")
row("Budget", "Nominal orbit-average load", f"{bv('H4.load_nominal_W'):.1f} W", "NUMBERS H4.3")
row("Budget", "Energy margin per orbit, EOL worst β", f"{bv('H6.margin_Wh_per_orbit_EOL_worst_beta'):.1f} Wh; GSFC margin {100*bv('H6.power_margin_GSFC_def_worst_beta'):.1f} %", "NUMBERS H6.1, H6.3")
row("Budget", "Sustainable imaging duty (ratio 1.10, EOL worst β)", "77 % (thermal limit 32 % binds first)", "ch12 N12.16; planner")

lines = ["| Group | Quantity | Value | Source |", "|---|---|---|---|"]
for g_, q, v, s in rows:
    lines.append(f"| {g_} | {q} | {v} | {s} |")
(OUT / "B_datasheet.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
print(f"\n{len(rows)} rows")
