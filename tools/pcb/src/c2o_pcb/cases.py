"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors; quantities are strings with units):

* ``c2o.pcb.stackup/1``    layers, controlled-impedance classes, thickness and symmetry checks
* ``c2o.pcb.powertree/1``  source, elements (loads, series parts, converters), budget, trips
* ``c2o.pcb.traces/1``     current per net -> width (IPC-2221, Brooks-Adam), drop, net classes,
                           KiCad project, rules and coupon; optional check of a routed board
* ``c2o.pcb.derating/1``   part stress analysis against EEE-INST-002 and ECSS-Q-ST-30-11C
* ``c2o.pcb.thermal/1``    hot parts on a clamped board: copper spreading, via fields, T_j
* ``c2o.pcb.board/1``      parts and nets -> KiCad netlist, BOM, connectivity checks

A value may be read from the EOSAT-1 configuration: ``{eosat1: "file.yaml:key"}``, with
``unit:`` beside it when the configuration key has no unit suffix
(``{eosat1: "simulation.yaml:eps.load_shed.levels_v.payload", unit: V}``).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

from . import TOOL, __version__
from . import current as CUR
from . import derating as DR
from . import impedance as IMP
from . import kicad as KC
from . import netlist as NL
from . import thermal as TH
from ._core import i18n, numbers
from .copper import T20, resistivity, via_resistance, vias_needed
from .fieldsolve import solve_line
from .methods import status as method_status
from .powertree import Element, Tree
from .qty import OZ_THICKNESS_M, QtyError, length, q
from .stackup import Layer, Stackup, solve_controlled

i18n.register(Path(__file__).resolve().parent / "i18n")
_LANG: list[str | None] = [None]


def _t(_key: str, **kw) -> str:
    """User-facing text in the run's language (TOOL_MAP principle 10)."""
    return i18n.t("pcb." + _key, _LANG[0], **kw)


class CaseError(ValueError):
    pass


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
    methods: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    files: dict[str, str] = field(default_factory=dict)   # name -> text, written by --out

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "methods": self.methods, "notes": self.notes,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


# ------------------------------------------------------------------ loading
def _read(path: Path) -> dict:
    doc = without_meta(yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    if not isinstance(doc, dict):
        raise CaseError(_t("err.mapping", path=path))
    return doc


class _Refs:
    """Resolves ``{eosat1: ref[, unit: U]}`` into a quantity string with its unit."""

    def __init__(self, root):
        self.root = root
        self.cfg = None
        self.provenance: dict[str, str] = {}

    def __call__(self, x, key=""):
        if isinstance(x, dict) and "eosat1" in x and set(x) <= {"eosat1", "unit"}:
            if self.cfg is None:
                from c2o_core import eosat1
                self.cfg = eosat1.load(self.root) if self.root else eosat1.load()
            val = self.cfg.get(str(x["eosat1"]))
            self.provenance[key] = str(val.source)
            if "unit" in x:
                return f"{val.raw} {x['unit']}"
            if val.unit:
                return f"{val.v} {val.unit}"
            raise CaseError(_t("err.ref_unit", key=key, ref=x["eosat1"]))
        if isinstance(x, dict):
            return {k: self(v, f"{key}.{k}" if key else str(k)) for k, v in x.items()}
        if isinstance(x, list):
            return [self(v, f"{key}[{i}]") for i, v in enumerate(x)]
        return x


def _load(path, schema: str, allowed: set[str], eosat1_root=None) -> tuple[dict, Path, dict]:
    path = Path(path)
    doc = _read(path)
    if doc.get("schema") != schema:
        raise CaseError(_t("err.schema", path=path, got=doc.get("schema"), want=schema))
    unknown = set(doc) - allowed - {"schema", "title", "note"}
    if unknown:
        raise CaseError(_t("err.unknown", path=path, keys=sorted(unknown)))
    refs = _Refs(eosat1_root)
    out = refs(doc)
    return out, path.parent, refs.provenance


def _keys(d: dict, allowed: set[str], where: str) -> None:
    unknown = set(d) - allowed
    if unknown:
        raise CaseError(_t("err.unknown", path=where, keys=sorted(unknown)))


def _q(x, dim: str, key: str) -> float:
    try:
        return q(x, dim, key)
    except (QtyError, ValueError) as e:
        raise CaseError(f"{key}: {e}") from None


def _row(res: CaseResult, label, value, unit, inputs, check, kind="calculated", basis=""):
    res.rows.append(numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                                      inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind,
                                      basis=basis))


def _method(res: CaseResult, m: str) -> str:
    st = method_status(m)
    res.methods[m] = st
    return st


def _kind(st: str) -> str:
    return "calculated" if st == "benchmarked" else "estimated"


# ------------------------------------------------------------------ stack-up
LAYER_KEYS = {"name", "type", "thickness", "role", "er", "tan_d", "k", "material", "copper_fill", "net"}
STACK_KEYS = {"name", "finish", "layers", "controlled", "checks", "fieldsolve"}


