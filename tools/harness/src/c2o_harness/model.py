"""Harness model: units, connectors, nets and conductors built from a case file and the
EOSAT-1 configuration (read-only), then pin-allocated and routed.

Build order
  1. units and their connectors (positions from ``geometry.yaml`` where it has them, the
     rest from the case file and labelled with their source, normally an extension);
  2. nets: the PDM lines and RF feeds from the configuration, the rest from the case file;
  3. contact requests per connector, pin allocation (``connectors.allocate``);
  4. conductors (one per contact pair), routed on the trunk (``routing.route``);
  5. bundle count of every trunk edge.
Gauge selection, voltage drop, derating, mass, grounding checks and test tables are in
``analysis``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from . import connectors as cx
from . import data, lines, qty
from .routing import Route, Trunk, route

SIG = data.load("signals.yaml")
PARTS = data.load("parts.yaml")


class ModelError(ValueError):
    pass


@dataclass
class Conn:
    unit: str
    id: str
    family: cx.Family
    classes: list[str]
    size: int | None
    position: np.ndarray
    fixed: dict | None = None        # a given pin table {pin: {net, role}}: the allocator is skipped

    @property
    def ref(self) -> str:
        return f"{self.unit}.{self.id}"


@dataclass
class Unit:
    id: str
    name: str
    position: np.ndarray
    connectors: list[Conn]
    return_isolated: bool = True
    ground_tie: bool = False
    bonded: bool = True
    antenna: str | None = None
    source: str = ""

    def connector_for(self, cls: str) -> Conn:
        for c in self.connectors:
            if cls in c.classes:
                return c
        raise ModelError(f"unit {self.id} has no connector for class {cls!r}")


@dataclass
class Net:
    id: str
    type: str
    ends: list[str]
    cls: str
    roles: list[str]
    power_roles: dict[str, str]
    pair: bool
    twisted: bool
    shielded: bool
    current_A: float = 0.0
    current_ref_A: float | None = None
    power_w: float | None = None
    v_min: float | None = None
    v_nom: float | None = None
    v_max: float | None = None
    trip_A: float | None = None
    drop_alloc_V: float | None = None
    loss_alloc_db: float | None = None
    multiplicity: int = 1
    line: str | None = None
    bus: bool = False
    max_length_m: float | None = None
    source: str = ""
    notes: list[str] = field(default_factory=list)

    @property
    def sigtype(self) -> dict:
        return SIG["types"][self.type]


@dataclass
class Conductor:
    id: str
    net: str
    role: str
    seg: int
    a: tuple[str, str, int]          # unit, connector, pin
    b: tuple[str, str, int]
    current_A: float
    power_kind: str | None
    colour: str
    route: Route | None = None
    awg: int | None = None
    n_bundle: int = 1
    coax: bool = False

    @property
    def length_m(self) -> float:
        return self.route.length_m if self.route else 0.0


@dataclass
class Rules:
    standard: str = "msfc"
    wire_rating_c: float = 200.0
    awg_candidates: tuple[int, ...] = (28, 26, 24, 22, 20, 18)
    max_awg: dict[str, int] = field(default_factory=lambda: {"power": 24, "signal": 26})
    harness_temp_K: float = 333.15
    env_temp_K: float | None = None
    lab_temp_K: float = 293.15
    drop_fraction: float = 0.01
    spare_fraction: float = 0.10
    contact_standard: str = "ecss"
    size_to_trip: bool = False
    shield_termination: str = "both_ends"
    loaded_threshold_A: float = 0.010
    dwv_mode: str = "dc"
    contact_allowance_ohm: float | None = None
    power_contact_redundancy: bool = False
    awg_diameter: str = "astm"       # astm: ASTM B258 rounded (NIST HB100); formula: unrounded law

    @property
    def rounded(self) -> bool:
        return self.awg_diameter == "astm"


@dataclass
class Harness:
    title: str
    units: dict[str, Unit]
    nets: dict[str, Net]
    conductors: list[Conductor]
    allocations: dict[str, cx.Allocation]
    trunk: Trunk | None
    edge_count: dict[tuple[str, str], int]
    rules: Rules
    bus: lines.Bus | None
    lines: list[lines.Line]
    provenance: dict[str, str]
    findings: list[dict] = field(default_factory=list)
    shields: list[dict] = field(default_factory=list)
    end_conn: dict[tuple[str, str], Conn] = field(default_factory=dict)

    def conn(self, ref: str) -> Conn:
        u, _, c = ref.partition(".")
        for k in self.units[u].connectors:
            if k.id == c:
                return k
        raise KeyError(ref)


# ------------------------------------------------------------------ helpers
def _vec(x, key) -> np.ndarray:
    a = np.asarray(x, float)
    if a.shape != (3,):
        raise ModelError(f"{key}: a position is [x, y, z] in metres")
    return a


def geometry_position(cfg, gid: str) -> tuple[np.ndarray, str]:
    """Position of ``gid`` in geometry.yaml: payload, or an id in star_trackers, antennas,
    thrusters."""
    geo = cfg.raw("geometry.yaml")
    if gid == "payload":
        return _vec(geo["payload"]["position_m"], gid), "geometry.yaml:payload.position_m"
    for sec in ("star_trackers", "antennas", "thrusters"):
        for i, item in enumerate(geo.get(sec, []) or []):
            if item.get("id") == gid:
                return _vec(item["position_m"], gid), f"geometry.yaml:{sec}[{i}].position_m"
    raise ModelError(f"geometry.yaml has no position for {gid!r}")


def _rules(spec: dict) -> Rules:
    r = Rules()
    if not spec:
        return r
    known = {"standard", "wire_rating_c", "awg_candidates", "max_awg", "harness_temp", "env_temp",
             "lab_temp", "drop_allocation", "spare_fraction", "contact_standard", "size_to_trip",
             "shield_termination", "loaded_threshold", "dwv_mode", "contact_allowance",
             "power_contact_redundancy", "awg_diameter"}
    bad = set(spec) - known
    if bad:
        raise ModelError(f"rules: unknown keys {sorted(bad)}")
    r.standard = spec.get("standard", r.standard)
    r.wire_rating_c = float(spec.get("wire_rating_c", r.wire_rating_c))
    r.awg_candidates = tuple(sorted((int(x) for x in spec.get("awg_candidates", r.awg_candidates)),
                                    reverse=True))
    r.max_awg = {**r.max_awg, **{k: int(v) for k, v in (spec.get("max_awg") or {}).items()}}
    r.harness_temp_K = qty.opt(spec, "harness_temp", "temperature", r.harness_temp_K)
    r.env_temp_K = qty.opt(spec, "env_temp", "temperature", r.env_temp_K)
    r.lab_temp_K = qty.opt(spec, "lab_temp", "temperature", r.lab_temp_K)
    r.drop_fraction = qty.opt(spec, "drop_allocation", "dimensionless", r.drop_fraction)
    r.spare_fraction = qty.opt(spec, "spare_fraction", "dimensionless", r.spare_fraction)
    r.contact_standard = spec.get("contact_standard", r.contact_standard)
    r.size_to_trip = bool(spec.get("size_to_trip", r.size_to_trip))
    r.shield_termination = spec.get("shield_termination", r.shield_termination)
    r.loaded_threshold_A = qty.opt(spec, "loaded_threshold", "current", r.loaded_threshold_A)
    r.dwv_mode = spec.get("dwv_mode", r.dwv_mode)
    r.contact_allowance_ohm = qty.opt(spec, "contact_allowance", "resistance", None)
    r.power_contact_redundancy = bool(spec.get("power_contact_redundancy", False))
    r.awg_diameter = spec.get("awg_diameter", r.awg_diameter)
    for k, allowed in (("standard", ("msfc", "ecss")), ("contact_standard", ("msfc", "ecss")),
                       ("shield_termination", ("both_ends", "single_end")), ("dwv_mode", ("dc", "ac")),
                       ("awg_diameter", ("astm", "formula"))):
        if getattr(r, k) not in allowed:
            raise ModelError(f"rules.{k} must be one of {allowed}")
    return r


def _new_net(nid: str, typ: str, ends: list[str], **kw) -> Net:
    if typ not in SIG["types"]:
        raise ModelError(f"net {nid}: unknown type {typ!r}; known: {sorted(SIG['types'])}")
    t = SIG["types"][typ]
    roles = list(t["roles"])
    return Net(id=nid, type=typ, ends=ends, cls=t["class"], roles=roles,
               power_roles=dict(t.get("power_roles") or {}),
               pair=len(roles) == 2 and not t.get("power_roles"),
               twisted=bool(t.get("twisted", False)), shielded=bool(t.get("shielded", False)),
               bus=bool(t.get("bus", False)), max_length_m=t.get("max_length_m"), **kw)


# ------------------------------------------------------------------ build
def build(case: dict, cfg=None) -> Harness:
    """Build the harness model from a loaded case (``cases.load``) and an EOSAT-1 config."""
    rules = _rules(case.get("rules") or {})
    prov: dict[str, str] = {}
    units: dict[str, Unit] = {}
    for u in case.get("units") or []:
        unknown = set(u) - {"id", "name", "position_m", "geometry", "connectors", "return_isolated",
                            "ground_tie", "bonded", "antenna", "source"}
        if unknown:
            raise ModelError(f"unit {u.get('id')}: unknown keys {sorted(unknown)}")
        if "geometry" in u:
            if cfg is None:
                raise ModelError(f"unit {u['id']}: geometry reference needs the EOSAT-1 config")
            pos, src = geometry_position(cfg, u["geometry"])
            prov[f"{u['id']}.position"] = src
        else:
            pos = _vec(u["position_m"], f"unit {u['id']}")
            prov[f"{u['id']}.position"] = u.get("source", "case file")
        conns = []
        for c in u.get("connectors") or []:
            fam = cx.family(c["family"])
            off = np.asarray(c.get("offset_m", [0, 0, 0]), float)
            size = c.get("contacts")
            bad = set(c) - {"id", "family", "contacts", "classes", "offset_m", "pins"}
            if bad:
                raise ModelError(f"unit {u['id']} connector {c.get('id')}: unknown keys {sorted(bad)}")
            fixed = c.get("pins")
            if fixed is not None:
                if not isinstance(fixed, dict) or not all(
                        e in (None, "nc", "NC") or (isinstance(e, dict) and set(e) <= {"net", "role", "name"}
                                                    and "net" in e and "role" in e) for e in fixed.values()):
                    raise ModelError(f"unit {u['id']} connector {c['id']}: pins is a map of pin number to "
                                     "{net, role} (optional name: the maker's signal name), or nc")
                if size in (None, "auto"):
                    raise ModelError(f"unit {u['id']} connector {c['id']}: a fixed pin table needs "
                                     "contacts (the connector's own number of contacts)")
            conns.append(Conn(u["id"], c["id"], fam, list(c.get("classes", ["power", "signal"])),
                              int(size) if size not in (None, "auto") else None, pos + off, fixed))
        units[u["id"]] = Unit(u["id"], u.get("name", u["id"]), pos, conns,
                              bool(u.get("return_isolated", True)), bool(u.get("ground_tie", False)),
                              bool(u.get("bonded", True)), u.get("antenna"), u.get("source", ""))

    nets: dict[str, Net] = {}
    pdm_lines: list[lines.Line] = []
    b = None
    e1 = case.get("eosat1") or {}
    if e1:
        if cfg is None:
            raise ModelError("the eosat1 block needs the EOSAT-1 configuration")
        b = lines.bus(cfg)
        if e1.get("power_lines"):
            pdm = e1.get("pdm_unit", "PDM")
            lu = e1.get("line_units") or {}
            pdm_lines = lines.eosat1_lines(cfg, e1.get("current_model", "d4"),
                                           e1.get("aocs_power", "line"))
            for ln in pdm_lines:
                if ln.name not in lu:
                    raise ModelError(f"eosat1.line_units has no unit for PDM line {ln.name!r}")
                n = _new_net(f"PWR_{ln.name}", "heater" if ln.kind == "heater" else "power",
                             [pdm, lu[ln.name]], current_A=ln.current_A, current_ref_A=ln.current_ref_A,
                             power_w=ln.power_w, v_min=b.v_min, v_nom=b.v_nom, v_max=b.v_ov,
                             trip_A=ln.trip_A, drop_alloc_V=rules.drop_fraction * b.v_min,
                             line=ln.name, source=ln.sources["power"])
                nets[n.id] = n
        rf = e1.get("rf") or {}
        if rf:
            loss = qty.opt(rf, "loss_allocation", "db", None)
            ant_units = {u.antenna: u.id for u in units.values() if u.antenna}
            for i, a in enumerate(cfg.raw("subsystems/ttc.yaml:sband_antennas")):
                if a["id"] not in ant_units:
                    raise ModelError(f"no unit carries S-band antenna {a['id']!r} (unit key 'antenna')")
                n = _new_net(f"RF_{a['id']}", "rf", [rf["sband_unit"], ant_units[a["id"]]],
                             loss_alloc_db=loss, source=f"subsystems/ttc.yaml:sband_antennas[{i}]")
                nets[n.id] = n
            if rf.get("uhf_unit") and cfg.raw("subsystems/ttc.yaml:beacon").get("enabled"):
                uid = ant_units.get(rf.get("uhf_antenna", "uhf_dipole"))
                if uid is None:
                    raise ModelError("no unit carries the UHF dipole (unit key 'antenna: uhf_dipole')")
                n = _new_net("RF_uhf_dipole", "rf", [rf["uhf_unit"], uid], loss_alloc_db=loss,
                             source="subsystems/ttc.yaml:beacon; geometry.yaml:antennas uhf_dipole")
                nets[n.id] = n

    for raw in case.get("nets") or []:
        known = {"id", "type", "from", "to", "bus", "power", "current", "voltage", "trip", "shielded",
                 "twisted", "source", "note", "drop_allocation", "loss_allocation", "max_length"}
        bad = set(raw) - known
        if bad:
            raise ModelError(f"net {raw.get('id')}: unknown keys {sorted(bad)}")
        ends = list(raw["bus"]) if "bus" in raw else [raw["from"], raw["to"]]
        volt = raw.get("voltage") or {}
        vmin = qty.opt(volt, "min", "voltage")
        vnom = qty.opt(volt, "nom", "voltage", vmin)
        vmax = qty.opt(volt, "max", "voltage", vnom)
        p = qty.opt(raw, "power", "power")
        i = qty.opt(raw, "current", "current")
        if i is None:
            i = (p / vmin) if (p and vmin) else 0.0
        n = _new_net(raw["id"], raw["type"], ends, current_A=float(i), power_w=p, v_min=vmin,
                     v_nom=vnom, v_max=vmax, trip_A=qty.opt(raw, "trip", "current"),
                     source=raw.get("source", "case file"))
        if "shielded" in raw:
            n.shielded = bool(raw["shielded"])
        if "twisted" in raw:
            n.twisted = bool(raw["twisted"])
        if raw.get("note"):
            n.notes.append(raw["note"])
        da = raw.get("drop_allocation")
        if da is not None:
            n.drop_alloc_V = qty.parse(da, "voltage") if isinstance(da, str) and da.strip().endswith("V") \
                else qty.parse(da, "dimensionless") * (vmin or 0.0)
        elif n.cls == "power" and vmin:
            n.drop_alloc_V = rules.drop_fraction * vmin
        n.loss_alloc_db = qty.opt(raw, "loss_allocation", "db", None)
        if raw.get("max_length") is not None:
            n.max_length_m = qty.parse(raw["max_length"], "length")
        if n.id in nets:
            raise ModelError(f"net {n.id} defined twice")
        nets[n.id] = n
    for n in nets.values():
        for u in n.ends:
            if u not in units:
                raise ModelError(f"net {n.id}: unknown unit {u!r}")

    ec = _end_connectors(units, nets)
    allocations, conductors, shields = _allocate_and_wire(units, nets, rules, ec)
    trunk = Trunk.from_case(case["routing"]) if case.get("routing") else None
    edge_count = _route_all(conductors, nets, trunk, case.get("routing") or {}, ec)
    h = Harness(case.get("title", ""), units, nets, conductors, allocations, trunk, edge_count, rules,
                b, pdm_lines, prov, shields=shields, end_conn=ec)
    return h


def _end_connectors(units, nets) -> dict[tuple[str, str], Conn]:
    """Connector of each net end: the unit's first connector of the net's class; a coax
    connector takes one net only, so further RF nets go to the next coax connector."""
    taken: set[str] = set()
    out = {}
    for n in nets.values():
        for u in n.ends:
            cands = [c for c in units[u].connectors if n.cls in c.classes]
            if not cands:
                raise ModelError(f"unit {u} has no connector for class {n.cls!r} (net {n.id})")
            pick = cands[0]
            if pick.family.layout == "coax":
                free = [c for c in cands if c.ref not in taken]
                if not free:
                    raise ModelError(f"unit {u}: no free coax connector for net {n.id}")
                pick = free[0]
                taken.add(pick.ref)
            out[(n.id, u)] = pick
    return out


def _contact_limit(fam: cx.Family, rules: Rules) -> float:
    return cx.contact_current_A(fam, rules.contact_standard)[0]


def _allocate_and_wire(units, nets, rules, ec):
    requests: dict[str, list[cx.Request]] = {}
    for n in nets.values():
        if n.power_roles:
            # paralleled contacts when the current exceeds one contact's derated current
            fams = [ec[(n.id, u)].family for u in n.ends]
            lim = min(_contact_limit(f, rules) for f in fams)
            m = max(1, math.ceil(n.current_A / lim - 1e-12))
            if rules.power_contact_redundancy and n.current_A > 0.5 * lim * m:
                m += 1
            n.multiplicity = m
        for k, u in enumerate(n.ends):
            c = ec[(n.id, u)]
            sufs = [""]
            if n.bus:
                sufs = (["out"] if k == 0 else ["in"] if k == len(n.ends) - 1 else ["in", "out"])
            for s in sufs:
                requests.setdefault(c.ref, []).append(cx.Request(
                    n.id, list(n.roles), dict(n.power_roles), n.pair, n.multiplicity,
                    n.current_A, s))
    allocations: dict[str, cx.Allocation] = {}
    for u in units.values():
        for c in u.connectors:
            reqs = requests.get(c.ref, [])
            if c.family.layout == "coax":
                allocations[c.ref] = cx.allocate(reqs, 1, "coax")
            elif c.fixed is not None:
                allocations[c.ref] = cx.fixed_allocation(reqs, c.fixed, c.size, c.family.layout)
            else:
                allocations[c.ref] = cx.allocate_auto(reqs, c.family, rules.spare_fraction, c.size)
                if c.size is None and allocations[c.ref] is not None:
                    c.size = allocations[c.ref].size
            if c.family.layout == "coax":
                c.size = 1
    # pins per (connector, net, rolekey), in pin order
    index: dict[tuple[str, str, str], list[int]] = {}
    for ref, al in allocations.items():
        for p in sorted(al.pins):
            net, rk = al.pins[p]
            index.setdefault((ref, net, rk), []).append(p)
    colours = SIG["colours"]
    conductors: list[Conductor] = []
    shields: list[dict] = []
    k = 0
    for n in nets.values():
        segs = [(n.ends[i], n.ends[i + 1]) for i in range(len(n.ends) - 1)]
        for s, (ua, ub) in enumerate(segs):
            ca, cb = ec[(n.id, ua)], ec[(n.id, ub)]
            for role in n.roles:
                ka = f"{role}_out" if n.bus else role
                kb = f"{role}_in" if n.bus else role
                pa = index.get((ca.ref, n.id, ka), [])
                pb = index.get((cb.ref, n.id, kb), [])
                for j in range(n.multiplicity):
                    k += 1
                    conductors.append(Conductor(
                        f"W{k:03d}", n.id, role, s,
                        (ua, ca.id, pa[j] if j < len(pa) else 0),
                        (ub, cb.id, pb[j] if j < len(pb) else 0),
                        n.current_A / n.multiplicity, n.power_roles.get(role),
                        colours.get(role, colours["default"]), coax=n.cls == "rf"))
            if n.shielded:
                shields.append({"id": f"S_{n.id}_{s}", "net": n.id, "seg": s, "a": ca.ref, "b": cb.ref,
                                "coax": n.cls == "rf"})
    return allocations, conductors, shields


def _route_all(conductors, nets, trunk, spec, ec) -> dict[tuple[str, str], int]:
    loop = qty.opt(spec, "service_loop", "length", 0.0)
    growth = qty.opt(spec, "growth", "dimensionless", 0.0)
    twist = float(PARTS["cables"]["twist_takeup"]["value"])
    counts: dict[tuple[str, str], int] = {}
    for c in conductors:
        pa = ec[(c.net, c.a[0])].position
        pb = ec[(c.net, c.b[0])].position
        tw = twist if (nets[c.net].twisted and not c.coax) else 1.0
        if trunk is None:
            d = float(np.abs(pa - pb).sum())
            raw = d + 2 * loop
            c.route = Route(raw * (1 + growth) * tw, raw, d, 0.0, 0.0, [], [])
        else:
            c.route = route(trunk, pa, pb, loop, growth, tw)
        for e in c.route.edges:
            counts[e] = counts.get(e, 0) + 1
    for c in conductors:
        if c.route.edges:
            c.n_bundle = max(counts[e] for e in c.route.edges)
        else:   # a direct run carries the conductors of its own net segment
            c.n_bundle = sum(1 for x in conductors if x.net == c.net and x.seg == c.seg)
    return counts
