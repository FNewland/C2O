#!/usr/bin/env python3
"""D2 Chapter 13: verification planning and close-out -- every number the chapter quotes.

13A  A 30-line verification control document (VCD) for EOSAT-1: method mix, closure by
     review milestone, status at the acceptance review (AR), lines that close only with a
     deviation, a waiver, an operating constraint or an in-orbit verification.
13B  sim/tools/power_budget.py as continuous verification by analysis: runs the tool (or
     reads a cached JSON run), applies the tool's own gate (margin ratio >= 1.10 and no
     load-shed events in the 'nominal' profile) and the requirement's own case
     (SR-PWR-001 is written for 'nominal_imaging'), and reports the gap between the two.
13C  OR-001..OR-003 verified by demonstration: procedure count by family from
     procedure_index.yaml, separation timer and command-loss timer from the configs, and the
     static audit of the 73 cards (sim/tools/procedure_audit.py, run with its report
     redirected to a temporary folder so nothing in sim/ is written).
13D  Success-run (zero-failure) demonstration: n = ln(1 - C) / ln(R), with a binomial
     cross-check, used to argue what a demonstration can and cannot prove.
13E  Delta-V requirement closure by analysis: rocket equation at mean Isp, checked against the
     BOL-Isp limiting case.

Usage:  python3 ch13_verification.py [--cached PATH_TO_power_budget_json] [--json out.json]
Stdlib + numpy + PyYAML. Text CC BY 4.0, code MIT, as the series.
"""
import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
import datetime as dt
import importlib.util
import json
import math
import pathlib
import subprocess
import sys
import tempfile
from collections import Counter

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIM = ROOT / "sim"
CFG = SIM / "configs" / "eosat1"
G0 = 9.80665


def load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


ext = load(HERE / "d2_extensions.yaml")
MS = {k: dt.date.fromisoformat(str(v)) for k, v in ext["milestones"].items()}