def stackup_from(doc: dict, where: str) -> Stackup:
    layers = []
    for i, d in enumerate(doc.get("layers") or []):
        _keys(d, LAYER_KEYS, f"{where} layers[{i}]")
        typ = d.get("type")
        if typ not in ("copper", "prepreg", "core", "mask"):
            raise CaseError(_t("err.layer_type", name=d.get("name"), type=typ))
        kw = {}
        if "k" in d:
            kw["k"] = _q(d["k"], "thermal_conductivity", f"{d['name']}.k")
        layers.append(Layer(str(d["name"]), typ, _q(d["thickness"], "length", f"{d['name']}.thickness"),
                            role=d.get("role", "signal" if typ == "copper" else ""),
                            er=float(d.get("er", 4.3)), tan_d=float(d.get("tan_d", 0.02)),
                            material=str(d.get("material", "")), copper_fill=d.get("copper_fill"),
                            net=str(d.get("net", "")), **kw))
    if not any(lay.is_copper for lay in layers):
        raise CaseError(_t("err.no_copper", path=where))
    return Stackup(layers, str(doc.get("name", "")), str(doc.get("finish", "ENIG")))


def load_stackup(path, eosat1_root=None) -> Stackup:
    doc, _, _ = _load(path, "c2o.pcb.stackup/1", STACK_KEYS, eosat1_root)
    return stackup_from(doc, str(path))


def run_stackup(path, eosat1_root=None, lang=None) -> CaseResult:
    _LANG[0] = lang
    doc, _, prov = _load(path, "c2o.pcb.stackup/1", STACK_KEYS, eosat1_root)
    st = stackup_from(doc, str(path))
    res = CaseResult("stackup", doc.get("title", _t("title.stackup")), {})
    sym, issues = st.symmetric()
    gs = st.in_plane_conductance()
    res.data.update(name=st.name, thickness_mm=st.thickness * 1e3, symmetric=sym, asymmetry=issues,
                    layers=st.table(), in_plane_conductance_W_K=gs,
                    through_conductance_W_m2K=st.through_conductance_per_area())
    res.tables.append(("layers", [_t("hdr.layer"), _t("hdr.type"), _t("hdr.thickness_um"), _t("hdr.role_er")],
                       [[d["name"], d["type"], f"{d['thickness_um']:.1f}",
                         (f"{d.get('role')} {d.get('oz', 0):.2f} oz" if d["type"] == "copper"
                          else (f"er {d.get('er')}" if d["type"] != "mask" else "-"))] for d in st.table()]))
    inputs = st.table()
    _row(res, _t("row.thickness", name=st.name), st.thickness * 1e3, "mm", inputs, _t("chk.sum_layers"))
    _row(res, _t("row.gs", name=st.name), gs, "W/K", inputs, _t("chk.gs"), kind="estimated",
         basis=_t("basis.fill"))
    chk = doc.get("checks") or {}
    _keys(chk, {"max_thickness", "symmetric", "agreement_pct", "pair_agreement_pct"}, f"{path} checks")
    if "max_thickness" in chk:
        tmax = _q(chk["max_thickness"], "length", "checks.max_thickness")
        res.checks.append(Check(_t("check.thickness"), st.thickness <= tmax + 1e-12,
                                f"{st.thickness*1e3:.3f} mm / {tmax*1e3:.3f} mm"))
    if chk.get("symmetric", False):
        res.checks.append(Check(_t("check.symmetric"), sym, "; ".join(issues) or "-"))
    agree = float(chk.get("agreement_pct", 3.0))
    agree_pair = float(chk.get("pair_agreement_pct", 5.0))
    fs = doc.get("fieldsolve", True)
    ctl_rows = []
    res.data["controlled"] = []
    for i, c in enumerate(doc.get("controlled") or []):
        _keys(c, {"name", "layer", "target", "pair", "spacing", "tolerance_pct"}, f"{path} controlled[{i}]")
        target = _q(c["target"], "resistance", f"controlled[{i}].target")
        pair = bool(c.get("pair", False))
        sp = _q(c["spacing"], "length", f"controlled[{i}].spacing") if pair else None
        try:
            r = solve_controlled(st, c["layer"], target, pair, sp)
        except ValueError as e:
            raise CaseError(f"{c.get('name')}: {e}") from None
        m = "impedance_pair" if pair else ("impedance_microstrip" if r["kind"] == "microstrip"
                                            else "impedance_stripline")
        _method(res, m)
        d = {"name": c.get("name", f"Z{i}"), **{k: v for k, v in r.items()}}
        d["width_mm"] = r["width_m"] * 1e3
        if fs:
            geom = {k: r[k] for k in ("h", "h1", "h2", "s") if k in r}
            f = solve_line(r["kind"], r["width_m"], r["er"], r["t_m"], **geom)
            d["field_solver_ohm"] = f.z0
            d["field_solver_er_eff"] = f.eeff
            d["agreement_pct"] = 100 * (f.z0 / r["z_ohm"] - 1)
            lim = agree_pair if pair else agree
            res.checks.append(Check(_t("check.agree", name=d["name"]), abs(d["agreement_pct"]) <= lim,
                                    f"{r['z_ohm']:.2f} / {f.z0:.2f} ohm ({d['agreement_pct']:+.2f} %, {lim:g} %)"))
            if pair:
                # one correction step: aim the closed form at target x Z_cf / Z_fs, check by field solver
                g2 = {k: v for k, v in geom.items()}
                w2 = IMP.solve_width(target * r["z_ohm"] / f.z0, r["kind"], r["er"], r["t_m"], **g2)
                f2 = solve_line(r["kind"], w2, r["er"], r["t_m"], **geom)
                d["width_field_solver_mm"] = w2 * 1e3
                d["field_solver_ohm_corrected"] = f2.z0
        res.data["controlled"].append(d)
        ctl_rows.append([d["name"], c["layer"], r["kind"], f"{target:g}", f"{d['width_mm']:.4f}",
                         f"{d.get('field_solver_ohm', float('nan')):.2f}", f"{r['er_eff']:.3f}",
                         f"{r['delay_ps_per_mm']:.3f}", "+".join(r["ref_planes"])])
        _row(res, _t("row.width_z", name=d["name"], z=f"{target:g}", layer=c["layer"]), d["width_mm"], "mm",
             {"stack": inputs, "c": c}, _t("chk.fs", z=f"{d.get('field_solver_ohm', float('nan')):.2f}"),
             kind=_kind(res.methods[m]))
    if ctl_rows:
        res.tables.append(("controlled", [_t("hdr.class"), _t("hdr.layer"), _t("hdr.line"), _t("hdr.target_ohm"),
                                          _t("hdr.width_mm"), _t("hdr.fs_ohm"), "er_eff", _t("hdr.delay"),
                                          _t("hdr.refs")], ctl_rows))
    res.data["provenance"] = prov
    return res


