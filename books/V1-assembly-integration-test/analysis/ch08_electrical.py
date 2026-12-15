"""Chapter 8 numbers: sequential power-on current profile, line over-current margins, harness drop and EGSE
current limits, CPT coverage from the 13 commissioning procedures, operating-hours budget.

Run:  python3 books/V1-assembly-integration-test/analysis/ch08_electrical.py
"""
import re, math, json
from v1b_common import load, limit, Log, EOSAT1, OUT

L = Log(8, "ch08_electrical.py", "Electrical integration and functional tests")
eps = load("subsystems/eps.yaml")
aocs = load("subsystems/aocs.yaml")
sim = load("simulation.yaml")
modes = aocs["control"]["modes"]
V_nom, V_min, V_cap = eps["battery"]["voltage_nom"], eps["battery"]["soc_0_v"], 33.4

P = {"obc": eps["obc_power_w"], "rx": eps["transponder_rx_power_w"], "tx_low": eps["transponder_power_w"],
     "tx_high": eps["transponder_hi_power_w"], "pl_stby": eps["payload_standby_power_w"], "pl_img": eps["payload_power_w"],
     "cooler": eps["fpa_cooler_power_w"], "htr_bat": sim["eps"]["line_power_w"]["htr_bat"], "htr_obc": sim["eps"]["line_power_w"]["htr_obc"]}

# ------------------------------------------------------------------ ground power-on sequence (LEOP-007 order, then COM order)
seq = [
    ("0", "Separation switches released: OBC + S-band receiver (non-switchable)", {"obc": P["obc"], "rx": P["rx"]}),
    ("1", "TX on, LOW tier into RF load (LEOP-004 state)", {"tx": P["tx_low"]}),
    ("2", "AOCS suite line on, AOCS MODE_OFF (LEOP-007 step 3)", {"aocs": modes["OFF"]["power_w"]}),
    ("3", "DETUMBLE commanded (LEOP-007 step 5)", {"aocs": modes["DETUMBLE"]["power_w"]}),
    ("4", "Wheels enabled, NOMINAL (COM-004)", {"aocs": modes["NOMINAL"]["power_w"]}),
    ("5", "Payload line on, STANDBY (COM-009)", {"pl": P["pl_stby"]}),
    ("6", "FPA cooler on (COM-010)", {"cooler": P["cooler"]}),
    ("7", "FINE_POINT (COM-012 step 1)", {"aocs": modes["FINE_POINT"]["power_w"]}),
    ("8", "Payload IMAGING (COM-012 step 4)", {"pl": P["pl_img"]}),
    ("9", "TX HIGH tier for dump (COM-012 step 8)", {"tx": P["tx_high"]}),
]
state, profile = {}, []
for sid, desc, upd in seq:
    state.update(upd)
    Pt = sum(state.values())
    profile.append({"step": sid, "desc": desc, "P_W": Pt, "I_nom_A": Pt / V_nom, "I_min_A": Pt / V_min, "I_cap_A": Pt / V_cap})
for p in profile:
    L.add(f"C8.1.{p['step']}", f"Step {p['step']}: {p['desc']}", f"{p['P_W']:.1f} W / {p['I_nom_A']:.3f} A", "",
          "eps.yaml, aocs.yaml control.modes, at 28.8 V", f"I at 24.0 V {p['I_min_A']:.3f} A; at 33.4 V {p['I_cap_A']:.3f} A", "calculated")
(OUT / "ch08_profile.json").write_text(json.dumps(profile, indent=1))
steady = P["obc"] + P["rx"] + P["tx_low"] + modes["NOMINAL"]["power_w"] + P["pl_stby"]
L.add("C8.2", "Steady NOMINAL ground configuration (TX LOW continuous, payload STANDBY)", steady, "W",
      "6.0 + 1.5 + 5.0 + 9.0 + 2.4", "power_budget.py nominal orbit-average 22.6 W with TX duty 3.77 W: 23.9 − (5.0 − 3.77) = 22.67 W", fmt="{:.1f}")
L.add("C8.3", "Peak ground load (step 9) relative to the 28.8 W sizing load in eps.yaml", profile[-1]["P_W"] / 28.8, "–",
      "C8.1.9 / 28.8 W", "–", fmt="{:.2f}")
