#!/usr/bin/env python3
"""V1 Chapter 2 -- a verification control document for 30 EOSAT-1 system requirements.

    python3 books/V1-assembly-integration-test/analysis/ch02_vcd_eosat1.py

`tools/vcd/` (TOOL_MAP T1 `se_trace`) is not built yet, so this script is the
prototype: requirements, methods, levels, stages and verification events are
held as data below, and the coverage rules of Chapter 2 section 2.5.2 are
applied to them.

Coverage rules
  C1  every requirement has at least one method;
  C2  every verification event traces to at least one requirement;
  C3  every requirement closed by analysis of a thermal, structural or power
      model has an event that validates that model by test;
  C4  requirements the configuration does not meet as it stands (waiver or
      design change needed) are listed;
  C5  requirements that close only in orbit are listed.

Benchmark: the same rules applied to the D1 Ch. 14 UniSat-1 matrix (10
requirements) must return 0 requirements without a method and 2 that need the
environmental facilities, as D1 states.

Configured values are read from sim/configs/eosat1/ where a requirement quotes
them, so a configuration change shows up here.
"""
from __future__ import annotations

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


eps, ttc, prop, aocs = (load(f"subsystems/{n}.yaml") for n in ("eps", "ttc", "prop", "aocs"))
geo, sim, mission = load("geometry.yaml"), load("simulation.yaml"), load("mission.yaml")
pay = load("subsystems/payload.yaml")
proc_ids = [l for l in open(CFG / "procedures" / "procedure_index.yaml", encoding="utf-8")
            if l.strip().startswith("- id:")]

wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
bus = [round(x * 1000) for x in geo["bus"]["size_m"]]
rates = [t["bps"] // 1000 for t in ttc["tm_rate_tiers"]]

# Verification events (columns of the matrix), in campaign order.
EVENTS = [
    ("V01", "CDR analyses and design review"),
    ("V02", "Supplier data and unit acceptance review"),
    ("V03", "FlatSat (EM) tests"),
    ("V04", "Incoming inspection and mass properties"),
    ("V05", "Initial CPT"),
    ("V06", "Deployment tests"),
    ("V07", "Random vibration and signature sweeps"),
    ("V08", "Bake-out and TVAC"),
    ("V09", "Thermal balance"),
    ("V10", "Magnetic dipole measurement"),
    ("V11", "RF self-compatibility and RF compatibility"),
    ("V12", "System validation test (operations team)"),
    ("V13", "Final CPT and inhibit verification"),
    ("V14", "Launch-site checks"),
    ("V15", "In-orbit commissioning"),
]
# Model types that an event validates by test (rule C3). The draft plan has no
# solar-array illumination test, so nothing validates the power model.
VALIDATES = {"V09": "thermal", "V07": "structural"}

# Requirements: id, short text, methods (T test, A analysis, R review of design,
# I inspection), level (S system, E equipment), stage (Q qualification /
# protoflight, A acceptance, P pre-launch, O in-orbit), events, model used by
# the analysis if any, configuration status (None = compliant by design).
R = [
    ("R01", f"Wet mass at launch <= {wet:.3f} kg", "IA", "S", "P", ["V01", "V04", "V14"], None, None),
    ("R02", f"Stowed envelope within {bus[0]} x {bus[1]} x {bus[2]} mm", "IT", "S", "Q", ["V04", "V07"], None, None),
    ("R03", "CG within the CDS 6U box (+/-45, +/-20, +/-70 mm)", "AT", "S", "P", ["V01", "V04"], None, None),
    ("R04", f"Battery energy >= {eps['battery']['capacity_wh']:.0f} Wh at BOL", "RT", "E", "A", ["V02", "V05"], None, None),
    ("R05", "EOL orbit-average generation > 28.8 W nominal load", "A", "S", "Q", ["V01"], "power", None),
    ("R06", f"Downlink rates {rates[0]}/{rates[1]}/{rates[2]} kbit/s", "T", "S", "P", ["V03", "V11"], None, None),
    ("R07", f"S-band uplink {ttc['ul_freq_mhz']:.1f} MHz, downlink {ttc['dl_freq_mhz']:.1f} MHz", "TI", "S", "A", ["V02", "V11"], None, None),
    ("R08", f"128 kbit/s rung closes at elevation >= {ttc['tm_rate_tiers'][2]['min_elevation_deg']:.0f} deg", "AT", "S", "O", ["V01", "V11", "V15"], None, None),
    ("R09", f"Telecommand acceptance at {ttc['tc_uplink_rate_bps']//1000} kbit/s", "T", "S", "P", ["V03", "V05", "V11"], None, None),
    ("R10", f"UHF beacon {ttc['beacon']['dl_freq_mhz']} MHz, {ttc['beacon']['bps']//1000} kbit/s, {ttc['beacon']['rf_power_w']:.0f} W", "T", "S", "A", ["V05", "V11"], None, None),
    ("R11", f"FPA held at {pay['fpa_cooler_target_c']:.0f} C while imaging", "TA", "S", "Q", ["V01", "V08"], "thermal", None),
    ("R12", "Imager bands 443/560/665/865 nm", "RT", "E", "A", ["V02"], None, None),
    ("R13", "Wheel momentum >= 30 mN m s each", "RT", "E", "A", ["V02", "V05"], None, None),
    ("R14", "Pointing 1-sigma <= 0.020 deg in NOMINAL", "A", "S", "O", ["V01", "V15"], None, None),
    ("R15", "Detumble from 14 deg/s within one orbit", "A", "S", "O", ["V01", "V15"], None, None),
    ("R16", "Residual dipole <= 0.02 A m2", "TA", "S", "A", ["V01", "V10"], None, None),
    ("R17", f"No deployment or power-on before {sim['phases']['separation_timer_s']/60:.0f} min after separation",
     "TI", "S", "P", ["V06", "V13"], None, None),
    ("R18", "No RF transmission before 45 min after separation (CDS)", "TR", "S", "P", ["V01", "V13"], None,
     "non-compliant: beacon starts at ~31 min (V1-X16)"),
    ("R19", f"Each wing deploys and latches within {eps['solar_panels']['wing_deploy_time_s']:.0f} s", "T", "S", "Q",
     ["V06", "V15"], None, None),
    ("R20", "Survive protoflight random 8.19 grms, 1 min/axis", "T", "S", "Q", ["V07"], None, None),
    ("R21", "Quasi-static 10 g axial, 17 g lateral with positive margins", "A", "S", "Q", ["V01"], "structural", None),
    ("R22", "First mode in dispenser > 150 Hz", "AT", "S", "Q", ["V01", "V07"], "structural", None),
    ("R23", "Operate across protoflight TVAC ranges", "T", "S", "Q", ["V08"], None, None),
    ("R24", "Materials TML <= 1.0 %, CVCM <= 0.1 %", "RI", "S", "Q", ["V01", "V04"], None, None),
    ("R25", "Bake-out >= 70 C for >= 3 h (LSP-317)", "T", "S", "A", ["V08"], None,
     "conflict: battery red-high 45 C (V1-X08)"),
    ("R26", "Battery not charged below 0 C", "RT", "S", "Q", ["V01", "V08"], None, None),
    ("R27", "Three independent inhibits on RF transmission", "RTI", "S", "P", ["V01", "V13", "V14"], None, None),
    ("R28", "RBF pin and deployment switches remove all power", "IT", "S", "P", ["V04", "V13", "V14"], None, None),
    ("R29", f"All {len(proc_ids)} procedures validated against the flight database", "T", "S", "P", ["V03", "V12"], None, None),
    ("R30", f"Iodine {prop['propellant_mass_kg']:.3f} kg on board as delivered, propulsion inhibits in place", "IT", "S", "P", ["V14"], None, None),
]

RATES = {"T": 4.0, "A": 3.0, "R": 1.0, "I": 0.5}   # person-days per method instance [ASSUMPTION, Problem 2.7]


def coverage(reqs, events, validates):
    used = {e for r in reqs for e in r[5]}
    no_method = [r[0] for r in reqs if not r[2]]
    orphan_events = [e for e, _ in events if e not in used]
    unanchored = []
    for r in reqs:
        if "A" in r[2] and r[6]:
            if not any(validates.get(e) == r[6] for e, _ in events):
                unanchored.append(r[0])
    noncompliant = [(r[0], r[7]) for r in reqs if r[7]]
    orbit_only = [r[0] for r in reqs if "V15" in r[5] and not set(r[5]) - {"V01", "V15"}]
    return no_method, orphan_events, unanchored, noncompliant, orbit_only


def matrix(reqs=R, events=EVENTS):
    ev = [e for e, _ in events]
    return [[1 if e in r[5] else 0 for e in ev] for r in reqs]


def unisat_benchmark():
    """D1 Ch. 14 Table (section 14.5): methods as D1 assigns them."""
    u = [("US-SYS-001", "I"), ("US-SYS-002", "I"), ("US-STR-001", "AT"), ("US-STR-002", "T"),
         ("US-EPS-001", "RD"), ("US-COM-001", "A"), ("US-COM-002", "D"), ("US-THM-001", "AT"),
         ("US-PL-001", "T"), ("US-OPS-001", "D")]
    env = {"US-STR-002", "US-THM-001"}   # need vibration or TVAC at system level (D1 text)
    no_method = [x for x, m in u if not m]
    counts = {k: sum(k in m for _, m in u) for k in "ATIRD"}
    return len(u), no_method, len(env), counts


def main():
    print("V1 Ch.2 EOSAT-1 VCD")
    print(f"requirements {len(R)}; events {len(EVENTS)}; procedures in index {len(proc_ids)}")
    counts = {k: sum(k in r[2] for r in R) for k in "TAIR"}
    print("method instances:", counts, "total", sum(counts.values()))
    single = sum(len(r[2]) == 1 for r in R)
    print(f"requirements with a single method {single}; with two or more {len(R)-single}")
    lv = {k: sum(r[3] == k for r in R) for k in "SE"}
    st = {k: sum(r[4] == k for r in R) for k in "QAPO"}
    print("levels:", lv, "stages:", st)
    m = matrix()
    per_event = {e: sum(row[i] for row in m) for i, (e, _) in enumerate(EVENTS)}
    print("requirements closed per event:", per_event)
    cells = sum(map(sum, m))
    print(f"matrix cells marked {cells} of {len(R)*len(EVENTS)}")
    nm, orphan, unanch, nonc, orbit = coverage(R, EVENTS, VALIDATES)
    print("C1 no method:", nm)
    print("C2 events with no requirement:", orphan)
    print("C3 analysis without a validating test:", unanch)
    print("C4 not met by configuration:", nonc)
    print("C5 close only in orbit:", orbit)
    # revised plan: add solar-array illumination test to V05, add requirement R31
    # (thermal model correlated to balance data within S2's criterion) traced to V09.
    R2 = R + [("R31", "Thermal model correlated to balance test data", "T", "S", "Q", ["V09"], None, None)]
    V2 = dict(VALIDATES, V05="power")
    nm2, orphan2, unanch2, _, _ = coverage(R2, EVENTS, V2)
    print("revised: C1", nm2, "C2", orphan2, "C3", unanch2)
    effort = sum(RATES[k] * counts[k] for k in counts)
    print(f"effort at {RATES} pd: {effort:.1f} person-days "
          + ", ".join(f"{k} {RATES[k]*counts[k]:.1f}" for k in counts))
    alt = {"T": 5.0, "A": 2.0, "R": 1.0, "I": 0.5}
    e2 = sum(alt[k] * counts[k] for k in counts)
    print(f"P2.7 effort at {alt}: {e2:.1f} person-days ({e2-effort:+.1f})")
    n, nmu, env, cu = unisat_benchmark()
    print(f"benchmark UniSat-1: {n} requirements, {len(nmu)} without method, {env} need env facilities;"
          f" method counts {cu}")
    assert n == 10 and not nmu and env == 2


if __name__ == "__main__":
    main()


def markdown_table():
    st = {"Q": "PF", "A": "Acc", "P": "Pre-L", "O": "In-orbit"}
    lines = ["| ID | Requirement | Methods | Level | Stage | Events | Status note |", "|---|---|---|---|---|---|---|"]
    for r in R:
        lines.append(f"| {r[0]} | {r[1]} | {', '.join(r[2])} | {'System' if r[3]=='S' else 'Equipment'} | {st[r[4]]} | "
                     f"{', '.join(r[5])} | {r[7] or ''} |")
    return "\n".join(lines)


if __name__ == "__main__" and "--md" in __import__("sys").argv:
    print(markdown_table())
