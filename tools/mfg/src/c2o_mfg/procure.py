"""Procurement plan: lead times against the AIT and programme schedules.

For every BOM item with a lead time (bought, modified, reused, material, or a
made item whose manufacturing time is entered as a lead time):

* need date: the first day of the AIT activity that receives or installs it
  (default the incoming-inspection activity of V1 Table 4.3), or a programme
  milestone (D2 X-07, V2 X7);
* lead time at the chosen confidence (P80 by default) from its distribution
  (beta-PERT for three-point estimates);
* order-by date = need date - transit allowance - lead time;
* float = order-by date - status date for an item not yet ordered, or
  need date - transit - expected arrival for an ordered item (promised date, or
  order date + lead time);
* long-lead flag when the order-by date falls before a stated milestone
  (normally CDR), so the item has to be released at PDR.

The forward check (order-by + lead + transit = need) is asserted in the tests.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

from .io import SchemaError, check_keys
from .quantities import as_date, days
from .schedule import Calendar, Plan, lay_back, parse_activities


@dataclass
class ProcRow:
    pn: str
    name: str
    kind: str
    supplier: str
    qty: float
    lead_p50_d: float
    lead_conf_d: float
    lead_mean_d: float
    need: str
    need_date: date
    order_by: date
    status: str
    ordered: date | None
    expected: date | None
    float_d: float
    long_lead: bool

    @property
    def late(self) -> bool:
        return self.float_d < 0

    def to_dict(self) -> dict:
        return {"pn": self.pn, "name": self.name, "kind": self.kind, "supplier": self.supplier, "qty": self.qty,
                "lead_p50_d": round(self.lead_p50_d, 2), "lead_conf_d": round(self.lead_conf_d, 2),
                "lead_mean_d": round(self.lead_mean_d, 2), "need": self.need, "need_date": self.need_date.isoformat(),
                "order_by": self.order_by.isoformat(), "status": self.status,
                "ordered": self.ordered.isoformat() if self.ordered else None,
                "expected": self.expected.isoformat() if self.expected else None,
                "float_d": round(self.float_d, 2), "late": self.late, "long_lead": self.long_lead}


@dataclass
class ProcPlan:
    rows: list[ProcRow]
    plan: Plan | None
    milestones: dict[str, date]
    status_date: date
    confidence: int
    transit_d: float
    long_lead_before: str

    @property
    def late(self) -> list[ProcRow]:
        return [r for r in self.rows if r.late]

    @property
    def long_lead(self) -> list[ProcRow]:
        return [r for r in self.rows if r.long_lead]


def need_dates(spec: str, plan: Plan | None, milestones: dict[str, date]) -> date:
    if plan is not None and spec in plan.cpm.es:
        return plan.start_of(spec)
    if spec in milestones:
        return milestones[spec]
    raise SchemaError(f"need {spec!r} is neither an AIT activity nor a milestone")


def build_plan(bom, milestones: dict[str, date], status_date: date, ait: dict | None, cal: Calendar,
               confidence: int = 80, transit: str = "0 d", default_need: str = "A01",
               needs: dict | None = None, orders: list[dict] | None = None,
               long_lead_before: str = "CDR", kinds=("buy", "modify", "reuse", "material", "make")) -> ProcPlan:
    plan = None
    if ait:
        check_keys(ait, {"activities", "anchor", "margin_pct", "margin_wd", "source"}, "ait", ("activities", "anchor"))
        acts = parse_activities(ait["activities"], "ait.activities")
        anchor = str(ait["anchor"])
        if anchor not in milestones:
            raise SchemaError(f"ait.anchor {anchor!r} is not in milestones")
        plan = lay_back(acts, anchor, milestones[anchor], cal, float(ait.get("margin_pct", 0.0)),
                        ait.get("margin_wd"))
    transit_d = days(transit, "transit")
    needs = {str(k): str(v) for k, v in (needs or {}).items()}
    ords = {}
    for i, o in enumerate(orders or []):
        check_keys(o, {"pn", "po", "ordered", "promised", "received", "note"}, f"orders[{i}]", ("pn",))
        ords[str(o["pn"])] = o
    if long_lead_before and long_lead_before not in milestones:
        raise SchemaError(f"long_lead_before {long_lead_before!r} is not in milestones")
    qty: dict[str, float] = {}
    for r in bom.explode():
        qty[r["pn"]] = qty.get(r["pn"], 0.0) + r["qty_ext"]
    rows: list[ProcRow] = []
    p = confidence / 100.0
    for pn, n in qty.items():
        part = bom.parts[pn]
        if part.lead_d is None or part.kind not in kinds:
            continue
        nd_spec = needs.get(pn, default_need)
        nd = need_dates(nd_spec, plan, milestones)
        lc = part.lead_d.ppf(p)
        order_by = nd - timedelta(days=math.ceil(lc + transit_d - 1e-9))
        o = ords.get(pn)
        ordered = expected = None
        if o and o.get("received"):
            status = "received"
            expected = as_date(o["received"], f"orders.{pn}.received")
            ordered = as_date(o["ordered"], f"orders.{pn}.ordered") if o.get("ordered") else None
            fl = (nd - expected).days - transit_d
        elif o and o.get("ordered"):
            status = "ordered"
            ordered = as_date(o["ordered"], f"orders.{pn}.ordered")
            expected = (as_date(o["promised"], f"orders.{pn}.promised") if o.get("promised")
                        else ordered + timedelta(days=math.ceil(lc - 1e-9)))
            fl = (nd - expected).days - transit_d
        else:
            status = "not ordered"
            fl = float((order_by - status_date).days)
        ll = bool(long_lead_before) and order_by < milestones[long_lead_before]
        rows.append(ProcRow(pn, part.name, part.kind, part.supplier, n, part.lead_d.ppf(0.5), lc,
                            part.lead_d.mean(), nd_spec, nd, order_by, status, ordered, expected, fl, ll))
    for pn in ords:
        if pn not in bom.parts:
            raise SchemaError(f"orders: {pn} is not in the BOM")
    rows.sort(key=lambda r: (r.float_d, r.pn))
    return ProcPlan(rows, plan, milestones, status_date, confidence, transit_d, long_lead_before)
