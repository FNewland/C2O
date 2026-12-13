"""The ``examples`` block of the shared fixture: real API answers, made by the server's code."""
from __future__ import annotations

from . import access, model, timetable, tz

#: (label, account, instructor, ISO time, simulator linked)
CASES = [
    ("garnet operator, week 10 (Garnet on console)", "ngozi.okafor@c2o.live", False, "2027-03-22T21:40:00Z", True),
    ("grey member observing, week 10", "aisha.rahman@c2o.live", False, "2027-03-22T21:40:00Z", True),
    ("grey member at Garnet's practice slot", "sofia.rossi@c2o.live", False, "2027-03-10T23:00:00Z", True),
    ("student between sessions", "zoe.nakamura@c2o.live", False, "2027-01-12T15:00:00Z", False),
    ("instructor during the week 7 walkthrough", "instructor.demo@c2o.live", True, "2027-03-01T23:00:00Z", True),
    ("teaching assistant during week 10", "ta.demo@c2o.live", False, "2027-03-22T21:40:00Z", True),
]


def build(doc: dict) -> dict:
    snap = {"classes": {c["id"]: c for c in doc["classes"]}, "timetable": doc["timetable"],
            "time_zone": doc.get("time_zone"), "domain": doc.get("domain")}
    zone = tz.zone(doc.get("time_zone"))
    cls = doc["classes"][0]
    out = {"me": {}, "now": [], "class_as_member": None, "timetable_first_two": None}
    for label, acct, instr, at, link in CASES:
        if acct not in out["me"]:
            out["me"][acct] = access.me(snap, acct, instructor=instr)
        out["now"].append({"case": label, "account": acct, "answer": access.now(
            snap, acct, instructor=instr, at=tz.parse(at), link_up=link)})
    out["class_as_member"] = model.for_member(cls, "zoe-nakamura")
    ps = timetable.placed(doc["timetable"]["slots"], zone)
    out["timetable_first_two"] = [timetable.view(p) for p in ps[:2]]
    return out