# ------------------------------------------------------------------ power tree
EL_KEYS = {"name", "type", "from", "to", "power", "current", "model", "v_rated", "on_above", "trip",
           "r", "v_out", "efficiency", "iq", "i_rating", "note"}
TREE_KEYS = {"source", "elements", "budget", "checks"}


def tree_from(doc: dict, where: str) -> Tree:
    src = doc.get("source") or {}
    _keys(src, {"net", "min", "nom", "max"}, f"{where} source")
    v = {k: _q(src[k], "voltage", f"source.{k}") for k in ("min", "nom", "max")}
    els = []
    for i, e in enumerate(doc.get("elements") or []):
        _keys(e, EL_KEYS, f"{where} elements[{i}]")
        k = f"elements[{i}]"
        kw = dict(name=str(e["name"]), type=str(e["type"]), src=str(e["from"]), dst=str(e.get("to", "")),
                  model=str(e.get("model", "constant_power")), note=str(e.get("note", "")))
        for key, dim in (("power", "power"), ("current", "current"), ("v_rated", "voltage"),
                         ("r", "resistance"), ("v_out", "voltage"), ("iq", "current")):
            if key in e:
                kw[key] = _q(e[key], dim, f"{k}.{key}")
        for key, dim in (("on_above", "voltage"), ("trip", "current"), ("i_rating", "current")):
            if key in e:
                kw[key] = _q(e[key], dim, f"{k}.{key}")
        if "efficiency" in e:
            kw["efficiency"] = float(e["efficiency"])
        if kw["type"] not in ("load", "series", "buck", "ldo"):
            raise CaseError(_t("err.el_type", name=kw["name"], type=kw["type"]))
        if kw["type"] == "load" and kw["model"] == "resistive" and not kw.get("v_rated"):
            raise CaseError(_t("err.v_rated", name=kw["name"]))
        els.append(Element(**kw))
    return Tree(str(src.get("net", "VBUS")), v, els)


def load_tree(path, eosat1_root=None) -> Tree:
    doc, _, _ = _load(path, "c2o.pcb.powertree/1", TREE_KEYS, eosat1_root)
    return tree_from(doc, str(path))


