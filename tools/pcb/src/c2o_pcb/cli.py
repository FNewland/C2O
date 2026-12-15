"""Command line: ``c2o-pcb <command> ...``.

    c2o-pcb stackup   --input case.yaml          stack-up, symmetry, controlled impedance
    c2o-pcb powertree --input case.yaml          rail currents, losses, budget, trips
    c2o-pcb traces    --input case.yaml [--fab]  widths, drops, net classes, KiCad rules and coupon
    c2o-pcb derate    --input case.yaml          part stress analysis (EEE-INST-002, ECSS)
    c2o-pcb thermal   --input case.yaml [--plot] copper spreading, via fields, junction temperatures
    c2o-pcb board     --input case.yaml          KiCad netlist, BOM, connectivity checks
    c2o-pcb run       --input case.yaml          dispatch on the schema line
    c2o-pcb width     --current 3.2 --copper "2 oz" --dt "10 K" [--layer internal] [--env air]
    c2o-pcb impedance --kind microstrip --w "0.3 mm" --h "0.2 mm" --er 4.3 [--t "35 um"] [--fieldsolve]
    c2o-pcb via       --hole "0.3 mm" --plating "25 um" --length "1.6 mm" [--current 0.7 --drop "5 mV"]
    c2o-pcb fab       --pcb board.kicad_pcb --out DIR       Gerber, drill, placement (kicad-cli)
    c2o-pcb check-board --pcb board.kicad_pcb --input traces.yaml
    c2o-pcb tools                                versions of the external programs found
    c2o-pcb validate  [--report md|json|yaml] [--write VALIDATION.md]

Common options: ``--format md|json|yaml``, ``--lang en|fr``, ``--eosat1 PATH``, ``--out DIR``
(writes ``<kind>_result.<fmt>``, the case's KiCad and BOM files, and appends rows to
``DIR/NUMBERS.md``). Exit status 1 when a check fails (a margin, a derating limit, a drop, a
board track narrower than its class) or a benchmark fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from . import copper, current, impedance
from . import kicad as KC
from ._core import bench, i18n, numbers
from .cases import CaseResult, _t, run_case, RUNNERS
from .fieldsolve import solve_line
from .methods import BENCH_DIR
from .qty import OZ_THICKNESS_M, length, q

PKG = Path(__file__).resolve().parent
i18n.register(PKG / "i18n")


def _cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for _name, head, rows in res.tables:
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.methods:
        out += [f"## {i18n.t('pcb.methods', lang)}", ""]
        for m, st in res.methods.items():
            key = "pcb.status.benchmarked" if st == "benchmarked" else "pcb.status.estimate"
            out.append(f"- `{m}`: {i18n.t(key, lang)}")
        out.append("")
        if any(st != "benchmarked" for st in res.methods.values()):
            out += [i18n.t("pcb.estimate_note", lang), ""]
    if res.notes:
        out += [f"## {i18n.t('pcb.notes', lang)}", ""] + [f"- {n}" for n in res.notes] + [""]
    if res.checks:
        out += [f"## {i18n.t('pcb.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("pcb.pass" if c.passed else "pcb.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    out += [f"## {i18n.t('pcb.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(res.data, default=str)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _dump(obj, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(obj, indent=2, default=str)
    return yaml.safe_dump(json.loads(json.dumps(obj, default=str)), sort_keys=False, allow_unicode=True)


def _plot_thermal(res: CaseResult, path: Path, out: Path, lang) -> Path | None:
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    import numpy as np
    from . import thermal as TH
    from .cases import THERM_KEYS, _load, _q
    # re-run the solver for the field (the case result keeps numbers only)
    doc, _, _ = _load(path, "c2o.pcb.thermal/1", THERM_KEYS)
    g_s = res.data["g_s_W_K"]
    L, W = (x * 1e-3 for x in res.data["board_mm"])
    srcs = []
    for p in doc.get("parts") or []:
        sz = p.get("size", ["5 mm", "5 mm"])
        srcs.append(TH.Source(p["name"], _q(p["power"], "power", "p"), _q(p["x"], "length", "x"),
                              _q(p["y"], "length", "y"), _q(sz[0], "length", "s"), _q(sz[1], "length", "s")))
    fd = TH.plate_fd(L, W, g_s, srcs, tuple(res.data["clamped"]), res.data["h_rad_W_m2K"], None,
                     res.data["uniform_power_W"])
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(5.6, 4.4))
    im = ax.imshow(np.asarray(fd.field).T, origin="lower", extent=(0, L * 1e3, 0, W * 1e3), cmap="inferno")
    fig.colorbar(im, ax=ax, label=_t("axis.rise"))
    for s in srcs:
        ax.add_patch(plt.Rectangle(((s.x - s.w / 2) * 1e3, (s.y - s.h / 2) * 1e3), s.w * 1e3, s.h * 1e3,
                                   fill=False, ec="white", lw=0.8))
        ax.text(s.x * 1e3, s.y * 1e3, s.name, color="white", ha="center", va="center", fontsize=7)
    ax.set_xlabel(_t("axis.x"))
    ax.set_ylabel(_t("axis.y"))
    return plotting.save(fig, "pcb_thermal_map", out, lang, strict=False)


def _write_outputs(res: CaseResult, a, lang, path) -> None:
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ext = a.format
    body = render_md(res, lang) if ext == "md" else _dump(res.as_dict(), ext)
    (out / f"{res.kind}_result.{ext}").write_text(body, encoding="utf-8")
    for name, text in res.files.items():
        (out / name).write_text(text, encoding="utf-8")
    p = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
    print(i18n.t("pcb.numbers_written", lang, path=p), file=sys.stderr)
    if res.files:
        print(i18n.t("pcb.files_written", lang, path=out), file=sys.stderr)
    if getattr(a, "plot", False) and res.kind == "thermal":
        f = _plot_thermal(res, Path(path), out, lang)
        print(i18n.t("pcb.figure_written", lang, path=f), file=sys.stderr)
    if getattr(a, "fab", False) and res.kind == "traces":
        name = next(n for n in res.files if n.endswith("_coupon.kicad_pcb"))
        try:
            man = KC.export_fab(out / name, out / "fab")
            print(i18n.t("pcb.fab_written", lang, path=out / "fab", version=man["version"]), file=sys.stderr)
        except KC.KicadUnavailable as e:
            print(i18n.t("pcb.kicad_missing", lang, why=e), file=sys.stderr)


# ---------------------------------------------------------------- validation report
ROUTES = [
    ("Every impedance (microstrip, symmetric and offset stripline, pairs)",
     "closed form vs 2-D finite-volume field solver (Richardson-extrapolated)", "within 1 % (single), 5 % (pairs)",
     "test_pcb_impedance.py::test_closed_forms_against_field_solver"),
    ("Stripline, zero thickness", "Cohn exact vs field solver; Wheeler 1978 at t -> 0 vs Cohn",
     "0.5 %; 1 %", "test_pcb_impedance.py::test_stripline_exact_and_wheeler"),
    ("Wide-strip limits", "parallel-plate limits Z = eta0 b/(4 w sqrt(er)) and eta0 h/(w sqrt(er))",
     "2 %", "test_pcb_impedance.py::test_wide_strip_limits"),
    ("Width for a target impedance", "Z(solve_width(Z0)) = Z0", "1e-9 rel.", "test_pcb_impedance.py::test_solve_width_round_trip"),
    ("IPC-2221 width and current", "closed-form inverse vs brentq root of the forward relation", "1e-9 rel.",
     "test_pcb_current.py::test_inverses_against_root_finding"),
    ("Brooks-Adam fits", "inverse vs root finding; dT proportional to I^a at fixed width; vacuum hotter than air",
     "1e-9 rel.", "test_pcb_current.py::test_brooks_adam_structure"),
    ("Copper resistance", "trace R = R_sq x squares; via R vs annulus integral; NBS 0.00393 slope",
     "1e-12 rel.", "test_pcb_copper.py"),
    ("Power tree", "energy balance P_in = P_loads + losses at every corner; S6 options by hand",
     "1e-9 rel.", "test_pcb_powertree.py::test_energy_balance"),
    ("Design current", "each D4 Table 10.2 line current recomputed by hand from the configuration",
     "1e-3 A", "test_pcb_powertree.py::test_d4_table_10_2_by_hand"),
    ("Derating", "D4 analysis/ch10_derating.py run as a separate process: same capacitor, monitor and MOSFET stresses",
     "1e-3", "test_pcb_derating.py::test_matches_d4_script"),
    ("Copper spreading", "finite volumes vs closed forms: two-edge strip (line and uniform), radial disc, radial fin",
     "1 % / 3 %", "test_pcb_thermal.py"),
    ("Netlist", "own KiCad netlist writer vs SKiDL (MIT) netlist of the same board: same connectivity",
     "identical", "test_pcb_netlist.py::test_skidl_route"),
    ("KiCad outputs", "coupon board through kicad-cli: Gerber track widths per net and drill sizes read back; "
     "job-file stack-up thickness", "1 um", "test_pcb_kicad.py::test_coupon_fab_round_trip"),
]


def validation_report(fmt: str = "md", lang: str | None = None) -> tuple[str, bool]:
    from .methods import table as method_table
    results = bench.run(bench.load_dir(BENCH_DIR))
    ok = all(r.passed for r in results)
    if fmt != "md":
        return bench.report(results, fmt), ok
    L = [f"# {i18n.t('pcb.validate.title', lang)}", "",
         f"Output of `c2o-pcb validate --report md` (c2o_pcb {__version__}). Status column: **V** = source "
         "read and confirmed on the date shown; **consistency** = agreement with a number another C2O "
         "volume publishes; **closed form** = no external source needed.", "",
         f"## 1. {i18n.t('pcb.validate.bench', lang)}", "", bench.report(results, "md").rstrip(), "",
         f"## 2. {i18n.t('pcb.validate.methods', lang)}", "",
         "| Method | Description | Benchmarks | Status |", "|---|---|---|---|"]
    for m, d, ids, st in method_table(results):
        L.append(f"| `{m}` | {d} | {ids} | {st} |")
    L += ["", "A method with no passing benchmark is labelled \"engineering estimate\" in every output that "
          "uses it; its NUMBERS rows are of kind `estimated`.", "",
          f"## 3. {i18n.t('pcb.validate.routes', lang)}", "",
          "| # | Quantity | Check | Agreement | Test |", "|---|---|---|---|---|"]
    for i, (qty, chk, agr, test) in enumerate(ROUTES, 1):
        L.append(f"| {i} | {qty} | {chk} | {agr} | `{test}` |")
    L += ["", f"## 4. {i18n.t('pcb.validate.eosat1', lang)}", "",
          "| Case | Passed | Key results |", "|---|---|---|"]
    ex = PKG.parents[1] / "examples" / "eosat1"
    for f in sorted(ex.glob("*.yaml")):
        try:
            r = run_case(f, None, lang)
            L.append(f"| `{f.name}` | {'yes' if r.passed else 'no (see note)'} | {_key_results(r)} |")
        except Exception as e:  # pragma: no cover - reported, not hidden
            L.append(f"| `{f.name}` | error | {type(e).__name__}: {e} |")
    L += ["", "Three cases exit 1 on purpose: `obc_powertree.yaml` (S6 WE13.2 option A, 3.46 W over the "
          "3 W allocation), `obc_stackup.yaml` (S6 Figure 13.3 is not symmetric, finding F-PCB-3) and "
          "`pdm_monitor_alternatives.yaml` (D4 Table 10.1, INA226-Q1 fails derating)."]
    L += ["", f"## 5. {i18n.t('pcb.validate.external', lang)}", ""] + [f"- {x}" for x in tool_versions()] + [""]
    return "\n".join(L) + "\n", ok


def _key_results(r: CaseResult) -> str:
    d = r.data
    if r.kind == "stackup":
        z = "; ".join(
            f"{c['name']} {c['width_mm']:.3f} mm ({c.get('field_solver_ohm', float('nan')):.1f} ohm FS"
            + (f"; FS width {c['width_field_solver_mm']:.3f} mm" if "width_field_solver_mm" in c else "") + ")"
            for c in d["controlled"])
        asym = "" if d["symmetric"] else f"; not symmetric: {d['asymmetry'][0]}"
        return f"{d['thickness_mm']:.3f} mm, G_s {d['in_plane_conductance_W_K']:.4f} W/K; {z}{asym}"
    if r.kind == "powertree":
        c = d["corners"]
        s = f"P_in {c['min']['p_in_W']:.3f} / {c['nom']['p_in_W']:.3f} / {c['max']['p_in_W']:.3f} W (min/nom/max)"
        trips = [(v["trip_ratio"], k) for k, v in d["loads"].items() if "trip_ratio" in v]
        if trips:
            s += f"; smallest trip ratio {min(trips)[1]} {min(trips)[0]:.2f}"
        if "budget" in d:
            s += f"; budget margin {d['budget']['margin_W']:+.3f} W"
        return s
    if r.kind == "traces":
        return "; ".join(f"{n} {v['width_mm']:.3f} mm ({v['governing']})" for n, v in d["nets"].items())
    if r.kind == "derating":
        return f"{len(d['rows'])} rows; overstressed: {', '.join(d['overstressed']) or 'none'}"
    if r.kind == "thermal":
        return "; ".join(f"{n} Tj {v.get('tj_C', float('nan')):.1f} degC (board +{v['board_rise_peak_K']:.2f} K"
                         + (f", {v['via_field']['n_for_target']} vias for {v['via_field']['target_K_W']:g} K/W"
                            if "via_field" in v and "n_for_target" in v["via_field"] else "") + ")"
                         for n, v in d["parts"].items())
    if r.kind == "board":
        return f"{d['parts']} parts, {d['nets']} nets, {len(d['findings'])} findings"
    return ""


def tool_versions() -> list[str]:
    out = []
    v = KC.cli_version()
    out.append(f"kicad-cli: {'.'.join(map(str, v)) if v else 'not found'} (GPL-3.0, run as an external program)")
    try:
        import importlib.metadata as md
        out.append(f"skidl: {md.version('skidl')} (MIT, optional extra)")
    except Exception:
        out.append("skidl: not installed (optional extra)")
    return out


# ---------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-pcb", description="PCB design checks (C2O T21)")
    p.add_argument("--version", action="version", version=f"c2o-pcb {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write results, KiCad files and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (thermal)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("stackup", "powertree", "traces", "derate", "thermal", "board", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
        if name in ("traces", "run"):
            sp.add_argument("--fab", action="store_true", help="also run kicad-cli on the coupon board")
    sw = sub.add_parser("width", parents=[common], help="trace width for a current")
    sw.add_argument("--current", type=float, required=True, help="A")
    sw.add_argument("--copper", default="1 oz")
    sw.add_argument("--dt", default="10 K")
    sw.add_argument("--layer", choices=("external", "internal"), default="external")
    sw.add_argument("--env", choices=("air", "vacuum"), default="vacuum")
    si = sub.add_parser("impedance", parents=[common], help="line impedance")
    si.add_argument("--kind", default="microstrip",
                    choices=("microstrip", "stripline", "stripline_asym", "diff_microstrip", "diff_stripline"))
    si.add_argument("--w", required=True)
    si.add_argument("--er", type=float, required=True)
    si.add_argument("--t", default="0 m")
    for k in ("h", "h1", "h2", "s"):
        si.add_argument(f"--{k}", default=None)
    si.add_argument("--fieldsolve", action="store_true")
    sv = sub.add_parser("via", parents=[common], help="via resistance and count")
    sv.add_argument("--hole", required=True)
    sv.add_argument("--plating", default="25 um")
    sv.add_argument("--length", required=True)
    sv.add_argument("--current", type=float, default=None)
    sv.add_argument("--drop", default=None)
    sf = sub.add_parser("fab", parents=[common], help="Gerber, drill and placement files (kicad-cli)")
    sf.add_argument("--pcb", required=True)
    sc = sub.add_parser("check-board", parents=[common], help="track widths of a routed board vs net classes")
    sc.add_argument("--pcb", required=True)
    sc.add_argument("--input", required=True, help="traces case that defines the net classes")
    sg = sub.add_parser("stack", parents=[common],
                        help="backbone pins, board stack pins and stack check of a GenCube mission (needs GenCube)")
    sg.add_argument("--mission", required=True, help="a gencube.mission/1 file")
    sg.add_argument("--stack", default=None, help="stack name (default: every stack of the mission)")
    sub.add_parser("tools", parents=[common], help="external programs found")
    sa = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sa.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sa.add_argument("--write", default=None, help="also write the Markdown report to this file")

    a = p.parse_args(argv)
    lang = a.lang
    cmd = {"derate": "derating"}.get(a.cmd, a.cmd)

    if cmd in RUNNERS or cmd == "run":
        fn = run_case if cmd == "run" else RUNNERS[cmd]
        res = fn(a.input, a.eosat1, lang)
        if a.format == "md":
            print(render_md(res, lang))
        else:
            print(_dump(res.as_dict(), a.format))
        if a.out:
            _write_outputs(res, a, lang, a.input)
        return 0 if res.passed else 1

    if cmd == "stack":
        import sys as _sys
        from c2o_core import parts as core_parts
        try:
            from . import gencube as gc
            mission = core_parts.load_mission(a.mission)
            names = [a.stack] if a.stack else mission.project.stacks()
            doc = {"backbone": gc.backbone_pins(mission),
                   "stacks": {st: {"boards": [gc.board_stack_pins(mission, p.designator) for p in mission.stack(st)],
                                   "check": gc.stack_check(mission, st, lang or "en")} for st in names}}
        except (core_parts.PartsUnavailable, core_parts.PartsError) as exc:
            print(str(exc), file=_sys.stderr)
            return 2
        print(_dump(doc, "yaml" if a.format == "md" else a.format))
        return 0

    if cmd == "width":
        t = length(a.copper, "copper")
        dt = q(a.dt, "temperature_difference", "dt")
        r = current.required_width(a.current, t, dt, a.layer, a.env)
        print(_dump(r.to_dict(), "yaml" if a.format == "md" else a.format))
        return 0

    if cmd == "impedance":
        geom = {k: length(getattr(a, k), k) for k in ("h", "h1", "h2", "s") if getattr(a, k)}
        w, t = length(a.w, "w"), q(a.t, "length", "t")
        z, ee = impedance.line_z0(a.kind, w, a.er, t, **geom)
        d = {"kind": a.kind, "z_ohm": z, "er_eff": ee, "delay_ps_per_mm": impedance.delay_s_per_m(ee) * 1e9}
        if a.kind == "microstrip":
            d["z_ipc2141_ohm"] = impedance.microstrip_ipc(w, geom["h"], a.er, t)
        if a.fieldsolve:
            d["field_solver"] = solve_line(a.kind, w, a.er, t, **geom).to_dict()
        print(_dump(d, "yaml" if a.format == "md" else a.format))
        return 0

    if cmd == "via":
        hole, plt, L = length(a.hole), length(a.plating), length(a.length)
        d = {"r_mohm_20C": copper.via_resistance(hole, plt, L) * 1e3,
             "theta_K_W": copper.via_thermal_resistance(hole, plt, L)}
        if a.current is not None and a.drop:
            d["vias_needed"] = copper.vias_needed(a.current, q(a.drop, "voltage", "drop"), hole, plt, L)
        print(_dump(d, "yaml" if a.format == "md" else a.format))
        return 0

    if cmd == "fab":
        try:
            man = KC.export_fab(a.pcb, a.out or "fab")
        except KC.KicadUnavailable as e:
            print(i18n.t("pcb.kicad_missing", lang, why=e), file=sys.stderr)
            return 2
        print(_dump(man, "yaml" if a.format == "md" else a.format))
        return 0

    if cmd == "check-board":
        from .cases import run_traces
        res = run_traces(a.input, a.eosat1, lang)
        found = KC.check_tracks(Path(a.pcb).read_text(encoding="utf-8"), res._classes)
        print(_dump({"board": a.pcb, "findings": found}, "yaml" if a.format == "md" else a.format))
        return 0 if not found else 1

    if cmd == "tools":
        print("\n".join(tool_versions()))
        return 0

    if cmd == "validate":
        text, ok = validation_report(a.report, lang)
        print(text, end="")
        if a.write:
            Path(a.write).write_text(text, encoding="utf-8")
        return 0 if ok else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
