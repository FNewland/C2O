#!/usr/bin/env python3
"""D2 Appendix A: the EOSAT-1 systems engineering data pack, generated from the volume's YAML
extensions and the chapters' result files (never typed by hand).

Reads analysis/d2_extensions.yaml, baseline_results.json (H1-H6) and the chapter results
ch05 (interfaces), ch09 (requirement counts), ch10 (risk register), ch13 (VCD), ch14 (ELR),
and writes analysis/appA_tables.md, whose tables Appendix A prints.

Usage:  python3 appA_datapack.py
"""
import datetime as dt
import json
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ext = yaml.safe_load(open(HERE / "d2_extensions.yaml", encoding="utf-8"))
base = json.load(open(HERE / "baseline_results.json", encoding="utf-8"))


def j(name):
    p = HERE / name
    return json.load(open(p, encoding="utf-8")) if p.exists() else None


out = []
w = out.append

# A.1 requirement baseline
r9 = j("ch09_results.json")
if r9:
    q = r9["9A_req"]
    w("**Table A.1** — EOSAT-1 requirement baseline by level (X-04), with allocation, method coverage and open TBD/TBC items at PDR.\n")
    w("| Level | Count |\n|---|---|")
    names = {"MR": "Mission (MR)", "SR": "System (SR)", "SSR": "Subsystem (SSR)", "IR": "Interface (IR)", "OR": "Operations (OR)"}
    for k, v in q["by_level"].items():
        w(f"| {names.get(k, k)} | {v} |")
    w(f"| **Total** | **{q['n']}** |")
    w(f"| System requirements allocated to subsystems | {q['sr_alloc_pct']:.1f} % |")
    w(f"| Requirements with a verification method | {q['method_pct']:.1f} % |")
    w(f"| Open TBD / TBC | {q['tbd']} / {q['tbc']} ({q['tbx_pct']:.1f} %) |\n")
    w("*[Source: analysis/ch09_reviews.py (9A); appA_datapack.py]*\n")

# A.1b seed set of Chapter 2 (parsed from the chapter script's output)
import re, subprocess, sys
o2 = subprocess.run([sys.executable, str(HERE / "ch02_requirements_metrics.py")], capture_output=True, text=True, cwd=str(HERE)).stdout
m1 = re.search(r"requirements: (\d+)\s+by level: (\{[^}]*\})", o2)
m2 = re.search(r"open TBD/TBC at SRR / PDR / CDR: (\d+) / (\d+) / (\d+)", o2)
m3 = re.search(r"upward trace coverage[^:]*: ([\d.]+) %", o2)
if m1 and m2:
    import ast
    lv = ast.literal_eval(m1.group(2))
    lvtxt = f"{lv['MR']} mission, {lv['SR']} system, {lv['SSR']} subsystem, {lv['IR']} interface and {lv['OR']} operations"
    w(f"Chapter 2 works with a seed set of {m1.group(1)} of these requirements ({lvtxt}); "
      f"its open TBD/TBC items fall from {m2.group(1)} at SRR to {m2.group(2)} at PDR and {m2.group(3)} at CDR, "
      f"and its upward trace coverage is {m3.group(1)} %. "
      "Table A.1 counts the full baseline that Chapter 9 reviews at PDR.\n")
    w("*[Source: analysis/ch02_requirements_metrics.py (2A); appA_datapack.py]*\n")

# A.2 interfaces
r5 = j("ch05_results.json")
if r5:
    reg = r5["N2"]["REG"]
    w(f"**Table A.2** — EOSAT-1 internal interface register ({len(reg)} interfaces): identifier, from, to, type and controlled parameter.\n")
    w("| ID | From | To | Type | Parameter | Source |\n|---|---|---|---|---|---|")
    for row in reg:
        w("| " + " | ".join(str(x) for x in row) + " |")
    w("\n*[Source: analysis/ch05_interfaces.py (N² register); appA_datapack.py]*\n")

# A.3 budgets by phase
h1, h2, h3 = base["H1"], base["H2"], base["H3"]
w("**Table A.3** — EOSAT-1 mass budget by phase (D1 Table 8.4 policy, X-03 categories) against the CDS 6U typical maximum of 12.00 kg.\n")
w("| Phase (review) | Dry MEV (kg) | System margin | Wet total (kg) | Margin against 12.00 kg |\n|---|---|---|---|---|")
rev = {"A": "A (SRR)", "B": "B (PDR)", "C": "C (CDR)", "D": "D (AR, measured)"}
for ph in h1["phases"]:
    w(f"| {rev[ph['phase']]} | {ph['mev_dry']:.2f} | {ph['sys_pct']} % | {ph['wet']:.2f} | {ph['margin_pct']:.1f} % |")
w(f"\nNode masses sum to {h1['sum_nodes']:.2f} kg against 12.0 kg dry; unallocated {h1['unallocated']:.2f} kg (X-01). "
  f"Equipment maturity allowance at Phase A/B: {h1['equipment_allowance_pct']:.1f} %.\n")