step_tol = 0.10   # pass band on each current step [ASSUMPTION]
L.add("C8.4", "Pass band on the step-0 current at 28.8 V (±10 % of power, telemetry or EGSE ammeter)",
      f"{profile[0]['I_nom_A']*(1-step_tol):.3f} – {profile[0]['I_nom_A']*(1+step_tol):.3f}", "A", "[ASSUMPTION: ±10 %]", "–", "calculated")

# ------------------------------------------------------------------ line over-current margins at 24.0 V (worst current)
lines = [("OBC", 0x0118, P["obc"]), ("TTC RX", 0x0119, P["rx"]), ("TTC TX (HIGH)", 0x011A, P["tx_high"]),
         ("Payload (IMAGING)", 0x011B, P["pl_img"]), ("FPA cooler", 0x011C, P["cooler"]), ("Battery heater", 0x011D, P["htr_bat"]),
         ("OBC heater", 0x011E, P["htr_obc"]), ("AOCS suite (FINE_POINT)", 0x011F, modes["FINE_POINT"]["power_w"])]
tab = []
for name, pid, pw in lines:
    lim = limit(pid)
    I = pw / V_min
    tab.append((name, pw, I, lim["yellow_high"], lim["red_high"], lim["yellow_high"] / I - 1))
    L.add(f"C8.5.{pid-0x0118}", f"{name}: current at 24.0 V vs yellow / red high", f"{I:.3f} vs {lim['yellow_high']} / {lim['red_high']}", "A",
          f"{pw} W; limits.yaml {hex(pid)}", f"margin to yellow {lim['yellow_high']/I-1:+.0%}", "calculated")
worst = min(tab, key=lambda r: r[5])
V_safe = sim["eps"]["bus_protection"]["eps_safe_v"]
aocs_lim = limit(0x011F)["yellow_high"]
L.add("C8.6b", "AOCS suite FINE_POINT margin to yellow at the 27.7 V EPS-safe bus level", aocs_lim / (modes["FINE_POINT"]["power_w"] / V_safe) - 1, "–",
      "simulation.yaml eps_safe_v 27.7 V", "15 W / 27.7 V = 0.542 A", fmt="{:+.0%}")
L.add("C8.6", "Smallest margin of worst-case line current to its yellow-high", f"{worst[0]}: {worst[5]:+.0%}", "",
      "C8.5", "–", "calculated")
(OUT / "ch08_lines.json").write_text(json.dumps(tab, indent=1))

# ------------------------------------------------------------------ harness drop and EGSE current limit
rho_cu = 1.72e-8
d24 = 0.0050 * 0.0254 * 92 ** ((36 - 24) / 39)   # AWG formula, m
A24 = math.pi * d24**2 / 4
R24 = rho_cu / A24
L.add("C8.7", "Resistance of AWG 24 copper", R24 * 1000, "mΩ/m", "ρ 1.72e-8 Ω m; AWG diameter law", "tables quote ≈ 84 mΩ/m", fmt="{:.1f}")
I_tx = P["tx_high"] / V_min
drop = I_tx * R24 * 2 * 0.5
L.add("C8.8", "Round-trip drop, 0.5 m AWG 24 pair, TX HIGH at 24.0 V", drop * 1000, "mV", "C8.7, 0.458 A", "I R", fmt="{:.0f}")
ilim = 1.2 * profile[-1]["P_W"] / V_min
L.add("C8.9", "EGSE supply current limit for the full-load step (120 % of 54.0 W at 24.0 V)", ilim, "A", "C8.1.9", "–", fmt="{:.2f}")
ilim0 = 1.2 * profile[0]["P_W"] / V_min
L.add("C8.10", "EGSE current limit for first power-on (120 % of step 0 at 24.0 V)", ilim0, "A", "C8.1.0", "a short draws the limit, not the supply's full rating", fmt="{:.3f}")

# ------------------------------------------------------------------ CPT coverage from commissioning procedures
tags = {
    "eps_checkout.md": "GGSSSSG", "tcs_verification.md": "GSSGGGGG", "aocs_sensor_calibration.md": "GGSSGGGGGS",
    "aocs_actuator_checkout.md": "GSGGGGGGSG", "aocs_mode_transitions.md": "SSSSSSSG", "ttc_link_verification.md": "GGOGGGGGGOGG",
    "obdh_checkout.md": "GGGGGGGGG", "fdir_configuration.md": "GGGGG", "payload_power_on.md": "GGGGGGGGG",
    "fpa_cooler_activation.md": "GGGSSSSOG", "payload_calibration.md": "GGGSGGOOOGG", "first_light.md": "SSSGSGGGO",
    "adcs_commissioning.md": "GGGSO"}
