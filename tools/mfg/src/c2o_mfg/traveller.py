"""Manufacturing and inspection travellers.

A traveller (``c2o.mfg.traveller/1``) is the ordered list of work steps for one
serialised item, with its workstation, planned time, inspection class and the
record of who did it, who inspected it and with what result. Inspection classes
follow the series glossaries (D4 App. E, V1 App. E): ``MIP`` (mandatory
inspection point) and ``KIP`` (key inspection point) are hold points at which
quality inspects before work proceeds; ``none`` is an operator step.

Rules checked (D4 Ch. 1 and 13, PA-05 of D4 Ch. 16):

* an inspection point that is passed names an inspector, and the inspector is not
  the operator of that step (no self-inspection);
* no step after an open or failed hold point is recorded as done (hold bypassed);
* a failed step names a nonconformance report (NCR);
* the traveller is complete when every step is passed or done.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .io import SchemaError, check_keys, load
from .quantities import days

SCHEMA = "c2o.mfg.traveller/1"
INSPECTION = ("none", "KIP", "MIP")
RESULTS = ("open", "done", "pass", "fail")
STEP_KEYS = {"n", "op", "station", "time", "inspection", "criteria", "evidence", "record", "note", "source"}
RECORD_KEYS = {"operator", "inspector", "date", "result", "ncr", "measured", "note"}


@dataclass
class Step:
    n: int
    op: str
    station: str
    time_h: float
    inspection: str
    criteria: str
    evidence: str
    operator: str = ""
    inspector: str = ""
    date: str = ""
    result: str = "open"
    ncr: list[str] = field(default_factory=list)
    measured: str = ""

    @property
    def closed(self) -> bool:
        return self.result in ("done", "pass")

    @property
    def hold(self) -> bool:
        return self.inspection in ("MIP", "KIP")


@dataclass
class Traveller:
    id: str
    item: dict
    steps: list[Step]
    workmanship: list[str]
    prepared_by: str = ""
    approved_by: str = ""
    path: Path | None = None

    @property
    def complete(self) -> bool:
        return all(s.closed for s in self.steps)

    @property
    def hours(self) -> float:
        return sum(s.time_h for s in self.steps)

    def counts(self) -> dict:
        return {"steps": len(self.steps), "MIP": sum(s.inspection == "MIP" for s in self.steps),
                "KIP": sum(s.inspection == "KIP" for s in self.steps),
                "closed": sum(s.closed for s in self.steps), "open": sum(s.result == "open" for s in self.steps),
                "failed": sum(s.result == "fail" for s in self.steps)}

    def ncrs(self) -> list[str]:
        return sorted({n for s in self.steps for n in s.ncr})

    def violations(self) -> list[str]:
        v = []
        held: Step | None = None
        for s in self.steps:
            if held is not None and s.result in ("done", "pass"):
                v.append(f"step {s.n} recorded {s.result} while hold point {held.n} ({held.inspection}) is {held.result}")
            if s.hold and s.result == "pass":
                if not s.inspector:
                    v.append(f"step {s.n} ({s.inspection}) passed without an inspector")
                elif s.operator and s.inspector.strip().lower() == s.operator.strip().lower():
                    v.append(f"step {s.n} ({s.inspection}): inspector {s.inspector} is also the operator")
            if s.hold and s.result == "done":
                v.append(f"step {s.n} is a {s.inspection}: record pass or fail, not done")
            if s.result == "fail" and not s.ncr:
                v.append(f"step {s.n} failed without an NCR reference")
            if s.closed and not s.operator and s.result == "done":
                v.append(f"step {s.n} done without an operator")
            if held is None and s.hold and s.result in ("open", "fail"):
                held = s
        return v

    def to_dict(self) -> dict:
        return {"id": self.id, "item": self.item, "complete": self.complete, "hours": self.hours,
                "counts": self.counts(), "ncrs": self.ncrs(), "violations": self.violations(),
                "steps": [{"n": s.n, "op": s.op, "station": s.station, "time_h": s.time_h,
                           "inspection": s.inspection, "criteria": s.criteria, "evidence": s.evidence,
                           "operator": s.operator, "inspector": s.inspector, "date": s.date,
                           "result": s.result, "ncr": s.ncr, "measured": s.measured} for s in self.steps]}


def load_traveller(path: str | Path) -> Traveller:
    path = Path(path)
    doc = load(path, SCHEMA, {"id", "item", "workmanship", "steps", "prepared_by", "approved_by", "source"})
    check_keys(doc.get("item") or {}, {"pn", "rev", "serial", "ci", "model", "name"}, f"{path.name}: item", ("pn",))
    steps = []
    last = 0
    for i, d in enumerate(doc.get("steps") or []):
        w = f"{path.name}: steps[{i}]"
        check_keys(d, STEP_KEYS, w, ("n", "op"))
        n = int(d["n"])
        if n <= last:
            raise SchemaError(f"{w}: step numbers must increase ({n} after {last})")
        last = n
        insp = str(d.get("inspection", "none"))
        if insp not in INSPECTION:
            raise SchemaError(f"{w}: inspection must be one of {INSPECTION}")
        rec = d.get("record") or {}
        check_keys(rec, RECORD_KEYS, f"{w}.record")
        res = str(rec.get("result", "open"))
        if res not in RESULTS:
            raise SchemaError(f"{w}.record: result must be one of {RESULTS}")
        ncr = rec.get("ncr") or []
        steps.append(Step(n, str(d["op"]), str(d.get("station", "") or ""),
                          days(d["time"], f"{w}.time") * 24.0 if d.get("time") else 0.0, insp,
                          str(d.get("criteria", "") or ""), str(d.get("evidence", "") or ""),
                          str(rec.get("operator", "") or ""), str(rec.get("inspector", "") or ""),
                          str(rec.get("date", "") or ""), res, [str(x) for x in (ncr if isinstance(ncr, list) else [ncr])],
                          str(rec.get("measured", "") or "")))
    if not steps:
        raise SchemaError(f"{path}: a traveller has at least one step")
    return Traveller(str(doc.get("id", path.stem)), dict(doc.get("item") or {}), steps,
                     [str(x) for x in doc.get("workmanship") or []], str(doc.get("prepared_by", "") or ""),
                     str(doc.get("approved_by", "") or ""), path)
