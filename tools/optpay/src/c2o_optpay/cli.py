"""Command line: ``c2o-optpay <command> ...``.

    c2o-optpay geometry   --input case.yaml [--out DIR] [--format md|json|yaml] [--plot]
    c2o-optpay radiometry --input case.yaml
    c2o-optpay mtf        --input case.yaml [--plot]
    c2o-optpay datavol    --input case.yaml
    c2o-optpay budget     --input case.yaml
    c2o-optpay run        --input case.yaml          (dispatch on the schema line)
    c2o-optpay gsd        --alt "513 km" --pitch "5.5 um" --focal "84.5 mm" [--pixels 8192]
    c2o-optpay mtf-diff   --wavelength "865 nm" --f-number 2.8 --pitch "5.5 um"
    c2o-optpay methods                               (validation status of each method)
    c2o-optpay validate   [--report md|json|yaml]    (benchmarks; md = the whole VALIDATION.md)

Common options: ``--eosat1 PATH`` (config root for ``{eosat1: ...}`` references),
``--lang en|fr``, ``--format``, ``--out DIR`` (writes ``<kind>_result.<fmt>`` and appends rows
to ``DIR/NUMBERS.md``), ``--plot``. Exit status 1 when a check of the case fails or a
benchmark fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import sys
from datetime import date
from pathlib import Path

import yaml

from . import __version__
from . import geometry as geo
from . import methods
from . import mtf as mt
from ._core import bench, i18n, numbers
from .cases import RUNNERS, CaseResult, run_case
from .qty import QuantityError, parse

PKG = Path(__file__).resolve().parent


def _t(text, lang):
    """Translate a cell that is a catalogue key; leave anything else as written."""
    if isinstance(text, tuple):
        return i18n.t(text[0], lang, **text[1])
    if isinstance(text, str) and text.startswith("optpay."):
        try:
            return i18n.t(text, lang)
        except KeyError:
            return text
    return text


def _cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", "", f"{i18n.t('optpay.instrument', lang)}: {res.instrument}", ""]
    for title, head, rows in res.tables:
        out += [f"## {_t(title, lang)}", ""]
        out.append("| " + " | ".join(_t(h, lang) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_cell(_t(c, lang)).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.findings:
        out += [f"## {i18n.t('optpay.findings', lang)}", ""]
        out += [f"- {i18n.t(k, lang, **kw)}" for k, kw in res.findings] + [""]
    if res.checks:
        out += [f"## {i18n.t('optpay.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("optpay.pass" if c.passed else "optpay.fail", lang)
            out.append(f"- **{mark}** {i18n.t(c.key, lang, **c.kw)}: {c.detail}")
        out.append("")
    out += [f"## {i18n.t('optpay.methods', lang)}", "",
            f"| {i18n.t('optpay.col.method', lang)} | {i18n.t('optpay.col.status', lang)} |", "|---|---|"]
    for m, s in res.method_status().items():
        out.append(f"| {i18n.t('optpay.method.' + m, lang)} (`{m}`) | {i18n.t('optpay.status.' + s, lang)} |")
    out += ["", i18n.t("optpay.estimate_note", lang), ""]
    out += [f"## {i18n.t('optpay.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(res.data, default=str)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _body(res: CaseResult, fmt: str, lang: str | None) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(lang), indent=2, default=str) + "\n"
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(lang), default=str)), sort_keys=False,
                              allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang: str | None) -> Path | None:
    bands = (res.data.get("mtf") or res.data).get("bands") if res.kind in ("mtf", "budget") else None
    if not bands or not any("curve" in b for b in bands.values()):
        return None
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from c2o_core import plotting
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for i, (name, b) in enumerate(bands.items()):
        if "curve" not in b:
            continue
        col = plotting.SERIES[i % len(plotting.SERIES)]
        ax.plot(b["curve"]["nu_px"], b["curve"]["across"], color=col,
                label=i18n.t("optpay.legend.across", lang, band=name))
        ax.plot(b["curve"]["nu_px"], b["curve"]["along"], "--", color=col,
                label=i18n.t("optpay.legend.along", lang, band=name))
    ax.set_xlabel(i18n.t("optpay.axis.nu_px", lang))
    ax.set_ylabel(i18n.t("optpay.axis.mtf", lang))
    ax.set_xlim(0, 0.5)
    ax.set_ylim(0, 1)
    ax.legend(fontsize=7, ncol=2)
    return plotting.save(fig, "optpay_mtf", out_dir, lang, strict=False)


# ---------------------------------------------------------------------------- validation document
ROUTES = 12          # optpay.val.route.1 .. 12
NOTES = 4            # optpay.val.note.1 .. 4


def validation_doc(results: list, lang: str | None = None) -> str:
    import numpy
    import scipy
    out = [f"# {i18n.t('optpay.val.title', lang)}", "",
           i18n.t("optpay.val.intro", lang, date=date.today().isoformat(), python=platform.python_version(),
                  numpy=numpy.__version__, scipy=scipy.__version__), ""]
    n_fail = sum(not r.passed for r in results)
    out += [i18n.t("optpay.val.all_pass", lang, n=len(results)) if not n_fail
            else i18n.t("optpay.val.some_fail", lang, n=n_fail), ""]
    out += [f"## {i18n.t('optpay.val.benchmarks', lang)}", "", bench.report(results, "md").rstrip(), ""]
    out += [f"## {i18n.t('optpay.val.methods', lang)}", "",
            f"| {i18n.t('optpay.col.method', lang)} | {i18n.t('optpay.col.status', lang)} | "
            f"{i18n.t('optpay.col.benchmarks', lang)} |", "|---|---|---|"]
    for row in methods.table():
        out.append(f"| {i18n.t('optpay.method.' + row['method'], lang)} (`{row['method']}`) | "
                   f"{i18n.t('optpay.status.' + row['status'], lang)} | {'; '.join(row['benchmarks']) or '-'} |")
    out += ["", i18n.t("optpay.estimate_note", lang), ""]
    out += [f"## {i18n.t('optpay.val.routes', lang)}", ""]
    out += [f"{k}. {i18n.t(f'optpay.val.route.{k}', lang)}" for k in range(1, ROUTES + 1)] + [""]
    out += [f"## {i18n.t('optpay.val.notes', lang)}", ""]
    out += [f"- {i18n.t(f'optpay.val.note.{k}', lang)}" for k in range(1, NOTES + 1)] + [""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-optpay", description="Optical payload budgets (C2O T15)")
    p.add_argument("--version", action="version", version=f"c2o-optpay {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write an MTF figure (mtf, budget with curve_points)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in (*RUNNERS, "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sg = sub.add_parser("gsd", parents=[common], help="nadir GSD, FOV and swath")
    sg.add_argument("--alt", required=True)
    sg.add_argument("--pitch", required=True)
    sg.add_argument("--focal", required=True)
    sg.add_argument("--pixels", type=int, default=None)
    sg.add_argument("--earth-radius", default="6371 km")
    sd = sub.add_parser("mtf-diff", parents=[common], help="diffraction MTF at the detector Nyquist frequency")
    sd.add_argument("--wavelength", required=True)
    sd.add_argument("--f-number", type=float, required=True)
    sd.add_argument("--pitch", required=True)
    sub.add_parser("methods", parents=[common], help="validation status of each method")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(methods.BENCH_DIR))

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in (*RUNNERS, "run"):
        res = run_case(a.input, a.eosat1) if a.cmd == "run" else RUNNERS[a.cmd](a.input, a.eosat1)
        body = _body(res, a.format, lang)
        print(body, end="")
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8")
            path = numbers.write_numbers_md(res.number_rows(lang), out / "NUMBERS.md", append=True)
            print(i18n.t("optpay.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("optpay.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "gsd":
        try:
            h, pt, f = parse(a.alt, "length"), parse(a.pitch, "length"), parse(a.focal, "length")
            re_ = parse(a.earth_radius, "length")
        except QuantityError as exc:
            p.error(str(exc))
        d = {"ifov_urad": geo.ifov(pt, f) * 1e6, "gsd_m": geo.gsd_nadir(h, pt, f)}
        if a.pixels:
            fov = geo.fov_full(a.pixels, pt, f)
            d.update({"fov_deg": math.degrees(fov), "swath_flat_km": geo.swath_flat(h, fov) / 1e3,
                      "swath_spherical_km": geo.swath_spherical(h, fov, re_) / 1e3})
        d.update({"ground_speed_km_s": geo.ground_speed(h, re_) / 1e3,
                  "line_rate_matched_hz": geo.ground_speed(h, re_) / d["gsd_m"]})
        print(json.dumps(d, indent=2) if a.format == "json" else yaml.safe_dump(d, sort_keys=False), end="")
        return 0

    if a.cmd == "mtf-diff":
        try:
            wl, pt = parse(a.wavelength, "length"), parse(a.pitch, "length")
        except QuantityError as exc:
            p.error(str(exc))
        nu = mt.nyquist(pt)
        d = {"nyquist_cy_mm": nu / 1e3, "cutoff_cy_mm": mt.cutoff(wl, a.f_number) / 1e3,
             "Q": wl * a.f_number / pt, "mtf_diffraction": mt.diffraction(nu, wl, a.f_number),
             "mtf_diffraction_numeric": mt.diffraction_numeric(nu, wl, a.f_number)}
        print(json.dumps(d, indent=2) if a.format == "json" else yaml.safe_dump(d, sort_keys=False), end="")
        return 0

    if a.cmd == "methods":
        rows = methods.table()
        if a.format == "md":
            print(f"| {i18n.t('optpay.col.method', lang)} | {i18n.t('optpay.col.status', lang)} |\n|---|---|")
            for r in rows:
                print(f"| {i18n.t('optpay.method.' + r['method'], lang)} (`{r['method']}`) | "
                      f"{i18n.t('optpay.status.' + r['status'], lang)} |")
        else:
            print(json.dumps(rows, indent=2) if a.format == "json" else yaml.safe_dump(rows, sort_keys=False), end="")
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        if a.report == "md":
            print(validation_doc(results, lang), end="")
        else:
            print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
