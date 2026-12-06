"""Capture normalised EOSAT-1 example results as test fixtures for the adapters.

    python tools/c2o_web/scripts/capture_viz_fixtures.py <tool> [example.yaml ...]

Runs each EOSAT-1 example of one tool in this process (one tool per call: the
machine is shared), normalises the result as the worker does, thins long
numeric lists to 300 points and writes
tools/c2o_web/tests/viz_fixtures/<tool>/<example>.json. Re-run after a tool's
output changes; the adapter tests read only these files, never the tools.
"""
from __future__ import annotations

import importlib
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from c2o_web.adapters import normalise  # noqa: E402

TOOLS = HERE.parent.parent
OUT = HERE.parent / "tests" / "viz_fixtures"
THIN = 300


def thin(x):
    if isinstance(x, dict):
        return {k: thin(v) for k, v in x.items()}
    if isinstance(x, list):
        if len(x) > THIN and all(isinstance(v, (int, float)) or v is None for v in x):
            step = math.ceil(len(x) / THIN)
            return x[::step] + ([x[-1]] if (len(x) - 1) % step else [])
        if len(x) > THIN:                  # rows (dicts): every k-th, and the last
            step = math.ceil(len(x) / THIN)
            return [thin(v) for v in x[::step]] + ([thin(x[-1])] if (len(x) - 1) % step else [])
        return [thin(v) for v in x]
    return x


def run_one(tool, cases, p):
    """The result object of one example: ``run_case``, or the CLI's ``run`` with the same capture
    the web worker uses (tools whose CLI dispatches to ``run_*``/``build``)."""
    if callable(getattr(cases, "run_case", None)):
        return cases.run_case(str(p))
    import contextlib
    import io
    from c2o_web.worker import patch_runners
    cli = importlib.import_module(f"c2o_{tool}.cli")
    got = []

    def wrap(fn):
        def inner(*a, **kw):
            r = fn(*a, **kw)
            got.append(r)
            return r
        return inner
    patched = patch_runners(cli, cases, wrap)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                cli.main(["run", "--input", str(p), "--format", "md"])
            except SystemExit:
                pass
    finally:
        for mod, name, fn in patched:
            setattr(mod, name, fn)
    if not got:
        raise RuntimeError("no result captured")
    return got[0]


def main(argv):
    tool, only = argv[0], set(argv[1:])
    cases = importlib.import_module(f"c2o_{tool}.cases")
    try:                                     # some tools register their catalogue in the CLI module
        importlib.import_module(f"c2o_{tool}.cli")
    except Exception:  # noqa: BLE001
        pass
    exdir = TOOLS / tool / "examples" / "eosat1"
    (OUT / tool).mkdir(parents=True, exist_ok=True)
    for p in sorted(exdir.rglob("*.yaml")):
        rel = p.relative_to(exdir).as_posix()
        if only and rel not in only:
            continue
        cwd = os.getcwd()
        try:
            os.chdir(p.parent)
            res = run_one(tool, cases, p)
        except Exception as exc:  # noqa: BLE001
            print(f"{tool}/{rel}: {type(exc).__name__}: {str(exc)[:120]}")
            continue
        finally:
            os.chdir(cwd)
        n = thin(normalise(res, "en", tool))
        n["data"].pop("provenance", None)
        n["data"].pop("sources", None)
        name = rel.replace("/", "__").rsplit(".", 1)[0] + ".json"
        (OUT / tool / name).write_text(json.dumps(n, indent=None, separators=(",", ":")), encoding="utf-8")
        print(f"{tool}/{rel}: {n['kind']} -> {name}")


if __name__ == "__main__":
    main(sys.argv[1:])
