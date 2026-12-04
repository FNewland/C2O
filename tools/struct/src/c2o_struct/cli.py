"""Command line: ``c2o-struct <command> ...``.

    c2o-struct loads  --input case.yaml [--out DIR] [--plot] [--format md|json|yaml] [--lang en|fr]
    c2o-struct beam   --input case.yaml
    c2o-struct plate  --input case.yaml
    c2o-struct joint  --input case.yaml
    c2o-struct modal  --input case.yaml
    c2o-struct random --input case.yaml
    c2o-struct sine   --input case.yaml
    c2o-struct run    --input case.yaml               (dispatch on the schema line)
    c2o-struct factors [--standard ecss] [--verification test] [--km early] [--kld typical]
    c2o-struct miles  --fn 300 --q 10 --asd 0.04
    c2o-struct materials
    c2o-struct status                                 (method status from the benchmarks)
    c2o-struct data verify                            (SHA-256 of the shipped data files)
    c2o-struct validate [--report md|json|yaml] [--full] [--write VALIDATION.md]

Common options: ``--eosat1 PATH`` (config root for ``{eosat1: ...}`` references),
``--lang en|fr``, ``--format``, ``--out DIR`` (writes ``<kind>_result.<fmt>`` and appends
rows to ``DIR/NUMBERS.md``), ``--plot``. Exit status 1 when a check of the case fails (a
negative margin, a frequency below its requirement) or a benchmark fails.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__, validation
from ._core import bench, i18n, numbers
from .cases import CaseResult, RUNNERS, note_text, run_case
from .datafiles import verify_all
from .loads import factor_set
from .materials import table as material_table
from .randvib import miles_grms

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"


def _col(header: str, lang: str | None) -> str:
    """Column header through the catalogue (key struct.col.<header>); unknown headers stay as written."""
    try:
        return i18n.t(f"struct.col.{header}", lang)
    except KeyError:
        return header


def _fmt_cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    st = res.method_status
    key = {"validated": "struct.status.validated", "engineering estimate": "struct.status.estimate"}.get(
        st, "struct.status.to_confirm")
    out = [f"# {res.title}", "", f"*{i18n.t('struct.method_status', lang)} {i18n.t(key, lang)}*", ""]
    for name, head, rows in res.tables:
        if not rows:
            continue
        out.append(f"**{i18n.t('struct.table.' + name, lang)}**")
        out.append("")
        out.append("| " + " | ".join(_col(h, lang).replace("|", "\\|") for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if any("[TO CONFIRM]" in str(c) for _, _, rows in res.tables for r in rows for c in r):
        out += [i18n.t("struct.to_confirm", lang), ""]
    if res.notes:
        flag = i18n.t("struct.typical", lang)
        out += [f"## {i18n.t('struct.notes', lang)}", ""] + [
            f"- {note_text(n, lang).replace('[TYPICAL, NOT AN ALLOWABLE]', flag)}" for n in res.notes] + [""]
    if res.checks:
        out += [f"## {i18n.t('struct.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("struct.pass" if c.passed else "struct.fail", lang)
            out.append(f"- **{mark}** {c.label(lang)} ({c.detail})")
        out.append("")
    out += [f"## {i18n.t('struct.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(res.data, default=_jsonable)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _jsonable(x):
    try:
        import numpy as np
        if isinstance(x, np.ndarray):
            return x.tolist()
        if isinstance(x, np.generic):
            return x.item()
    except ImportError:  # pragma: no cover
        pass
    return str(x)


def _dump(res: CaseResult, fmt: str, lang: str | None) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=_jsonable)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=_jsonable)), sort_keys=False,
                              allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang: str | None) -> Path | None:
    """Figure for the random (transmissibility-weighted response ASD) and sine cases."""
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    import numpy as np
    from . import randvib, sine
    if res.kind not in ("random", "sine"):
        return None
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if res.kind == "random":
        f = np.geomspace(20, 2000, 2000)
        for name, r in res.data["responses"].items():
            ax.loglog(f, randvib.transmissibility(f, r["fn_hz"], r["q"]) ** 2,
                      label=f"{name} ({r['fn_hz']:g} Hz, Q {r['q']:g})")
        ax.set_ylabel(i18n.t("struct.axis.h2", lang))
    else:
        r = np.linspace(0.05, 3.0, 2000)
        for name, m in res.data["modes"].items():
            ax.semilogy(r, sine.transmissibility(r, m["q"]), label=f"{name} (Q {m['q']:g})")
        ax.set_ylabel(i18n.t("struct.axis.h", lang))
    ax.set_xlabel(i18n.t("struct.axis.frequency" if res.kind == "random" else "struct.axis.ratio", lang))
    ax.legend()
    return plotting.save(fig, f"struct_{res.kind}", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-struct", description="Structural hand analysis (C2O T3)")
    p.add_argument("--version", action="version", version=f"c2o-struct {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (random, sine)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in (*RUNNERS, "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sf = sub.add_parser("factors", parents=[common], help="show a factor set")
    sf.add_argument("--standard", default="ecss")
    sf.add_argument("--verification", default="test")
    sf.add_argument("--model", default="protoflight")
    sf.add_argument("--km", default="early")
    sf.add_argument("--kld", default=None)
    sm = sub.add_parser("miles", parents=[common], help="Miles' equation")
    sm.add_argument("--fn", type=float, required=True)
    sm.add_argument("--q", type=float, required=True)
    sm.add_argument("--asd", type=float, required=True)
    sub.add_parser("materials", parents=[common], help="list the material table")
    sub.add_parser("status", parents=[common], help="method status from the benchmarks")
    sd = sub.add_parser("data", parents=[common], help="data file checks")
    sd.add_argument("action", choices=("verify",))
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--full", action="store_true", help="the whole VALIDATION.md (md only)")
    sv.add_argument("--write", default=None, help="write the report to this file as well")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in RUNNERS or a.cmd == "run":
        res = (RUNNERS[a.cmd] if a.cmd in RUNNERS else run_case)(a.input, a.eosat1)
        print(_dump(res, a.format, lang))
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_dump(res, a.format, lang), encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("struct.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("struct.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "factors":
        km = a.km if a.km in ("early", "correlated") else float(a.km)
        kld = a.kld if a.kld in (None, "typical") else float(a.kld)
        fs = factor_set(a.standard, a.verification, a.model, km, kld)
        print(yaml.safe_dump(fs.as_dict(), sort_keys=False, allow_unicode=True), end="")
        return 0

    if a.cmd == "miles":
        g = miles_grms(a.fn, a.q, a.asd)
        print(yaml.safe_dump({"miles_grms": g, "peak_3sigma_g": 3 * g}, sort_keys=False), end="")
        return 0

    if a.cmd == "materials":
        for name, m in material_table().items():
            print(f"{name:14s} E {m.E/1e9:6.1f} GPa  sy {m.sy/1e6:6.0f} MPa  su {m.su/1e6:6.0f} MPa  "
                  f"{m.flag}  {m.source}")
        return 0

    if a.cmd == "status":
        for fam, st in validation.table().items():
            print(f"{fam:8s} {st}")
        return 0

    if a.cmd == "data":
        res = verify_all()
        for k, ok in res.items():
            print(f"{k:10s} {'ok' if ok else 'SHA-256 MISMATCH'}")
        return 0 if all(res.values()) else 1

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        if a.full and a.report == "md":
            from .report import document
            text = document(a.dir)
        else:
            text = bench.report(results, a.report)
        print(text, end="")
        if a.write:
            Path(a.write).write_text(text, encoding="utf-8", newline="\n")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
