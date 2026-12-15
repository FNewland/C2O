"""Harness analysis on a built model: gauge selection, voltage drop and loss, current and
voltage derating, trip coordination, contact checks, ECSS-E-ST-50-14 cable checks, bus
lengths, RF feed loss, grounding and shielding rules, mass roll-up.

Gauge selection (per net segment, all its conductors get one gauge): the thinnest gauge in
``rules.awg_candidates`` that is no thinner than ``rules.max_awg[class]`` and for which
  * every conductor's current <= its derated current in its densest bundle segment, and
  * the round-trip drop of the net at the hot-case temperature <= the net's allocation, and
  * with ``rules.size_to_trip``, the trip level <= the derated current.
The criterion that set the gauge is reported ("governs").
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import connectors as cx
from . import data, wire
from ._core import i18n
from .model import Harness, Net

PARTS = data.load("parts.yaml")
SIG = data.load("signals.yaml")
DER = data.load("derating.yaml")


@dataclass
class Check:
    """A check whose name and detail are rendered in the reader's language.

    ``key`` names ``harness.chk.<key>`` (the name) and ``harness.chk.<dkey or key>.d`` (the
    detail) in the i18n catalogues; ``kw`` fills their placeholders. A ``problems`` entry
    (a list of (key, args)) is rendered from ``harness.pb.<key>`` and joined."""
    key: str
    passed: bool
    kw: dict = field(default_factory=dict)
    fail: bool = True            # False: reported, does not set the exit status
    dkey: str | None = None

    def _kw(self, lang):
        kw = dict(self.kw)
        if "governs" in kw:
            kw["governs"] = i18n.t(f"harness.gov.{kw['governs']}", lang)
        if "problems" in kw:
            kw["problems"] = "; ".join(i18n.t(f"harness.pb.{k}", lang, **a) for k, a in kw["problems"])
        return kw

    def name(self, lang=None) -> str:
        return i18n.t(f"harness.chk.{self.key}", lang, **self._kw(lang))

    def detail(self, lang=None) -> str:
        return i18n.t(f"harness.chk.{self.dkey or self.key}.d", lang, **self._kw(lang))


def finding(fid: str, key: str, **kw) -> dict:
    return {"id": fid, "key": key, "kw": kw}


def finding_text(f: dict, lang=None) -> str:
    kw = dict(f["kw"])
    if "rule" in kw:
        kw["rule"] = i18n.t(f"harness.term.{kw['rule']}", lang)
    return i18n.t(f"harness.f.{f['key']}", lang, **kw)


@dataclass
class NetResult:
    net: str
    awg: int | None
    governs: str
    length_m: float              # one way (longest conductor of the net, per segment summed)
    drop_V: float | None
    drop_alloc_V: float | None
    loss_W: float
    derated_A: float | None
    worst_wire_A: float
    n_bundle: int
    trip_A: float | None
    trip_over_derated: bool | None
    loss_db: float | None = None
    capacitance_F: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


@dataclass
class Analysis:
    nets: dict[str, NetResult]
    checks: list[Check]
    findings: list[dict]
    mass: dict
    totals: dict


def _derate(awg: int, n: int, h: Harness, frac: float) -> wire.Derated:
    r = h.rules
    return wire.derated_current(awg, n, r.standard, r.wire_rating_c, r.env_temp_K, frac)


def _fraction_loaded(h: Harness) -> dict[tuple[str, str], float]:
    loaded: dict[tuple[str, str], int] = {}
    for c in h.conductors:
        if c.current_A >= h.rules.loaded_threshold_A:
            for e in c.route.edges:
                loaded[e] = loaded.get(e, 0) + 1
    return {e: loaded.get(e, 0) / n for e, n in h.edge_count.items()}


def _net_drop(h: Harness, n: Net, awg: int) -> float:
    """Round-trip drop of a supply/return net: sum over supply and return conductors of
    I_wire R' L (paralleled conductors share the current)."""
    rp = wire.resistance_per_m(awg, h.rules.harness_temp_K, rounded=h.rules.rounded)
    by_role: dict[str, list] = {}
    for c in h.conductors:
        if c.net == n.id:
            by_role.setdefault(c.role, []).append(c)
    drop = 0.0
    for role, cs in by_role.items():
        # paralleled conductors: equal current, the longest sets the drop
        drop += max(x.current_A * rp * x.length_m for x in cs)
    return drop