w("**Table A.4** — EOSAT-1 power and ΔV budgets.\n")
w("| Budget | Value |\n|---|---|")
w(f"| EOL orbit-average generation, worst beta | {h2['gen']:.1f} W |")
w(f"| Orbit-average load, nominal imaging | {h2['load']:.1f} W |")
w(f"| Power margin against capability / over load | {h2['margin_vs_capability_pct']:.1f} % / {h2['margin_over_load_pct']:.1f} % |")
w(f"| ΔV capability (iodine thruster, Isp {h3['isp']:.0f} s) | {h3['capability']:.1f} m/s |")
w(f"| ΔV required, EOSAT-1 rule / ESA rule | {h3['req_eosat']:.2f} / {h3['req_esa']:.2f} m/s |")
w(f"| ΔV margin, EOSAT-1 rule / ESA rule | {h3['capability']-h3['req_eosat']:+.1f} / {h3['capability']-h3['req_esa']:+.1f} m/s |")
w(f"| Thruster starts / firing time for the budget | {h3['starts']:.0f} (109 qualified) / {h3['firing_h']:.0f} h (1500 h rated) |")
w(f"| Power ratio, one arc per orbit, EOL worst beta | {h3['power_ratio']:.2f} (≥ 1.10 required) |")
r14 = j("ch14_results.json")
if r14:
    d = r14["dv"]
    w(f"| ΔV remaining at ELR (design drag) / reserve | {d['remaining_at_ELR']:.1f} / {d['reserve_rule']:.0f} m/s |")
    w(f"| Starts remaining at ELR (design drag) / reserve | {d['starts_at_ELR']:.0f} / {d['reserve_starts']} |")
w("\n*[Source: analysis/00_baseline_check.py (H1–H3); analysis/ch14_operations_eol.py; appA_datapack.py]*\n")

# A.5 risks
r10 = j("ch10_results.json")
if r10:
    titles = {"R-01": "Wet mass exceeds launch allocation", "R-02": "Start reserve eroded by drag above design case",
              "R-03": "Disposal lifetime > 5 yr under low solar activity", "R-04": "Imager TRL 5 at PDR delays CDR",
              "R-05": "Single-string magnetometer, gyros and propulsion", "R-06": "Continuous imaging drains battery (operator error)",
              "R-07": "Unverified on-board parameter change (Hitomi pattern)"}
    w("**Table A.5** — EOSAT-1 risk register at PDR (X-09; 5 × 5 scales of D1 §15.2).\n")
    w("| ID | Risk | L | C | Score | Band |\n|---|---|---|---|---|---|")
    for x in r10["10A_register"]:
        w(f"| {x['id']} | {titles.get(x['id'], '')} | {x['L']} | {x['C']} | {x['score']} | {x['band']} |")
    w("\n*[Source: X-09; analysis/ch10_risk_reserve.py (10A); appA_datapack.py]*\n")

# A.6 reviews
ms = {k: dt.date.fromisoformat(str(v)) for k, v in ext["milestones"].items()}
w("**Table A.6** — EOSAT-1 project schedule (X-07, back-planned from orbit.yaml `t0_epoch`).\n")
w("| Milestone | Date | Months from Phase B kick-off |\n|---|---|---|")
for k, v in ms.items():
    w(f"| {k.replace('KO_phaseB', 'Phase B kick-off')} | {v.isoformat()} | {(v - ms['KO_phaseB']).days / 30.4375:.1f} |")
w("\n*[Source: analysis/d2_extensions.yaml milestones; appA_datapack.py]*\n")

# A.7 cost
h4, h5 = base["H4"], base["H5"]
w("**Table A.7** — EOSAT-1 cost baseline and earned-value status (X-06, X-11; kCAD 2025; all lines assumptions).\n")
w("| Quantity | Value |\n|---|---|")
w(f"| Bottom-up hardware / total to end of operations | {h4['hw']} / {h4['total']} kCAD |")
w(f"| Monte Carlo P50 / P70 / P80 | {h4['p50']:.0f} / {h4['p70']:.0f} / {h4['p80']:.0f} kCAD |")
w(f"| D1 mass-CER total for the same 7 lines / bottom-up | {h4['cer_total']:.0f} / {h4['bu_same_lines']} kCAD (ratio {h4['cer_ratio']:.1f}) |")
w(f"| EVM at month 15: CPI / SPI / EAC (BAC/CPI) | {h5['cpi']:.3f} / {h5['spi']:.3f} / {h5['eac_cpi']:.0f} kCAD |")
w("\n*[Source: analysis/00_baseline_check.py (H4, H5); appA_datapack.py]*\n")

# A.8 VCD summary
r13 = j("ch13_results.json")
if r13:
    v = r13["vcd"]
    w("**Table A.8** — EOSAT-1 VCD sample (30 lines) at the acceptance review.\n")
    w("| Quantity | Value |\n|---|---|")
    w(f"| Lines due by AR / closed | {v['planned_by_AR']} / {v['closed_by_AR']} ({v['closed_by_AR_pct']:.1f} %) |")
    w(f"| Closed with RFD / by operating rule | {', '.join(v['closed_special']['closed-RFD'])} / {', '.join(v['closed_special']['closed-OPS'])} |")
    w(f"| Open (nonconformance or finding) | {', '.join(v['open_ncr_ids'])} |")
    w(f"| Planned for in-orbit verification | {', '.join(v['open_iov_ids'])} |")
    w("\n*[Source: analysis/ch13_verification.py (13A); appA_datapack.py]*\n")

txt = "\n".join(out).replace("| -", "| −").replace("/ -", "/ −")
(HERE / "appA_tables.md").write_text(txt, encoding="utf-8")
print(txt)
