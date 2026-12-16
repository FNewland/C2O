"""Command line: ``c2o-core <command> ...``.

    c2o-core eosat1 get orbit.yaml:altitude_km [--eosat1 PATH] [--ext overlay.yaml]
    c2o-core eosat1 summary | check
    c2o-core orbit sso --alt "513 km"
    c2o-core orbit eclipse --alt "513 km" --beta "20.8 deg" [--model conical]
    c2o-core orbit beta --raan "120 deg" --inc "97.39 deg" --at 2026-08-20T12:00:00Z
    c2o-core orbit beta-year [--eosat1 PATH]
    c2o-core validate [--report md|json|yaml] [--dir benchmarks/]
    c2o-core data list | verify | refresh NAME
    c2o-core i18n status
    c2o-core constants
    c2o-core register resolve CASE.yaml --register mission_values.json   (the case with every
                                                {register: key} replaced by the register value)
    c2o-core register check CASE.yaml --register mission_values.json     (what follows the register,
                                                which typed values differ from it)

Exit status is non-zero when a validation case or a data checksum fails, or
when ``eosat1 check`` reports an error finding.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime
from pathlib import Path

from . import __version__, bench, constants, data, eosat1, i18n, orbit
from . import units as u

BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmarks"


def _dt(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _emit(obj, fmt: str) -> None:
    if fmt == "json":
        print(json.dumps(obj, indent=2, default=str))
    elif fmt == "yaml":
        import yaml
        print(yaml.safe_dump(json.loads(json.dumps(obj, default=str)), sort_keys=False), end="")
    else:
        for k, v in obj.items():
            print(f"| {k} | {v} |")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-core", description="C2O shared core tools")
    p.add_argument("--version", action="version", version=f"c2o-core {__version__}")
    p.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    p.add_argument("--lang", choices=i18n.LANGS, default=None)
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("eosat1", help="read the EOSAT-1 configuration")
    pe.add_argument("action", choices=("get", "summary", "check"))
    pe.add_argument("key", nargs="?")
    pe.add_argument("--eosat1", default=None, help="config root (default sim/configs/eosat1)")
    pe.add_argument("--ext", action="append", default=[], help="extension overlay YAML")

    po = sub.add_parser("orbit", help="orbit geometry")
    po.add_argument("action", choices=("sso", "eclipse", "beta", "beta-year"))
    po.add_argument("--alt", default="513 km")
    po.add_argument("--beta", default="0 deg")
    po.add_argument("--model", default="cylindrical",
                    choices=("cylindrical", "conical", "penumbra"))
    po.add_argument("--raan", default="120 deg")
    po.add_argument("--inc", default="97.39 deg")
    po.add_argument("--at", default="2026-08-20T12:00:00Z")
    po.add_argument("--eosat1", default=None)

    pv = sub.add_parser("validate", help="run the benchmark cases")
    pv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    pv.add_argument("--dir", default=str(BENCH_DIR))

    pd = sub.add_parser("data", help="shipped tables")
    pd.add_argument("action", choices=("list", "verify", "refresh"))
    pd.add_argument("name", nargs="?")

    pi = sub.add_parser("i18n", help="catalogue status")
    pi.add_argument("action", choices=("status",))

    sub.add_parser("constants", help="print the constants table")

    pr = sub.add_parser("register", help="mission values exported by the SpaceCDF parameter register")
    pr.add_argument("action", choices=("resolve", "check"))
    pr.add_argument("case", help="case file")
    pr.add_argument("--register", default=None, help="mission-values file (default $C2O_REGISTER)")

    a = p.parse_args(argv)
    fmt = a.format

    if a.cmd == "eosat1":
        cfg = eosat1.load(a.eosat1, extensions=a.ext)
        if a.action == "get":
            if not a.key:
                p.error("eosat1 get needs a key, e.g. orbit.yaml:altitude_km")
            v = cfg.get(a.key)
            _emit({"key": a.key, "value_si": v.v, "unit": v.unit, "raw": v.raw,
                   "raw_unit": v.raw_unit, "source": str(v.source), "tag": v.tag}, fmt)
        elif a.action == "summary":
            o, m, pr = cfg.orbit, cfg.mass_properties, cfg.prop
            _emit({"altitude_km": o.alt_mean_m / 1e3, "inclination_deg": math.degrees(o.inc_rad),
                   "ltan_h": round(o.ltan_h, 3), "epoch": o.epoch.isoformat(),
                   "dry_mass_kg": pr.dry_mass_kg, "propellant_kg": pr.propellant_kg,
                   "wet_mass_kg": pr.wet_mass_kg, "aocs_mass_kg": m.mass_kg,
                   "stations": len(o.stations)}, fmt)
        else:
            findings = cfg.check_consistency()
            for f in findings:
                print(f"[{f.severity}] {f.code}: {f.message}")
            return 1 if any(f.severity == "error" for f in findings) else 0
        return 0

    if a.cmd == "orbit":
        h = u.parse(a.alt, "length")
        if a.action == "sso":
            r_mean = orbit.mean_ground_track_radius(u.parse(a.inc, "angle"))
            res = {"alt_km": h / 1e3,
                   "i_sso_deg (a = R_eq + h)": math.degrees(orbit.sso_inclination(
                       constants.R_EARTH_EQ + h)),
                   "i_sso_deg (a = mean ground-track radius + h)": math.degrees(
                       orbit.sso_inclination(r_mean + h)),
                   "mean_ground_track_radius_km": r_mean / 1e3}
        elif a.action == "eclipse":
            b = u.parse(a.beta, "angle")
            res = {"alt_km": h / 1e3, "beta_deg": math.degrees(b), "model": a.model,
                   "fraction": orbit.eclipse_fraction(h, b, a.model),
                   "duration_min": orbit.eclipse_duration(h, b, a.model) / 60.0,
                   "period_min": orbit.period(constants.R_EARTH_EQ + h) / 60.0}
        elif a.action == "beta":
            res = {"beta_deg": math.degrees(orbit.beta_angle(
                u.parse(a.raan, "angle"), u.parse(a.inc, "angle"), _dt(a.at)))}
        else:
            o = eosat1.load(a.eosat1, numbers=None).orbit
            d, b = orbit.beta_series_for(o, days=365.0, step_days=1.0)
            bd = [math.degrees(x) for x in b]
            res = {"beta_min_deg": min(bd), "beta_max_deg": max(bd),
                   "abs_beta_range_deg": f"{min(abs(x) for x in bd):.1f}-{max(abs(x) for x in bd):.1f}"}
        _emit(res, fmt)
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1

    if a.cmd == "data":
        if a.action == "list":
            for n, e in data.manifest().items():
                print(f"{n}: {e['file']} — {e.get('description', '')}")
            return 0
        if a.action == "verify":
            res = data.verify_all()
            for n, ok in res.items():
                print(i18n.t("cli.data.ok" if ok else "cli.data.bad", a.lang, name=n))
            return 0 if all(res.values()) else 1
        if not a.name:
            p.error("data refresh needs a table name")
        print(f"{a.name}: new sha256 {data.refresh(a.name)} (update MANIFEST.yaml by hand)")
        return 0

    if a.cmd == "i18n":
        st = i18n.status()
        for lang, s in st.items():
            print(f"{lang}: {s['keys']} keys, {len(s['missing'])} missing"
                  + (f" ({', '.join(s['missing'])})" if s["missing"] else ""))
        return 0

    if a.cmd == "register":
        import yaml

        from . import register as reg
        from . import seed
        try:
            r = reg.load(a.register) if a.register else reg.default_register()
            doc = yaml.safe_load(Path(a.case).read_text(encoding="utf-8"))
            if not isinstance(doc, dict):
                raise reg.RegisterError(f"{a.case}: a case file is a mapping")
            if a.action == "check":
                res = reg.check(doc, r)
                _emit(res, a.format if a.format != "md" else "yaml")
                return 1 if res["problems"] or res["differs"] else 0
            resolved, rows = reg.substitute(doc, r)
        except (OSError, yaml.YAMLError, reg.RegisterError) as exc:
            print(f"c2o-core register: {exc}", file=sys.stderr)
            return 2
        if rows:
            resolved["seeded_from"] = [*(resolved.get("seeded_from") or []), *rows]
        print(seed.dump_case(resolved), end="")
        return 0

    if a.cmd == "constants":
        print(constants.as_markdown(), end="")
        return 0
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
