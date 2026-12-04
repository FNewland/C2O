"""Command line: ``c2o-dvbud <command> ...``.

    c2o-dvbud budget   --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-dvbud blowdown --input case.yaml
    c2o-dvbud disposal --input case.yaml
    c2o-dvbud run      --input case.yaml               (dispatch on the schema line)
    c2o-dvbud rocket   --m0 "12.4 kg" --isp 208 (--dv "5 m/s" | --mp "0.1 kg") [--thrust "0.33 N"]
    c2o-dvbud hohmann  --from "513 km" --to "390 km"
    c2o-dvbud perigee  --alt "513 km" --perigee "390 km"
    c2o-dvbud lifetime --alt "513 km" [--perigee "390 km"] --B 77.9 [--scale 0.35 | --f107 70 | --scenario weak]
    c2o-dvbud validate [--report md|json|yaml] [--write VALIDATION.md]

Common options: ``--eosat1 PATH`` (config root for ``{eosat1: ...}`` references),
``--lang en|fr``, ``--format``, ``--out DIR``, ``--plot``. Exit status is 1 when a check of
the case fails (a negative dv margin, propellant that runs out, a disposal over the rule)
or a benchmark fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers, units
from .cases import CaseResult, run_blowdown, run_budget, run_case, run_disposal

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"
_STATUS = ("benchmarked", "engineering estimate", "input")


def _jsonable(obj):
    return json.loads(json.dumps(obj, default=str))


def _tx(v, lang: str | None) -> str:
    """Render a cell: i18n messages in the output language, floats to 4 figures."""
    if hasattr(v, "text"):
        return v.text(lang)
    if isinstance(v, float):
        return f"{v:.4g}"
    if isinstance(v, str) and v in _STATUS:
        return i18n.t(f"dvbud.status.{v.replace(' ', '_')}", lang)
    return str(v)


def _col(key: str, lang: str | None) -> str:
    if key.startswith("life:"):
        return i18n.t("dvbud.col.life", lang, model=key[5:])
    return i18n.t(f"dvbud.col.{key}", lang)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {_tx(res.title, lang)}", ""]
    for name, head, rows in res.tables:
        out += [f"## {i18n.t(f'dvbud.table.{name}', lang)}", ""]
        out.append("| " + " | ".join(_col(h, lang) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_tx(c, lang).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.notes:
        out += [f"## {i18n.t('dvbud.notes', lang)}", ""]
        out += [f"- {i18n.t(n, lang)}" for n in res.notes]
        out.append("")
    if res.checks:
        out += [f"## {i18n.t('dvbud.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("dvbud.pass" if c.passed else "dvbud.fail", lang)
            out.append(f"- **{mark}** {_tx(c.name, lang)}: {_tx(c.detail, lang)}")
        out.append("")
    out += [f"## {i18n.t('dvbud.result', lang)}", "", "```yaml",
            yaml.safe_dump(_jsonable(res.data), sort_keys=False, allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _body(res: CaseResult, fmt: str, lang: str | None) -> str:
    if fmt == "json":
        return json.dumps(_jsonable(res.as_dict()), indent=2) + "\n"
    if fmt == "yaml":
        return yaml.safe_dump(_jsonable(res.as_dict()), sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang: str | None) -> Path | None:
    from c2o_core import plotting
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if res.kind == "budget":
        lines = res.data["lines"]
        names = [l["name"] for l in lines]
        ax.barh(names[::-1], [l["dv_m_s"] for l in lines][::-1], color=plotting.COLORS["accent"])
        ax.axvline(0, color=plotting.COLORS["ink"], lw=0.8)
        ax.set_xlabel(i18n.t("dvbud.axis.dv", lang))
    elif res.kind == "blowdown":
        seq = res.data.get("sequence") or []
        if not seq:
            plt.close(fig)
            return None
        t = [0.0]
        p = [seq[0]["p_before"] / 1e5]
        for b in seq:
            t.append(t[-1] + b["t"])
            p.append(b["p_after"] / 1e5)
        ax.plot(t, p, "o-", color=plotting.COLORS["accent"])
        ax.set_xlabel(i18n.t("dvbud.axis.firing_time", lang))
        ax.set_ylabel(i18n.t("dvbud.axis.pressure", lang))
    elif res.kind == "disposal":
        part = (res.data.get("propulsive") or {}).get("partial")
        if not part:
            plt.close(fig)
            return None
        hp = [r["perigee_km"] for r in part]
        for k in part[0]:
            if k.startswith("life_"):
                ax.plot(hp, [r[k] for r in part], "o-", label=k[5:-3])
        ax.axhline(5.0, color=plotting.COLORS["grey"], ls="--", lw=0.8)
        ax.set_xlabel(i18n.t("dvbud.axis.perigee", lang))
        ax.set_ylabel(i18n.t("dvbud.axis.lifetime", lang))
        ax.legend(fontsize=7)
    else:  # pragma: no cover
        plt.close(fig)
        return None
    return plotting.save(fig, f"dvbud_{res.kind}", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-dvbud", description="dv budgets, propellant and disposal (C2O T9)")
    p.add_argument("--version", action="version", version=f"c2o-dvbud {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure into --out")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("budget", "blowdown", "disposal", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sr = sub.add_parser("rocket", parents=[common], help="rocket equation for one burn")
    sr.add_argument("--m0", required=True, help='initial mass, e.g. "12.4 kg"')
    sr.add_argument("--isp", type=float, required=True, help="Isp in s")
    sr.add_argument("--dv", default=None, help='e.g. "5 m/s"')
    sr.add_argument("--mp", default=None, help='propellant mass, e.g. "0.4 kg"')
    sr.add_argument("--thrust", default=None, help='e.g. "0.33 N" (adds the burn time)')
    sh = sub.add_parser("hohmann", parents=[common], help="Hohmann transfer between circular altitudes")
    sh.add_argument("--from", dest="h1", required=True)
    sh.add_argument("--to", dest="h2", required=True)
    sg = sub.add_parser("perigee", parents=[common], help="perigee-lowering (disposal) burn")
    sg.add_argument("--alt", required=True)
    sg.add_argument("--perigee", required=True)
    sl = sub.add_parser("lifetime", parents=[common], help="drag lifetime, circular or alt x perigee")
    sl.add_argument("--alt", required=True)
    sl.add_argument("--perigee", default=None)
    sl.add_argument("--B", type=float, required=True, help="ballistic coefficient m/(C_D A), kg/m2")
    g = sl.add_mutually_exclusive_group()
    g.add_argument("--scale", default="1.0", help="exponential model scale (number, mean, solar_minimum, design)")
    g.add_argument("--f107", type=float, default=None, help="SpaceCDF NRLMSIS 2.1 at constant F10.7")
    g.add_argument("--scenario", default=None, help="SpaceCDF solar-cycle scenario (strong, nominal, weak)")
    sl.add_argument("--start-year", type=float, default=2026.5)
    sl.add_argument("--stop", default="120 km")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--write", default=None, help="write the full VALIDATION.md (with --report md)")

    a = p.parse_args(argv)
    lang = a.lang

    def emit(obj):
        print(json.dumps(_jsonable(obj), indent=2) if a.format == "json"
              else yaml.safe_dump(_jsonable(obj), sort_keys=False, allow_unicode=True), end="")

    if a.cmd in ("budget", "blowdown", "disposal", "run"):
        fn = {"budget": run_budget, "blowdown": run_blowdown, "disposal": run_disposal, "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1)
        body = _body(res, a.format, lang)
        print(body, end="")
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("dvbud.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("dvbud.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "rocket":
        from . import rocket as R
        m0 = units.parse(a.m0, "mass")
        out = {"m0_kg": m0, "isp_s": a.isp, "c_m_s": R.exhaust_velocity(a.isp)}
        if a.dv is not None:
            dv = units.parse(a.dv, "velocity")
            out.update(dv_m_s=dv, propellant_kg=R.propellant_for_dv(m0, dv, a.isp))
        elif a.mp is not None:
            mp = units.parse(a.mp, "mass")
            dv = R.dv_from_masses(m0, m0 - mp, a.isp)
            out.update(propellant_kg=mp, dv_m_s=dv)
        else:
            p.error("rocket needs --dv or --mp")
        if a.thrust:
            f = units.parse(a.thrust, "force")
            out.update(thrust_N=f, burn_time_s=R.burn_time(m0, out["dv_m_s"], f, a.isp),
                       burn_time_constant_mass_s=R.burn_time_constant_mass(m0, out["dv_m_s"], f))
        emit(out)
        return 0

    if a.cmd == "hohmann":
        from .manoeuvres import hohmann, radius_of
        r1, r2 = radius_of(units.parse(a.h1, "length")), radius_of(units.parse(a.h2, "length"))
        dv1, dv2, tof = hohmann(r1, r2)
        emit({"r1_km": r1 / 1e3, "r2_km": r2 / 1e3, "dv1_m_s": dv1, "dv2_m_s": dv2,
              "dv_total_m_s": dv1 + dv2, "tof_s": tof})
        return 0

    if a.cmd == "perigee":
        from .manoeuvres import perigee_lowering, perigee_lowering_linear, radius_of
        r, rp = radius_of(units.parse(a.alt, "length")), radius_of(units.parse(a.perigee, "length"))
        emit({"r_km": r / 1e3, "rp_km": rp / 1e3, "dv_m_s": perigee_lowering(r, rp),
              "dv_linear_m_s": perigee_lowering_linear(r, rp)})
        return 0

    if a.cmd == "lifetime":
        from .lifetime import YEAR, Exponential, SpaceCDFMsis, lifetime_circular, lifetime_eccentric
        alt = units.parse(a.alt, "length")
        stop = units.parse(a.stop, "length")
        if a.f107 is not None or a.scenario is not None:
            model = SpaceCDFMsis(a.f107, a.scenario)
        else:
            try:
                model = Exponential(float(a.scale))
            except ValueError:
                model = Exponential(a.scale)
        if a.perigee:
            hp = units.parse(a.perigee, "length")
            d = lifetime_eccentric(hp, alt, a.B, model, a.start_year, stop)
        else:
            d = lifetime_circular(alt, a.B, model, a.start_year, stop)
        emit({"model": model.label, "lifetime_yr": d.lifetime / YEAR, "capped": d.capped,
              "start_year": a.start_year, "stop_km": stop / 1e3})
        return 0

    if a.cmd == "validate":
        if a.write:
            from .validation import document
            text, ok = document(a.dir)
            Path(a.write).write_text(text, encoding="utf-8")
            print(text, end="")
            return 0 if ok else 1
        results = bench.run(bench.load_dir(a.dir))
        print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2  # pragma: no cover


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())


__all__ = ["main", "render_md"]