def run_powertree(path, eosat1_root=None, lang=None) -> CaseResult:
    _LANG[0] = lang
    doc, _, prov = _load(path, "c2o.pcb.powertree/1", TREE_KEYS, eosat1_root)
    tree = tree_from(doc, str(path))
    issues = tree.check()
    if issues:
        raise CaseError("; ".join(issues))
    res = CaseResult("powertree", doc.get("title", _t("title.powertree")), {})
    st = _method(res, "power_tree")
    inputs = doc
    corners = {}
    ctab = []
    for name in ("min", "nom", "max"):
        r = tree.solve(tree.v[name])
        corners[name] = {"v_source": r.v_source, "p_in_W": r.p_in, "i_in_A": r.net_i[tree.source],
                         "p_loads_W": sum(r.load_p.values()), "efficiency": r.efficiency,
                         "net_v": r.net_v, "net_i_A": r.net_i, "loss_W": r.loss}
        ctab.append([name, f"{r.v_source:.2f}", f"{r.net_i[tree.source]:.4f}", f"{r.p_in:.4f}",
                     f"{sum(r.loss.values()):.4f}", f"{r.efficiency:.4f}"])
        _row(res, _t("row.i_in", corner=name, v=f"{r.v_source:g}"), r.net_i[tree.source], "A", inputs,
             _t("chk.i_in", p=f"{r.p_in:.4f}", v=f"{r.v_source:g}"), kind=_kind(st))
        _row(res, _t("row.p_in", corner=name), r.p_in, "W", inputs,
             _t("chk.p_in", pl=f"{sum(r.load_p.values()):.4f}", pd=f"{sum(r.loss.values()):.4f}"), kind=_kind(st))
    res.data["corners"] = corners
    # the tree's connections, for the web view's power-tree drawing (additive)
    res.data["topology"] = {"source": tree.source,
                            "elements": [{k: (str(e[k]) if e.get(k) is not None else None)
                                          for k in ("name", "type", "from", "to")}
                                         for e in doc.get("elements") or [] if isinstance(e, dict)]}
    res.tables.append(("corners", [_t("hdr.corner"), _t("hdr.v_source"), _t("hdr.i_in"), _t("hdr.p_in"),
                                   _t("hdr.p_loss"), _t("hdr.efficiency")], ctab))
    net_i, loads = tree.design_currents()
    res.data["design_current_A"] = net_i
    res.data["loads"] = loads
    ltab = []
    for n, d in loads.items():
        ltab.append([n, d["net"], d["model"], f"{d['at_v']:.2f}", f"{d['current_a']:.4f}",
                     f"{d.get('trip_a', float('nan')):.3g}", f"{d.get('trip_ratio', float('nan')):.2f}"])
        _row(res, _t("row.load_i", name=n), d["current_a"], "A", inputs,
             _t("chk.load_i", v=f"{d['at_v']:.2f}", model=d["model"]), kind=_kind(st))
    res.tables.append(("loads", [_t("hdr.load"), _t("hdr.net"), _t("hdr.model"), _t("hdr.at_v"),
                                 _t("hdr.i_worst"), _t("hdr.trip"), _t("hdr.trip_ratio")], ltab))
    ntab = [[n, f"{i:.4f}"] for n, i in net_i.items()]
    res.tables.append(("nets", [_t("hdr.net"), _t("hdr.i_design")], ntab))
    ser = tree.series_stress()
    res.data["elements"] = ser
    chk = doc.get("checks") or {}
    _keys(chk, {"min_trip_ratio", "max_current_ratio"}, f"{path} checks")
    if "min_trip_ratio" in chk:
        lim = float(chk["min_trip_ratio"])
        worst = min(((d["trip_ratio"], n) for n, d in loads.items() if "trip_ratio" in d), default=None)
        if worst:
            res.checks.append(Check(_t("check.trip", r=f"{lim:g}"), worst[0] >= lim,
                                    _t("det.trip", name=worst[1], r=f"{worst[0]:.2f}")))
    if "max_current_ratio" in chk:
        lim = float(chk["max_current_ratio"])
        for n, d in ser.items():
            if "i_ratio" in d:
                res.checks.append(Check(_t("check.rating", name=n), d["i_ratio"] <= lim,
                                        f"{d['i_ratio']:.3f} / {lim:g}"))
    bud = doc.get("budget")
    if bud:
        _keys(bud, {"input_power", "at"}, f"{path} budget")
        pmax = _q(bud["input_power"], "power", "budget.input_power")
        at = bud.get("at", "nom")
        p = corners[at]["p_in_W"]
        res.data["budget"] = {"allocation_W": pmax, "at": at, "p_in_W": p, "margin_W": pmax - p}
        res.checks.append(Check(_t("check.budget", at=at), p <= pmax + 1e-12,
                                f"{p:.4f} W / {pmax:.4f} W ({pmax - p:+.4f} W)"))
        _row(res, _t("row.budget_margin", at=at), pmax - p, "W", inputs, _t("chk.budget", p=f"{p:.4f}", a=f"{pmax:g}"),
             kind=_kind(st))
    res.data["provenance"] = prov
    return res


# ------------------------------------------------------------------ traces
NET_KEYS = {"net", "layer", "length", "current", "class", "clearance", "max_drop", "min_width"}
TRACE_KEYS = {"stackup", "powertree", "dt", "environment", "nets", "ambient", "board", "via",
              "rho_factor", "min_width"}


def _trace_classes(doc, base, eosat1_root, where):
    st = load_stackup((base / doc["stackup"]).resolve(), eosat1_root)
    tree = load_tree((base / doc["powertree"]).resolve(), eosat1_root) if "powertree" in doc else None
    design = tree.design_currents()[0] if tree else {}
    return st, tree, design


