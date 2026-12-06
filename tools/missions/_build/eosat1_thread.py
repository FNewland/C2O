"""The EOSAT-1 worked example: one run of the mission through SpaceCDF and every tool.

    python tools/missions/_build/eosat1_thread.py --work DIR [--only step,step] [--from step]
    python tools/missions/_build/eosat1_thread.py --work DIR --freeze
    python tools/missions/_build/eosat1_thread.py --work DIR --show STEP

Writes tools/missions/eosat1/ (contract: docs/plan_2026-12/WORKED_EXAMPLE.md). The steps are
in steps_*.py, in lifecycle order; each builds its cases from upstream approved outputs with
c2o_core.seed, runs them through the c2o_web runner and records an approval by seat. Run one
step at a time on a shared machine; ``--freeze`` writes mission.yaml and the manifest and
checks the package with c2o_core.mission.load.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from thread import REPO, Thread  # noqa: E402

PACKAGE = REPO / "tools" / "missions" / "eosat1"
MODULES = ["steps_design", "steps_detailed", "steps_build_test", "steps_launch_ops_review"]

HEADER = {
    "version": 3,
    "title": {"en": "EOSAT-1 worked example", "fr": "Exemple traité EOSAT-1"},
    "description": {
        "en": "EOSAT-1, a 6U Earth-observation CubeSat with an iodine ion thruster, taken once from the "
              "SpaceCDF study through every engineering tool to the simulator configuration. Each step's "
              "case is built from the approved outputs of earlier steps; open findings stay visible in "
              "the approvals.",
        "fr": "EOSAT-1, un CubeSat 6U d'observation de la Terre à propulseur ionique à iode, suivi une fois "
              "de l'étude SpaceCDF à la configuration du simulateur en passant par chaque outil d'ingénierie. "
              "Le cas de chaque étape est construit à partir des résultats approuvés des étapes précédentes ; "
              "les constats ouverts restent visibles dans les approbations.",
    },
    "spacecraft": "EOSAT-1",
    "built": "2026-12-05",
    "compare": {"rel_tol": 0.01, "abs_tol": 1.0e-9},
}


def all_steps():
    out = []
    for name in MODULES:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError as exc:
            if exc.name != name:
                raise
            continue
        out += mod.STEPS
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--from", dest="start", default="")
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--show", default="")
    ap.add_argument("--keys", action="store_true")
    a = ap.parse_args(argv)
    th = Thread(PACKAGE, Path(a.work))
    steps = all_steps()
    order = [sid for sid, _fn in steps]
    if a.show:
        for r in th.state["steps"][a.show]["runs"]:
            res = json.loads((PACKAGE / r["dir"] / "web_result.json").read_text()) \
                if (PACKAGE / r["dir"] / "web_result.json").is_file() else {}
            print("==", r["case"], r["id"], "passed:", res.get("passed"), "kind:", res.get("kind"),
                  "viz:", bool(res.get("viz")), "error:", res.get("error"))
            for c in res.get("checks") or []:
                print("  ", "PASS" if c.get("passed") else "FAIL", c.get("name"), "|", str(c.get("detail"))[:150])
            sc = res.get("scalars") or {}
            print("  scalars:", {k: (round(v, 6) if isinstance(v, float) else v) for k, v in list(sc.items())[:60]})
            if a.keys:
                def walk(o, p="", d=0):
                    if d > 2:
                        return
                    if isinstance(o, dict):
                        for k, v in list(o.items())[:40]:
                            print("   ", p + str(k), type(v).__name__,
                                  (v if isinstance(v, (int, float, str)) and len(str(v)) < 60 else ""))
                            walk(v, p + str(k) + ".", d + 1)
                    elif isinstance(o, list) and o:
                        walk(o[0], p + "[0].", d + 1)
                walk(res.get("result") or {})
        return 0
    if a.freeze:
        import approvals
        approvals.apply(th)
        m = th.freeze(order, HEADER)
        print(f"frozen: {len(m.thread)} steps, {len(m.tools)} tools, {len(m.manifest)} files")
        for sid, names in th.outside_files.items():
            print(f"  named outside the step's cases: {sid}: {', '.join(names)}")
        return 0
    only = [s for s in a.only.split(",") if s]
    started = not a.start
    for sid, fn in steps:
        if sid == a.start:
            started = True
        if (only and sid not in only) or not started:
            continue
        print(f"[{sid}]", flush=True)
        fn(th)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
