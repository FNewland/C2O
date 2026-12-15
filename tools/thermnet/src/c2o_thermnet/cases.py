"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.thermnet.network/1``   a network file: ``network:`` in the tcs.yaml form, optional
  ``heaters:`` in the tcs.yaml form (name, power_w, on_temp_c, off_temp_c) and ``heater_nodes``
* ``c2o.thermnet.orbit/1``     orbit case: heat loads, periodic and/or steady solution,
  margins, heater sizing, sensitivity, ESATAN-style export
* ``c2o.thermnet.viewfactor/1`` closed-form configuration factors and MLI

Quantities are strings with units (``"513 km"``, ``"-30.44 deg"``, ``"3 W"``,
``"5 degC"``, ``"1361 W/m2"``) or ``{eosat1: <file.yaml:key>}`` references. A bare
number is refused for temperatures and powers. Temperature differences take
``"10 K"``. Dimensionless values (albedo, alpha, multipliers, duty) are numbers.
``expect: {key: [value, tolerance]}`` turns a result into a check; the key names
its unit (``structure.mean_c`` in degC, ``battery.duty`` as a fraction,
``q_abs_total_w`` in W).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from . import TOOL, __version__
from ._core import casefile, i18n, numbers, units
from .environment import ArrayModel, Environment, Orbit, orbit_from_eosat1, orbit_loads, preset
from .export import esatan_text
from .heaters import authority, installed_power, required_power_network
from .methods import status as method_status
from .network import K0, Heater, Link, Network, NetworkError, from_eosat1, from_spec, heaters_from_tcs
from .solver import periodic, steady
from . import viewfactor as vf

NETWORK_SCHEMA = "c2o.thermnet.network/1"


class CaseError(ValueError):
    pass


class Msg:
    """A user-facing text kept as a catalogue key and arguments; rendered per language."""

    def __init__(self, key: str, **kw):
        self.key, self.kw = key, kw

    def render(self, lang: str | None = None) -> str:
        return i18n.t(f"thermnet.{self.key}", lang, **self.kw)

    def __str__(self) -> str:
        return self.render("en")

    def __repr__(self) -> str:
        return f"Msg({self.key!r})"


def text(x, lang: str | None = None) -> str:
    return x.render(lang) if isinstance(x, Msg) else str(x)


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    scalars: dict[str, float] = field(default_factory=dict)
    attachments: dict[str, str] = field(default_factory=dict)   # file name -> text (written with --out)
    findings: list[dict] = field(default_factory=list)          # design-review findings; never fail a case

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "checks": [{"name": text(c.name), "passed": c.passed, "detail": text(c.detail)} for c in self.checks],
                "scalars": self.scalars, "result": self.data}


# ---------------------------------------------------------------------- loading helpers
def _read(path: Path) -> dict:
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return doc


def _has_ref(x) -> bool:
    if isinstance(x, dict):
        return set(x) == {"eosat1"} or any(_has_ref(v) for v in x.values())
    if isinstance(x, list):
        return any(_has_ref(v) for v in x)
    return False


def _needs_cfg(raw: dict) -> bool:
    o = raw.get("orbit") or {}
    return (_has_ref(raw) or raw.get("network") == "eosat1" or raw.get("array") == "eosat1"
            or (isinstance(o, dict) and o.get("from") == "eosat1")
            or any(isinstance(h, str) for h in raw.get("heaters", []) or []))


def _load(path, schema: str, allowed: set[str], eosat1_root=None):
    path = Path(path)
    raw = _read(path)
    cfg = None
    if _needs_cfg(raw):
        from c2o_core import eosat1
        cfg = eosat1.load(eosat1_root) if eosat1_root else eosat1.load()
    doc = casefile.load_case(path, schema, allowed | {"title", "note"}, eosat1=cfg)
    doc["_raw"] = raw
    return doc, path.parent, cfg


_DIMS = {"temperature": "degC", "power": "W", "length": "km", "angle": "deg", "irradiance": "W/m2",
         "time": "s", "area": "m2"}


def _q(value, raw, dim: str, key: str) -> float:
    """A quantity: a resolved EOSAT-1 reference (already SI) or a string with units."""
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        raise CaseError(f"{key}: give a unit (for example \"{raw} {_DIMS.get(dim, '')}\")")
    try:
        return units.parse(raw, dim)
    except Exception as exc:  # noqa: BLE001
        raise CaseError(f"{key}: {exc}") from None


def _limit_c(value, raw, key: str) -> float:
    """A node temperature limit in degC: a string with units, or a reference to a configuration
    temperature (tcs.yaml keeps its thresholds in degC, with no unit suffix on the key)."""
    if isinstance(raw, dict) and set(raw) == {"eosat1"}:
        return float(value)
    return _q(value, raw, "temperature", key) - K0


def _dT(raw, key: str) -> float:
    """A temperature difference: "10 K" (or "10 dK")."""
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        raise CaseError(f"{key}: give a unit (for example \"{raw} K\")")
    m = re.fullmatch(r"\s*([+-]?\d+(?:\.\d*)?(?:[eE][+-]?\d+)?)\s*(K|dK|delta_K)\s*", str(raw))
    if not m:
        raise CaseError(f"{key}: a temperature difference is written \"10 K\"")
    return float(m.group(1))