def run_traces(path, eosat1_root=None, lang=None) -> CaseResult:
    _LANG[0] = lang
    doc, base, prov = _load(path, "c2o.pcb.traces/1", TRACE_KEYS, eosat1_root)
    st, tree, design = _trace_classes(doc, base, eosat1_root, str(path))
    dt = _q(doc.get("dt", "10 K"), "temperature_difference", "dt")
    env = str(doc.get("environment", "vacuum"))
    amb = _q(doc.get("ambient", "60 degC"), "temperature", "ambient")
    rho_f = float(doc.get("rho_factor", 1.0))
    via_d = doc.get("via") or {}
    _keys(via_d, {"hole", "plating", "diameter"}, f"{path} via")
    via_hole = _q(via_d.get("hole", "0.4 mm"), "length", "via.hole")
    via_pl = _q(via_d.get("plating", "25 um"), "length", "via.plating")
    via_dia = _q(via_d.get("diameter", "0.8 mm"), "length", "via.diameter")
    res = CaseResult("traces", doc.get("title", _t("title.traces")), {})
    s1, s2 = _method(res, "trace_ipc2221"), _method(res, "trace_brooks_adam")
    _method(res, "copper_resistance")
    if env not in ("air", "vacuum"):
        raise CaseError(_t("err.env", env=env))
    res.notes.append(_t("note.env", env=_t(f"env.{env}")))
    tab, classes, out_nets = [], [], {}
    for i, n in enumerate(doc.get("nets") or []):
        _keys(n, NET_KEYS, f"{path} nets[{i}]")
        net = str(n["net"])
        if "current" in n:
            cur = _q(n["current"], "current", f"nets[{i}].current")
            src = _t("src.case")
        elif net in design:
            cur = design[net]
            src = _t("src.tree")
        else:
            raise CaseError(_t("err.no_current", net=net))
        layer = str(n["layer"])
        lay = st.layers[st.index(layer)]
        if not lay.is_copper:
            raise CaseError(_t("err.not_copper", layer=layer))
        outer = st.is_outer(layer)
        wr = CUR.required_width(cur, lay.thickness, dt, "external" if outer else "internal", env)
        t_hot = amb + dt
        L = _q(n["length"], "length", f"nets[{i}].length") if "length" in n else None
        vmax = _q(n["max_drop"], "voltage", f"nets[{i}].max_drop") if "max_drop" in n else None
        wmin = _q(n.get("min_width", doc.get("min_width", "0.15 mm")), "length", f"nets[{i}].min_width")
        cand = {"ipc2221": wr.width_ipc2221_m, "brooks_adam": wr.width_brooks_adam_m, "min_width": wmin}
        if L is not None and vmax is not None:
            cand["drop"] = resistivity(t_hot, rho_f) * L * cur / (lay.thickness * vmax)
        gov = max(cand, key=cand.get)
        w = math.ceil(cand[gov] * 1e6 - 1e-6) / 1e6        # whole micrometres, never below the need
        dt_ba, row = CUR.brooks_adam_dt(cur, w, lay.thickness, "vacuum" if env == "vacuum" else
                                        ("external" if outer else "internal"))
        d = {**wr.to_dict(), "net": net, "current_source": src, "dt_at_width_K": dt_ba,
             "width_drop_mm": cand.get("drop", float("nan")) * 1e3, "min_width_mm": wmin * 1e3,
             "width_mm": w * 1e3, "governing": gov}
        if L is not None:
            r = resistivity(t_hot, rho_f) * L / (w * lay.thickness)
            d.update(length_mm=L * 1e3, r_mohm=r * 1e3, drop_mV=cur * r * 1e3, loss_mW=cur * cur * r * 1e3,
                     t_conductor_C=t_hot - 273.15)
            if vmax is not None:
                res.checks.append(Check(_t("check.drop", net=net), cur * r <= vmax * (1 + 1e-9),
                                        f"{cur*r*1e3:.2f} mV / {vmax*1e3:.1f} mV"))
        res.checks.append(Check(_t("check.rise", net=net), dt_ba <= dt * (1 + 1e-9),
                                f"{dt_ba:.2f} K / {dt:g} K"))
        nv = vias_needed(cur, 0.005, via_hole, via_pl, st.thickness, t_hot)
        d["vias_for_5mV"] = nv
        d["via_r_mohm"] = via_resistance(via_hole, via_pl, st.thickness, t_hot, rho_f) * 1e3
        cls = str(n.get("class", net))
        clr = _q(n["clearance"], "length", f"nets[{i}].clearance") if "clearance" in n else 0.2e-3
        out_nets[net] = d
        classes.append(KC.NetClass(cls, [net], w, clr, via_dia, via_hole, layer, cur, note=gov))
        tab.append([net, layer, f"{cur:.4f}", f"{lay.thickness/OZ_THICKNESS_M:.2f}",
                    f"{wr.width_ipc2221_m*1e3:.3f}", f"{wr.width_brooks_adam_m*1e3:.3f}",
                    f"{d['width_drop_mm']:.3f}", f"{w*1e3:.3f}", gov,
                    f"{d.get('drop_mV', float('nan')):.2f}", f"{dt_ba:.2f}", str(nv)])
        stx = {"ipc2221": s1, "brooks_adam": s2}.get(gov, res.methods["copper_resistance"])
        _row(res, _t("row.width", net=net, layer=layer), w * 1e3, "mm",
             {"I": cur, "t": lay.thickness, "dt": dt, "env": env, "L": L, "vmax": vmax},
             _t("chk.width", a=f"{wr.width_ipc2221_m*1e3:.3f}", b=f"{wr.width_brooks_adam_m*1e3:.3f}",
                c=f"{d['width_drop_mm']:.3f}", fit=row.cite()), kind=_kind(stx))
    res.data["nets"] = out_nets
    res.data["dt_K"] = dt
    res.data["environment"] = env
    res.tables.append(("widths", [_t("hdr.net"), _t("hdr.layer"), _t("hdr.i_design"), "oz", "IPC-2221 mm",
                                  "Brooks-Adam mm", _t("hdr.drop_width"), _t("hdr.width_mm"), _t("hdr.governs"),
                                  _t("hdr.drop_mv"), _t("hdr.rise_k"), _t("hdr.vias")], tab))
    if any("[TO CONFIRM]" in d["fit"] for d in out_nets.values()):
        res.notes.append(_t("note.to_confirm"))
    name = Path(path).stem
    res.files[f"{name}.kicad_pro"] = KC.project_json(name, classes)
    res.files[f"{name}.kicad_dru"] = KC.rules_dru(classes, _t("note.dru", tool=TOOL, v=__version__))
    res.files[f"{name}_coupon.kicad_pcb"] = KC.coupon_pcb(st, classes, title=f"{name} coupon")
    res.data["netclasses"] = [{"name": c.name, "nets": c.nets, "layer": c.layer, "width_mm": c.width_m * 1e3,
                               "current_a": c.current_a} for c in classes]
    if "board" in doc:
        bp = (base / doc["board"]).resolve()
        found = KC.check_tracks(bp.read_text(encoding="utf-8"), classes)
        res.data["board_findings"] = found
        res.checks.append(Check(_t("check.board_tracks", board=bp.name), not found,
                                "; ".join(f"{f['net']} {f['width_m']*1e3:.3f} < {f['required_m']*1e3:.3f} mm"
                                          for f in found) or "-"))
    res.data["provenance"] = prov
    res._classes = classes            # for the CLI (fab outputs)
    res._stackup = st
    return res


