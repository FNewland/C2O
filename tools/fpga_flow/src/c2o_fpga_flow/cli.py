"""Command line: ``c2o-fpga_flow <command> ...``.

    c2o-fpga_flow flow     --input case.yaml [--out DIR] [--toolchain auto|native|yowasp]
    c2o-fpga_flow seu      --input case.yaml
    c2o-fpga_flow edac     --input case.yaml
    c2o-fpga_flow tmr      --input case.yaml
    c2o-fpga_flow campaign --input case.yaml
    c2o-fpga_flow run      --input case.yaml          (dispatch on the schema line)
    c2o-fpga_flow tools                               (programs found, builds, versions, licences)
    c2o-fpga_flow secded   --word 0x0801C000
    c2o-fpga_flow validate [--report md|json|yaml]

Common options: ``--format md|json|yaml``, ``--lang en|fr``, ``--eosat1 PATH``, ``--out DIR``
(writes ``<kind>_result.<fmt>`` and appends rows to ``DIR/NUMBERS.md``), ``--plot``.
Exit status 1 when a check of the case fails or a benchmark fails, so CI can own a claim.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import yaml

from . import __version__, models, toolchain
from ._core import i18n, numbers
from .cases import CaseResult, run_case
from .validate import BENCH_DIR, render as render_validation, run_benchmarks

PKG = Path(__file__).resolve().parent
i18n.register(PKG / "i18n")
KINDS = ("flow", "seu", "edac", "tmr", "campaign", "run")


def _t(key: str, lang, **kw) -> str:
    return i18n.t(f"fpga_flow.{key}", lang, **kw)


def _cell(v) -> str:
    if isinstance(v, float):
        return f"{v:.4g}"
    return "-" if v is None else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for lb in res.labels:
        out += [f"*{lb}*", ""]
    for _name, head, rows in res.tables:
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.checks:
        out += [f"## {_t('md.checks', lang)}", ""]
        for c in res.checks:
            mark = _t("md.pass" if c.passed else "md.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    if res.skipped:
        out += [f"## {_t('md.skipped', lang)}", ""] + [f"- {s}" for s in res.skipped] + [""]
    if res.rows:
        out += [f"## {_t('md.numbers', lang)}", "", numbers.HEADER.rstrip("\n")]
        out += [r.markdown().rstrip("\n") for r in res.rows]
        out.append("")
    out += [f"## {_t('md.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(res.data, default=str)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _dump(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False,
                              allow_unicode=True)
    return render_md(res, lang)


def _plot_seu(res: CaseResult, out_dir: Path, lang) -> Path | None:
    """Simplex unavailability and P(TMR defeated) against the scrub period (S6 Fig. 11.2 style)."""
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    sc = res.data.get("scrub") or {}
    if not sc:
        return None
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    T = [v["period_s"] for v in sc.values()]
    ax.loglog(T, [v["U_simplex"] for v in sc.values()], "o-", label=_t("plot.u_simplex", lang))
    for k in next(iter(sc.values())):
        if k.startswith("P_tmr_life_G"):
            ax.loglog(T, [v[k] for v in sc.values()], "s--", label=_t("plot.p_tmr", lang, G=k[12:]))
    ax.set_xlabel(_t("plot.scrub_period", lang))
    ax.set_ylabel(_t("plot.probability", lang))
    ax.legend()
    return plotting.save(fig, "fpga_flow_seu_scrub", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    lang0 = os.environ.get("C2O_LANG")
    p = argparse.ArgumentParser(prog="c2o-fpga_flow", description=_t("cli.description", lang0))
    p.add_argument("--version", action="version", version=f"c2o-fpga_flow {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help=_t("cli.eosat1", lang0))
    common.add_argument("--out", default=None, help=_t("cli.out", lang0))
    common.add_argument("--plot", action="store_true", help=_t("cli.plot", lang0))
    common.add_argument("--toolchain", default=None, choices=("auto", "native", "yowasp", "native-only",
                                                               "yowasp-only"), help=_t("cli.toolchain", lang0))
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in KINDS:
        sp = sub.add_parser(name, parents=[common], help=_t(f"cli.cmd.{name}", lang0))
        sp.add_argument("--input", required=True)
    sub.add_parser("tools", parents=[common], help=_t("cli.cmd.tools", lang0))
    ss = sub.add_parser("secded", parents=[common], help=_t("cli.cmd.secded", lang0))
    ss.add_argument("--word", required=True, help="0x0801C000")
    sv = sub.add_parser("validate", parents=[common], help=_t("cli.cmd.validate", lang0))
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    a = p.parse_args(argv)
    lang = a.lang
    if a.toolchain:
        os.environ["C2O_FPGA_TOOLCHAIN"] = a.toolchain

    if a.cmd in KINDS:
        if a.cmd != "run":
            doc = yaml.safe_load(Path(a.input).read_text(encoding="utf-8")) or {}
            if not str(doc.get("schema", "")).startswith(f"c2o.fpga_flow.{a.cmd}/"):
                p.error(_t("cli.wrong_schema", lang, cmd=a.cmd, schema=doc.get("schema")))
        work = Path(a.out) / "work" if a.out else None
        res = run_case(a.input, a.eosat1, work, lang)
        body = _dump(res, a.format, lang)
        print(body)
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(_t("cli.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot and res.kind == "seu":
                fig = _plot_seu(res, out, lang)
                if fig:
                    print(_t("cli.figure_written", lang, path=fig), file=sys.stderr)
        for s in res.skipped:
            print(_t("cli.skipped", lang, what=s), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "tools":
        rows = toolchain.report()
        if a.format == "md":
            print(f"| {_t('col.program', lang)} | {_t('col.build', lang)} | {_t('col.version', lang)} | "
                  f"{_t('col.licence', lang)} |\n|---|---|---|---|")
            for r in rows:
                print(f"| {r['program']} | {r['build']} | {r['version']} | {r['licence']} |")
        else:
            print(json.dumps(rows, indent=2) if a.format == "json" else yaml.safe_dump(rows, sort_keys=False))
        return 0

    if a.cmd == "secded":
        w = int(a.word, 0)
        c = models.secded_encode(w)
        print(yaml.safe_dump({"word": f"0x{w:08X}", "codeword": f"0x{c:010X}",
                              "check_bits_c1_c2_c4_c8_c16_c32": "".join(str((c >> k) & 1)
                                                                       for k in models.CHECK_POS),
                              "overall_parity": c & 1}, sort_keys=False), end="")
        return 0

    if a.cmd == "validate":
        results = run_benchmarks(a.dir)
        if a.report == "md":
            print(render_validation(results, lang), end="")
        else:
            rows = [{"id": r["case"].id, "status": r["status"], "value": r["value"],
                     "expected": r["case"].expected, "citation": r["case"].citation} for r in results]
            print(json.dumps(rows, indent=2, default=str) if a.report == "json"
                  else yaml.safe_dump(json.loads(json.dumps(rows, default=str)), sort_keys=False))
        return 0 if all(r["status"] in ("pass", "skipped") for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
