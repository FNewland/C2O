"""Command line: ``c2o-radenv <command> ...``.

    c2o-radenv spectra --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-radenv dose    --input case.yaml
    c2o-radenv sector  --input case.yaml
    c2o-radenv see     --input case.yaml
    c2o-radenv ddd     --input case.yaml
    c2o-radenv run     --input case.yaml            (dispatch on the schema line)
    c2o-radenv range   --particle p|e|alpha --material Al (--energy "50 MeV" | --thickness "2.5 mm Al")
    c2o-radenv esp     --energy "10 MeV" --years "2 yr" --cl 0.95
    c2o-radenv validate [--report md|json|yaml] [--write VALIDATION.md]
    c2o-radenv data list|verify|refresh [NAME]

Common options: ``--eosat1 PATH`` (config root for ``{eosat1: ...}``
references), ``--lang en|fr``, ``--format``, ``--out DIR`` (writes
``<kind>_result.<fmt>`` and appends rows to ``DIR/NUMBERS.md``), ``--plot``.
Exit status 1 when a check of the case fails (a margin, a published value not
reproduced) or a benchmark fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__, data, runits, solar, stopping
from ._core import bench, i18n, numbers
from .cases import CaseResult, run_case, run_ddd, run_dose, run_sector, run_see, run_spectra

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"

PROG = {"p": "pstar", "e": "estar", "alpha": "astar"}


def _fmt_cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for _name, head, rows in res.tables:
        out.append("| " + " | ".join(i18n.t(f"radenv.col.{h}", lang) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    st = res.status(lang)
    if st:
        out += [f"## {i18n.t('radenv.methods', lang)}", ""]
        out += [f"- `{m}`: **{v['status']}** ({v['basis']})" for m, v in st.items()]
        out += ["", i18n.t("radenv.estimate_note", lang), ""]
    if res.checks:
        out += [f"## {i18n.t('radenv.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("radenv.pass" if c.passed else "radenv.fail", lang)
            out.append(f"- **{mark}** {c.name(lang)}: {c.detail(lang)}")
        out.append("")
    out += [f"## {i18n.t('radenv.result', lang)}", "", "```yaml",
            yaml.safe_dump(res.as_dict()["result"], sort_keys=False, allow_unicode=True, width=110).rstrip(),
            "```", ""]
    return "\n".join(out)


def _body(res: CaseResult, fmt: str, lang: str | None) -> str:
    d = res.as_dict()
    d["methods"] = res.status(lang)
    d["checks"] = [{"name": c.name(lang), "passed": c.passed, "detail": c.detail(lang)} for c in res.checks]
    if fmt == "json":
        return json.dumps(d, indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(d, default=str)), sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang: str | None) -> Path | None:
    from c2o_core import plotting
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    if res.kind not in ("dose", "spectra"):
        return None
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if res.kind == "dose":
        k = next(k for k in res.data if k.endswith(tuple("0123456789")) and isinstance(res.data[k], dict))
        m = next(iter(res.data[k]))
        d = res.data[k][m]
        for comp in ("total", "e", "s", "p", "brem"):
            ax.loglog(d["depths_mm"], [max(v, 1e-3) for v in d[comp]], label=i18n.t(f"radenv.legend.{comp}", lang))
        ax.set_xlabel(i18n.t("radenv.axis.depth", lang))
        ax.set_ylabel(i18n.t("radenv.axis.dose", lang))
    else:
        from .spectra import eosat1_trapped
        for mdl in ("AP8MIN", "AE8MAX"):
            s = eosat1_trapped(mdl)
            m = s.F > 0
            ax.loglog(s.E[m], s.F[m], label=mdl)
        ax.set_xlabel(i18n.t("radenv.axis.energy", lang))
        ax.set_ylabel(i18n.t("radenv.axis.flux", lang))
    ax.legend()
    return plotting.save(fig, f"radenv_{res.kind}", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-radenv", description="Radiation environment and effects (C2O T10)")
    p.add_argument("--version", action="version", version=f"c2o-radenv {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (dose, spectra)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("spectra", "dose", "sector", "see", "ddd", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sr = sub.add_parser("range", parents=[common], help="CSDA range, residual energy, threshold")
    sr.add_argument("--particle", choices=tuple(PROG), default="p")
    sr.add_argument("--material", default="Al")
    sr.add_argument("--energy", default=None, help='e.g. "50 MeV"')
    sr.add_argument("--thickness", default=None, help='e.g. "2.5 mm Al" or "0.675 g/cm2"')
    se = sub.add_parser("esp", parents=[common], help="ESP solar-proton fluence")
    se.add_argument("--energy", required=True, help='Table B-8/B-9 energy, e.g. "10 MeV"')
    se.add_argument("--years", required=True, help='years of high activity, e.g. "2 yr"')
    se.add_argument("--cl", type=float, default=0.95)
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--write", default=None, help="write the Markdown report to this file (VALIDATION.md)")
    sd = sub.add_parser("data", parents=[common], help="shipped tables: list, verify, refresh")
    sd.add_argument("action", choices=("list", "verify", "refresh"))
    sd.add_argument("name", nargs="?")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in ("spectra", "dose", "sector", "see", "ddd", "run"):
        fn = {"spectra": run_spectra, "dose": run_dose, "sector": run_sector, "see": run_see,
              "ddd": run_ddd, "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1)
        print(_body(res, a.format, lang))
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_body(res, a.format, lang), encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("radenv.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("radenv.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "range":
        T = stopping.table(PROG[a.particle], a.material)
        res = {"title": i18n.t("radenv.range.title", lang), "particle": a.particle, "material": a.material,
               "table": T.name}
        if a.energy:
            E = runits.energy_mev(a.energy)
            res.update(energy_MeV=E, csda_range_g_cm2=float(T.range(E)),
                       csda_range_mm_al=runits.mm_al(float(T.range(E))) if a.material == "Al" else None,
                       stopping_MeV_cm2_g=float(T.stopping(E)))
            if a.particle == "p":
                res["let_si_MeV_cm2_mg"] = float(stopping.let_si(E))
        if a.thickness:
            t = runits.areal_g_cm2(a.thickness, a.material)
            res.update(areal_density_g_cm2=t, threshold_MeV=T.threshold(t))
            if a.energy:
                res["residual_MeV"] = float(T.residual([runits.energy_mev(a.energy)], t)[0])
        print(json.dumps(res, indent=2) if a.format == "json" else yaml.safe_dump(res, sort_keys=False,
                                                                                    allow_unicode=True))
        return 0

    if a.cmd == "esp":
        E, yrs = runits.energy_mev(a.energy), runits.years(a.years)
        res = {"title": i18n.t("radenv.esp.title", lang), "energy_MeV": E, "active_years": yrs,
               "confidence": a.cl, "fluence_cm2": solar.esp_fluence(E, yrs, a.cl)}
        print(json.dumps(res, indent=2) if a.format == "json" else yaml.safe_dump(res, sort_keys=False,
                                                                                    allow_unicode=True))
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        ok = all(r.passed for r in results)
        if a.report == "md":
            from .validation import reference_numbers, check_reference, report
            text = report(lang)
            ok = ok and all(check_reference(it)[1] for it in reference_numbers())
            if a.write:
                Path(a.write).write_text(text, encoding="utf-8", newline="\n")
                print(i18n.t("radenv.validation_written", lang, path=a.write), file=sys.stderr)
            print(text)
        else:
            print(bench.report(results, a.report), end="")
        return 0 if ok else 1

    if a.cmd == "data":
        if a.action == "list":
            for n, e in data.manifest().items():
                print(f"{n:24s} {e['file']:28s} {e.get('description', '')}")
            return 0
        if a.action == "verify":
            res = data.verify_all()
            for n, ok in res.items():
                print(f"{n:24s} {i18n.t('radenv.data.ok' if ok else 'radenv.data.bad', lang)}")
            return 0 if all(res.values()) else 1
        if not a.name:
            p.error("data refresh needs a table name")
        sha = data.refresh(a.name)
        print(i18n.t("radenv.data.refreshed", lang, name=a.name, sha=sha))
        return 0
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