# ----------------------------------------------------------------------------- 13A VCD
# Each line: id, level, method(s), stage at which the line is planned to close, status at
# AR, evidence. Stages: CDR (analysis/review closed on the design baseline), QR
# (qualification evidence: EM/FlatSat/PFM qualification tests), AR (acceptance of the PFM),
# ORR (operational validation on the simulator and ground segment), IOV (in-orbit
# verification at the CRR). Status at AR: closed, closed-RFD (deviation), closed-OPS
# (closed by an operating constraint carried to the flight operations manual), open-IOV
# (planned to close in orbit), open-NCR (a nonconformance or finding is open).
# [ASSUMPTION: the planned stage of each line is D2's verification plan (X-04, X-07).]
VCD = [
    ("MR-001",      "M",  "T,D", "IOV", "open-IOV",  "EM band test at QR; first light and calibration COM-011/012"),
    ("MR-002",      "M",  "A",   "CDR", "closed",    "orbit.yaml, mission.yaml; launch-provider orbit"),
    ("MR-003",      "M",  "A,R", "CDR", "closed",    "prop.yaml 2-yr dV budget; eps.yaml 3-yr EOL case"),
    ("SR-MASS-001", "S",  "I",   "AR",  "closed-RFD","PFM mass 12.38 kg > 12.00 kg; RFD and mission-specific allocation (X-02)"),
    ("SR-PWR-001",  "S",  "A,T", "AR",  "closed",    "power_budget.py worst beta; array illumination test at AR"),
    ("SR-PWR-002",  "S",  "A,R", "CDR", "closed-OPS","imaging duty <= 77.9 % rule in the flight operations manual"),
    ("SR-LNK-001",  "S",  "A,T", "AR",  "closed",    "link_budget_ladder.py; RF compatibility test with a station"),
    ("SR-DAT-001",  "S",  "A,D", "ORR", "closed",    "end-to-end data-flow test, image dump at 128 kbit/s"),
    ("SR-DV-001",   "S",  "A",   "CDR", "closed",    "rocket equation, capability 354.3 vs 65.76 m/s"),
    ("SR-EOL-001",  "S",  "A",   "CDR", "closed",    "prop.yaml decay analysis 4.2 yr at solar minimum"),
    ("SR-RED-001",  "S",  "R,I", "AR",  "closed",    "design review CDR; inspection of PFM harness"),
    ("SR-AOCS-001",  "S",  "A,T", "IOV", "open-IOV",  "AOCS simulation (CDR); sensor tests (QR); COM-003/005 in orbit"),
    ("SR-PL-001",  "S",  "A,T", "IOV", "open-IOV",  "payload.yaml geometry 33.4 m; EM optical test; first light"),
    ("SR-THM-001",  "S",  "A,T", "AR",  "open-NCR",  "tcs.yaml network; PFM thermal-vacuum; S2 findings open"),
    ("SR-LCH-001",  "S",  "T",   "AR",  "closed",    "PFM random vibration at protoflight level 8.19 grms (V1)"),
    ("SR-RAD-001",  "S",  "A",   "CDR", "closed",    "dose-depth analysis with 2.5 mm Al (D3)"),
    ("SR-WDG-001",  "SS", "I,T", "AR",  "open-NCR",  "obdh.yaml 30 s; manual states 10 s (S6/S7)"),
    ("SR-CLK-001",  "SS", "A,T", "AR",  "open-NCR",  "obdh.yaml 12 ppm; manual states < 1 ms/day (S6/S7)"),
    ("SR-FDIR-001", "S",  "T,D", "ORR", "closed",    "17 protection rules exercised on FlatSat and simulator"),
    ("SR-ITU-001",  "S",  "A",   "CDR", "open-NCR",  "S-band PFD vs ITU RR Article 21 (L1, S8 finding)"),
    ("SR-CDS-001",  "S",  "I,T", "AR",  "open-NCR",  "first transmission vs CDS 45-min rule (V2, V1 finding)"),
    ("SR-DRAG-001", "S",  "A",   "CDR", "open-NCR",  "drag area 0.07 m2 below 0.0827 m2 ram face (S5 finding)"),
    ("SR-PROP-001", "SS", "T,D", "ORR", "closed",    "arm interlocks: PFM functional test; simulator demonstration"),
    ("IR-EPS-001",  "I",  "T",   "QR",  "closed",    "FlatSat bus test 24.0-33.6 V at every user"),
    ("IR-PL-001",   "I",  "T",   "QR",  "closed",    "EM imager on FlatSat: 5.0 V rail, 5.5 / 2.4 W"),
    ("IR-TTC-001",  "I",  "T",   "AR",  "closed",    "PFM RF test, 2025.0 / 2200.0 MHz"),
    ("IR-GS-001",   "I",  "A",   "ORR", "closed",    "station acceptance data, G/T 18.5-22.0 dB/K"),
    ("OR-001",      "O",  "T,D", "ORR", "closed",    "separation-timer test (AR); LEOP simulation (ORR)"),
    ("OR-002",      "O",  "T,D", "ORR", "closed",    "command-loss switch: FlatSat test; simulator run 24 h"),
    ("OR-003",      "O",  "D",   "ORR", "closed",    "73 cards flown on the simulator; static audit, 0 findings"),
]
STAGES = ["SRR", "PDR", "CDR", "QR", "AR", "ORR", "CRR"]
STAGE_OF = {"CDR": "CDR", "QR": "QR", "AR": "AR", "ORR": "ORR", "IOV": "CRR"}


