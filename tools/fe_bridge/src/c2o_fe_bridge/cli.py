"""Command line: ``c2o-fe_bridge <command> ...``.

    c2o-fe_bridge plate --input case.yaml          plate modes on a mesh series
    c2o-fe_bridge beam  --input case.yaml          cantilever: deflection, frequencies, stress
    c2o-fe_bridge frame --input case.yaml [--nx N] [--quick] [--workdir DIR]
    c2o-fe_bridge run   --input case.yaml          (dispatch on the schema line)
    c2o-fe_bridge cad   --input frame_case.yaml --out DIR     STEP files from the CadQuery front end
    c2o-fe_bridge programs                         gmsh / ccx / CadQuery found and their versions
    c2o-fe_bridge status                           method status from the benchmarks
    c2o-fe_bridge validate [--report md|json|yaml] [--full [--results DIR]] [--write PATH]

Common options: ``--input``, ``--eosat1 PATH`` (config root for ``{eosat1: ...}``
references), ``--out DIR`` (result file, NUMBERS.md rows, solver decks under DIR/work),
``--format md|json|yaml``, ``--lang en|fr``, ``--plot``. Exit status 1 when a check fails
(a margin, a frequency requirement, a model check, a benchmark), 2 when Gmsh or CalculiX is
missing for a command that needs them.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__, programs, validation
from ._core import i18n, numbers
from .cases import CaseError, CaseResult, note_text, run_beam, run_case, run_frame, run_plate

PKG = Path(__file__).resolve().parent

STATUS_KEY = {validation.VALIDATED: "fe_bridge.status.validated",
              validation.TO_CONFIRM: "fe_bridge.status.to_confirm",
              validation.ESTIMATE: "fe_bridge.status.estimate"}


def _cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def _col(h: str, lang) -> str:
    try:
        return i18n.t(f"fe_bridge.col.{h}", lang)
    except KeyError:
        return h


def render_md(res: CaseResult, lang: str | None = None) -> str:
    st = res.method_status
    out = [f"# {res.title}", "", f"*{i18n.t('fe_bridge.method_status', lang)} {i18n.t(STATUS_KEY[st], lang)}*",
           "", f"*{i18n.t('fe_bridge.programs_used', lang, **programs.versions())}*", ""]
    for name, head, rows in res.tables:
        out.append(f"**{i18n.t('fe_bridge.table.' + name, lang)}**")
        out.append("")
        out.append("| " + " | ".join(_col(h, lang) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.notes:
        out += [f"## {i18n.t('fe_bridge.notes', lang)}", ""] + [f"- {note_text(n, lang)}" for n in res.notes] + [""]
    if res.checks:
        out += [f"## {i18n.t('fe_bridge.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("fe_bridge.pass" if c.passed else "fe_bridge.fail", lang)
            out.append(f"- **{mark}** {c.label(lang)}: {c.detail}")
        out.append("")
    data = {k: v for k, v in res.as_dict()["result"].items() if k not in ("model_checks",)}
    for k in ("random",):
        if k in data:
            for bc, axes in data[k].items():
                if isinstance(axes, dict):
                    for ax in axes.values():
                        if isinstance(ax, dict):
                            ax.pop("fq", None)
                            ax.pop("H", None)
    out += [f"## {i18n.t('fe_bridge.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(data, default=str)), sort_keys=False,
                           allow_unicode=True, width=110).rstrip(), "```", ""]
    return "\n".join(out)


def _body(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False,
                              allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang) -> Path | None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from c2o_core import plotting
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if res.kind == "plate":
        n = [m["n_short"] for m in res.data["meshes"]]
        f = [m["f_Hz"][0] for m in res.data["meshes"]]
        ax.semilogx(n, f, "o-", label=res.data["element"])
        ax.axhline(res.data["reference"]["f1_Hz"], color=plotting.COLORS.get("grey", "grey"), ls="--",
                   label=i18n.t("fe_bridge.legend.reference", lang))
        ax.set_xlabel(i18n.t("fe_bridge.axis.elements", lang))
        ax.set_ylabel(i18n.t("fe_bridge.axis.f1", lang))
    elif res.kind == "frame6u" and "random" in res.data:
        rnd = res.data["random"]
        for bc in ("A", "B"):
            for nm, r in (rnd.get(bc) or {}).items():
                ax.loglog(r["fq"], r["H"], label=f"{bc} {nm}")
        ax.set_xlabel(i18n.t("fe_bridge.axis.frequency", lang))
        ax.set_ylabel(i18n.t("fe_bridge.axis.h", lang, unit=rnd["unit"]))
    else:
        plt.close(fig)
        return None
    ax.legend()
    return plotting.save(fig, f"fe_bridge_{res.kind}", out_dir, lang, strict=False)


def _write_out(res: CaseResult, out: Path, fmt: str, lang, plot: bool) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{res.kind}_result.{fmt}").write_text(_body(res, fmt, lang), encoding="utf-8")
    if fmt != "json":   # validate --full reads the JSON form
        (out / f"{res.kind}_result.json").write_text(_body(res, "json", lang), encoding="utf-8")
    path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
    print(i18n.t("fe_bridge.numbers_written", lang, path=path), file=sys.stderr)
    if plot:
        fig = _plot(res, out, lang)
        if fig:
            print(i18n.t("fe_bridge.figure_written", lang, path=fig), file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-fe_bridge", description="Scripted open FE route (C2O T4)")
    p.add_argument("--version", action="version", version=f"c2o-fe_bridge {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write the result, NUMBERS.md and the solver decks here")
    common.add_argument("--plot", action="store_true", help="write a figure (plate, frame)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("plate", "beam", "frame", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
        sp.add_argument("--workdir", default=None, help="solver working directory (default DIR/work or a temp dir)")
        if name in ("frame", "run"):
            sp.add_argument("--nx", type=int, default=None, help="elements across X (overrides the case)")
            sp.add_argument("--quick", action="store_true", help="skip the free-free and rigid-body checks")
    sc = sub.add_parser("cad", parents=[common], help="STEP files of a frame6u case (CadQuery)")
    sc.add_argument("--input", required=True)
    sub.add_parser("programs", parents=[common], help="external programs and their versions")
    sub.add_parser("status", parents=[common], help="method status from the benchmarks")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--full", action="store_true", help="the whole VALIDATION.md (runs the EOSAT-1 examples)")
    sv.add_argument("--results", default=None, help="read frame6u_result.json here instead of running nx 10")
    sv.add_argument("--write", default=None, help="write the report to this file")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in ("plate", "beam", "frame", "run"):
        if not programs.have_fe():
            print(i18n.t("fe_bridge.missing", lang, **programs.versions()), file=sys.stderr)
            return 2
        wd = a.workdir or (str(Path(a.out) / "work") if a.out else None)
        try:
            if a.cmd == "frame":
                res = run_frame(a.input, a.eosat1, wd, nx=a.nx, quick=a.quick)
            elif a.cmd == "run":
                res = run_case(a.input, a.eosat1, wd, nx=a.nx, quick=a.quick)
            else:
                res = {"plate": run_plate, "beam": run_beam}[a.cmd](a.input, a.eosat1, wd)
        except CaseError as exc:
            print(f"{i18n.t('fe_bridge.case_error', lang)} {exc}", file=sys.stderr)
            return 2
        print(_body(res, a.format, lang))
        if a.out:
            _write_out(res, Path(a.out), a.format, lang, a.plot)
        return 0 if res.passed else 1

    if a.cmd == "cad":
        from . import cad
        from .cases import _load, build_frame, FRAME_KEYS
        if not cad.available():
            print(i18n.t("fe_bridge.no_cadquery", lang), file=sys.stderr)
            return 2
        case, _ = _load(a.input, "c2o.fe_bridge.frame6u/1", FRAME_KEYS, a.eosat1)
        model, extra = build_frame(case)
        out = Path(a.out or ".")
        out.mkdir(parents=True, exist_ok=True)
        g = cad.FrameGeometry(model.X, model.Y, model.levels, extra["windows"],
                              deck_t=[model.decks[n].t for n in model.deck_names])
        for f in (cad.midsurface_step(g, out / "frame_midsurface.step"), cad.solid_step(g, out / "frame_solid.step")):
            print(i18n.t("fe_bridge.step_written", lang, path=f))
        return 0

    if a.cmd == "programs":
        from . import cad
        v = programs.versions()
        rows = {"gmsh": v["gmsh"], "ccx": v["ccx"], "cadquery": cad.version()}
        print(yaml.safe_dump(rows, sort_keys=False) if a.format != "json" else json.dumps(rows))
        return 0 if programs.have_fe() else 2

    if a.cmd == "status":
        for fam, st in validation.table().items():
            print(f"{fam:8s} {i18n.t(STATUS_KEY[st], lang)}")
        return 0

    if a.cmd == "validate":
        from .report import validation_md
        outs = validation.run_all()
        if a.full:
            text = validation_md(outs, results_dir=a.results, lang=lang)
        else:
            text = validation.report(outs, a.report)
        if a.write:
            Path(a.write).write_text(text, encoding="utf-8")
        print(text, end="")
        return 0 if all(o.passed or o.result is None for o in outs) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
