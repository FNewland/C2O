"""Command line: ``c2o-launch_if <command> ...``.

    c2o-launch_if fit         --input case.yaml [--out DIR] [--plot]
    c2o-launch_if massprops   --input case.yaml
    c2o-launch_if inhibits    --input case.yaml
    c2o-launch_if timeline    --input case.yaml
    c2o-launch_if icd         --input case.yaml
    c2o-launch_if procurement --input case.yaml
    c2o-launch_if run         --input case.yaml          (dispatch on the schema line)
    c2o-launch_if dispensers [ID]
    c2o-launch_if cutsets --top "and(or(A,B),C)"      (quick tree; gates and(), or())
    c2o-launch_if validate [--report md|json|yaml] [--write VALIDATION.md]

Common options: ``--format md|json|yaml``, ``--lang en|fr``, ``--eosat1 PATH``,
``--out DIR`` (writes ``<kind>_result.<fmt>``, appends ``NUMBERS.md`` rows, and
writes attachments such as the T5 test-level case), ``--plot``. Exit status 1
when a check or a compliance line fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers
from .cases import CaseResult, RUNNERS, legal_notice_block, run_case
from .dispensers import load_dispenser, shipped
from .faulttree import FaultTree, analyse
from .validation import results as bench_results, validation_markdown

T = i18n.t


def _cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""] + legal_notice_block(lang)
    for _name, head, rows in res.tables:
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            cells = [_cell(c) for c in r]
            if _name == "matrix":
                cells[6] = T(f"launch_if.verdict.{r[6]}", lang)
            out.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
        out.append("")
    if res.matrix:
        c = res.data.get("matrix_counts", {})
        out += [T("launch_if.matrix_counts", lang, **{k: c.get(k, 0) for k in ("pass", "fail", "open", "info")}), ""]
    flat = [str(c) for _, _, rows in res.tables for r in rows for c in r]
    if any("[TO CONFIRM]" in s for s in flat):
        out += [T("launch_if.to_confirm", lang), ""]
    if res.data.get("method"):
        out += [f"*{T('launch_if.method', lang)}: {res.data['method']}*", ""]
    if res.findings:
        out += [f"## {T('launch_if.findings', lang)}", ""] + [f"- {f}" for f in res.findings] + [""]
    if res.checks:
        out += [f"## {T('launch_if.checks', lang)}", ""]
        for c in res.checks:
            mark = T("launch_if.pass" if c.passed else "launch_if.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    out += [f"## {T('launch_if.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(res.data, default=str)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _body(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False,
                              allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang) -> Path | None:
    """Bar chart of how much of each fit allowance the spacecraft uses (fit cases)."""
    if res.kind != "fit":
        return None
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    labels, vals = [], []
    m = res.data.get("mass")
    if m:
        labels.append(T("launch_if.plot.mass", lang))
        vals.append(100 * m["mass_kg"] / m["limit_kg"])
    for a, u in (res.data.get("cg", {}).get("use_pct") or {}).items():
        labels.append(f"CG {a.upper()}")
        vals.append(u)
    for p in res.data.get("protrusions", []):
        if "allowance_mm" in p:
            labels.append(p["name"])
            vals.append(100 * p["beyond_rail_plane_mm"] / p["allowance_mm"])
    if not vals:
        return None
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.barh(labels, vals, color=[plotting.COLORS["accent"] if v <= 100 else
                                 plotting.COLORS["accent_2"] for v in vals])
    ax.axvline(100, color=plotting.COLORS["grey"], ls="--")
    ax.set_xlabel(T("launch_if.plot.use", lang))
    return plotting.save(fig, "launch_if_fit_use", out_dir, lang, strict=False)


def _parse_expr(text: str):
    """``and(or(A,B),C)`` -> {'and': [{'or': ['A','B']}, 'C']}."""
    toks = re.findall(r"[A-Za-z_][A-Za-z0-9_.]*|\(|\)|,", text)
    pos = [0]

    def node():
        t = toks[pos[0]]
        pos[0] += 1
        if pos[0] < len(toks) and toks[pos[0]] == "(" and t.lower() in ("and", "or"):
            pos[0] += 1
            kids = [node()]
            while toks[pos[0]] == ",":
                pos[0] += 1
                kids.append(node())
            if toks[pos[0]] != ")":
                raise ValueError(f"expected ) in {text!r}")
            pos[0] += 1
            return {t.lower(): kids}
        return t
    tree = node()
    if pos[0] != len(toks):
        raise ValueError(f"trailing text in {text!r}")
    return tree


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-launch_if", description="Launch interface compliance (C2O T19)")
    p.add_argument("--version", action="version", version=f"c2o-launch_if {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write result.<fmt>, NUMBERS.md and attachments here")
    common.add_argument("--plot", action="store_true", help="write a figure (fit cases)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in list(RUNNERS) + ["run"]:
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sd = sub.add_parser("dispensers", parents=[common], help="list or show a dispenser file")
    sd.add_argument("id", nargs="?")
    sc = sub.add_parser("cutsets", parents=[common], help="minimal cut sets of a quick expression")
    sc.add_argument("--top", required=True, help='for example "and(or(SWA,LIGHT),PA)"')
    sc.add_argument("--not-credited", default="", help="comma-separated events taken as occurred")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--write", default=None, help="write the full VALIDATION.md here (with --report md)")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in RUNNERS or a.cmd == "run":
        fn = run_case if a.cmd == "run" else RUNNERS[a.cmd]
        res = fn(a.input, a.eosat1, lang)
        body = _body(res, a.format, lang)
        print(body, end="" if body.endswith("\n") else "\n")
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(T("launch_if.numbers_written", lang, path=path), file=sys.stderr)
            for fname, text in res.attachments.items():
                (out / fname).write_text(text, encoding="utf-8")
                print(T("launch_if.attachment_written", lang, path=out / fname), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(T("launch_if.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "dispensers":
        if a.id:
            d = load_dispenser(a.id)
            print(yaml.safe_dump(d.doc, sort_keys=False, allow_unicode=True), end="")
        else:
            for k in shipped():
                d = load_dispenser(k)
                print(f"{k:12s} {d.document}  [{', '.join(d.slots)}]")
            print("\n".join(legal_notice_block(lang)), end="")
        return 0

    if a.cmd == "cutsets":
        tree = FaultTree.from_dict({"top": _parse_expr(a.top)}, "cli")
        nc = [x for x in a.not_credited.split(",") if x]
        pr = analyse(tree, nc)
        d = pr.as_dict()
        print(json.dumps(d, indent=2) if a.format == "json" else yaml.safe_dump(d, sort_keys=False), end="")
        return 0

    if a.cmd == "validate":
        res = list(bench_results())
        if a.report == "md":
            text = validation_markdown(__version__)
            if a.write:
                Path(a.write).write_text(text, encoding="utf-8")
                print(T("launch_if.validation_written", lang, path=a.write), file=sys.stderr)
            print(text, end="")
        else:
            print(bench.report(res, a.report), end="")
        return 0 if res and all(r.passed for r in res) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
