#!/usr/bin/env python3
"""V2 Chapter 7 -- EOSAT-1 hazard list, inhibit fault tolerance and hazard energies.

Computes:
  A  Stored energies of the EOSAT-1 hazard sources (battery, pressurant) from
     the configs and the baseline script.
  B  Inhibit counts and fault tolerance of each hazardous release path as the
     size of the minimum cut set minus one (series inhibits; X2, X4), checked
     against the severity rule (catastrophic -> 2 faults, critical -> 1).
  C  RF power-density figures used in the RF hazard report (far-field).
  D  The hazard matrix data for Fig 7.2 and the numerical answers to problems.
Run: python3 ch07_safety.py [--json ch07_results.json]
"""
import argparse
import importlib.util
import itertools
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
spec = importlib.util.spec_from_file_location("baseline", HERE / "00_baseline_check.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


eps = load("subsystems/eps.yaml")
ttc = load("subsystems/ttc.yaml")
sim = load("simulation.yaml")
R = {}


def rec(k, v, unit="", note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


# ---------------------------------------------------------------- A energies
E_bat = eps["battery"]["capacity_wh"] * 3600.0
soc = sim["eps"]["initial"]["soc_pct"] / 100
rec("A.battery_energy_full", round(E_bat / 1e3, 0), "kJ", "100 Wh x 3600")
rec("A.battery_energy_at_sep", round(E_bat * soc / 1e3, 0), "kJ", "at 90 % SoC")
E_n2 = B.R["H2.stored_energy[N2]"]["value"]
rec("A.pressurant_energy_N2", E_n2, "J", "H2d")
rec("A.ratio_battery_to_pressurant", round(E_bat * soc / E_n2), "x")
rec("A.pressurant_vs_20kJ", round(E_n2 / 20000 * 100, 1), "% of threshold")

# ---------------------------------------------------------------- B fault tolerance


def min_cut_size(paths):
    """Paths: list of sets of inhibits; release needs every inhibit of ONE path
    to fail.  Min cut = smallest set of failed inhibits completing a path."""
    return min(len(p) for p in paths)


def brute_check(paths, inhibits):
    """Independent check: smallest subset of inhibits whose failure releases."""
    for k in range(1, len(inhibits) + 1):
        for combo in itertools.combinations(inhibits, k):
            if any(p <= set(combo) for p in paths):
                return k
    return None


hazards = {
    # name: (release paths, severity)
    "Inadvertent RF (S-band or UHF) before 45 min": (
        [{"SW-A", "SW-B", "SW-C"}], "catastrophic"),     # timer not counted [CDS14] 2.3.7.2
    "Premature deployment in dispenser": (
        [{"SW-A", "SW-B", "SW-C"}], "critical"),         # burn wire needs battery power
    "Inadvertent propellant release": (
        [{"SW-A", "SW-B", "SW-C", "LV", "FCV"}], "catastrophic"),
    # X4 counting: power line held off by switches counted ONCE as 'prop line',
    # latch branches A||B count once (LV), thruster FCV.
    "Inadvertent propellant release (X4 counting)": (
        [{"PROP-LINE", "LV-A", "FCV"}, {"PROP-LINE", "LV-B", "FCV"}], "catastrophic"),
    # Iodine thruster since 2026-12-04 (prop.yaml, tcs.yaml, simulation.yaml): the prop line is
    # held off by the switches and is default OFF (counted once, X4: PROP-LINE); the reservoir
    # heater is MANUAL by default and must be commanded on (HTR); a firing also needs the
    # two-step arm within 300 s (ARM). No pressure vessel, no valves.
    "Inadvertent iodine heating, vapour release (X4 counting)": (
        [{"PROP-LINE", "HTR"}], "critical"),
    "Inadvertent thruster firing (X4 counting)": (
        [{"PROP-LINE", "HTR", "ARM"}], "critical"),
}
need = {"catastrophic": 2, "critical": 1, "marginal": 0}
for h, (paths, sev) in hazards.items():
    inh = sorted(set().union(*paths))
    mc = min_cut_size(paths)
    bc = brute_check(paths, inh)
    assert mc == bc
    ft = mc - 1
    rec(f"B.FT[{h}]", ft, "faults", f"min cut {mc}; severity {sev} needs {need[sev]}; "
        f"{'meets' if ft >= need[sev] else 'FAILS'}")

# Variant: the manual's sequence powers OBC + receiver at separation, so the
# OBC software becomes the only barrier between battery and the TX line
# inside the 45 minutes; the three hardware switches have already opened.
rec("B.FT_after_separation_TX", 0, "faults", "after separation only software holds TX off: inhibits are spent")

# ---------------------------------------------------------------- C RF density


def S(eirp_w, r):
    return eirp_w / (4 * math.pi * r ** 2)


g = 10 ** (ttc["sc_gain_dbi"] / 10)
cases = {"S-band HIGH": ttc["pa_max_power_w"] * g,
         "S-band NOMINAL": ttc["pa_nominal_power_w"] * g,
         "UHF beacon": ttc["beacon"]["rf_power_w"] * 10 ** (ttc["beacon"]["sc_gain_dbi"] / 10)}
for name, e in cases.items():
    rec(f"C.EIRP_W[{name}]", round(e, 2), "W")
    rec(f"C.S_1m[{name}]", round(S(e, 1.0), 3), "W/m^2")
# far-field distance check for the UHF dipole (2 D^2/lambda), D = 0.34 m [ASSUMPTION: tip-to-tip length]
lam = 3e8 / (ttc["beacon"]["dl_freq_mhz"] * 1e6)
rec("C.UHF_wavelength", round(lam, 3), "m")
rec("C.UHF_far_field", round(2 * 0.34 ** 2 / lam, 2), "m", "2D^2/lambda, D = 0.34 m")
rec("C.check.inverse_square", round(S(cases["S-band HIGH"], 2.0) / S(cases["S-band HIGH"], 1.0), 3), "-",
    "doubling distance quarters density")

# ---------------------------------------------------------------- D problems
# P7.2 cold-gas: 0.5 L of N2 at 100 bar abs loaded at 20 C; hot 60 C
p0, V, T0, T1 = 100e5, 0.5e-3, 293.15, 333.15
p1 = p0 * T1 / T0
E = B.stored_energy_isentropic(p1, V, 1.40)
rec("P7.2.MEOP", round(p1 / 1e5, 1), "bar abs")
rec("P7.2.MEOP_psid", round((p1 - 101325) / 6894.757), "psid")
rec("P7.2.energy_isentropic", round(E), "J")
rec("P7.2.energy_bound_vacuum", round(p1 * V / 0.4), "J")
# P7.6 power density at 0.5 m from S-band HIGH
rec("P7.6.S_0.5m", round(S(cases["S-band HIGH"], 0.5), 2), "W/m^2")
# P7.7 schematic: two series switches in the battery line, one software-driven
# FET in the TX line, a timer: count
paths = [{"SW1", "SW2", "FET"}]
rec("P7.7.inhibits", min_cut_size(paths), "-", "timer not counted")
rec("P7.7.FT", min_cut_size(paths) - 1, "faults")

# matrix data for Fig 7.2: (hazard short name, severity index, achieved FT)
matrix = [   # EOSAT-1 with the iodine thruster (the former module's rows are in the chapter text)
    ("Battery thermal runaway", "catastrophic", "design (cell screening, protection)"),
    ("Iodine heating / vapour release", "critical", 1),
    ("Inadvertent thruster firing", "critical", 2),
    ("Inadvertent RF", "catastrophic", 2),
    ("Premature deployment", "critical", 2),
    ("Debris / detached parts", "critical", "design (2.1.1 retention)"),
    ("Iodine exposure (ground handling)", "critical", "procedure (handling)"),
]
rec("D.matrix", matrix, "-")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    for k, v in R.items():
        print(f"{k:<58} {v['value']!s:>12} {v['unit']:<10} {v['note']}")
    if a.json:
        Path(a.json).write_text(json.dumps(R, indent=2))


if __name__ == "__main__":
    main()