def select_gauges(h: Harness) -> dict[str, NetResult]:
    r = h.rules
    frac = _fraction_loaded(h)
    out: dict[str, NetResult] = {}
    for n in h.nets.values():
        cs = [c for c in h.conductors if c.net == n.id]
        if n.cls == "rf":
            length = max(c.length_m for c in cs)
            alpha = float(PARTS["cables"]["coax_loss_db_per_m"]["value"])
            il = sum(h.end_conn[(n.id, u)].family.insertion_loss_db or 0.0 for u in n.ends)
            out[n.id] = NetResult(n.id, None, "coax", length, None, None, 0.0, None, 0.0, 1, None,
                                  None, loss_db=alpha * length + il)
            continue
        thinnest = r.max_awg.get(n.cls, r.max_awg.get("signal", 26))
        cands = [a for a in r.awg_candidates if a <= thinnest]       # thick enough
        cands.sort(reverse=True)                                       # thinnest first
        chosen, governs = None, ""
        prev_cur = True
        for awg in cands:
            ok_cur = True
            for c in cs:
                fr = max((frac.get(e, 1.0) for e in c.route.edges), default=1.0)
                try:
                    d = _derate(awg, c.n_bundle, h, fr)
                except KeyError:
                    ok_cur = False
                    break
                if c.current_A > d.current_A + 1e-12:
                    ok_cur = False
                if r.size_to_trip and n.trip_A and n.trip_A / n.multiplicity > d.current_A + 1e-12:
                    ok_cur = False
            ok_drop = True
            if n.power_roles and n.drop_alloc_V is not None:
                ok_drop = _net_drop(h, n, awg) <= n.drop_alloc_V + 1e-12
            if ok_cur and ok_drop:
                chosen = awg
                if awg == cands[0]:
                    governs = "max_awg"
                else:
                    governs = "current" if not prev_cur else "drop"
                break
            prev_cur = ok_cur
        if not cands:
            chosen, governs = thinnest, "NONE"
        elif chosen is None:
            chosen, governs = cands[-1], "NONE"
        for c in cs:
            c.awg = chosen
        rp = wire.resistance_per_m(chosen, r.harness_temp_K, rounded=r.rounded)
        worst = max(cs, key=lambda c: (c.current_A, c.n_bundle))
        fr = max((frac.get(e, 1.0) for e in worst.route.edges), default=1.0)
        try:
            der = _derate(chosen, max(c.n_bundle for c in cs), h, fr).current_A
        except KeyError:
            der = None
        drop = _net_drop(h, n, chosen) if n.power_roles else None
        loss = sum(c.current_A ** 2 * rp * c.length_m for c in cs)
        segs = sorted({c.seg for c in cs})
        length = sum(max(c.length_m for c in cs if c.seg == s) for s in segs)
        tod = None
        if n.trip_A is not None and der is not None:
            tod = n.trip_A / n.multiplicity > der + 1e-12
        out[n.id] = NetResult(n.id, chosen, governs, length, drop, n.drop_alloc_V, loss, der,
                              max(c.current_A for c in cs), max(c.n_bundle for c in cs), n.trip_A, tod)
    return out


