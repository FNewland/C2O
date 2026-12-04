"""Command line: ``c2o-review_pack <command> ...``.

    c2o-review_pack build   --input pack.yaml [--review PDR] [--baseline TAG] --out DIR [--no-html]
    c2o-review_pack evm     --input evm.yaml [--month 15]
    c2o-review_pack risks   --input risks.yaml [--review PDR]
    c2o-review_pack items   --input items.yaml [--input more.yaml] [--review AR]
    c2o-review_pack stale   --input results.yaml [--evidence ev.yaml] [--vcd vcd.yaml]
    c2o-review_pack stamp   --input results.yaml [--id RES-1 ...]
    c2o-review_pack gates   --input gates.yaml
    c2o-review_pack gates-import --spacecdf design/configs/gate_exit_criteria.yaml --review PDR
    c2o-review_pack rid-sheet --input pack.yaml
    c2o-review_pack run     --input <any review_pack file>      (dispatch on the schema line)
    c2o-review_pack reviews | schemes [ID]
    c2o-review_pack validate [--report md|json|yaml] [--write VALIDATION.md]

Common options: ``--format md|json|yaml``, ``--lang en|fr``, ``--eosat1 PATH``, ``--out DIR``,
``--plot``. Exit status 1 when a check fails: a margin below its policy, a stale result, a board
outcome of NO GO or NOT READY, a blocking risk, a benchmark not reproduced.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers
from .cases import Result, run_evm, run_gates, run_items, run_risks, run_stale, schema_of
from .pack import build, write_pack

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"


def t(key, lang=None, **kw):
    return i18n.t(f"review_pack.{key}", lang, **kw)


def render_md(res: Result, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for _name, head, rows in res.tables:
        out.append("| " + " | ".join(str(h) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    out += [n for n in res.notes] + ([""] if res.notes else [])
    if res.checks:
        out += [f"## {t('h.checks', lang)}", ""]
        for c in res.checks:
            out.append(f"- **{t('pass' if c.passed else 'fail', lang)}** {c.name}: {c.detail}")
        out.append("")
    return "\n".join(out)


def _dump(obj, fmt):
    if fmt == "json":
        return json.dumps(obj, indent=2, default=str)
    return yaml.safe_dump(json.loads(json.dumps(obj, default=str)), sort_keys=False, allow_unicode=True)


def _emit(res: Result, a) -> None:
    body = render_md(res, a.lang) if a.format == "md" else _dump(res.as_dict(), a.format)
    print(body)
    if a.out:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8", newline="\n")
        if res.rows:
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(t("numbers_written", a.lang, path=path), file=sys.stderr)
        if a.plot and res.kind == "evm":
            fig = plot_evm(res, out, a.lang)
            print(t("figure_written", a.lang, path=fig), file=sys.stderr)


def plot_evm(res: Result, out_dir: Path, lang: str | None):
    """PV curve (or table) with EV and AC at the status month, and ES marked."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from c2o_core import plotting
    from . import evm as _evm
    e = res.data
    i = e["indicators"]
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    T = e["duration_months"]
    pm = e["pv_model"]
    if pm.get("curve") == "beta":
        f = _evm.beta_pv(i["bac"], T, pm["a"], pm["b"])
        xs = [T * k / 200 for k in range(201)]
        ax.plot(xs, [f(x) for x in xs], color=plotting.COLORS["accent"], label="PV")
    ax.plot([e["status_month"]], [i["ev"]], "o", label="EV")
    ax.plot([e["status_month"]], [i["ac"]], "s", label="AC")
    if "earned_schedule" in e:
        ax.axvline(e["earned_schedule"]["es"], ls="--", color="grey", label="ES")
    ax.set_xlabel(t("axis.month", lang))
    ax.set_ylabel(t("axis.cost", lang, unit=e["unit"]))
    ax.legend()
    return plotting.save(fig, "review_pack_evm", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-review_pack", description="Review data packs and earned value (C2O T2)")
    p.add_argument("--version", action="version", version=f"c2o-review_pack {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write results and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (evm)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sb = sub.add_parser("build", parents=[common], help="build a review data pack")
    sb.add_argument("--input", required=True)
    sb.add_argument("--review", default=None)
    sb.add_argument("--baseline", default=None)
    sb.add_argument("--no-html", action="store_true")
    se = sub.add_parser("evm", parents=[common], help="earned value status")
    se.add_argument("--input", required=True)
    se.add_argument("--month", type=float, default=None)
    sr = sub.add_parser("risks", parents=[common], help="risk register at a review")
    sr.add_argument("--input", required=True)
    sr.add_argument("--review", default=None)
    si = sub.add_parser("items", parents=[common], help="open items (RID, NCR, RFD, RFW, action)")
    si.add_argument("--input", required=True, action="append")
    si.add_argument("--review", default=None)
    ss = sub.add_parser("stale", parents=[common], help="stale-result list")
    ss.add_argument("--input", required=True)
    ss.add_argument("--evidence", default=None)
    ss.add_argument("--vcd", default=None)
    st = sub.add_parser("stamp", parents=[common], help="record the present input hashes of results")
    st.add_argument("--input", required=True)
    st.add_argument("--id", action="append", default=None)
    sg = sub.add_parser("gates", parents=[common], help="show gate criteria")
    sg.add_argument("--input", required=True)
    sgi = sub.add_parser("gates-import", parents=[common], help="gate file from SpaceCDF's criteria")
    sgi.add_argument("--spacecdf", required=True)
    sgi.add_argument("--review", required=True)
    sri = sub.add_parser("rid-sheet", parents=[common], help="RID sheet (CSV) of a pack")
    sri.add_argument("--input", required=True)
    sru = sub.add_parser("run", parents=[common], help="any review_pack file (dispatch on schema)")
    sru.add_argument("--input", required=True)
    sub.add_parser("reviews", parents=[common], help="list the reviews")
    ssc = sub.add_parser("schemes", parents=[common], help="list or show risk scoring schemes")
    ssc.add_argument("id", nargs="?")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--write", default=None, help="write the full VALIDATION.md here")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd == "run":
        kind = schema_of(a.input)
        a.cmd = kind
        if kind == "items":
            a.input = [a.input]
        for k, v in (("review", None), ("baseline", None), ("no_html", False), ("month", None),
                     ("evidence", None), ("vcd", None)):
            setattr(a, k, getattr(a, k, v))

    if a.cmd == "build":
        pk = build(a.input, a.eosat1, a.review, lang)
        if a.baseline:
            pk.baseline = a.baseline
        if a.out:
            files = write_pack(pk, a.out, lang, html=not a.no_html)
            print(t("pack_written", lang, n=len(files), path=a.out), file=sys.stderr)
        if a.format == "md":
            from .render import markdown
            print(markdown(pk, lang), end="")
        else:
            print(_dump(pk.as_dict(), a.format))
        return 0 if pk.passed else 1

    if a.cmd in ("evm", "risks", "items", "stale", "gates"):
        res = {"evm": lambda: run_evm(a.input, a.month, lang),
               "risks": lambda: run_risks(a.input, a.review, lang),
               "items": lambda: run_items(a.input, a.review, lang),
               "stale": lambda: run_stale(a.input, a.eosat1, a.evidence, a.vcd, lang),
               "gates": lambda: run_gates(a.input, lang)}[a.cmd]()
        _emit(res, a)
        return 0 if res.passed else 1

    if a.cmd == "stamp":
        from .stale import load_manifest, stamp
        done = stamp(load_manifest(a.input), a.id, a.eosat1)
        print(t("stamped", lang, n=len(done), ids=", ".join(done)))
        return 0

    if a.cmd == "gates-import":
        from .gates import import_spacecdf
        doc = import_spacecdf(a.spacecdf, a.review)
        text = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100)
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"gates_{doc['review'].lower()}.yaml").write_text(text, encoding="utf-8", newline="\n")
        print(text, end="")
        return 0

    if a.cmd == "rid-sheet":
        from .render import rid_sheet
        pk = build(a.input, a.eosat1, None, lang)
        text = rid_sheet(pk, pk.item_set, lang)
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / "rid_sheet.csv").write_text(text, encoding="utf-8", newline="\n")
        print(text, end="")
        return 0

    if a.cmd == "reviews":
        from .reviews import reviews
        rows = reviews()
        if a.format == "md":
            print("| Review | Name | Phase | Margin phase | NASA |\n|---|---|---|---|---|")
            for r in rows:
                print(f"| {r['id']} | {r['name']} | {r['phase']} | {r['margin_phase']} | {r['nasa']} |")
        else:
            print(_dump(rows, a.format))
        return 0

    if a.cmd == "schemes":
        from .risks import load_scheme, shipped_schemes
        if a.id:
            print(Path(load_scheme(a.id).path).read_text(encoding="utf-8"), end="")
        else:
            for k in shipped_schemes():
                s = load_scheme(k)
                print(f"{k:24s} {s.name}")
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        if a.write:
            from .validation_doc import write_validation
            write_validation(Path(a.write), results)
            print(t("validation_written", lang, path=a.write), file=sys.stderr)
        print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