def _check_keys(d: dict, allowed: set[str], where: str) -> None:
    unknown = set(d) - allowed
    if unknown:
        raise CaseError(f"{where}: unknown keys {sorted(unknown)}")


def _row(rows, label, value, unit, inputs, check, kind="calculated", basis=""):
    rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                  inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis))


# ---------------------------------------------------------------------- network
def load_network_file(path: str | Path) -> Network:
    doc = _read(Path(path))
    if doc.get("schema") != NETWORK_SCHEMA:
        raise CaseError(f"{path}: schema must be {NETWORK_SCHEMA}")
    _check_keys(doc, {"schema", "title", "note", "source", "network", "heaters"}, str(path))
    hs = heaters_from_tcs({"heaters": doc.get("heaters", []) or [], "network": doc["network"]})
    return from_spec(doc["network"], hs, source=str(doc.get("source", path)))


def _network(case: dict, base: Path, cfg) -> Network:
    spec = case.get("network", "eosat1")
    try:
        if spec == "eosat1":
            net = from_eosat1(cfg, heaters=None)
        elif isinstance(spec, str):
            net = load_network_file((base / spec).resolve())
        else:
            raise CaseError("network: 'eosat1' or the path of a c2o.thermnet.network/1 file")
    except NetworkError as exc:
        raise CaseError(str(exc)) from None
    mod = case.get("modify") or {}
    if mod:
        _check_keys(mod, {"g_mul", "rad_mul", "alpha_mul", "eps_mul", "alpha_add", "all_g", "all_alpha",
                          "all_eps", "stowed", "add_conductors", "add_radiative"}, "modify")
        cond_add = [Link(c["a"], c["b"], float(c["g_w_per_k"])) for c in mod.get("add_conductors", []) or []]
        rad_add = [Link(r["a"], r["b"], float(r["ea_m2"])) for r in mod.get("add_radiative", []) or []]
        net = net.copy_with(mod.get("g_mul"), mod.get("rad_mul"), mod.get("alpha_mul"), mod.get("eps_mul"),
                            mod.get("alpha_add"), float(mod.get("all_g", 1.0)), float(mod.get("all_alpha", 1.0)),
                            float(mod.get("all_eps", 1.0)), bool(mod.get("stowed", False)))
        if cond_add or rad_add:
            net = Network(net.names, net.C, net.conductors + cond_add, net.radiative + rad_add, net.surfaces,
                          net.heaters, net.initial, net.stowed_contact, net.source + " (modified)")
    lump = case.get("lump")
    if lump:
        _check_keys(lump, {"groups", "drop"}, "lump")
        net = net.lump(lump.get("groups", {}) or {}, lump.get("drop", []) or [])
    return net


def _heaters(case: dict, raw: dict, net: Network, cfg) -> dict[str, Heater]:
    if "heaters" not in case:
        return {}
    out: dict[str, Heater] = {}
    tcs = cfg.raw("subsystems/tcs.yaml") if cfg is not None else None
    for i, h in enumerate(case["heaters"] or []):
        if isinstance(h, str):
            if tcs is None:
                raise CaseError(f"heaters[{i}]: {h!r} names an EOSAT-1 heater but no config was loaded")
            found = heaters_from_tcs(tcs, [h])
            if not found:
                raise CaseError(f"heaters[{i}]: no heater {h!r} in tcs.yaml")
            hh = found[0]
        else:
            r = raw["heaters"][i]
            # (not "on"/"off": YAML 1.1 reads those words as booleans)
            _check_keys(h, {"name", "node", "power", "on_temp", "off_temp"}, f"heaters[{i}]")
            hh = Heater(h["name"], h["node"], _q(h["power"], r["power"], "power", f"heaters[{i}].power"),
                        _q(h["on_temp"], r["on_temp"], "temperature", f"heaters[{i}].on_temp"),
                        _q(h["off_temp"], r["off_temp"], "temperature", f"heaters[{i}].off_temp"))
        lump = case.get("lump") or {}
        for g, members in (lump.get("groups") or {}).items():
            if hh.node in members:
                hh = Heater(hh.name, g, hh.power, hh.on, hh.off)
        if hh.node not in net.idx:
            raise CaseError(f"heater {hh.name}: node {hh.node!r} is not in the network")
        out[hh.name] = hh
    return out


ORBIT_SUB = {"from", "altitude", "earth_radius", "period", "beta", "n_phase", "eclipse_fraction"}


