#!/usr/bin/env python3
"""D4 Chapter 1: the few computed numbers of the PA chapter.

    python3 analysis/ch01_pa_plan.py

1A  Hitomi timeline arithmetic from the JAXA experience report (24 May 2016): days from the
    erroneous thruster-parameter upload (28 Feb 2016) to the loss (26 Mar 2016); wheel momentum
    at Safe Hold entry as a fraction of its limit (112 of 120 N m s).
1B  EOSAT-1 product tree: units per subsystem read from the configs and manual (counts that
    the PA plan's critical-item screen starts from), number of single-string units in the
    Chapter 3 mission-success chain.
1C  PA deliverables per review from analysis/data/pa_deliverables.yaml (Figure 1.2).
1D  Mission-success numbers quoted in Chapter 1, imported from ch03_rbd_eosat1 and
    ch02_distributions so that Chapter 1 cannot drift from them.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
from collections import Counter
from pathlib import Path

import yaml

VOL = Path(__file__).resolve().parents[1]
ROOT = VOL.parents[1]
CFG = ROOT / "sim" / "configs" / "eosat1"


def mod(name):
    spec = importlib.util.spec_from_file_location(name, VOL / "analysis" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def main():
    upload, loss, change = dt.date(2016, 2, 28), dt.date(2016, 3, 26), dt.date(2016, 2, 25)
    print(f"1A Hitomi: parameter change {change}, upload {upload}, loss {loss}: "
          f"{(loss - upload).days} days from upload to loss; momentum 112/120 = {112/120:.3f}")
    aocs = yaml.safe_load((CFG / "subsystems/aocs.yaml").read_text(encoding="utf-8"))
    eps = yaml.safe_load((CFG / "subsystems/eps.yaml").read_text(encoding="utf-8"))
    ttc = yaml.safe_load((CFG / "subsystems/ttc.yaml").read_text(encoding="utf-8"))
    n_lines = len(eps["power_lines"]); n_switch = sum(1 for k, v in eps["power_lines"].items() if k not in ("obc", "ttc_rx"))
    print(f"1B wheels {aocs['reaction_wheels']['count']}; power lines {n_lines} ({n_switch} switchable, "
          f"2 non-switchable: obc, ttc_rx); S-band patches {len(ttc['sband_antennas'])}")
    ch3 = mod("ch03_rbd_eosat1")
    single = [n for n, ty, a, p in ch3.BLOCKS if a in ("single", "series")]
    red = [n for n, ty, a, p in ch3.BLOCKS if a not in ("single", "series")]
    print(f"   RBD blocks {len(ch3.BLOCKS)}: single-string {len(single)}, redundant {len(red)}")
    _, rows = ch3.system_r(); rm = dict(rows)
    u_single = sum(1 - rm[n] for n in single); u_all = sum(1 - r for r in rm.values())
    crit = ["magnetometer", "gyro unit", "payload imager", "S-band patch release", "battery", "EPS control/MPPT"]
    u_crit = sum(1 - rm[n] for n in crit)
    print(f"   single-string share of summed block unreliability {u_single:.4f}/{u_all:.4f} = {u_single/u_all:.3f};"
          f" six critical-item candidates {u_crit:.4f} = {u_crit/u_all:.3f}")
    d = yaml.safe_load((VOL / "analysis/data/pa_deliverables.yaml").read_text(encoding="utf-8"))
    cnt = Counter(r for it in d["deliverables"] for r in it["slots"])
    print("1C deliverables per review:", ", ".join(f"{r} {cnt[r]}" for r in d["reviews"]))
    R3, _ = ch3.system_r(); R1, _ = ch3.system_r(t=ch3.HPY); Rss, _ = ch3.system_r(redundant=False)
    ch2 = mod("ch02_distributions")
    print(f"1D R(3 y) {R3:.3f}; R(1 y) {R1:.3f}; single string R(3 y) {Rss:.3f}; GSFC Weibull R(1 y) "
          f"{ch2.weib_R(365.25):.3f}; KM R(365 d) {ch2.KM[365]}")


if __name__ == "__main__":
    main()
