"""Harness test tables handed to T16 ``ait_kit`` (schema ``c2o.harness.ait_tests/1``).

Two levels:

* **Harness acceptance, before mate** (NASA-STD-8739.4A Chapter 18): continuity of every
  conductor and shield, then dielectric withstanding voltage (DWV), then insulation
  resistance (IR), in that order (18.3.2). DWV and IR are applied between each conductor
  and all other conductors, shields and connector bodies tied together, and between each
  shield and the rest.
* **Spacecraft level, after integration** (books/V1 Table 8.3, extension V1-X19): case
  bonds, power-return isolation of each unit, single-point ground open and closed.

Continuity limit: R'(T_lab) L of the conductor plus the contact resistance of a mated pair
at each end (books/V1 Table 8.1: "conductor resistance plus contact allowance").
DWV level: the least of the standard's level and every datasheet DWV in the path. A
datasheet DWV given in another form (ac rms against a dc test) is converted with the peak
factor sqrt(2) and the row is marked [TO CONFIRM].
"""
from __future__ import annotations

import math

from . import data, wire
from ._core import i18n
from .model import Harness

T = data.load("tests.yaml")
PARTS = data.load("parts.yaml")
SCHEMA = "c2o.harness.ait_tests/1"


def _ref(end) -> str:
    return f"{end[0]}.{end[1]}:{end[2]}"


def render_item(x, lang=None) -> str:
    """Text of a table cell given as (i18n key, args); a ``why`` argument is a list of such
    pairs, rendered and joined."""
    if not isinstance(x, (tuple, list)):
        return x
    key, kw = x
    kw = dict(kw)
    if isinstance(kw.get("why"), list):
        kw["why"] = "; ".join(render_item(tuple(w), lang) for w in kw["why"])
    if "conv" in kw:
        kw["conv"] = i18n.t("harness.ait.why.conv", lang) if kw["conv"] else ""
    return i18n.t(f"harness.ait.{key}", lang, **kw)


def dwv_level(h: Harness, families=None) -> tuple[float, str, list[str], bool]:
    """Test voltage for an item, its form, the limiting rating and whether a datasheet DWV
    of the other form was converted. ``families``: the connector families in the item's path
    (default: every connector of the harness)."""
    s = T["nasa_std_8739_4a"]["dwv"]
    mode = h.rules.dwv_mode
    level = float(s["dc_V"] if mode == "dc" else s["ac_rms_V"])
    form = "dc" if mode == "dc" else "ac_rms"
    why = [("why.std", {"v": f"{level:g}", "form": form})]
    converted = False
    if families is None:
        families = {c.family.name: c.family for u in h.units.values() for c in u.connectors}.values()
    ratings = [(("why.conn", {"fam": f.name}), f.dwv_V, f.dwv_form) for f in families]
    w = PARTS["wire"]["dwv_V"]
    ratings.append((("why.wire", {}), float(w["value"]), w.get("form", "ac_rms")))
    for name, v, f in ratings:
        conv = f != form
        if conv:
            v = v * math.sqrt(2) if (f == "ac_rms" and form == "dc") else v / math.sqrt(2)
        if v < level - 1e-9:
            key, kw = name
            level, why = v, [(key, {**kw, "v": f"{v:.0f}", "form": form, "conv": "x" if conv else ""})]
            converted = conv
    return level, form, why, converted