tot = {"G": 0, "S": 0, "O": 0}; tc_n = {"G": 0, "S": 0, "O": 0}; v_n = {"G": 0, "S": 0, "O": 0}
per_proc = []
for f, tg in tags.items():
    t = (EOSAT1 / "procedures" / "commissioning" / f).read_text(encoding="utf-8")
    pid = re.match(r"# (COM-\d+)", t).group(1)
    body = t.split("## Procedure Steps")[1] if "## Procedure Steps" in t else t
    for stop in ("## Off-Nominal", "## Exit", "## Post"):
        body = body.split(stop)[0]
    parts = re.split(r"(?m)^### Step [^\n]*\n", body)[1:]
    assert len(parts) == len(tg), (f, len(parts), len(tg))
    row = {"id": pid, "G": 0, "S": 0, "O": 0}
    for blk, c in zip(parts, tg):
        tot[c] += 1; row[c] += 1
        tc_n[c] += len(re.findall(r"(?m)^\*\*TC:\*\*", blk))
        v_n[c] += len(re.findall(r"(?m)^\*\*Verify:\*\*", blk))
    per_proc.append(row)
per_proc.sort(key=lambda r: int(r["id"][4:]))
(OUT / "ch08_cpt.json").write_text(json.dumps(per_proc, indent=1))
nsteps = sum(tot.values())
L.add("C8.11", "Commissioning steps in COM-001…COM-013", nsteps, "", "13 procedure files", "sum of per-procedure counts", fmt="{:d}")
L.add("C8.12", "Steps runnable on the bench / with stimulus / orbit only", f"{tot['G']} / {tot['S']} / {tot['O']}", "",
      "classification table in this script", f"shares {tot['G']/nsteps:.0%} / {tot['S']/nsteps:.0%} / {tot['O']/nsteps:.0%}", "calculated")
L.add("C8.13", "TC lines / Verify lines in ground-runnable steps (G + S)", f"{tc_n['G']+tc_n['S']} / {v_n['G']+v_n['S']}", "",
      "regex on **TC:** / **Verify:**", f"orbit-only steps hold {tc_n['O']} TC, {v_n['O']} verifies", "calculated")
t_tc, t_v, t_setup = 1.0, 0.5, 60.0   # min [ASSUMPTION]
t_cpt = (t_setup + t_tc * (tc_n["G"] + tc_n["S"]) + t_v * (v_n["G"] + v_n["S"])) / 60
L.add("C8.14", "Estimated CPT duration (setup 60 min, 1 min per TC, 0.5 min per verification)", t_cpt, "h",
      "[ASSUMPTION: unit times]", "order of a working day", fmt="{:.1f}")

# ------------------------------------------------------------------ operating-hours budget [ASSUMPTION schedule]
# TVAC chamber time from Chapter 10 (review 2026-12-03; was NUMBERS H4.8 104.7 h)
TVAC_H = json.loads((OUT.parent / "ch10_tvac.json").read_text(encoding="utf-8"))["T.campaign_4cyc_h"]["value"]
ops = [("Bench integration and safe-to-mate power-ons", 15 * 6.0), ("CPTs (4 off)", 4 * t_cpt),
       ("LPTs around vibration (6 off, 2 h)", 6 * 2.0), (f"TVAC powered (90 % of {TVAC_H:.0f} h)", 0.9 * TVAC_H),
       ("EMC and RF self-compatibility", 16.0), ("Deployment, mass properties, alignment", 8.0),
       ("System validation and end-to-end tests", 48.0), ("Launch-site checks", 6.0)]
tot_h = sum(h for _, h in ops)
for i, (n, h) in enumerate(ops, 1):
    L.add(f"C8.15.{i}", n, h, "h", "[ASSUMPTION: campaign schedule]", "–", fmt="{:.1f}")
L.add("C8.16", "Powered hours accumulated in the campaign", tot_h, "h", "sum C8.15", "GEVS 2.3.4 baseline 1000 h", fmt="{:.0f}")
L.add("C8.17", "Fraction of GEVS 1000 h baseline / 350 h failure-free window", f"{tot_h/1000:.2f} / {tot_h/350:.2f}", "–", "C8.16", "–", "calculated")
L.add("C8.18", "Hours in vacuum relative to GEVS 200 h in-vacuum share", 0.9 * TVAC_H / 200, "–", "C8.15.4", "–", fmt="{:.2f}")
L.add("C8.19", "Total with a 500 h elevated-temperature burn-in (GEVS App. B 2.3.4 option)", tot_h + 500, "h", "C8.16 + 500", "–", fmt="{:.0f}")