def _cap_checks(h: Harness, res: dict[str, NetResult], checks: list[Check]):
    """ECSS-E-ST-50-14C capacitance limits: core-to-shield for a shielded line where the
    interface gives one, otherwise core-to-core. Per-metre values are engineering estimates."""
    cc = float(PARTS["cables"]["capacitance_core_core_F_per_m"]["value"])
    cs = float(PARTS["cables"]["capacitance_core_shield_F_per_m"]["value"])
    for n in h.nets.values():
        t = n.sigtype
        if n.shielded and "cap_core_shield_max_F" in t:
            key, cprime, label = "cap_core_shield_max_F", cs, "core-shield"
        elif "cap_core_core_max_F" in t:
            key, cprime, label = "cap_core_core_max_F", cc, "core-core"
        elif "cap_bus_max_F" in t:
            # a multi-drop bus (I2C): the wiring of every segment loads the bus; unit input
            # capacitance is not known here and is not counted
            L = res[n.id].length_m
            c = cc * L
            res[n.id].capacitance_F["bus wiring"] = c
            checks.append(Check("cap_bus", c <= float(t[key := "cap_bus_max_F"]),
                                {"net": n.id, "c": f"{c*1e12:.0f}", "lim": f"{float(t[key])*1e12:.0f}",
                                 "len": f"{L:.2f}", "cp": f"{cc*1e12:.0f}"}, dkey="cap"))
            continue
        else:
            continue
        L = res[n.id].length_m
        c = cprime * L
        res[n.id].capacitance_F[label] = c
        checks.append(Check("cap_cs" if label == "core-shield" else "cap_cc", c <= float(t[key]),
                            {"net": n.id, "c": f"{c*1e12:.0f}", "lim": f"{float(t[key])*1e12:.0f}",
                             "len": f"{L:.2f}", "cp": f"{cprime*1e12:.0f}"}, dkey="cap"))