# ------------------------------------------------------------------ derating
PART_KEYS = {"ref", "part", "family", "temperature", "temperature_case", "temperature_ambient",
             "ratings", "applied", "note"}
DERATE_KEYS = {"standards", "policy", "parts", "rating_series"}


def run_derating(path, eosat1_root=None, lang=None) -> CaseResult:
    _LANG[0] = lang
    doc, _, prov = _load(path, "c2o.pcb.derating/1", DERATE_KEYS, eosat1_root)
    stds = [DR.load_standard(s) for s in doc.get("standards", ["eee-inst-002", "ecss"])]
    policy = list(doc.get("policy", [stds[0].id]))
    res = CaseResult("derating", doc.get("title", _t("title.derating")), {})
    st = _method(res, "derating")
    rows, tab, over = [], [], []
    for i, p in enumerate(doc.get("parts") or []):
        _keys(p, PART_KEYS, f"{path} parts[{i}]")
        part = {"ref": str(p["ref"]), "part": str(p.get("part", "")), "family": str(p["family"])}
        for k, key in (("temperature", "temperature_c"), ("temperature_case", "temperature_case_c"),
                       ("temperature_ambient", "temperature_ambient_c")):
            if k in p:
                part[key] = _q(p[k], "temperature", f"parts[{i}].{k}") - 273.15
        ratings, applied = {}, {}
        for k, v in (p.get("ratings") or {}).items():
            if k == "tjmax":
                ratings[k] = _q(v, "temperature", f"parts[{i}].ratings.tjmax") - 273.15
            elif k in DR.DIMS:
                ratings[k] = _q(v, DR.DIMS[k], f"parts[{i}].ratings.{k}")
            else:
                raise CaseError(_t("err.param", ref=part["ref"], p=k))
        for k, v in (p.get("applied") or {}).items():
            if k not in DR.DIMS:
                raise CaseError(_t("err.param", ref=part["ref"], p=k))
            val = _q(v, DR.DIMS[k], f"parts[{i}].applied.{k}")
            applied[k] = val - 273.15 if k == "tj" else val
        part["ratings"], part["applied"] = ratings, applied
        try:
            srows = DR.stress_rows(part, stds)
        except DR.DeratingError as e:
            raise CaseError(str(e)) from None
        for r in srows:
            ok = r.passed(policy)
            d = {"ref": r.ref, "part": r.part, "family": r.family, "parameter": r.parameter,
                 "applied": r.applied, "rating": r.rating, "unit": r.unit, "stress": r.stress,
                 "limits": r.limits, "passes": r.passes, "sources": r.sources, "pass_policy": ok,
                 "temperature_c": r.temperature_c}
            rows.append(d)
            lim_txt = " / ".join("-" if r.limits[s.id] is None else f"{r.limits[s.id]:.3g}" for s in stds)
            pass_txt = " / ".join({True: _t("pass"), False: _t("fail"), None: "-"}[r.passes[s.id]] for s in stds)
            tab.append([r.ref, r.parameter, f"{r.applied:.4g} {r.unit}",
                        "-" if r.rating is None else f"{r.rating:.4g}",
                        "-" if r.stress is None else f"{r.stress:.3f}", lim_txt, pass_txt])
            label = _t("row.stress", ref=r.ref, p=r.parameter)
            if r.stress is not None:
                _row(res, label, r.stress, "-", {"part": part}, _t("chk.stress", a=f"{r.applied:.4g}",
                                                                   b=f"{r.rating:.4g}", u=r.unit), kind=_kind(st))
            if not ok:
                over.append(d)
                res.checks.append(Check(_t("check.derate", ref=r.ref, p=r.parameter), False,
                                        _t("det.derate", s="-" if r.stress is None else f"{r.stress:.3f}",
                                           lim=lim_txt, std=", ".join(policy))))
    res.data["rows"] = rows
    res.data["policy"] = policy
    res.data["overstressed"] = [f"{d['ref']} {d['parameter']}" for d in over]
    res.tables.append(("stress", [_t("hdr.ref"), _t("hdr.param"), _t("hdr.applied"), _t("hdr.rating"),
                                  _t("hdr.stress"), _t("hdr.allowed", stds=" / ".join(s.id for s in stds)),
                                  _t("hdr.result", stds_short=" / ".join(s.id for s in stds))], tab))
    series = doc.get("rating_series")
    if series:
        res.data["rating_series"] = series
    if not over:
        res.checks.append(Check(_t("check.derate_all", std=", ".join(policy)), True, f"{len(rows)}"))
    res.data["provenance"] = prov
    return res


# ------------------------------------------------------------------ thermal
TPART_KEYS = {"name", "power", "x", "y", "size", "theta_jc", "theta_cb", "theta_interface", "via_field",
              "tjmax", "tj_limit", "family", "standard"}
THERM_KEYS = {"stackup", "g_s", "board", "emissivity", "parts", "uniform_power", "cell"}