def _orbit(case: dict, raw: dict, cfg) -> Orbit:
    o = case.get("orbit") or {}
    ro = raw.get("orbit") or {}
    _check_keys(o, ORBIT_SUB, "orbit")
    src = o.get("from", "eosat1" if case.get("network", "eosat1") == "eosat1" else None)
    if "beta" not in o:
        raise CaseError("orbit.beta is required (for example \"-30.44 deg\")")
    beta = _q(o["beta"], ro["beta"], "angle", "orbit.beta")
    n_phase = int(o.get("n_phase", 720))
    ef = float(o["eclipse_fraction"]) if "eclipse_fraction" in o else None
    if src == "eosat1":
        b = orbit_from_eosat1(cfg, beta, n_phase, eclipse_fraction=ef)
        alt, re_, per = b.altitude, b.r_earth, b.period
    elif src is None:
        alt = re_ = per = None
    else:
        raise CaseError("orbit.from must be 'eosat1' or absent")
    if "altitude" in o:
        alt = _q(o["altitude"], ro["altitude"], "length", "orbit.altitude")
    if "earth_radius" in o:
        re_ = _q(o["earth_radius"], ro["earth_radius"], "length", "orbit.earth_radius")
    if "period" in o:
        per = _q(o["period"], ro["period"], "time", "orbit.period")
    if None in (alt, re_, per):
        raise CaseError("orbit: give altitude, earth_radius and period, or from: eosat1")
    return Orbit(alt, re_, per, beta, n_phase, ef)


def _environment(case: dict, raw: dict) -> Environment:
    e = case.get("environment", "nominal")
    if isinstance(e, str):
        try:
            return preset(e)
        except KeyError as exc:
            raise CaseError(str(exc)) from None
    re_ = raw["environment"]
    _check_keys(e, {"name", "solar_flux", "albedo", "olr", "source"}, "environment")
    return Environment(_q(e["solar_flux"], re_["solar_flux"], "irradiance", "environment.solar_flux"),
                       float(e["albedo"]), _q(e["olr"], re_["olr"], "irradiance", "environment.olr"),
                       e.get("name", "case"), e.get("source", "case file"))


def _array(case: dict, raw: dict, cfg) -> ArrayModel | None:
    a = case.get("array", "eosat1" if case.get("network", "eosat1") == "eosat1" else None)
    scale = float(case.get("array_scale", 1.0))
    if a is None or a == "none":
        return None
    if a == "eosat1":
        return ArrayModel.from_eosat1(cfg, scale)
    _check_keys(a, {"K", "cell_areas_m2", "reference_flux"}, "array")
    ra = raw["array"]
    return ArrayModel(_q(a["K"], ra["K"], "irradiance", "array.K"),
                      {k: float(v) for k, v in a["cell_areas_m2"].items()},
                      _q(a.get("reference_flux", "1361 W/m2"), ra.get("reference_flux", "1361 W/m2"), "irradiance",
                         "array.reference_flux"), scale)


def _node_powers(case: dict, raw: dict, net: Network) -> np.ndarray:
    P = {}
    for k, v in (case.get("loads") or {}).items():
        P[k] = _q(v, raw["loads"][k], "power", f"loads.{k}")
    try:
        return net.vector(P)
    except NetworkError as exc:
        raise CaseError(f"loads: {exc}") from None


# ---------------------------------------------------------------------- orbit case
ORBIT_KEYS = {"network", "modify", "lump", "orbit", "environment", "attitude", "wings", "array", "array_scale",
              "loads", "heaters", "stuck", "analysis", "solver", "fixed", "limits", "uncertainty",
              "heater_sizing", "sensitivity", "report_nodes", "expect", "export", "source", "joints"}

THERMAL_CLASSES_FILE = Path(__file__).resolve().parent / "data" / "thermal_classes.yaml"