def vcd_numbers():
    n = len(VCD)
    meth_lines = Counter()
    for _, _, m, _, _, _ in VCD:
        for x in m.split(","):
            meth_lines[x] += 1
    multi = sum(1 for v in VCD if "," in v[2])
    status = Counter(v[4] for v in VCD)
    level = Counter(v[1] for v in VCD)
    # planned closure: line closes at its planned stage
    planned = {s: 0 for s in STAGES}
    for v in VCD:
        planned[STAGE_OF[v[3]]] += 1
    cum, c = {}, 0
    for s in STAGES:
        c += planned[s]
        cum[s] = c
    # achieved by AR: lines planned at or before AR and whose status at AR is a closure
    closed_states = {"closed", "closed-RFD", "closed-OPS"}
    order = {s: i for i, s in enumerate(STAGES)}
    ach = {s: 0 for s in STAGES}
    for v in VCD:
        st = STAGE_OF[v[3]]
        if v[4] in closed_states:
            ach[st] += 1
    achieved_cum, c = {}, 0
    for s in STAGES:
        if order[s] <= order["AR"]:
            c += ach[s]
            achieved_cum[s] = c
    closed_at_ar = sum(1 for v in VCD if v[4] in closed_states and order[STAGE_OF[v[3]]] <= order["AR"])
    planned_by_ar = cum["AR"]
    # check: every line counted once
    assert sum(planned.values()) == n
    assert sum(status.values()) == n
    return {
        "n": n,
        "methods_lines": dict(meth_lines),
        "multi_method_lines": multi,
        "level": dict(level),
        "status_at_AR": dict(status),
        "planned_per_stage": planned,
        "planned_cum": cum,
        "achieved_cum_to_AR": achieved_cum,
        "planned_by_AR": planned_by_ar,
        "closed_by_AR": closed_at_ar,
        "closed_by_AR_pct": 100.0 * closed_at_ar / planned_by_ar,
        "open_ncr_ids": [v[0] for v in VCD if v[4] == "open-NCR"],
        "open_iov_ids": [v[0] for v in VCD if v[4] == "open-IOV"],
        "closed_special": {k: [v[0] for v in VCD if v[4] == k] for k in ("closed-RFD", "closed-OPS")},
        "milestone_dates": {s: MS[s].isoformat() for s in STAGES},
    }


# ----------------------------------------------------------------------------- 13B power
def power_numbers(cached):
    if cached:
        raw = json.loads(pathlib.Path(cached).read_text(encoding="utf-8"))
        if "output" in raw:
            txt, rc = json.dumps(raw["output"]), raw["exit_status"]
        else:
            txt, rc = json.dumps(raw), None
    else:
        p = subprocess.run([sys.executable, str(SIM / "tools" / "power_budget.py"),
                            "--profile", "all", "--report", "json"],
                           capture_output=True, text=True, cwd=str(SIM))
        txt, rc = p.stdout, p.returncode
        (HERE / "ch13_power_budget_run.json").write_text(
            json.dumps({"exit_status": rc, "date": dt.date.today().isoformat(), "output": json.loads(txt)}, indent=1),
            encoding="utf-8")
    d = json.loads(txt)
    rows = []
    for case, runs in d["results"].items():
        for r in runs:
            rows.append({"case": case, "profile": r["profile"], "gen_w": r["gen_avg_w"],
                         "load_w": r["load_avg_w"], "ratio": r["margin_ratio"],
                         "shed": r["shed_events"], "soc_min": r["soc_min"]})
    # the tool's own gate
    gate_fail = [r for r in rows if r["profile"] == "nominal" and (r["ratio"] < 1.10 or r["shed"] > 0)]
    tool_gate_pass = not gate_fail
    # the requirement's case
    req_rows = [r for r in rows if r["profile"] == "nominal_imaging"]
    req_pass = all(r["ratio"] >= 1.10 and r["shed"] == 0 for r in req_rows)
    worst_req = min(req_rows, key=lambda r: r["ratio"])
    nominal_rows = [r for r in rows if r["profile"] == "nominal"]
    worst_nom = min(nominal_rows, key=lambda r: r["ratio"])
    cont = [r for r in rows if r["profile"] == "imaging_continuous"]
    duty = d["sustainable_imaging_duty"]
    # independent check: margin ratio = gen/load recomputed
    for r in rows:
        assert abs(r["ratio"] - r["gen_w"] / r["load_w"]) < 1e-9
    # second check: the design duty is the linear interpolation the tool documents
    wb = [x for x in duty if x["case"].startswith("worst")][0]
    nom_wb = [r for r in rows if r["case"].startswith("worst") and r["profile"] == "nominal"][0]
    cont_wb = [r for r in rows if r["case"].startswith("worst") and r["profile"] == "imaging_continuous"][0]
    duty_check = 100 * (nom_wb["gen_w"] / 1.10 - nom_wb["load_w"]) / (cont_wb["load_w"] - nom_wb["load_w"])
    assert abs(duty_check - wb["design_pct"]) < 1e-6
    return {"tool_exit_status": rc, "tool_gate_pass": tool_gate_pass, "requirement_case_pass": req_pass,
            "worst_nominal": worst_nom, "worst_nominal_imaging": worst_req,
            "continuous": cont, "duty": duty, "rows": rows,
            "contact": d["contact_stats"]}