def run_thermal(path, eosat1_root=None, lang=None) -> CaseResult:
    _LANG[0] = lang
    doc, base, prov = _load(path, "c2o.pcb.thermal/1", THERM_KEYS, eosat1_root)
    res = CaseResult("thermal", doc.get("title", _t("title.thermal")), {})
    st = _method(res, "spreading")
    _method(res, "via_field")
    res.notes.append(_t("note.estimate"))
    stack = None
    if "stackup" in doc:
        stack = load_stackup((base / doc["stackup"]).resolve(), eosat1_root)
        g_s = stack.in_plane_conductance()
    elif "g_s" in doc:
        g_s = _q(doc["g_s"], "conductance", "g_s")
    else:
        raise CaseError(_t("err.gs"))
    b = doc.get("board") or {}
    _keys(b, {"length", "width", "clamped", "edge_temperature"}, f"{path} board")
    L = _q(b["length"], "length", "board.length")
    W = _q(b["width"], "length", "board.width")
    clamped = tuple(b.get("clamped", ["left", "right"]))
    t_edge = _q(b.get("edge_temperature", "60 degC"), "temperature", "board.edge_temperature")
    eps = float(doc.get("emissivity", 0.0))
    h = TH.h_radiation(eps, t_edge) if eps > 0 else 0.0
    uniform = _q(doc["uniform_power"], "power", "uniform_power") if "uniform_power" in doc else 0.0
    sources, specs = [], []
    for i, p in enumerate(doc.get("parts") or []):
        _keys(p, TPART_KEYS, f"{path} parts[{i}]")
        sz = p.get("size", ["5 mm", "5 mm"])
        s = TH.Source(str(p["name"]), _q(p["power"], "power", f"parts[{i}].power"),
                      _q(p["x"], "length", f"parts[{i}].x"), _q(p["y"], "length", f"parts[{i}].y"),
                      _q(sz[0], "length", f"parts[{i}].size"), _q(sz[1], "length", f"parts[{i}].size"))
        sources.append(s)
        specs.append(p)
    cell = _q(doc["cell"], "length", "cell") if "cell" in doc else None
    fd = TH.plate_fd(L, W, g_s, sources, clamped, h, cell, uniform)
    res.data.update(g_s_W_K=g_s, board_mm=[L * 1e3, W * 1e3], clamped=list(clamped),
                    edge_temperature_C=t_edge - 273.15, h_rad_W_m2K=h, uniform_power_W=uniform,
                    grid=list(fd.grid), max_rise_K=fd.t_max_k)
    total = uniform + sum(s.power_w for s in sources)
    strip = TH.strip_uniform(total, g_s, L, W) if set(clamped) == {"left", "right"} else None
    res.data["strip_uniform_rise_K"] = strip
    parts, tab = {}, []
    for s, p in zip(sources, specs):
        # closed form: disc of equal area, clamped at the distance to the nearest clamped edge
        dist = {"left": s.x, "right": L - s.x, "bottom": s.y, "top": W - s.y}
        r_sink = min(dist[e] for e in clamped) if clamped else min(L, W) / 2
        r_src = math.sqrt(s.w * s.h / math.pi)
        rad = TH.radial(s.power_w, g_s, r_src, r_sink, "mean") if r_sink > r_src else float("nan")
        d = {"power_W": s.power_w, "board_rise_mean_K": fd.rise_k[s.name], "board_rise_peak_K": fd.peak_k[s.name],
             "radial_estimate_K": rad, "r_sink_mm": r_sink * 1e3}
        theta_cb = None
        if "via_field" in p:
            v = p["via_field"]
            _keys(v, {"n", "hole", "plating", "pad", "fill_k", "target", "board_thickness"},
                  f"{s.name}.via_field")
            pad = [_q(x, "length", f"{s.name}.via_field.pad") for x in v["pad"]]
            hole = _q(v.get("hole", "0.3 mm"), "length", "via_field.hole")
            plt = _q(v.get("plating", "25 um"), "length", "via_field.plating")
            bt = (_q(v["board_thickness"], "length", "board_thickness") if "board_thickness" in v
                  else stack.thickness if stack else None)
            if bt is None:
                raise CaseError(_t("err.board_thickness", name=s.name))
            fill = _q(v["fill_k"], "thermal_conductivity", "fill_k") if "fill_k" in v else 0.0
            kz = 0.3
            if "n" in v:
                theta_cb = TH.via_field(int(v["n"]), hole, plt, bt, pad[0] * pad[1], kz, fill)
                d["via_field"] = {"n": int(v["n"]), "theta_K_W": theta_cb}
            if "target" in v:
                tgt = _q(v["target"], "thermal_resistance", "via_field.target")
                need = TH.vias_for(tgt, hole, plt, bt, pad[0] * pad[1], kz, fill)
                d.setdefault("via_field", {})["n_for_target"] = need
                d["via_field"]["target_K_W"] = tgt
        if "theta_cb" in p:
            theta_cb = _q(p["theta_cb"], "thermal_resistance", f"{s.name}.theta_cb")
        if "theta_interface" in p and theta_cb is not None:
            ti = _q(p["theta_interface"], "thermal_resistance", f"{s.name}.theta_interface")
            d["theta_interface_K_W"] = ti
            theta_cb = theta_cb + ti
        theta_jc = _q(p["theta_jc"], "thermal_resistance", f"{s.name}.theta_jc") if "theta_jc" in p else None
        if theta_cb is not None and theta_jc is not None:
            tj = TH.junction(t_edge, fd.peak_k[s.name], s.power_w, theta_cb, theta_jc) - 273.15
            d.update(theta_cb_K_W=theta_cb, theta_jc_K_W=theta_jc, tj_C=tj)
            lim = None
            if "tj_limit" in p:
                lim = _q(p["tj_limit"], "temperature", f"{s.name}.tj_limit") - 273.15
                lsrc = _t("src.case")
            elif "tjmax" in p and "family" in p:
                std = DR.load_standard(p.get("standard", "ecss"))
                rule = std.rule(p["family"], "tj")
                if rule:
                    lim = DR.tj_limit(rule, _q(p["tjmax"], "temperature", "tjmax") - 273.15)
                    lsrc = std.cite(p["family"])
            if lim is not None:
                d.update(tj_limit_C=lim, tj_margin_K=lim - tj)
                res.checks.append(Check(_t("check.tj", name=s.name), tj <= lim + 1e-9,
                                        f"{tj:.1f} degC / {lim:.1f} degC ({lsrc})"))
            _row(res, _t("row.tj", name=s.name), tj, "degC", {"g_s": g_s, "p": p, "edge": t_edge},
                 _t("chk.tj", edge=f"{t_edge-273.15:.1f}", b=f"{fd.peak_k[s.name]:.2f}",
                    th=f"{theta_cb + theta_jc:.2f}"), kind="estimated", basis=_t("basis.estimate"))
        _row(res, _t("row.rise", name=s.name), fd.rise_k[s.name], "K", {"g_s": g_s, "p": p},
             _t("chk.rise", r=f"{rad:.2f}"), kind="estimated", basis=_t("basis.estimate"))
        parts[s.name] = d
        tab.append([s.name, f"{s.power_w:.3f}", f"{fd.rise_k[s.name]:.2f}", f"{fd.peak_k[s.name]:.2f}",
                    f"{rad:.2f}", f"{d.get('theta_cb_K_W', float('nan')):.2f}",
                    f"{d.get('tj_C', float('nan')):.1f}", f"{d.get('tj_limit_C', float('nan')):.1f}"])
    res.data["parts"] = parts
    res.tables.append(("parts", [_t("hdr.part"), "P W", _t("hdr.rise_mean"), _t("hdr.rise_peak"),
                                 _t("hdr.radial"), "theta_cb K/W", "Tj degC", _t("hdr.tj_limit")], tab))
    res.data["provenance"] = prov
    return res


