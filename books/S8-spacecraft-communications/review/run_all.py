#!/usr/bin/env python3
"""Rerun every analysis and figure script of S8 from a clean subprocess, in dependency order.
Writes review/run_all.log. Each analysis script's stdout goes to analysis/<name>.out."""
import subprocess, sys, time, os
from pathlib import Path
VOL = Path(__file__).resolve().parents[1]
A, F = VOL / "analysis", VOL / "figures" / "scripts"
EXTRA = {  # argument conventions used by the authors
 "00_baseline_check": ["--json", "00_baseline_check.json"],
 "ch02_doppler": ["--series", "ch02_doppler_series.npz"],
 "ch03_margin_statistics": ["--samples", "ch03_mc_samples.npz"],
 "ch04_occupied_bw": ["--psd", "ch04_psd.npz"],
 "ch04_pa_regrowth": ["--series", "ch04_regrowth.npz"],
}
SKIP = {"ch09_mom", "ch15_dr_renumber", "ch05_problems"}  # module / editor tool / run after deps
def key(p):
    s = p.stem
    if s.startswith("ch"):
        ch = int(s[2:4]); return (1, ch, 1 if "problems" in s else 0, s)
    if s.startswith("00"): return (0, 0, 0, s)
    return (2, 0, 0, s)
scripts = sorted([p for p in A.glob("*.py") if p.stem not in SKIP], key=key)
# ch05_problems depends on the other ch05 jsons: keep it in sequence
scripts.insert(max(i for i, p in enumerate(scripts) if p.stem.startswith("ch05")) + 1, A / "ch05_problems.py")
env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
env["MPLBACKEND"] = "Agg"
log = []
def run(p, cwd, out=None):
    t = time.time()
    r = subprocess.run([sys.executable, str(p)] + EXTRA.get(p.stem, []), cwd=cwd, env=env,
                       capture_output=True, text=True, timeout=3000)
    if out is not None and r.returncode == 0:
        out.write_text(r.stdout, encoding="utf-8")
    log.append(f"{'PASS' if r.returncode == 0 else 'FAIL'} {time.time()-t:7.1f}s {p.relative_to(VOL)}"
               + ("" if r.returncode == 0 else "\n    " + r.stderr.strip().replace("\n", "\n    ")[-1500:]))
    print(log[-1], flush=True)
only = sys.argv[1:]
for p in scripts:
    if only and not any(o in p.stem for o in only): continue
    run(p, A, A / f"{p.stem}.out")
for p in sorted(F.glob("*.py")):
    if only and not any(o in p.stem for o in only): continue
    run(p, F)
(VOL / "review" / ("run_all.log" if not only else "run_partial.log")).write_text("\n".join(log) + "\n")
