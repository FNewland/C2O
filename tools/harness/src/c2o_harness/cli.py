"""Command line: ``c2o-harness <command> ...``.

    c2o-harness case     --input case.yaml [--out DIR] [--plot]   whole harness (c2o.harness.case/1)
    c2o-harness lines    --input lines.yaml                       PDM line table (c2o.harness.lines/1)
    c2o-harness run      --input <any case>                       dispatch on the schema line
    c2o-harness icd      --input case.yaml                        ICD, connectors and pin allocation
    c2o-harness wirelist --input case.yaml [--csv FILE]           pin-to-pin wiring list
    c2o-harness tests    --input case.yaml [--out DIR]            AIT harness test tables (for ait_kit)
    c2o-harness drawing  --input case.yaml --out DIR [--no-run]   WireViz YAML, and WireViz if installed
    c2o-harness mass     --input case.yaml                        mass roll-up
    c2o-harness wire     --awg 24 [--temp "60 degC"] [--length "0.5 m"] [--current 0.458]
    c2o-harness derate   --awg 24 --n 18 [--rating 150] [--standard msfc|ecss]
    c2o-harness validate [--report md|json|yaml] [--document]

Common options: ``--format md|json|yaml``, ``--lang en|fr``, ``--eosat1 PATH`` (config root,
default sim/configs/eosat1), ``--out DIR`` (writes the documents, ``<kind>_result.<fmt>`` and
appends rows to ``DIR/NUMBERS.md``), ``--plot``. Exit status 1 when a check of the case fails
or a benchmark fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import yaml

from . import __version__, qty, wire
from . import wireviz as wv
from ._core import bench, i18n, numbers
from .cases import CaseResult, run_case, run_harness, run_lines, wiring_list
from .render import ait_md, render_md

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"


def _dump(obj, fmt) -> str:
    if fmt == "json":
        return json.dumps(obj, indent=2, default=str)
    return yaml.safe_dump(json.loads(json.dumps(obj, default=str)), sort_keys=False, allow_unicode=True)


def _emit(res: CaseResult, fmt: str, lang, tables=None) -> str:
    return render_md(res, lang, tables) if fmt == "md" else _dump(res.as_dict(), fmt)


def _write(out: Path, name: str, text: str, lang) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    p = out / name
    p.write_text(text, encoding="utf-8")
    print(i18n.t("harness.written", lang, path=p), file=sys.stderr)
    return p


def plot_routes(res: CaseResult, out_dir: Path, lang) -> Path | None:
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    h = res.harness
    if h is None:
        return None
    plotting.apply_style()
    fig = plt.figure(figsize=(6.4, 5.2))
    ax = fig.add_subplot(111, projection="3d")
    if h.trunk:
        for a, b in h.trunk.edges:
            p, q = h.trunk.nodes[a], h.trunk.nodes[b]
            n = h.edge_count.get((a, b) if a <= b else (b, a), 0)
            ax.plot([p[0], q[0]], [p[1], q[1]], [p[2], q[2]], color=plotting.COLORS["accent"],
                    lw=0.8 + 0.15 * n)
    for u in h.units.values():
        ax.scatter(*u.position, color=plotting.COLORS["accent_2"], s=18)
        ax.text(*u.position, f" {u.id}", fontsize=7)
    ax.set_xlabel(i18n.t("harness.axis.x", lang))
    ax.set_ylabel(i18n.t("harness.axis.y", lang))
    ax.set_zlabel(i18n.t("harness.axis.z", lang))
    ax.set_title(i18n.t("harness.axis.title", lang))
    return plotting.save(fig, "harness_routing", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-harness", description="Spacecraft wire harness (C2O T22)")
    p.add_argument("--version", action="version", version=f"c2o-harness {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write documents and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="draw the routing figure (case)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("case", "lines", "run", "icd", "wirelist", "tests", "drawing", "mass"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} from a case file")
        sp.add_argument("--input", required=True)
        if name == "wirelist":
            sp.add_argument("--csv", default=None, help="also write the list as CSV")
        if name == "drawing":
            sp.add_argument("--no-run", action="store_true", help="write the WireViz YAML only")
    sub.add_parser("families", parents=[common], help="list the connector families held as data")
    sg = sub.add_parser("parts", parents=[common],
                        help="pins, ports and stack check of a GenCube mission (needs GenCube)")
    sg.add_argument("--mission", required=True, help="a gencube.mission/1 file")
    sg.add_argument("--designator", default=None, help="one selected part (default: all)")
    sw = sub.add_parser("wire", parents=[common], help="resistance, drop and mass of one wire")
    sw.add_argument("--awg", type=int, required=True)
    sw.add_argument("--temp", default="20 degC")
    sw.add_argument("--length", default="1 m")
    sw.add_argument("--current", type=float, default=0.0, help="A")
    sd = sub.add_parser("derate", parents=[common], help="derated current of a wire in a bundle")
    sd.add_argument("--awg", type=int, required=True)
    sd.add_argument("--n", type=int, default=1)
    sd.add_argument("--rating", type=float, default=200.0, help="wire temperature rating, C")
    sd.add_argument("--standard", choices=("msfc", "ecss"), default="msfc")
    sd.add_argument("--env", default=None, help='ECSS environment temperature, e.g. "70 degC"')
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--document", action="store_true", help="print the whole VALIDATION.md")
    sv.add_argument("--dir", default=str(BENCH_DIR))

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in ("case", "lines", "run", "icd", "wirelist", "tests", "drawing", "mass"):
        fn = {"case": run_harness, "lines": run_lines}.get(a.cmd, run_case)
        res = fn(a.input, a.eosat1)
        out = Path(a.out) if a.out else None
        if a.cmd in ("icd", "wirelist", "tests", "drawing", "mass") and res.harness is None:
            p.error(f"{a.cmd} needs a c2o.harness.case/1 file")
        if a.cmd == "icd":
            text = _emit(res, a.format, lang, ("icd", "connectors", "pins"))
        elif a.cmd == "mass":
            text = _emit(res, a.format, lang, ("mass", "bundles"))
        elif a.cmd == "wirelist":
            text = _emit(res, a.format, lang, ("wiring",))
            if a.csv:
                with open(a.csv, "w", newline="", encoding="utf-8") as fh:
                    w = csv.writer(fh)
                    w.writerow(next(t[1] for t in res.tables if t[0] == "wiring"))
                    w.writerows(wiring_list(res.harness))
        elif a.cmd == "tests":
            text = ait_md(res.ait, lang) if a.format == "md" else _dump(res.ait, a.format)
        elif a.cmd == "drawing":
            text = wv.to_yaml(res.harness)
            if out:
                _write(out, "harness.yml", text, lang)
                if not a.no_run:
                    if wv.available():
                        rr = wv.run(res.harness, out)
                        print(i18n.t("harness.wireviz.ran", lang, version=rr.version, rc=rr.returncode),
                              file=sys.stderr)
                        if not rr.ok:
                            print(rr.stderr, file=sys.stderr)
                            return 1
                    else:
                        print(i18n.t("harness.wireviz.missing", lang), file=sys.stderr)
                return 0
        else:
            text = _emit(res, a.format, lang)
        print(text)
        if out and a.cmd in ("case", "lines", "run"):
            ext = a.format
            _write(out, f"{res.kind}_result.{ext}", text, lang)
            numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            if res.harness is not None:
                _write(out, "icd.md", render_md(res, lang, ("icd", "connectors", "pins")), lang)
                _write(out, "wiring_list.md", render_md(res, lang, ("wiring",)), lang)
                _write(out, "ait_tests.yaml", _dump(res.ait, "yaml"), lang)
                _write(out, "ait_tests.md", ait_md(res.ait, lang), lang)
                _write(out, "harness.yml", wv.to_yaml(res.harness), lang)
                if a.plot:
                    fig = plot_routes(res, out, lang)
                    if fig:
                        print(i18n.t("harness.written", lang, path=fig), file=sys.stderr)
        elif out and a.cmd == "tests":
            _write(out, "ait_tests.yaml", _dump(res.ait, "yaml"), lang)
            _write(out, "ait_tests.md", ait_md(res.ait, lang), lang)
        return 0 if res.passed else 1

    if a.cmd == "families":
        from . import connectors as cx
        print(f"# {i18n.t('harness.families.title', lang)}\n")
        for name, f in cx.families().items():
            line = f"- {name}: {f['layout']}, {f['sizes']}"
            if not f["usable"]:
                line += " [TO CONFIRM] " + i18n.t("harness.families.todo", lang, doc=f["document_to_read"])
            print(line)
        return 0

    if a.cmd == "parts":
        from c2o_core import parts as core_parts
        try:
            from . import gencube as gc
            mission = core_parts.load_mission(a.mission)
            out_doc = {"parts": [gc.part_interface(mission, d) for d in
                                 ([a.designator] if a.designator else sorted(mission.parts))]}
            if mission.project.stacks():
                out_doc["stack_check"] = {st: gc.stack_check(mission, st, lang or "en")
                                          for st in mission.project.stacks()}
        except core_parts.PartsUnavailable as exc:
            print(str(exc), file=sys.stderr)
            return 2
        except core_parts.PartsError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        print(_dump(out_doc, "json" if a.format == "json" else "yaml"))
        return 0

    if a.cmd == "wire":
        T = qty.parse(a.temp, "temperature")
        L = qty.parse(a.length, "length")
        r = wire.resistance_per_m(a.awg, T)
        d = {"awg": a.awg, "diameter_mm": wire.awg_diameter_m(a.awg) * 1e3,
             "area_mm2": wire.awg_area_m2(a.awg) * 1e6, "temp_c": T - 273.15,
             "mohm_per_m": r * 1e3, "length_m": L, "resistance_mohm": r * L * 1e3,
             "round_trip_drop_mV": 2 * L * r * a.current * 1e3, "loss_mW": 2 * L * r * a.current ** 2 * 1e3,
             "copper_g_per_m": wire.conductor_mass_per_m(a.awg) * 1e3}
        print(_dump(d, "json" if a.format == "json" else "yaml"))
        return 0

    if a.cmd == "derate":
        env = qty.parse(a.env, "temperature") if a.env else None
        d = wire.derated_current(a.awg, a.n, a.standard, a.rating, env)
        print(_dump(d.as_dict(), "json" if a.format == "json" else "yaml"))
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        if a.document:
            from .validation_doc import document
            print(document(results), end="")
        else:
            print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
