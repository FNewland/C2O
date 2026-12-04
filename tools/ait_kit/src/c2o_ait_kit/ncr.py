"""Nonconformance reports with the data fields of ECSS-Q-ST-10-09C Rev.1 Annex A.

An NCR log file (schema ``c2o.ait_kit.ncr_log/1``)::

    project: EOSAT-1
    company: ...
    ncrs:
      - ncr_no: NCR-017
        status: open | closed
        classification: major | minor
        disposition: use_as_is | rework | repair | return_to_supplier | scrap
        retest: ...                # V1 Appendix C.4 adds retest and effect on the VCD
        vcd_effect: ...
        <any of the 38 DRD field keys>

``check`` lists what a record still lacks: every record needs the identification
fields; a closed one also needs a classification, a disposition, the cause, the
verification of the NRB actions and the close-out; a major one needs the
customer NRB dispositions; a request for waiver needs its RFW identifier.
"""
from __future__ import annotations

from . import drd as _drd

EXTRA_KEYS = ("status", "disposition", "retest", "vcd_effect", "rfw_id", "title", "requirements")
REQUIRED_ALWAYS = ("ncr_no", "nc_item", "procedure_no", "nc_observation", "activity", "description", "initiator")
REQUIRED_CLOSED = ("classification", "disposition", "cause", "verification", "close_out")
TODO = "[TO BE COMPLETED]"


def template(ncr_no: str = "NCR-XXX", **known) -> dict:
    """A blank NCR with every DRD field, plus the V1 extras."""
    d = _drd.load("ncr")
    rec = {"ncr_no": ncr_no, "status": "open"}
    for h in d.headings:
        rec.setdefault(h["key"], "")
    for k in EXTRA_KEYS:
        rec.setdefault(k, "")
    rec["status"] = "open"
    rec.update({k: v for k, v in known.items() if v not in (None, "")})
    return rec


def check(rec: dict) -> list[str]:
    """Problems with one NCR record (empty: complete for its status)."""
    d = _drd.load("ncr")
    keys = set(d.keys()) | set(EXTRA_KEYS)
    out = [f"unknown field {k!r}" for k in rec if k not in keys]
    status = rec.get("status", "open")
    if status not in ("open", "closed"):
        out.append(f"status must be open or closed, not {status!r}")
    for k in REQUIRED_ALWAYS:
        if not str(rec.get(k) or "").strip():
            out.append(f"{k} is empty")
    cls = str(rec.get("classification") or "").lower()
    if cls and cls not in d.extra["classifications"]:
        out.append(f"classification must be minor or major, not {cls!r}")
    disp = str(rec.get("disposition") or "").lower()
    if disp and disp not in d.extra["dispositions"]:
        out.append(f"disposition must be one of {d.extra['dispositions']}, not {disp!r}")
    if status == "closed":
        for k in REQUIRED_CLOSED:
            if not str(rec.get(k) or "").strip():
                out.append(f"closed NCR: {k} is empty")
        if cls == "major" and not str(rec.get("customer_nrb_dispositions") or "").strip():
            out.append("closed major NCR: customer_nrb_dispositions is empty")
    if str(rec.get("request_for_waiver") or "").lower() in ("yes", "true") and not rec.get("rfw_id"):
        out.append("request_for_waiver is yes but rfw_id is empty")
    return out


def check_log(doc: dict) -> dict:
    if doc.get("schema") != "c2o.ait_kit.ncr_log/1":
        raise ValueError("NCR log schema must be c2o.ait_kit.ncr_log/1")
    unknown = set(doc) - {"schema", "project", "company", "ncrs", "title", "note"}
    if unknown:
        raise ValueError(f"NCR log: unknown keys {sorted(unknown)}")
    seen = set()
    for r in doc.get("ncrs", []):
        if r.get("ncr_no") in seen:
            raise ValueError(f"NCR log: {r.get('ncr_no')} appears twice")
        seen.add(r.get("ncr_no"))
    return doc


def summary(doc: dict) -> dict:
    recs = doc.get("ncrs", [])
    by = lambda k, v: sum(str(r.get(k, "")).lower() == v for r in recs)  # noqa: E731
    return {"ncrs": len(recs), "open": by("status", "open"), "closed": by("status", "closed"),
            "major": by("classification", "major"), "minor": by("classification", "minor"),
            "unclassified": sum(not r.get("classification") for r in recs),
            "incomplete": sum(bool(check(r)) for r in recs)}