L.add("C8.7b", "Resistance of 0.5 m of AWG 24", R24 * 0.5 * 1000, "mΩ", "C8.7", "–", fmt="{:.0f}")
L.add("C8.14b", "CPT duration increase if each verification takes 1 min", 0.5 * (v_n["G"] + v_n["S"]) / 60, "h", "C8.13", "–", fmt="{:.1f}")
L.add("C8.18b", "Extra vacuum hours to reach the GEVS 200 h share", 200 - 0.9 * TVAC_H, "h", "C8.15.4", f"= {(200-0.9*TVAC_H)/24:.1f} days", fmt="{:.1f}")
# ------------------------------------------------------------------ problem answers
for j, step in ((2, 2), (3, 3)):
    pass
I_steps = [round(p["I_nom_A"], 3) for p in profile[:4]]
# ------------------------------------------------------------------ grounding classes, bus terminations, battery energy (2026-12-15)
def parallel(*r):
    return 1.0 / sum(1.0 / x for x in r)
L.add("C8.20", "Return to structure, link open, three RC-tied boards (510 kΩ, 510 kΩ, 1 MΩ)", parallel(510.0, 510.0, 1000.0), "kΩ",
      "published option-sheet examples [ISIS-EPS-OS, RL-RW-ICD]; illustrative stack", "limits: one board alone 510 kΩ; n equal boards R/n", fmt="{:.0f}")
L.add("C8.21", "CAN bus resistance, power off, two 120 Ω terminations", parallel(120.0, 120.0), "Ω", "120 Ω per termination (ISO 11898-2)",
      "three terminations would read 40 Ω", fmt="{:.0f}")
E_S3 = 3.5 * V_nom
L.add("C8.22", "Pack energy by S3's arithmetic / excess over the 100 Wh figure", f"{E_S3:.1f} / {E_S3 - 100.0:.1f}", "Wh",
      "3.5 Ah cell capacity (S3 Ch. 6) x eps.yaml voltage_nom; CP-6UCDS-1.0 §3.1.5 figure", f"eps.yaml capacity_wh {eps['battery']['capacity_wh']:.0f} Wh", "calculated")
L.add("C8.23", "State of charge at which 100.8 Wh stores 100 Wh", 100.0 / E_S3 * 100.0, "%", "C8.22", "below 100 %", fmt="{:.1f}")

L.add("P8.2", "Bus current after steps 0–3 at 28.8 V", " / ".join(f"{x:.3f}" for x in I_steps), "A", "C8.1", "–", "calculated")
b3 = profile[3]["I_nom_A"]
L.add("P8.2b", "Step-3 pass band at ±10 %", f"{b3*0.9:.3f} – {b3*1.1:.3f}", "A", "C8.1.3", "–", "calculated")
L.add("P8.2c", "Extra load implied by a 0.70 A reading at step 3", 0.70 * V_nom - profile[3]["P_W"], "W", "0.70 A × 28.8 V − 16.5 W", "–", fmt="{:.1f}")
L.add("P8.1", "TX LOW / RX line currents at 28.8 V", f"{P['tx_low']/V_nom:.3f} / {P['rx']/V_nom:.3f}", "A", "eps.yaml", "–", "calculated")
L.add("P8.5b", "Hours after a repair at 250 h within the campaign plan / extra needed for 100 h failure-free", f"{tot_h-250:.0f} / {100-(tot_h-250):.0f}", "h", "C8.16", "–", "calculated")
L.add("P8.7", "FPA cooler current at 27.7 V / margin to 0.8 A yellow", f"{P['cooler']/V_safe:.3f} A / {0.8/(P['cooler']/V_safe)-1:+.0%}", "", "limits 0x011C", "–", "calculated")
L.add("P8.5", "Campaign hours without burn-in vs 1000 h", f"{tot_h:.0f} h ({tot_h/1000:.0%})", "", "C8.16", "–", "calculated")
lpt = (t_setup / 2 + 1.0 * 20 + 0.5 * 30) / 60
L.add("P8.6", "LPT with 20 TCs and 30 verifications, 30 min setup", lpt, "h", "unit times of C8.14", "< 2 h", fmt="{:.2f}")
L.write("Assumptions are marked in the Inputs column. Power values are configuration values; measured currents in AIT "
        "replace them.")