def thermal_classes() -> dict:
    """The class rows of ``data/thermal_classes.yaml`` (T0 to T4)."""
    doc = yaml.safe_load(THERMAL_CLASSES_FILE.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.thermnet.thermal_classes/1":
        raise CaseError("data/thermal_classes.yaml: schema must be c2o.thermnet.thermal_classes/1")
    return doc["classes"]


def _joints(case: dict, net: Network) -> tuple[Network, list[dict]]:
    """The case-level ``joints:`` map: link name (``obc-structure``) -> thermal class, or
    ``{class: T0, conductance: configured | measured}``.

    ``configured`` (the default) keeps the network's value. ``measured`` replaces it by the top
    of the class's measured range, the default for a new design (owner ruling 9). Returns the
    network to solve and one entry per named joint."""
    spec = case.get("joints")
    if not spec:
        return net, []
    if not isinstance(spec, dict):
        raise CaseError("joints: a map of link name (a-b) to thermal class")
    classes = thermal_classes()
    links = {}
    for lk in net.conductors:
        links[f"{lk.a}-{lk.b}"] = lk
        links[f"{lk.b}-{lk.a}"] = lk
    mul: dict[str, float] = {}
    out = []
    for name, entry in spec.items():
        if isinstance(entry, dict):
            _check_keys(entry, {"class", "conductance", "note"}, f"joints.{name}")
            cls, mode = entry.get("class"), entry.get("conductance", "configured")
        else:
            cls, mode = entry, "configured"
        if name not in links:
            raise CaseError(f"joints: no conductor {name!r} in the network")
        if cls not in classes:
            raise CaseError(f"joints.{name}: unknown thermal class {cls!r}; classes: {sorted(classes)}")
        if mode not in ("configured", "measured"):
            raise CaseError(f"joints.{name}.conductance: configured or measured")
        lk = links[name]
        rng = classes[cls].get("measured_range_w_per_k")
        g = float(lk.value)
        used = g
        if mode == "measured":
            if not rng:
                raise CaseError(f"joints.{name}: class {cls} has no measured conductance range to default to")
            used = float(rng[1])
            mul[lk.label] = used / g
        out.append({"link": f"{lk.a}-{lk.b}", "nodes": (lk.a, lk.b), "class": cls, "mode": mode,
                    "configured_w_per_k": g, "used_w_per_k": used,
                    "measured_range_w_per_k": list(rng) if rng else None,
                    "range_note": classes[cls].get("range_note", ""),
                    "range_status": classes[cls].get("range_status", "C"),
                    "capacity": classes[cls].get("capacity", ""),
                    "capacity_status": classes[cls].get("capacity_status", "estimate")})
    return (net.copy_with(g_mul=mul) if mul else net), out


def _joint_findings(joints: list[dict], net: Network, P) -> list[dict]:
    """Design-review findings for the named joints. A finding is never a failed check."""
    out = []
    for j in joints:
        rng = j["measured_range_w_per_k"]
        a, b = j["nodes"]
        # the board is the node that dissipates; its own load crosses the joint
        loads = {n: float(P[net.idx[n]]) for n in (a, b)}
        board = max(loads, key=loads.get)
        load = loads[board]
        j = {k: v for k, v in j.items() if k != "nodes"}
        if j["mode"] == "measured":
            out.append({**j, "code": "joint_default_measured", "node": board,
                        "text": Msg("finding.joint_default", link=j["link"], cls=j["class"],
                                    g=f"{j['used_w_per_k']:g}", lo=f"{rng[0]:g}", hi=f"{rng[1]:g}",
                                    cfg=f"{j['configured_w_per_k']:g}")})
            continue
        if not rng or j["configured_w_per_k"] <= rng[1] * (1 + 1e-9):
            continue
        g = j["configured_w_per_k"]
        rise = {"configured_k": load / g, "at_range_high_k": load / rng[1], "at_range_low_k": load / rng[0]}
        out.append({**j, "code": "joint_above_measured", "node": board, "load_w": load,
                    "conduction_rise": rise,
                    "text": Msg("finding.joint_above", link=j["link"], cls=j["class"], g=f"{g:g}",
                                lo=f"{rng[0]:g}", hi=f"{rng[1]:g}", note=j["range_note"], node=board,
                                load=f"{load:g}", r0=f"{rise['configured_k']:.1f}",
                                r1=f"{rise['at_range_high_k']:.0f}", r2=f"{rise['at_range_low_k']:.0f}")})
    return out


def run_orbit(path: str | Path, eosat1_root=None) -> CaseResult:
    case, base, cfg = _load(path, "c2o.thermnet.orbit/1", ORBIT_KEYS, eosat1_root)
    raw = case["_raw"]
    net = _network(case, base, cfg)
    net = net.copy_with(heaters=_heaters(case, raw, net, cfg))
    net, joints = _joints(case, net)
    orbit = _orbit(case, raw, cfg)
    env = _environment(case, raw)
    arr = _array(case, raw, cfg)
    attitude = case.get("attitude", "nadir")
    loads = orbit_loads(net, orbit, env, attitude, arr, bool(case.get("wings", True)))
    P = _node_powers(case, raw, net)
    analysis = case.get("analysis", "periodic")
    if analysis not in ("periodic", "steady", "both"):
        raise CaseError("analysis must be periodic, steady or both")
    solver = case.get("solver") or {}
    _check_keys(solver, {"method", "tol_K", "max_orbits", "require_convergence", "average_orbits"}, "solver")
    method = solver.get("method", "implicit")
    report = case.get("report_nodes") or list(net.names)
    for nm in report:
        if nm not in net.idx:
            raise CaseError(f"report_nodes: unknown node {nm!r}")
    res = CaseResult("orbit", case.get("title", "orbit thermal case"), {})
    if joints:
        res.findings = _joint_findings(joints, net, P)
        res.data["joints"] = [{k: v for k, v in j.items() if k != "nodes"} for j in joints]
        res.data["findings"] = [{**{k: v for k, v in f.items() if k != "text"}, "text": text(f["text"])}
                                for f in res.findings]
    S = res.scalars
    inputs = {"case": raw, "network": net.summary()}
    res.data["network"] = net.summary()
    # the links themselves, for the web view's network drawing (additive)
    res.data["links"] = {"nodes": list(net.names),
                         "conductive": [[lk.a, lk.b, float(lk.value)] for lk in net.conductors],
                         "radiative": [[lk.a, lk.b, float(lk.value)] for lk in net.radiative]}
    res.data["environment"] = {"name": env.name, "S_w_m2": env.S, "albedo": env.albedo, "olr_w_m2": env.olr,
                               "source": env.source}
    res.data["orbit"] = {"altitude_km": orbit.altitude / 1e3, "earth_radius_km": orbit.r_earth / 1e3,
                         "period_s": orbit.period, "beta_deg": math.degrees(orbit.beta), "n_phase": orbit.n_phase,
                         "sunlit_fraction": float(loads.lit.mean()),
                         "eclipse_fraction_cylindrical": orbit.cylindrical_eclipse_fraction(),
                         "attitude": attitude}
    S["q_abs_total_w"] = float(loads.mean.sum())
    S["q_el_total_w"] = float(loads.q_el.mean(0).sum())
    S["p_int_w"] = float(P.sum())
    S["sunlit_fraction"] = float(loads.lit.mean())
    for nm, v in loads.per_node_mean(net).items():
        S[f"{nm}.q_abs_w"] = v
    _row(res.rows, Msg("row.q_abs"), S["q_abs_total_w"], "W", inputs,
         Msg("chk.sunlit", f=f"{S['sunlit_fraction']:.4f}", c=f"{1 - orbit.cylindrical_eclipse_fraction():.4f}"))
    res.data["methods"] = {"orbit_loads": method_status("orbit_loads")}
    head = [Msg("h.node"), Msg("h.q_abs")]
    stats_all = {}
    fixed = {}
    if case.get("fixed"):
        for k, v in case["fixed"].items():
            fixed[k] = _q(v, raw["fixed"][k], "temperature", f"fixed.{k}")
    if analysis in ("steady", "both"):
        ss = steady(net, loads.mean, P, fixed=fixed)
        res.data["steady"] = {"T_c": ss.as_c(), "iterations": ss.iterations, "held_power_W": ss.held_power}
        res.data["methods"]["steady"] = method_status("steady")
        for nm, v in ss.as_c().items():
            S[f"{nm}.steady_c"] = v
        for nm, p in ss.held_power.items():
            S[f"{nm}.held_power_w"] = p
        head.append(Msg("h.steady"))
    per = None
    if analysis in ("periodic", "both"):
        per = periodic(net, loads, P, method, net.heaters, case.get("stuck"), float(solver.get("tol_K", 1e-3)),
                       int(solver.get("max_orbits", 80)))
        stats_all = per.stats_c()
        res.data["periodic"] = {"method": method, "orbits": per.orbits, "converged": per.converged,
                                "substeps": per.substeps, "duty": per.duty,
                                "heater_energy_Wh": {k: v / 3600 for k, v in per.heater_energy_J.items()},
                                "energy_closure_J": per.energy_closure_J, "throughput_J": per.throughput_J,
                                "nodes_c": stats_all}
        res.data["methods"][f"transient.{method}"] = method_status(f"transient.{method}")
        if net.heaters:
            res.data["methods"]["thermostat"] = method_status("thermostat")
        if solver.get("require_convergence", True) or per.converged:
            res.checks.append(Check(Msg("chk.periodic"), per.converged,
                                    Msg("chk.periodic_ok", n=per.orbits, tol=solver.get("tol_K", 1e-3))
                                    if per.converged else Msg("chk.periodic_no", n=per.orbits)))
        else:
            res.data.setdefault("labels", []).append(str(Msg("chk.periodic_no", n=per.orbits)))
        nav = int(solver.get("average_orbits", 0))
        if nav:
            nav = min(nav, per.orbits)
            res.data["periodic"]["average_over_orbits"] = nav
            res.data["periodic"]["duty_average"] = per.duty_average(nav)
            res.data["periodic"]["mean_average_c"] = per.mean_average_c(nav)
            res.data["periodic"]["duty_history"] = per.duty_history
            for k, v in per.duty_average(nav).items():
                S[f"{k}.duty_avg"] = v
                _row(res.rows, Msg("row.duty_avg", h=k, n=nav), v, "-", inputs,
                     Msg("chk.duty_spread", lo=f"{min(per.duty_history[k][-nav:]):.3f}",
                         hi=f"{max(per.duty_history[k][-nav:]):.3f}"))
            for nm, v in per.mean_average_c(nav).items():
                S[f"{nm}.mean_avg_c"] = v
        # second route: orbit-average steady state with the duty-averaged heater power
        P_avg = P.copy()
        for k, h in net.heaters.items():
            P_avg[net.idx[h.node]] += h.power * per.duty[k]
        ss2 = steady(net, loads.mean, P_avg).as_c()
        for k, v in per.duty.items():
            S[f"{k}.duty"] = v
            _row(res.rows, Msg("row.duty", h=k), v, "-", inputs,
                 Msg("chk.energy", e=f"{per.heater_energy_J[k]/3600:.3f}"))
        S["orbits"] = per.orbits
        S["energy_closure_j"] = per.energy_closure_J
        for nm in net.names:
            for k in ("mean", "min", "max"):
                S[f"{nm}.{k}_c"] = stats_all[nm][k]
        for nm in report:
            st = stats_all[nm]
            chk = Msg("chk.closure", e=f"{per.energy_closure_J:.1e}", q=f"{per.throughput_J:.3e}",
                      ss=f"{ss2[nm]:+.2f}")
            _row(res.rows, Msg("row.mean", n=nm), st["mean"], "degC", inputs, chk)
            _row(res.rows, Msg("row.min", n=nm), st["min"], "degC", inputs, chk)
            _row(res.rows, Msg("row.max", n=nm), st["max"], "degC", inputs, chk)
        res.data["periodic"]["steady_with_mean_heater_c"] = ss2
        res.data["_plot"] = {"trace": {"t_s": per.t.tolist(), "lit": loads.lit.tolist(),
                                       "nodes": {nm: (per.node(nm) - K0).tolist() for nm in report[:8]}}}
        head += [Msg("h.mean"), Msg("h.min"), Msg("h.max")]
    # margins
    U = _dT(case["uncertainty"], "uncertainty") if "uncertainty" in case else 0.0
    lim_rows = {}
    for nm, lim in (case.get("limits") or {}).items():
        if nm not in net.idx:
            raise CaseError(f"limits: unknown node {nm!r}")
        rl = raw["limits"][nm]
        lo = _limit_c(lim[0], rl[0], f"limits.{nm}[0]")
        hi = _limit_c(lim[1], rl[1], f"limits.{nm}[1]")
        if stats_all:
            tmin, tmax = stats_all[nm]["min"], stats_all[nm]["max"]
        elif "steady" in res.data:
            tmin = tmax = res.data["steady"]["T_c"][nm]
        else:
            continue
        mc, mh = (tmin - U) - lo, hi - (tmax + U)
        S[f"{nm}.cold_margin_k"], S[f"{nm}.hot_margin_k"] = mc, mh
        lim_rows[nm] = (lo, hi, mc, mh)
        res.checks.append(Check(Msg("chk.limits", n=nm, u=f"{U:g}"), mc >= 0 and mh >= 0,
                                Msg("chk.limits_detail", mc=f"{mc:+.1f}", mh=f"{mh:+.1f}", lo=f"{lo:+.1f}",
                                    hi=f"{hi:+.1f}")))
        _row(res.rows, Msg("row.cold_margin", n=nm, u=f"{U:g}"), mc, "K", inputs, "(T_min - U) - limit_low")
        _row(res.rows, Msg("row.hot_margin", n=nm, u=f"{U:g}"), mh, "K", inputs, "limit_high - (T_max + U)")
    if lim_rows:
        head += [Msg("h.limits"), Msg("h.cold_margin"), Msg("h.hot_margin")]
        # node limits and margins as numbers, for the web view (additive)
        res.data["limits_c"] = {nm: {"low": lo, "high": hi, "cold_margin_k": mc, "hot_margin_k": mh,
                                     "uncertainty_k": U} for nm, (lo, hi, mc, mh) in lim_rows.items()}
    table = []
    for nm in report:
        r = [nm, f"{S[f'{nm}.q_abs_w']:.2f}"]
        if "steady" in res.data:
            r.append(f"{res.data['steady']['T_c'][nm]:+.2f}")
        if stats_all:
            st = stats_all[nm]
            r += [f"{st['mean']:+.2f}", f"{st['min']:+.2f}", f"{st['max']:+.2f}"]
        if lim_rows:
            if nm in lim_rows:
                lo, hi, mc, mh = lim_rows[nm]
                r += [f"{lo:+.1f} .. {hi:+.1f}", f"{mc:+.1f}", f"{mh:+.1f}"]
            else:
                r += ["-", "-", "-"]
        table.append(r)
    res.tables.append(("nodes", head, table))
    if per is not None and net.heaters:
        res.tables.append(("heaters", [Msg("h.heater"), Msg("h.node"), Msg("h.power"), Msg("h.onoff"),
                                       Msg("h.duty"), Msg("h.wh_orbit")],
                           [[k, h.node, f"{h.power:g}", f"{h.on - K0:+.1f}/{h.off - K0:+.1f}",
                             f"{per.duty[k]:.3f}", f"{per.heater_energy_J[k]/3600:.3f}"]
                            for k, h in net.heaters.items()]))
    if case.get("heater_sizing"):
        _heater_sizing(res, case, raw, net, loads, P, inputs)
    if case.get("sensitivity"):
        _sensitivity(res, case, net, orbit, env, arr, attitude, P, method, inputs)
    if case.get("export") == "esatan":
        res.attachments["network_esatan.txt"] = esatan_text(
            net, res.title, {nm: st["mean"] for nm, st in stats_all.items()} if stats_all else None)
    elif case.get("export") not in (None, False):
        raise CaseError("export: only 'esatan' is supported")
    _expect(res, case.get("expect"))
    for m, s in res.data["methods"].items():
        if s == "engineering estimate":
            res.data.setdefault("labels", []).append(f"{m}: engineering estimate")
    return res


def _heater_sizing(res: CaseResult, case, raw, net: Network, loads, P, inputs) -> None:
    rows = []
    out = []
    for i, hs in enumerate(case["heater_sizing"]):
        _check_keys(hs, {"node", "target", "heater", "duty_limit", "T_ref"}, f"heater_sizing[{i}]")
        rh = raw["heater_sizing"][i]
        node = hs["node"]
        tgt = _q(hs["target"], rh["target"], "temperature", f"heater_sizing[{i}].target")
        T_ref = _q(hs.get("T_ref", "15 degC"), rh.get("T_ref", "15 degC"), "temperature", "T_ref")
        h = net.heaters.get(hs.get("heater", ""))
        pw = h.power if h else None
        auth = authority(net, node, pw if pw else 1.0, T_ref)
        req = required_power_network(net, loads.mean, P, node, tgt)
        dl = float(hs.get("duty_limit", 0.7))
        inst = installed_power(req["P_required_W"], dl)
        d = {"node": node, "target_c": tgt - K0, "T_free_c": req["T_free_K"] - K0,
             "P_required_W": req["P_required_W"], "duty_limit": dl, "P_installed_needed_W": inst,
             "G_W_per_K": auth["G_W_per_K"], "tau_s": auth["tau_s"]}
        if pw:
            d.update({"heater": h.name, "P_heater_W": pw, "authority_K": auth["authority_K"],
                      "authority_cond_only_K": pw / auth["G_cond_W_per_K"]})
            res.scalars[f"{h.name}.authority_k"] = auth["authority_K"]
            res.checks.append(Check(Msg("chk.installed", h=h.name, p=f"{pw:g}", d=f"{dl * 100:.0f} %"), pw >= inst,
                                    Msg("chk.installed_detail", r=f"{req['P_required_W']:.2f}",
                                        t=f"{tgt - K0:+.1f}", i=f"{inst:.2f}", d=f"{dl * 100:.0f} %")))
            _row(res.rows, Msg("row.authority", h=h.name), auth["authority_K"], "K", inputs,
                 Msg("chk.cond_only", a=f"{pw / auth['G_cond_W_per_K']:.2f}"))
        res.scalars[f"{node}.p_required_w"] = req["P_required_W"]
        res.scalars[f"{node}.tau_s"] = auth["tau_s"]
        _row(res.rows, Msg("row.p_required", n=node, t=f"{tgt - K0:+.1f}"), req["P_required_W"], "W",
             inputs, Msg("chk.held", t=f"{req['T_free_K'] - K0:+.2f}"))
        out.append(d)
        rows.append([node, f"{tgt - K0:+.1f}", f"{d['T_free_c']:+.2f}", f"{req['P_required_W']:.2f}",
                     f"{inst:.2f}", f"{pw:g}" if pw else "-", f"{d.get('authority_K', float('nan')):.1f}" if pw else "-",
                     f"{auth['tau_s']:.0f}"])
    res.data["heater_sizing"] = out
    res.data["methods"]["steady"] = method_status("steady")
    res.data["methods"]["heater.authority"] = method_status("heater.authority")
    res.tables.append(("heater_sizing", [Msg("h.node"), Msg("h.target"), Msg("h.free"), Msg("h.p_req"),
                                         Msg("h.p_duty"), Msg("h.installed"), Msg("h.authority"), Msg("h.tau")],
                       rows))


def _sensitivity(res: CaseResult, case, net, orbit, env, arr, attitude, P, method, inputs) -> None:
    s = case["sensitivity"]
    _check_keys(s, {"delta", "params", "nodes"}, "sensitivity")
    delta = float(s.get("delta", 0.2))
    nodes = s.get("nodes") or [n for n in net.names][:4]
    params = s.get("params", ["alpha", "eps", "G"])
    base = periodic(net, orbit_loads(net, orbit, env, attitude, arr), P, method).stats_c()
    rows, data = [], {}
    for prm in params:
        for sign in (-1, +1):
            f = 1 + sign * delta
            kw = {"alpha": {"all_alpha": f}, "eps": {"all_eps": f}, "G": {"all_g": f}}.get(prm)
            if kw is None:
                raise CaseError(f"sensitivity.params: {prm!r} is not alpha, eps or G")
            n2 = net.copy_with(**kw)
            st = periodic(n2, orbit_loads(n2, orbit, env, attitude, arr), P, method).stats_c()
            for nm in nodes:
                dm = st[nm]["mean"] - base[nm]["mean"]
                dmin = st[nm]["min"] - base[nm]["min"]
                dmax = st[nm]["max"] - base[nm]["max"]
                data[f"{prm}{'+' if sign > 0 else '-'}{delta:g}.{nm}"] = {"d_mean": dm, "d_min": dmin, "d_max": dmax}
                rows.append([Msg("h.factor", p=prm, f=f"{f:g}"), nm, f"{dm:+.2f}", f"{dmin:+.2f}", f"{dmax:+.2f}"])
    res.data["sensitivity"] = {"delta": delta, "base_c": {n: base[n] for n in nodes}, "changes_K": data,
                               "note": "one parameter group at a time; emittance capped at 0.99"}
    res.tables.append(("sensitivity", [Msg("h.change"), Msg("h.node"), Msg("h.d_mean"), Msg("h.d_min"),
                                       Msg("h.d_max")], rows))


def _expect(res: CaseResult, expect) -> None:
    for key, spec in (expect or {}).items():
        if key not in res.scalars:
            raise CaseError(f"expect: no result named {key!r}; known: {sorted(res.scalars)[:12]}...")
        val, tol = float(spec[0]), float(spec[1])
        got = res.scalars[key]
        res.checks.append(Check(Msg("chk.expect", k=key, v=f"{val:g}"), abs(got - val) <= tol,
                                Msg("chk.expect_detail", g=f"{got:.6g}", v=f"{val:g}", t=f"{tol:g}",
                                    d=f"{got - val:+.3g}")))


# ---------------------------------------------------------------------- view factors
VF_KEYS = {"items", "expect"}
VF_TYPES = {
    "parallel_rectangles": (("a", "b", "c"), "length"),
    "perpendicular_rectangles": (("l", "w", "h"), "length"),
    "coaxial_discs": (("r1", "r2", "a"), "length"),
    "plate_to_sphere": (("theta", "altitude", "radius"), None),
    "mli_ideal": (("n_shields", "eps"), None),
    "mli_lockheed": (("n_shields", "layer_density_per_cm", "T_hot", "T_cold"), None),
    "parallel_plates": (("e1", "e2"), None),
}


def run_viewfactor(path: str | Path, eosat1_root=None) -> CaseResult:
    case, base, cfg = _load(path, "c2o.thermnet.viewfactor/1", VF_KEYS, eosat1_root)
    raw = case["_raw"]
    res = CaseResult("viewfactor", case.get("title", "configuration factors"), {"items": {}})
    rows = []
    for i, it in enumerate(case.get("items", []) or []):
        ri = raw["items"][i]
        typ = it.get("type")
        if typ not in VF_TYPES:
            raise CaseError(f"items[{i}].type must be one of {sorted(VF_TYPES)}")
        keys, dim = VF_TYPES[typ]
        _check_keys(it, set(keys) | {"type", "name"}, f"items[{i}]")
        name = it.get("name", f"{typ}_{i}")
        g = {k: (_q(it[k], ri[k], dim, f"items[{i}].{k}") if dim else it[k]) for k in keys}
        d = {"type": typ}
        if typ == "parallel_rectangles":
            F = vf.parallel_rectangles(g["a"], g["b"], g["c"])
            d.update(F=F, check=Msg("vf.symmetric"))
        elif typ == "perpendicular_rectangles":
            F = vf.perpendicular_rectangles(g["l"], g["w"], g["h"])
            F21 = vf.perpendicular_rectangles(g["l"], g["h"], g["w"])
            d.update(F=F, F21=F21, reciprocity_error=g["w"] * F - g["h"] * F21,
                     check=Msg("vf.reciprocity", e=f"{g['w'] * F - g['h'] * F21:.1e}"))
        elif typ == "coaxial_discs":
            F = vf.coaxial_discs(g["r1"], g["r2"], g["a"])
            F21 = vf.coaxial_discs(g["r2"], g["r1"], g["a"])
            d.update(F=F, F21=F21, check=Msg("vf.reciprocity", e=f"{g['r1']**2 * F - g['r2']**2 * F21:.1e}"))
        elif typ == "plate_to_sphere":
            th = _q(it["theta"], ri["theta"], "angle", f"items[{i}].theta")
            h = _q(it["altitude"], ri["altitude"], "length", f"items[{i}].altitude")
            R = _q(it["radius"], ri["radius"], "length", f"items[{i}].radius")
            hr = R / (R + h)
            F = vf.plate_to_sphere(th, hr)
            Fn = vf.plate_to_sphere_numeric(th, hr, 600)
            d.update(F=F, F_numeric=Fn, F_average=vf.plate_to_sphere_average(hr),
                     check=Msg("vf.quadrature", f=f"{Fn:.4f}"))
        elif typ == "mli_ideal":
            F = vf.mli_ideal(int(g["n_shields"]), float(g["eps"]))
            d.update(F=F, check=Msg("vf.n0", f=f"{vf.mli_ideal(0, float(g['eps'])):.5f}"))
        elif typ == "parallel_plates":
            F = vf.parallel_plates_eps_eff(float(g["e1"]), float(g["e2"]))
            d.update(F=F, check="1/(1/e1 + 1/e2 - 1)")
        else:
            th_ = _q(it["T_hot"], ri["T_hot"], "temperature", "T_hot")
            tc_ = _q(it["T_cold"], ri["T_cold"], "temperature", "T_cold")
            L = vf.mli_lockheed(int(g["n_shields"]), float(g["layer_density_per_cm"]), th_, tc_)
            F = L["eps_eff"]
            d.update(L, F=F, check=Msg("vf.lockheed", f=f"{L['eps_eff_rad_only']:.3e}"))
        meth = {"mli_ideal": "mli.ideal", "parallel_plates": "mli.ideal", "mli_lockheed": "mli.lockheed"}.get(
            typ, "viewfactor.closed_form")
        d["method_status"] = method_status(meth)
        res.data["items"][name] = {k: (str(v) if isinstance(v, Msg) else v) for k, v in d.items()}
        res.scalars[f"{name}.F"] = F
        rows.append([name, typ, f"{F:.6g}", d["check"], d["method_status"]])
        _row(res.rows, f"{name} ({typ})", F, "-", {"type": typ, **{k: str(v) for k, v in g.items()}}, d["check"],
             kind="estimated" if d["method_status"] == "engineering estimate" else "calculated",
             basis="engineering estimate (no passing benchmark)" if d["method_status"] == "engineering estimate" else "")
    res.tables.append(("factors", [Msg("h.name"), Msg("h.type"), Msg("h.value"), Msg("h.check"),
                                   Msg("h.method")], rows))
    _expect(res, case.get("expect"))
    return res


RUNNERS = {"orbit": run_orbit, "viewfactor": run_viewfactor}


def run_case(path: str | Path, eosat1_root=None) -> CaseResult:
    """Dispatch on the schema line."""
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema.startswith(f"c2o.thermnet.{kind}/"):
            return fn(path, eosat1_root)
    raise CaseError(f"{path}: schema {schema!r} is not a thermnet case")


__all__ = ["Msg", "text", "CaseError", "Check", "CaseResult", "load_network_file", "run_orbit", "run_viewfactor", "run_case",
           "RUNNERS"]