# ------------------------------------------------------------------ board
BOARD_KEYS = {"name", "parts", "single_node_ok", "powertree", "dcl", "traces", "buses"}


def run_board(path, eosat1_root=None, lang=None) -> CaseResult:
    _LANG[0] = lang
    doc, base, prov = _load(path, "c2o.pcb.board/1", BOARD_KEYS, eosat1_root)
    try:
        board = NL.board_from_spec(str(doc.get("name", Path(path).stem)), doc.get("parts") or [],
                                   doc.get("single_node_ok") or [])
    except (ValueError, KeyError) as e:
        raise CaseError(str(e)) from None
    res = CaseResult("board", doc.get("title", _t("title.board")), {})
    power_nets = None
    if "powertree" in doc:
        tree = load_tree((base / doc["powertree"]).resolve(), eosat1_root)
        power_nets = tree.nets()[1:]          # the source net is off the board
    findings = board.check(power_nets)
    if doc.get("buses"):
        findings += NL.check_buses(board, doc["buses"])
    nets = board.nets()
    res.data.update(name=board.name, parts=len(board.parts), nets=len(nets), findings=findings,
                    bom=NL.bom_rows(board))
    errors = [f for f in findings if f["severity"] == "error"]
    res.checks.append(Check(_t("check.erc"), not errors,
                            "; ".join(f"{f['code']}: {f['message']}" for f in errors) or
                            _t("det.erc", p=len(board.parts), n=len(nets))))
    if "dcl" in doc:
        dp = (base / doc["dcl"]).resolve()
        if dp.is_file():
            dcl = yaml.safe_load(dp.read_text(encoding="utf-8"))
            want = {p["ref"]: int(p.get("qty", 1)) for p in dcl.get("parts", [])}
            have = NL.dcl_counts(board)
            comp = []
            for ref, qn in want.items():
                comp.append({"dcl": ref, "dcl_qty": qn, "board_qty": have.get(ref, 0)})
            extra = sorted(set(have) - set(want))
            res.data["dcl_comparison"] = comp
            res.data["dcl_not_in_list"] = extra
            res.tables.append(("dcl", [_t("hdr.dcl_line"), _t("hdr.dcl_qty"), _t("hdr.board_qty")],
                               [[c["dcl"], c["dcl_qty"], c["board_qty"]] for c in comp]))
            res.notes.append(_t("note.dcl", n=sum(want.values()), m=sum(have.get(r, 0) for r in want)))
        else:
            res.notes.append(_t("note.no_dcl", path=dp))
    res.tables.append(("bom", ["refs", "qty", "value", "footprint", "part"],
                       [[r["refs"], r["qty"], r["value"], r["footprint"], r["part"]] for r in res.data["bom"]]))
    name = board.name
    res.files[f"{name}.net"] = NL.kicad_netlist(board, source=str(Path(path).name))
    res.files[f"{name}_bom.csv"] = NL.bom_csv(board)
    _row(res, _t("row.parts", name=name), len(board.parts), "-", doc.get("parts"), _t("chk.parts"))
    res.data["provenance"] = prov
    res._board = board
    return res


RUNNERS = {"stackup": run_stackup, "powertree": run_powertree, "traces": run_traces,
           "derating": run_derating, "thermal": run_thermal, "board": run_board}


def run_case(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    doc = _read(Path(path))
    schema = str(doc.get("schema", ""))
    for kind, fn in RUNNERS.items():
        if schema == f"c2o.pcb.{kind}/1":
            return fn(path, eosat1_root, lang)
    raise CaseError(_t("err.schema_any", path=path, got=schema))
