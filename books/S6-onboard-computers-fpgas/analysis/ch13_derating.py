#!/usr/bin/env python3
"""S6 Ch 13 WE13.1 -- derating of the EOSAT-1 OBC power path, ECSS-Q-ST-30-11C Rev.2 beside
EEE-INST-002 (rules as tabulated in D4 Ch 10 section 10.2 and in the standards themselves).

Electrical inputs
  battery bus 24.0-33.6 V, nominal 28.8 V (eps.yaml); derating voltage 34.0 V = over-voltage
  yellow limit (mcs/limits.yaml 0x0105; same choice as D4 Ch 10)
  OBC board 3 W (tcs.yaml default_dissipation_w.obc; eps.yaml obc_power_w 6.0 = OBC 3 W + PDU 3 W)
  GR712RC: VDD 1.8 V (1.65-1.95 V), VDDIO 3.3 V (3.0-3.6 V), core 15 mW/MHz max one core
  + 50 mW static at 80 MHz = 1.25 W; theta_jc 4 K/W; Tj max 150 C   [GR712RC-DS]
Assumed design [ASSUMPTION, a representative point-of-load chain, generic ratings]
  buck converter 28.8 V -> 3.3 V, 60 V input rating (40 V alternative shown), efficiency 85 %
  core regulator 3.3 V -> 1.8 V: LDO rated 1.5 A, or a second buck (efficiency 85 %)
  3.3 V rail load other than the core: GR712RC I/O 0.25 W, memories and transceivers 0.40 W
  regulators: theta_jb 30 K/W (exposed-pad package on the board), Tj max 150 C
  SEL switch: P-MOSFET 20 V / 5 A; sense resistor 20 mOhm, 0.25 W; trip at 2 x nominal current
  decoupling capacitors on 3.3 V: X7R 6.3 V; bus input capacitor 63 V (D4 Ch 10 result)
Board temperature for thermal checks: +70 C (mcs/limits.yaml red-high; bounds every case).
"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
R = {}
Vbus = 34.0
Tb = 70.0
P_core = 15e-3 * 80 + 0.050                 # 1.25 W
I_core = P_core / 1.8
P_io, P_other = 0.25, 0.40
eta = 0.85
# --- option A: LDO for the core
P_ldo = (3.3 - 1.8) * I_core
I33_A = (P_io + P_other) / 3.3 + I_core
P_in_A = (3.3 * I33_A) / eta
# --- option B: second buck for the core
P33_B = (P_io + P_other) + P_core / eta
I33_B = P33_B / 3.3
P_in_B = P33_B / eta
R["P_core_W"] = P_core; R["I_core_A"] = I_core; R["P_ldo_W"] = P_ldo
R["optA_board_input_W"] = P_in_A; R["optB_board_input_W"] = P_in_B
R["optA_I33_A"] = I33_A; R["optB_I33_A"] = I33_B
R["optA_loss_W"] = P_in_A - (P_core + P_io + P_other)
R["optB_loss_W"] = P_in_B - (P_core + P_io + P_other)
R["board_budget_W"] = 3.0
R["optA_margin_W"] = 3.0 - P_in_A
R["optB_margin_W"] = 3.0 - P_in_B
R["obc_line_current_A_at_24V_optA"] = P_in_A / 24.0
theta = 30.0
R["ldo_Tj_C"] = Tb + P_ldo * theta
buck_loss_A = P_in_A * (1 - eta)
R["buck_loss_optA_W"] = buck_loss_A
R["buck_Tj_optA_C"] = Tb + buck_loss_A * theta
# --- stresses
rows = []
def row(part, param, applied, rating, ecss, eee, unit):
    s = applied / rating
    rows.append({"part": part, "parameter": param, "applied": round(applied, 3), "rating": rating,
                 "unit": unit, "stress": round(s, 3), "ECSS_limit": ecss, "EEE_limit": eee,
                 "ECSS_pass": (s <= ecss) if isinstance(ecss, float) else ecss,
                 "EEE_pass": (s <= eee) if isinstance(eee, float) else eee})
row("Bus input capacitor (ceramic)", "DC voltage", Vbus, 63.0, 0.60, 0.60, "V")
row("Bus input capacitor, 50 V alternative", "DC voltage", Vbus, 50.0, 0.60, 0.60, "V")
row("Buck converter, 60 V part", "input voltage", Vbus, 60.0, 1.0, 0.80, "V")
row("Buck converter, 40 V part", "input voltage", Vbus, 40.0, 1.0, 0.80, "V")
row("GR712RC VDDIO (3.3 V +3 %)", "supply vs max recommended (ECSS)", 3.3 * 1.03, 3.6, 1.0, "n/a", "V")
row("GR712RC VDDIO (3.3 V +3 %)", "supply vs absolute maximum (EEE 0.9)", 3.3 * 1.03, 4.2, "n/a", 0.90, "V")
row("GR712RC VDD (1.8 V +2 %)", "supply vs max recommended (ECSS)", 1.8 * 1.02, 1.95, 1.0, "n/a", "V")
row("GR712RC VDD (1.8 V +2 %)", "supply vs absolute maximum (EEE 0.9)", 1.8 * 1.02, 2.4, "n/a", 0.90, "V")
row("Core regulator (LDO or buck, 1.5 A)", "output current", I_core, 1.5, 0.80, 0.80, "A")
row("SEL P-MOSFET", "V_DS", 3.3 * 1.03, 20.0, 0.80, 0.75, "V")
row("SEL P-MOSFET", "I_D at trip (2 x nominal)", 2 * I33_B, 5.0, 0.75, 0.75, "A")
row("Sense resistor 20 mOhm", "power at trip", (2 * I33_B) ** 2 * 0.020, 0.25, 0.50, 0.60, "W")
row("Decoupling capacitor 6.3 V X7R on 3.3 V", "DC voltage", 3.3 * 1.03, 6.3, 0.60, "needs >= 100 V rating (low-voltage rule, CDR style)", "V")
R["rows"] = rows
R["Tj_limit_C"] = min(110.0, 150 - 40)
R["ldo_margin_K"] = R["Tj_limit_C"] - R["ldo_Tj_C"]
(HERE / "results_ch13_derating.json").write_text(json.dumps(R, indent=1))
print(json.dumps({k: v for k, v in R.items() if k != "rows"}, indent=1))
for r in rows:
    print(r["part"], r["parameter"], r["stress"], r["ECSS_pass"], r["EEE_pass"])