# ----------------------------------------------------------------------------- 13C ops
def ops_numbers():
    idx = load(CFG / "procedures" / "procedure_index.yaml")["procedures"]
    fam = Counter(p["category"] for p in idx)
    sim = load(CFG / "simulation.yaml")
    ttc = load(CFG / "subsystems" / "ttc.yaml")
    sep = sim["phases"]["separation_timer_s"]
    cmdloss = ttc["cmd_loss_switch_timeout_s"]
    # static audit, report redirected to a temp dir
    spec = importlib.util.spec_from_file_location("procedure_audit", SIM / "tools" / "procedure_audit.py")
    mod = importlib.util.module_from_spec(spec)
    sys_argv = sys.argv
    sys.argv = ["procedure_audit.py"]
    findings = None
    scanned = None
    sys.modules["procedure_audit"] = mod
    try:
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as td:
            mod.OUT_DIR = pathlib.Path(td)
            import contextlib, io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                try:
                    mod.main()
                except SystemExit:
                    pass
            out = buf.getvalue()
        for line in out.splitlines():
            if line.startswith("Scanned"):
                scanned = int(line.split()[1])
            if line.startswith("Findings:"):
                findings = int(line.split()[1])
    finally:
        sys.argv = sys_argv
    cds_rule_s = 45 * 60      # CDS Rev 14.1 45-minute rule (series baseline: V2/V1 finding)
    return {"procedures": len(idx), "by_family": dict(fam), "separation_timer_s": sep,
            "separation_timer_min": sep / 60.0, "cmd_loss_timeout_s": cmdloss,
            "cmd_loss_timeout_h": cmdloss / 3600.0, "audit_scanned": scanned,
            "audit_findings": findings, "cds_rule_s": cds_rule_s,
            "sep_minus_cds_s": sep - cds_rule_s}


# ----------------------------------------------------------------------------- 13D success run
def success_run():
    out = []
    for R, C in [(0.90, 0.90), (0.95, 0.90), (0.99, 0.90), (0.90, 0.50)]:
        n_exact = math.log(1 - C) / math.log(R)
        n = math.ceil(n_exact - 1e-12)
        # binomial check: probability of n successes in n trials if true reliability = R
        p_all = R ** n
        assert p_all <= 1 - C + 1e-12
        assert R ** (n - 1) > 1 - C
        out.append({"R": R, "C": C, "n_exact": n_exact, "n": n, "R_pow_n": p_all})
    # what 5 successful demonstrations prove at 90 % confidence: R_L = (1-C)^(1/n)
    rl5 = (1 - 0.90) ** (1 / 5)
    rl1 = (1 - 0.90) ** (1 / 1)
    return {"table": out, "RL_5_at_90": rl5, "RL_1_at_90": rl1}


# ----------------------------------------------------------------------------- 13E dV
def dv_numbers():
    prop = load(CFG / "subsystems" / "prop.yaml")
    md = prop["sc_dry_mass_kg"]
    mp = prop["propellant_mass_kg"]
    isp = prop["isp_s"]
    cap = isp * G0 * math.log((md + mp) / md)
    res = prop["residual_propellant_kg"]
    cap_res = isp * G0 * math.log((md + mp) / (md + res))     # limiting case: the 19 g residual unusable
    req = 65.76                                                # SR-DV-001 (prop.yaml TOTAL REQUIRED)
    # second method: small-mass-ratio expansion dv ~ Isp g0 (mp/md)(1 - mp/(2 md))
    x = mp / md
    approx = isp * G0 * (x - x * x / 2 + x ** 3 / 3)
    assert abs(approx - cap) < 0.01
    return {"cap": cap, "cap_above_residual": cap_res, "required": req,
            "margin": cap - req, "margin_pct_of_req": 100 * (cap - req) / req, "series_check": approx}


