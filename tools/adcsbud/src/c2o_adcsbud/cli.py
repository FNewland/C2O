"""Command line: ``c2o-adcsbud <command> ...``.

    c2o-adcsbud disturbances --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-adcsbud momentum     --input case.yaml
    c2o-adcsbud actuators    --input case.yaml
    c2o-adcsbud pointing     --input case.yaml
    c2o-adcsbud run          --input case.yaml          (dispatch on the schema line)
    c2o-adcsbud field     --alt "513 km" [--b0 "31.2 uT"]
    c2o-adcsbud envelope  --elevation "30 deg" --capacity "29.95 mNms" [--bias "6.53 mNms"]
    c2o-adcsbud slew      --angle "30 deg" --inertia "0.15 kg m2" --torque "4.9 mN m" [--rate-max "0.5 deg/s"]
    c2o-adcsbud data      (verify the SHA-256 of the shipped tables)
    c2o-adcsbud validate  [--report md|json|yaml] [--write VALIDATION.md]

Common options: ``--eosat1 PATH`` (config root for ``{eosat1: ...}`` references),
``--lang en|fr``, ``--format``, ``--out DIR``, ``--plot``. Exit status is 1 when a
check of the case fails (a requirement, an envelope, a margin) or a benchmark fails.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import yaml

from . import __version__
from ._core import bench, i18n, numbers
from .cases import CaseResult, q, run_actuators, run_case, run_disturbances, run_momentum, run_pointing

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"
i18n.register(PKG / "i18n")
STATUS_KEYS = {"benchmarked": "adcsbud.status.benchmarked", "engineering estimate": "adcsbud.status.estimate"}


def _fmt_cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def _jsonable(obj):
    return json.loads(json.dumps(obj, default=lambda o: o.tolist() if isinstance(o, np.ndarray) else str(o)))


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    if res.status:
        out += [f"## {i18n.t('adcsbud.methods', lang)}", ""]
        for m, s in res.status.items():
            out.append("- " + i18n.t("adcsbud.line", lang, a=i18n.t("adcsbud.method." + m, lang),
                                     b=i18n.t(STATUS_KEYS[s], lang)))
        out.append("")
        if "engineering estimate" in res.status.values():
            out += [i18n.t("adcsbud.estimate_note", lang), ""]
    for _name, head, rows in res.tables:
        out.append("| " + " | ".join(h.replace("|", "\\|") for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.checks:
        out += [f"## {i18n.t('adcsbud.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("adcsbud.pass" if c.passed else "adcsbud.fail", lang)
            out.append(f"- **{mark}** " + i18n.t("adcsbud.line", lang, a=c.name, b=c.detail))
        out.append("")
    out += [f"## {i18n.t('adcsbud.result', lang)}", "", "```yaml",
            yaml.safe_dump(_jsonable(res.data), sort_keys=False, allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _dump(res: CaseResult, fmt: str, lang: str | None) -> str:
    if fmt == "json":
        return json.dumps(_jsonable(res.as_dict()), indent=2)
    if fmt == "yaml":
        return yaml.safe_dump(_jsonable(res.as_dict()), sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang: str | None) -> Path | None:
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if res.kind == "momentum" and res.series:
        t = res.series["t"] / res.series["period"]
        for k, h in res.series["h"].items():
            ax.plot(t, h * 1e3, lw=2.0 if k == "total" else 1.2, label=i18n.t(f"adcsbud.source.{k}", lang))
        ax.set_xlabel(i18n.t("adcsbud.axis.orbits", lang))
        ax.set_ylabel(i18n.t("adcsbud.axis.momentum", lang))
        ax.legend()
    elif res.kind == "disturbances":
        keys = ["gravity_gradient", "aerodynamic", "solar_pressure", "magnetic"]
        ax.bar([i18n.t(f"adcsbud.source.{k}", lang) for k in keys], [res.data[k] * 1e6 for k in keys],
               color=plotting.COLORS["accent"])
        ax.set_ylabel(i18n.t("adcsbud.axis.torque", lang))
    else:
        plt.close(fig)
        return None
    return plotting.save(fig, f"adcsbud_{res.kind}", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-adcsbud", description="ADCS budgets (C2O T8)")
    p.add_argument("--version", action="version", version=f"c2o-adcsbud {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (disturbances, momentum)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("disturbances", "momentum", "actuators", "pointing", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sf = sub.add_parser("field", parents=[common], help="centred-dipole field at an altitude")
    sf.add_argument("--alt", required=True)
    sf.add_argument("--b0", default="31.2 uT")
    se = sub.add_parser("envelope", parents=[common], help="pyramid wheel envelope")
    se.add_argument("--elevation", required=True)
    se.add_argument("--capacity", required=True)
    se.add_argument("--bias", default=None, help="bias momentum per wheel, signs +,-,+,-")
    se.add_argument("--fraction", type=float, default=0.7)
    ss = sub.add_parser("slew", parents=[common], help="rest-to-rest slew")
    ss.add_argument("--angle", required=True)
    ss.add_argument("--inertia", required=True)
    ss.add_argument("--torque", required=True)
    ss.add_argument("--rate-max", default=None)
    sub.add_parser("data", parents=[common], help="verify the shipped tables")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--write", default=None, help="write the full VALIDATION.md (with --report md)")

    a = p.parse_args(argv)
    lang = a.lang

    def emit(obj):
        print(json.dumps(_jsonable(obj), indent=2) if a.format == "json"
              else yaml.safe_dump(_jsonable(obj), sort_keys=False, allow_unicode=True), end="")

    if a.cmd in ("disturbances", "momentum", "actuators", "pointing", "run"):
        fn = {"disturbances": run_disturbances, "momentum": run_momentum, "actuators": run_actuators,
              "pointing": run_pointing, "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1, lang)
        print(_dump(res, a.format, lang))
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_dump(res, a.format, lang), encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("adcsbud.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("adcsbud.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "field":
        from .env import R_E, dipole_field_range
        alt = q(a.alt, "length", "--alt")
        beq, bp = dipole_field_range(R_E + alt, q(a.b0, "magnetic_field", "--b0"))
        emit({"altitude_km": alt / 1e3, "b_equator_uT": beq * 1e6, "b_pole_uT": bp * 1e6})
        return 0

    if a.cmd == "envelope":
        from . import wheels
        A = wheels.pyramid(q(a.elevation, "angle", "--elevation"))
        cap = q(a.capacity, "angular_momentum", "--capacity")
        bias = None
        if a.bias:
            bias = q(a.bias, "angular_momentum", "--bias") * np.array([1, -1, 1, -1.0])
        s = wheels.WheelArray(A, cap, 0.0, bias).summary(a.fraction)
        s.pop("torque_xyz_Nm")
        emit(s)
        return 0

    if a.cmd == "slew":
        from .slew import simulate, slew
        th, I_ = q(a.angle, "angle", "--angle"), q(a.inertia, "inertia", "--inertia")
        T = q(a.torque, "torque", "--torque")
        wm = q(a.rate_max, "angular_rate", "--rate-max") if a.rate_max else None
        d = slew(th, I_, T, wm).to_dict()
        d["simulated_time_s"] = simulate(th, I_, T, wm)
        emit(d)
        return 0

    if a.cmd == "data":
        import hashlib
        man = yaml.safe_load((PKG / "data" / "MANIFEST.yaml").read_text(encoding="utf-8"))
        ok = True
        for name, e in man["tables"].items():
            sha = hashlib.sha256((PKG / "data" / e["file"]).read_bytes()).hexdigest()
            good = sha == e["sha256"]
            ok &= good
            print(f"{name:14s} {e['file']:20s} {'ok' if good else 'SHA-256 MISMATCH'}")
        return 0 if ok else 1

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
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
