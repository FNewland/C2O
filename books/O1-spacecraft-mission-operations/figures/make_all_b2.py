"""Regenerate every Book 2 figure (English and French) into figures/out/.

Usage:  python3 make_all_b2.py                  # all fig_b2_*.py, EN then FR
        python3 make_all_b2.py 02_3 17_2        # only scripts whose name contains these
        python3 make_all_b2.py --lang en|fr|all

Each generator runs in its own process with this directory as cwd. A run fails
if the script exits non-zero, prints CHECK-FAIL (text below 6.5 pt printed,
overlapping text, text out of its box or off the canvas; see b2_common.check),
or, in French, leaves an English string untranslated (FR-MISSING).
The per-figure audit is written to out/checks/<name>[_fr].json.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(argv):
    langs = ["en", "fr"]
    if "--lang" in argv:
        i = argv.index("--lang")
        v = argv[i + 1]
        langs = ["en", "fr"] if v == "all" else [v]
        argv = argv[:i] + argv[i + 2:]
    scripts = sorted(HERE.glob("fig_b2_*.py"))
    if argv:
        scripts = [s for s in scripts if any(a in s.stem for a in argv)]
    failed = []
    for lang in langs:
        env = {**os.environ, "FIG_LANG": lang}
        for s in scripts:
            r = subprocess.run([sys.executable, s.name], cwd=HERE, env=env, capture_output=True, text=True)
            bad = [l for l in (r.stdout + r.stderr).splitlines()
                   if l.startswith("CHECK-FAIL") or l.startswith("FR-MISSING")]
            if r.returncode or bad:
                failed.append(f"{s.stem} [{lang}]")
                print(f"FAIL {s.stem} [{lang}]")
                for l in bad[:40]:
                    print("   ", l)
                if r.returncode:
                    print(r.stderr[-1500:])
            else:
                print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else f"OK {s.stem} [{lang}]")
    n = len(scripts) * len(langs)
    print(f"\n{n - len(failed)}/{n} generator runs clean ({', '.join(langs)}).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
