"""Command line: ``c2o-orbenv <command> ...``.

    c2o-orbenv density  --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-orbenv ao       --input case.yaml
    c2o-orbenv lifetime --input case.yaml
    c2o-orbenv run      --input case.yaml          (dispatch on the schema line)
    c2o-orbenv rho      --h "513 km" --f107 140 [--model table|spacecdf|cira72|pymsis]
    c2o-orbenv flux     --n 1.6e13 --v "7685 m/s" --temp "1022 K" [--angle "60 deg"]
    c2o-orbenv life     --h0 "513 km" --b 77.9 --f107 140 [--r-ref "6366.1 km"]
    c2o-orbenv yields   [--set misse2|banks2004]
    c2o-orbenv data     list | verify | refresh NAME [--gfz PATH]
    c2o-orbenv validate [--report md|json|yaml] [--write PATH]

Common options: ``--eosat1 PATH`` (config root), ``--lang en|fr``, ``--format``,
``--out DIR`` (writes ``<kind>_result.<fmt>`` and appends rows to ``DIR/NUMBERS.md``),
``--plot``. Exit status 1 when a check of the case fails or a benchmark fails.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from . import ao, atmosphere as atm, datafiles, lifetime as lt, solar
from ._core import i18n, numbers, units
from .cases import CaseResult, run_ao, run_case, run_density, run_lifetime

PKG = Path(__file__).resolve().parent
i18n.register(PKG / "i18n")


def _cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    t = lambda k, **kw: i18n.t(k, lang, **kw)  # noqa: E731
    out = [f"# {res.title}", ""]
    for tab in res.tables:
        out += [f"## {t(tab.key)}", ""]
        out.append("| " + " | ".join(t(h) for h in tab.head) + " |")
        out.append("|" + "---|" * len(tab.head))
        for r in tab.rows:
            out.append("| " + " | ".join(_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    for e in sorted(set(res.estimates)):
        out += [f"> **{t('orbenv.estimate')}**: {t('orbenv.estimate.' + e)}", ""]
    if res.checks:
        out += [f"## {t('orbenv.checks')}", ""]
        for c in res.checks:
            mark = t("orbenv.pass" if c.passed else "orbenv.fail")
            out.append(f"- **{mark}** {t(c.key, **c.kw)}: {c.detail}")
        out.append("")
    out += [f"## {t('orbenv.result')}", "", "```yaml",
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


def _plot(res: CaseResult, out_dir: Path, lang) -> Path | None:
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    t = lambda k: i18n.t(k, lang)  # noqa: E731
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if res.kind == "density":
        pts = res.data["points"]
        for f in sorted({p["f107"] for p in pts}):
            sel = [p for p in pts if p["f107"] == f]
            ax.semilogx([p["rho_kg_m3"] for p in sel], [p["h_km"] for p in sel], "o-", label=f"F10.7 {f:g}")
        ax.set_xlabel(t("orbenv.axis.rho")); ax.set_ylabel(t("orbenv.axis.h"))
    elif res.kind == "ao" and res.data.get("forecast"):
        for w, d in res.data["forecast"].items():
            ax.plot(range(1, len(d["curve"]) + 1), [c["fluence_cm2"] for c in d["curve"]], label=w)
        ax.set_xlabel(t("orbenv.axis.month")); ax.set_ylabel(t("orbenv.axis.fluence"))
    elif res.kind == "lifetime":
        names = list(res.data["lifetimes"])
        ax.barh(range(len(names)), [res.data["lifetimes"][k]["lifetime_yr"] for k in names])
        ax.set_yticks(range(len(names)), names, fontsize=6)
        ax.set_xlabel(t("orbenv.axis.life"))
    else:
        plt.close(fig)
        return None
    if ax.get_legend_handles_labels()[0]:
        ax.legend()
    return plotting.save(fig, f"orbenv_{res.kind}", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-orbenv", description="Neutral environment, AO and drag lifetime (C2O T11)")
    p.add_argument("--version", action="version", version=f"c2o-orbenv {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write the result and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("density", "ao", "lifetime", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sr = sub.add_parser("rho", parents=[common], help="density at one point")
    sr.add_argument("--h", required=True); sr.add_argument("--f107", type=float, default=140.0)
    sr.add_argument("--model", choices=atm.MODELS, default="table")
    sf = sub.add_parser("flux", parents=[common], help="AO flux on a plate")
    sf.add_argument("--n", type=float, required=True, help="O number density, m^-3")
    sf.add_argument("--v", required=True); sf.add_argument("--temp", required=True)
    sf.add_argument("--angle", default="0 deg", help="normal to ram angle")
    sl = sub.add_parser("life", parents=[common], help="lifetime at constant F10.7")
    sl.add_argument("--h0", required=True); sl.add_argument("--b", type=float, required=True)
    sl.add_argument("--f107", type=float, default=140.0)
    sl.add_argument("--model", choices=("table", "spacecdf", "cira72"), default="table")
    sl.add_argument("--r-ref", default="wgs84")
    sy = sub.add_parser("yields", parents=[common], help="erosion-yield table")
    sy.add_argument("--set", default="misse2")
    sd = sub.add_parser("data", parents=[common], help="shipped tables")
    sd.add_argument("action", choices=("list", "verify", "refresh"))
    sd.add_argument("name", nargs="?")
    sd.add_argument("--gfz", default=None, help="GFZ Kp/ap/F10.7 file for f107_monthly_obs")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--write", default=None, help="write the report to this file (VALIDATION.md)")

    a = p.parse_args(argv)
    lang = a.lang
    t = lambda k, **kw: i18n.t(k, lang, **kw)  # noqa: E731

    if a.cmd in ("density", "ao", "lifetime", "run"):
        fn = {"density": run_density, "ao": run_ao, "lifetime": run_lifetime, "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1)
        print(_dump(res, a.format, lang))
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_dump(res, a.format, lang), encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(t("orbenv.numbers_written", path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(t("orbenv.figure_written", path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "rho":
        h = units.parse(a.h, "length")
        f = atm.density_function(a.model)
        d = {"h_km": h / 1e3, "f107": a.f107, "model": a.model, "rho_kg_m3": f(h, a.f107),
             "scale_height_km": atm.scale_height(f, h, a.f107) / 1e3}
        if a.model == "table":
            c = atm.table().composition(h, a.f107)
            d.update({"T_K": c["T"], "n_O_m3": c["n"]["O"], "O_mass_fraction": c["mass_fraction"]["O"]})
        print(json.dumps(d, indent=2) if a.format == "json" else yaml.safe_dump(d, sort_keys=False))
        return 0

    if a.cmd == "flux":
        import math
        v = units.parse(a.v, "velocity")
        T = units.parse(a.temp, "temperature")
        th = units.parse(a.angle, "angle")
        g = ao.flux(a.n, v, T, math.cos(th))
        d = {"flux_m2_s": g, "flux_cm2_s": g * 1e-4, "cold_beam_m2_s": ao.flux_cold_beam(a.n, v, math.cos(th)),
             "ratio_to_nV": g / (a.n * v), "speed_ratio": ao.speed_ratio(v, T)}
        print(yaml.safe_dump(d, sort_keys=False))
        return 0

    if a.cmd == "life":
        h0 = units.parse(a.h0, "length")
        r_ref = lt.RE if a.r_ref == "wgs84" else units.parse(a.r_ref, "length")
        rho = atm.density_function(a.model)
        r = lt.decay_circular(h0, a.b, solar.constant(a.f107), rho, r_ref)
        q = lt.lifetime_quadrature(h0, a.b, lambda h: rho(h, a.f107), r_ref)
        print(yaml.safe_dump({"h0_km": h0 / 1e3, "B_kg_m2": a.b, "f107": a.f107, "model": a.model,
                              "lifetime_yr": r.years, "quadrature_yr": q}, sort_keys=False))
        return 0

    if a.cmd == "yields":
        rows = {m: {"ey_1e-24_cm3": ao.erosion_yield(m, a.set) / 1e-30, **ao.yield_entry(m, a.set)}
                for m in datafiles.read_yaml("erosion_yields")["sets"][a.set]["materials"]}
        print(yaml.safe_dump({"set": a.set, **ao.yield_source(a.set), "materials": rows},
                             sort_keys=False, allow_unicode=True))
        return 0

    if a.cmd == "data":
        if a.action == "list":
            for k, e in datafiles.manifest().items():
                print(f"{k:28s} {e['file']}")
            return 0
        if a.action == "verify":
            res = datafiles.verify_all()
            for k, ok in res.items():
                print(f"{k:28s} {t('orbenv.pass') if ok else t('orbenv.fail')}")
            return 0 if all(res.values()) else 1
        from . import generate
        target = datafiles.DATA / datafiles.entry(a.name)["file"]
        if a.name == "nrlmsis21_global_mean_ap15":
            generate.global_mean_table(target)
        elif a.name == "f107_monthly_obs" and a.gfz:
            generate.f107_monthly_obs(Path(a.gfz), target)
        else:
            p.error(f"{a.name} is source data or needs --gfz; refresh it by hand")
        print(t("orbenv.refreshed", name=a.name, sha=datafiles.sha256(target)))
        return 0

    if a.cmd == "validate":
        from .validation import report, run_all
        results = run_all()
        text = report(results, a.report)
        print(text, end="")
        if a.write:
            Path(a.write).write_text(text, encoding="utf-8", newline="\n")
        return 0 if all(r.passed for r in results if r.ran) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
