#!/usr/bin/env python3
"""D4 Chapter 13 -- EOSAT-1 power harness: line currents, wire derating, overcurrent-trip
coordination, crimp pull-test values and sampling arithmetic.

Inputs (read from the configs, never typed in where a config holds them):
  sim/configs/eosat1/subsystems/eps.yaml      unit powers, battery OCV range, power lines
  sim/configs/eosat1/simulation.yaml          line_power_w, overcurrent.thresholds_a, bus cap
Published values (cited in the chapter):
  MSFC-STD-3012A App. A "Wire and Cable": single-wire current in vacuum (200 C wire),
      bundle factor (29-N)/28 for N<15, 0.5 for N>=15; 150 C wire 0.65, 135 C wire 0.45.
  ECSS-Q-ST-70-26C Rev.1 cl. 5.4.3.2 (75 % of intrinsic wire strength) and Table B-1
      (typical minimum crimp tensile strength by AWG).
Assumptions (flagged in NUMBERS_ch13.md):
  A13-1 electronic loads draw constant power (DC/DC input), so current is highest at the
        lowest bus voltage; heaters are resistive with the rated power at 28.8 V nominal.
  A13-2 the PDM output harness is one helical bundle carrying the 9 lines as supply+return
        pairs, N = 18 conductors, 24 AWG (Dugan's small-mission guidance).
  A13-3 harness run 0.5 m one way; standard annealed copper 1.724e-8 ohm m.
Run:  python3 analysis/ch13_harness.py [--json]
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[3]
CFG = ROOT / "sim" / "configs" / "eosat1"
eps = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))

V_MIN = float(eps["battery"]["soc_0_v"])        # 24.0 V
V_NOM = float(eps["battery"]["voltage_nom"])    # 28.8 V
V_MAX = float(eps["battery"]["soc_100_v"])      # 33.6 V
lp = sim["eps"]["line_power_w"]
trip = sim["eps"]["overcurrent"]["thresholds_a"]

V_OV = float(sim["eps"]["bus_protection"]["ov_v"])   # 34.0 V, highest configured bus value
V_REF = 28.0                                         # "about 150 % of nominal at 28 V" (simulation.yaml comment)
shed = sim["eps"]["load_shed"]["levels_v"]           # a shed line never sees a bus below its level

# line: (power W at the worst operating point, kind). Same worst-case convention as Chapter 10
# (analysis/ch10_derating.py): constant-power loads at their load-shed level (24.0 V if never
# shed), resistive heaters at the 34.0 V over-voltage flag.
LINES = {
    "obc":         (float(eps["obc_power_w"]), "const_p"),
    "ttc_rx":      (float(eps["transponder_rx_power_w"]), "const_p"),
    "ttc_tx":      (float(eps["transponder_hi_power_w"]), "const_p"),   # HIGH tier 11 W
    "payload":     (float(eps["payload_power_w"]), "const_p"),          # imaging 5.5 W
    "fpa_cooler":  (float(eps["fpa_cooler_power_w"]), "const_p"),
    "htr_bat":     (float(lp["htr_bat"]), "resistive"),
    "htr_obc":     (float(lp["htr_obc"]), "resistive"),
    "aocs_wheels": (float(lp["aocs_wheels"]), "const_p"),
    "prop":        (float(lp["prop"]), "const_p"),
}

def v_worst(line: str) -> float:
    return V_OV if LINES[line][1] == "resistive" else float(shed.get(line, V_MIN))

def current(line: str, v: float) -> float:
    p, kind = LINES[line]
    if kind == "const_p":
        return p / v
    return v / (V_NOM**2 / p)          # resistor rated P at 28.8 V

rows = []
for ln in LINES:
    vw = v_worst(ln)
    i_w = current(ln, vw); i_ref = LINES[ln][0] / V_REF
    rows.append(dict(line=ln, p_w=LINES[ln][0], kind=LINES[ln][1], v_worst=vw, i_worst=i_w,
                     i_28=i_ref, trip_a=float(trip[ln]), trip_over_nom=float(trip[ln]) / i_ref,
                     trip_over_worst=float(trip[ln]) / i_w))

# --- MSFC-STD-3012A wire derating (24 AWG, vacuum)
ISW_24_VAC = 4.7; ISW_22_VAC = 6.5; ISW_26_VAC = 3.4
def bundle_factor(n: int) -> float:
    return (29 - n) / 28 if n < 15 else 0.5
N = 18
f_b = bundle_factor(N)
I_der = {"200C": ISW_24_VAC * f_b, "150C": ISW_24_VAC * 0.65 * f_b, "135C": ISW_24_VAC * 0.45 * f_b}
I_der22 = {"200C": ISW_22_VAC * f_b, "150C": ISW_22_VAC * 0.65 * f_b}
worst_line = max(rows, key=lambda r: r["i_worst"])
over = {k: [r["line"] for r in rows if r["trip_a"] > v] for k, v in I_der.items()}
# margin of the worst load on the 150 C bundle rating
load_ratio_150 = worst_line["i_worst"] / I_der["150C"]

# --- voltage drop sanity (A13-3)
RHO = 1.724e-8; A24 = 0.22e-6; L = 0.5
r_m = RHO / A24
dv_worst = worst_line["i_worst"] * r_m * 2 * L

# --- crimp tensile values (ECSS-Q-ST-70-26C Rev.1 Table B-1) and checks
CRIMP_MIN_N = {28: 35, 26: 45, 24: 60, 22: 65, 20: 110, 18: 170, 16: 250}
SECTION_MM2 = {28: 0.095, 26: 0.15, 24: 0.22, 22: 0.38, 20: 0.6, 18: 0.93, 16: 1.34}
intrinsic_24 = CRIMP_MIN_N[24] / 0.75
uts_24 = intrinsic_24 / SECTION_MM2[24]      # N/mm2 = MPa

# --- sampling arithmetic: what a 3-sample pull test can show (success run)
def r_demo(n: int, c: float) -> float:
    return (1 - c) ** (1 / n)
r3_90 = r_demo(3, 0.90)
n_for_99_90 = math.ceil(math.log(0.10) / math.log(0.99))
# probability that a harness of 40 crimps contains at least one defective crimp, defect rate q
def p_any(q: float, n: int = 40) -> float:
    return 1 - (1 - q) ** n
p40_1e3 = p_any(1e-3); p40_1e2 = p_any(1e-2)

# --- problem answers
f10 = bundle_factor(10); I24_b10_200 = ISW_24_VAC * f10
intrinsic_26 = CRIMP_MIN_N[26] / 0.75; uts_26 = intrinsic_26 / SECTION_MM2[26]
dv_pct = dv_worst / worst_line["v_worst"] * 100
# heater power at the top of the battery range (resistive, rated at 28.8 V)
p_htr_bat_336 = LINES["htr_bat"][0] * (V_OV / V_NOM) ** 2   # at 34.0 V

out = dict(f10=f10, I24_b10_200=I24_b10_200, intrinsic_26=intrinsic_26, uts_26=uts_26,
           dv_pct=dv_pct, p_htr_bat_336=p_htr_bat_336, V_MIN=V_MIN, V_NOM=V_NOM, V_MAX=V_MAX, rows=rows, N=N, bundle_factor=f_b,
           I_der_24=I_der, I_der_22=I_der22, worst_line=worst_line["line"],
           worst_i=worst_line["i_worst"], load_ratio_150=load_ratio_150,
           trips_over_rating=over, r_ohm_per_m=r_m, dv_worst=dv_worst,
           intrinsic_24_N=intrinsic_24, uts_24_MPa=uts_24, r3_90=r3_90,
           n_for_R099_C090=n_for_99_90, p40_q1e3=p40_1e3, p40_q1e2=p40_1e2,
           sum_i_24=sum(LINES[l][0] / V_MIN for l in LINES))
def main():
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1)); sys.exit()
    print(f"Bus: {V_MIN} / {V_NOM} / {V_MAX} V")
    print(f"{'line':12s} {'P W':>5s} {'Vworst':>6s} {'Iworst':>6s} {'I@28':>6s} {'trip A':>6s} {'trip/I28':>8s} {'trip/Iworst':>11s}")
    for r in rows:
        print(f"{r['line']:12s} {r['p_w']:5.1f} {r['v_worst']:6.1f} {r['i_worst']:6.3f} {r['i_28']:6.3f} {r['trip_a']:6.2f} {r['trip_over_nom']:8.2f} {r['trip_over_worst']:11.2f}")
    print(f"sum of all line powers / 24 V (all on, no shed): {out['sum_i_24']:.2f} A")
    print(f"bundle N={N}: factor {f_b:.3f}; 24 AWG derated bundle current {I_der}")
    print(f"22 AWG derated bundle current {I_der22}")
    print(f"worst load {worst_line['line']} {worst_line['i_worst']:.3f} A = {load_ratio_150:.2f} of the 150 C rating")
    print(f"trips above the derated wire rating: {over}")
    print(f"24 AWG copper {r_m*1000:.1f} mohm/m; drop at worst load, 2 x 0.5 m: {dv_worst*1000:.0f} mV")
    print(f"24 AWG crimp: min 60 N -> intrinsic >= {intrinsic_24:.0f} N -> UTS >= {uts_24:.0f} MPa")
    print(f"3 passing pull tests demonstrate R >= {r3_90:.3f} at 90 % confidence; R=0.99 needs {n_for_99_90}")
    print(f"problems: f10 {f10:.3f}, 24AWG N=10 200C {I24_b10_200:.2f} A; 26 AWG intrinsic {intrinsic_26:.0f} N UTS {uts_26:.0f} MPa; drop {dv_pct:.2f} % of the cooler shed level; battery heater at 34.0 V {p_htr_bat_336:.2f} W")
    print(f"P(>=1 bad crimp in 40) at q=1e-3: {p40_1e3:.4f}; at q=1e-2: {p40_1e2:.3f}")


if __name__ == "__main__":
    main()