def analyse(h: Harness, fail_trip: bool = True) -> Analysis:
    r = h.rules
    res = select_gauges(h)
    checks: list[Check] = []
    findings: list[dict] = []

    # ---- gauge, current, drop, trip
    for n in h.nets.values():
        x = res[n.id]
        if n.cls == "rf":
            if n.loss_alloc_db is not None:
                ok = x.loss_db <= n.loss_alloc_db + 1e-9
                kw = {"net": n.id, "loss": f"{x.loss_db:.2f}", "alloc": f"{n.loss_alloc_db:.2f}",
                      "len": f"{x.length_m:.3f}"}
                checks.append(Check("rf_loss", ok, kw))
                if not ok:
                    findings.append(finding(f"RF-{n.id}", "rf", **kw))
            continue
        checks.append(Check("gauge", x.governs != "NONE",
                            {"net": n.id, "awg": x.awg, "governs": x.governs,
                             "i": f"{x.worst_wire_A:.3f}",
                             "der": "-" if x.derated_A is None else f"{x.derated_A:.3f}", "n": x.n_bundle}))
        if x.drop_V is not None and x.drop_alloc_V is not None:
            checks.append(Check("drop", x.drop_V <= x.drop_alloc_V + 1e-12,
                                {"net": n.id, "drop": f"{x.drop_V*1e3:.1f}", "alloc": f"{x.drop_alloc_V*1e3:.0f}"}))
        if x.trip_over_derated is not None:
            checks.append(Check("trip", not x.trip_over_derated,
                                {"net": n.id, "trip": f"{x.trip_A:g}", "der": f"{x.derated_A:.2f}",
                                 "std": r.standard, "rating": f"{r.wire_rating_c:.0f}", "n": x.n_bundle},
                                fail=fail_trip))
            if x.trip_over_derated:
                findings.append(finding(f"TRIP-{n.id}", "trip", net=n.id, trip=f"{x.trip_A:g}",
                                        der=f"{x.derated_A:.2f}", awg=x.awg, n=x.n_bundle))
        if n.v_max:
            vr = float(PARTS["wire"]["voltage_rating_V"]["value"])
            dwv = float(PARTS["wire"]["dwv_V"]["value"])
            ok, _ = wire.wire_voltage_ok(n.v_max, vr, r.standard, dwv)
            if r.standard == "ecss":
                kw = {"net": n.id, "std": r.standard, "v": f"{n.v_max:.1f}", "lim": f"{0.5 * vr:.0f}",
                      "rating": f"{vr:.0f}"}
            else:
                kw = {"net": n.id, "std": r.standard, "got": f"{dwv:.0f}", "need": f"{2 * n.v_max:.1f}",
                      "v": f"{n.v_max:.1f}"}
            checks.append(Check("wire_v", ok, kw, dkey=f"wire_v_{r.standard}"))
        if n.max_length_m:
            checks.append(Check("length", x.length_m <= n.max_length_m,
                                {"net": n.id, "len": f"{x.length_m:.2f}", "lim": f"{n.max_length_m:g}"}))

    # ---- contacts
    for ref, al in h.allocations.items():
        conn = h.conn(ref)
        checks.append(Check("pins", al.ok, {"ref": ref, "fam": conn.family.name, "size": al.size,
                                            "used": len(al.pins), "spare": al.spare, "ko": len(al.keepout),
                                            "problems": list(al.problems)},
                            dkey="pins" if al.ok else "pins_bad"))
        if conn.family.layout == "coax":
            continue
        kinds = {}
        for c in h.conductors:
            for end in (c.a, c.b):
                if f"{end[0]}.{end[1]}" == ref and c.power_kind:
                    kinds[end[2]] = c.power_kind
        pairs = []
        for n in h.nets.values():
            if n.pair:
                by: dict[str, list[int]] = {}
                for p_, (nn, rk) in sorted(al.pins.items()):
                    if nn == n.id:
                        by.setdefault(rk.split("_")[-1] if n.bus else "", []).append(p_)
                pairs += [tuple(g) for g in by.values() if len(g) == 2]
        v = cx.rule_violations(al, kinds, pairs)
        checks.append(Check("sep", not v, {"ref": ref, "problems": v}, dkey="sep" if not v else "sep_bad"))
        lim_v, _ = cx.contact_voltage_limit_V(conn.family, r.contact_standard)
        vmax = max((h.nets[nn].v_max or 0.0) for nn, _ in al.pins.values()) if al.pins else 0.0
        if vmax > 0:
            checks.append(Check("contact_v", vmax <= lim_v, {"ref": ref, "v": f"{vmax:.1f}", "lim": f"{lim_v:.0f}",
                                                              "dwv": f"{conn.family.dwv_V:g}"}))
        worst = 0.0
        wd_min = None
        for c in h.conductors:
            if ref in (f"{c.a[0]}.{c.a[1]}", f"{c.b[0]}.{c.b[1]}"):
                worst = max(worst, c.current_A)
                if res[c.net].derated_A is not None:
                    wd_min = res[c.net].derated_A if wd_min is None else min(wd_min, res[c.net].derated_A)
        lim_i, _ = cx.contact_current_A(conn.family, r.contact_standard,
                                        wd_min if r.contact_standard == "msfc" else None)
        checks.append(Check("contact_i", worst <= lim_i + 1e-12,
                            {"ref": ref, "i": f"{worst:.3f}", "lim": f"{lim_i:.2f}",
                             "rating": f"{conn.family.contact_rating_A:g}"}, dkey=f"contact_i_{r.contact_standard}"))
        if conn.family.max_wire_awg:
            thick = min((c.awg for c in h.conductors if c.awg and ref in
                         (f"{c.a[0]}.{c.a[1]}", f"{c.b[0]}.{c.b[1]}")), default=None)
            if thick is not None:
                checks.append(Check("contact_awg", thick >= conn.family.max_wire_awg,
                                    {"ref": ref, "awg": thick, "max": conn.family.max_wire_awg}, fail=False))

    _cap_checks(h, res, checks)

    # ---- grounding and shielding
    ties = [u.id for u in h.units.values() if u.ground_tie]
    checks.append(Check("spg", len(ties) == 1, {"units": ", ".join(ties) or "-"}))
    not_iso = [u.id for u in h.units.values() if not u.return_isolated and not u.ground_tie]
    checks.append(Check("iso", not not_iso, {"n": len(h.units) - len(ties), "units": ", ".join(not_iso)},
                        dkey="iso" if not not_iso else "iso_bad"))
    for n in h.nets.values():
        if n.power_roles:
            roles = {c.role for c in h.conductors if c.net == n.id}
            checks.append(Check("ret", roles == set(n.roles), {"net": n.id}))
    for s in h.shields:
        n = h.nets[s["net"]]
        want = "both_ends" if n.sigtype.get("shield_both_ends") else None
        if s["coax"]:
            continue
        if want and r.shield_termination != want:
            basis = n.sigtype.get("shield_basis")
            if any(f["id"] == f"SHIELD-{n.id}" for f in findings):
                continue                       # one finding per net, however many segments
            findings.append(finding(f"SHIELD-{n.id}", "shield_emc" if basis else "shield", net=n.id,
                                    type=n.type, rule=r.shield_termination,
                                    source=basis or n.sigtype["source"]))
    for n in h.nets.values():
        if n.bus:
            res[n.id].notes.append(i18n.t("harness.note.bus", None, n=len(n.ends),
                                          len=f"{res[n.id].length_m:.2f}"))

    mass = mass_rollup(h, res)
    worst_drop = max((x.drop_V / x.drop_alloc_V for x in res.values() if x.drop_V is not None
                      and x.drop_alloc_V), default=0.0)
    totals = {"units": len(h.units), "nets": len(h.nets), "conductors": len(h.conductors),
              "shields": len(h.shields), "connectors": len(h.allocations),
              "contacts_used": sum(len(a.pins) for a in h.allocations.values()),
              "contacts_total": sum(a.size for a in h.allocations.values()),
              "wire_length_m": sum(c.length_m for c in h.conductors),
              "worst_drop_fraction_of_allocation": worst_drop,
              "max_bundle": max(h.edge_count.values(), default=0)}
    return Analysis(res, checks, findings, mass, totals)