def problems():
    """Numerical answers to the chapter's problems."""
    due = 180 - 44
    closed = 112 + 9 + 4
    p3 = {"due": due, "closed": closed, "closed_pct": 100 * closed / due, "departures_pct": 100 * 13 / closed}
    p4 = {"db_headroom": 26 - 3}
    n7 = math.log(1 - 0.90) / math.log(0.98)
    return {"P13.3": p3, "P13.4": p4, "P13.7": {"n_exact": n7, "n": math.ceil(n7)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cached")
    ap.add_argument("--json", default=str(HERE / "ch13_results.json"))
    a = ap.parse_args()
    res = {"date": dt.date.today().isoformat(), "vcd": vcd_numbers(), "power": power_numbers(a.cached),
           "ops": ops_numbers(), "success_run": success_run(), "dv": dv_numbers(), "problems": problems()}
    v = res["vcd"]
    print("13A VCD lines", v["n"], "levels", v["level"])
    print("    methods (lines using each)", v["methods_lines"], "multi-method", v["multi_method_lines"])
    print("    status at AR", v["status_at_AR"])
    print("    planned per stage", v["planned_per_stage"], "cum", v["planned_cum"])
    print("    achieved cum to AR", v["achieved_cum_to_AR"])
    print(f"    closed by AR {v['closed_by_AR']} of {v['planned_by_AR']} planned = {v['closed_by_AR_pct']:.1f} %")
    print("    open NCR", v["open_ncr_ids"]); print("    open IOV", v["open_iov_ids"]); print("    special", v["closed_special"])
    p = res["power"]
    print("13B tool exit status", p["tool_exit_status"], "tool gate pass", p["tool_gate_pass"],
          "requirement case pass", p["requirement_case_pass"])
    wn, wi = p["worst_nominal"], p["worst_nominal_imaging"]
    print(f"    worst nominal: {wn['case']} gen {wn['gen_w']:.1f} load {wn['load_w']:.2f} ratio {wn['ratio']:.2f}")
    print(f"    worst nominal_imaging: {wi['case']} gen {wi['gen_w']:.1f} load {wi['load_w']:.2f} ratio {wi['ratio']:.2f}")
    for r in p["continuous"]:
        print(f"    continuous: {r['case']} load {r['load_w']:.2f} ratio {r['ratio']:.3f} shed {r['shed']} socmin {r['soc_min']:.1f}")
    for d in p["duty"]:
        print(f"    duty {d['case']}: design {d['design_pct']:.1f} % breakeven {d['breakeven_pct']:.1f} %")
    for r in p["rows"]:
        print(f"      {r['case'][:10]} {r['profile']:<20} gen {r['gen_w']:.2f} load {r['load_w']:.2f} ratio {r['ratio']:.3f} shed {r['shed']} soc {r['soc_min']:.1f}")
    o = res["ops"]
    print("13C procedures", o["procedures"], o["by_family"], "sep timer", o["separation_timer_s"], "s",
          "cmd loss", o["cmd_loss_timeout_h"], "h", "audit scanned", o["audit_scanned"], "findings", o["audit_findings"],
          "sep - CDS 45 min", o["sep_minus_cds_s"], "s")
    s = res["success_run"]
    for t in s["table"]:
        print(f"13D R={t['R']} C={t['C']}: n={t['n_exact']:.2f} -> {t['n']}  (R^n={t['R_pow_n']:.4f})")
    print(f"    R_L after 5 successes at 90 %: {s['RL_5_at_90']:.3f}; after 1: {s['RL_1_at_90']:.3f}")
    d = res["dv"]
    print(f"13E dV cap {d['cap']:.1f} (above the residual {d['cap_above_residual']:.1f}) req {d['required']} "
          f"margin {d['margin']:.1f} m/s ({d['margin_pct_of_req']:.1f} %) series {d['series_check']:.2f}")
    print("Problems", res["problems"])
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)


if __name__ == "__main__":
    main()