def tables(h: Harness) -> dict:
    n87 = T["nasa_std_8739_4a"]
    x19 = T["v1_x19"]
    rows: list[dict] = []
    k = 0

    def txt(x):
        return render_item(x, "en")

    def add(kind, item, a, b, limit, unit, method, clause, expected=None, flag=""):
        nonlocal k
        k += 1
        row = {"id": f"HT-{k:03d}", "kind": kind, "item": txt(item), "from": a, "to": txt(b),
               "limit": limit, "unit": unit, "method": txt(method), "clause": clause,
               "i18n": {f: [v[0], v[1]] for f, v in (("item", item), ("to", b), ("method", method))
                        if isinstance(v, tuple)}}
        if expected is not None:
            row["expected"] = expected
        if flag:
            row["flag"] = flag
        rows.append(row)

    lab = h.rules.lab_temp_K
    # 1. continuity
    for c in h.conductors:
        ca = h.conn(f"{c.a[0]}.{c.a[1]}").family
        cb = h.conn(f"{c.b[0]}.{c.b[1]}").family
        if c.coax:
            rnom = 0.0
        else:
            rnom = wire.resistance_per_m(c.awg, lab, rounded=h.rules.rounded) * c.length_m
        allow = h.rules.contact_allowance_ohm
        lim = rnom + (2 * allow if allow is not None else ca.contact_r_ohm + cb.contact_r_ohm)
        add("continuity", f"{c.id} {c.net}.{c.role}", _ref(c.a), _ref(c.b), round(lim, 6), "ohm max",
            ("m.continuity", {}),
            f"{n87['continuity']['clause']}; books/V1 Table 8.1",
            expected=round(rnom, 6))
    for s in h.shields:
        add("continuity", ("i.shield", {"id": s["id"]}), f"{s['a']}:shell", f"{s['b']}:shell", None,
            "continuity", ("m.shield", {}), "books/V1 Table 8.1 (shield continuity)")
    # 2. DWV, 3. IR: the level of each item is set by the connectors in its own path
    d = n87["dwv"]
    items = [(f"{c.id} {c.net}.{c.role}", _ref(c.a), [f"{c.a[0]}.{c.a[1]}", f"{c.b[0]}.{c.b[1]}"])
             for c in h.conductors]
    items += [(("i.shield", {"id": s["id"]}), f"{s['a']}:shell", [s["a"], s["b"]]) for s in h.shields]
    levels: dict[str, int] = {}
    for name, a, refs in items:
        v, form, why, conv = dwv_level(h, [h.conn(r).family for r in refs])
        levels[f"{v:.0f} V {form}"] = levels.get(f"{v:.0f} V {form}", 0) + 1
        add("dwv", name, a, ("t.rest", {}), d["leakage_max_A"], "A max",
            ("m.dwv", {"v": f"{v:.0f}", "form": form, "ramp": f"{d['ramp_V_per_s']:g}",
                       "dwell": f"{d['dwell_s']:g}", "why": why}), d["clause"].split(":")[0],
            flag="[TO CONFIRM] DWV form converted" if conv else "")
    ir = n87["ir"]
    for name, a, _ in items:
        add("ir", name, a, ("t.rest", {}), ir["min_ohm"], "ohm min",
            ("m.ir", {"v": f"{ir['test_V']:g}", "t": f"{ir['max_time_s']:g}"}), ir["clause"].split(":")[0])
    # 4. spacecraft level (V1-X19)
    tie = [u for u in h.units.values() if u.ground_tie]
    for u in h.units.values():
        if u.bonded:
            add("bond", ("i.case", {"u": u.id}), f"{u.id}:case", ("t.structure", {}), x19["bond_max_ohm"],
                "ohm max", ("m.bond", {}), "books/V1 V1-X19")
        if u.return_isolated and not u.ground_tie:
            add("isolation", ("i.ret_case", {"u": u.id}), f"{u.id}:return", f"{u.id}:case",
                x19["isolation_min_ohm"], "ohm min",
                ("m.iso", {"v": f"{x19['isolation_test_max_V']:g}"}), "books/V1 V1-X19")
    if tie:
        t0 = tie[0].id
        add("isolation", ("i.spg_open", {}), f"{t0}:return", ("t.structure", {}),
            x19["isolation_min_ohm"], "ohm min", ("m.iso", {"v": f"{x19['isolation_test_max_V']:g}"}),
            "books/V1 V1-X19")
        add("bond", ("i.spg_closed", {}), f"{t0}:return", ("t.structure", {}),
            x19["single_point_closed_max_ohm"], "ohm max", ("m.bond", {}), "books/V1 V1-X19")
    counts = {}
    for r in rows:
        counts[r["kind"]] = counts.get(r["kind"], 0) + 1
    v, form = min((float(k.split()[0]), k.split()[2]) for k in levels) if levels else (0.0, "dc")
    return {"schema": SCHEMA, "harness": h.title, "order": n87["order"]["value"],
            "dwv_V": v, "dwv_form": form, "dwv_levels": levels, "counts": counts, "tests": rows,
            "note": "Harness-level rows (continuity, dwv, ir) are run on the unmated harness; "
                    "bond and isolation rows after integration (books/V1 §8.2), and again after "
                    "vibration and thermal cycling."}