# ------------------------------------------------------------------ mass
def wire_mass_per_m(awg: int, rounded: bool = True) -> tuple[float, float]:
    """(conductor, insulation) kg/m of hook-up wire of gauge ``awg``."""
    w = PARTS["wire"]
    cond = wire.conductor_mass_per_m(awg, float(w["stranding_factor"]["value"]), rounded)
    tab = DER["ecss_q_st_30_11c_rev2"]["annex_c"]["copper"]
    if awg in tab:
        od = tab[awg][1] * 1e-3
    else:   # outside Table C-1: conductor diameter + 2 x 0.15 mm wall (estimate)
        od = wire.awg_diameter_m(awg) + 0.3e-3
    ins = wire.insulation_mass_per_m(awg, od, float(w["insulation_density_kg_m3"]["value"]))
    return cond, ins


def mass_rollup(h: Harness, res: dict[str, NetResult]) -> dict:
    cab = PARTS["cables"]
    cond = ins = coax = shield = 0.0
    for c in h.conductors:
        if c.coax:
            coax += float(cab["coax_mass_kg_per_m"]["value"]) * c.length_m
            continue
        a, b = wire_mass_per_m(c.awg, h.rules.rounded)
        cond += a * c.length_m
        ins += b * c.length_m
    for s in h.shields:
        if s["coax"]:
            continue
        L = max(c.length_m for c in h.conductors if c.net == s["net"] and c.seg == s["seg"])
        shield += float(cab["shield_mass_kg_per_m"]["value"]) * L
    conn = 0.0
    for ref, al in h.allocations.items():
        if al.pins:
            conn += h.conn(ref).family.mass(al.size)
    sub = cond + ins + coax + shield + conn
    ties = float(cab["ties_and_sleeving_fraction"]["value"]) * sub
    return {"conductor_kg": cond, "insulation_kg": ins, "coax_kg": coax, "shield_kg": shield,
            "connectors_kg": conn, "ties_sleeving_kg": ties, "total_kg": sub + ties,
            "kind": "estimated",
            "basis": "conductor mass from the AWG law and copper density (NIST HB100); insulation, "
                     "shields, coax, connectors and ties are engineering estimates (data/parts.yaml)"}
