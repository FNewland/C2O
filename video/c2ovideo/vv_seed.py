"""Setup helper for V-SCDF-27 (verification planning): the study of the verification walk.

``design/tests/e2e/walk_verification.py`` builds a short Northern Fire and Ice study (needs,
mission, system and subsystem requirements) and 24 verification entries. This helper uses the same
requirements and entries (read from that file, so the two never drift), and adds the pointing
requirement the walk writes on camera (SYS-PNT-02), without its verification: the video opens it.
The study is a solo study, like the walk's. Storyboards call it before the capture::

    - python: {call: "video/c2ovideo/vv_seed.py:study", app: spacecdf, save: study}

Kept out of ``helpers.py`` so that adding it does not change the fingerprint of every other video.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WALK = REPO / "design" / "tests" / "e2e" / "walk_verification.py"

#: the filmed person (the browser's ``scdf.client_id`` and typed name), as in the walk
CLIENT, NAME = "walk-verification", "Bea Testperson"
#: written by the walk on camera; here it is in the study (under MIS-SCI-10), its verification left
#: for the video, with one requirement under it that is already verified, so that its roll-up line shows
POINTING = ("SYS-PNT-02", "system", "performance", "MIS-SCI-10",
            "The spacecraft shall point the payload boresight to within 1.0 deg (3 sigma) during imaging.")
POINTING_CHILD = ("ADC-ATT-02", "subsystem", "performance", "SYS-PNT-02",
                  "The ADCS shall know the boresight direction to within 0.1 deg (3 sigma).")
POINTING_CHILD_ENTRY = ("T", "unit", "acceptance", "PFM", "Star tracker and attitude filter test on the bench",
                        "<= 0.1 deg 3 sigma", "aocs_engineer", None)


def walk():
    """The walk module (its REQS and ENTRIES)."""
    spec = importlib.util.spec_from_file_location("c2ovideo_walk_verification", WALK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def study(client, entries: bool = True) -> str:
    """Create the study, its requirements and (``entries``) the walk's verification entries.
    Returns the study id."""
    w = walk()
    c = type(client)(client.base, {**getattr(client, "headers", {}), "X-C2O-Client": CLIENT, "X-C2O-Name": NAME})

    def ok(r):
        r.raise_for_status()
        return r.json()

    sid = ok(c.post("/api/studies/", json={"requirements": {"name": "Northern Fire and Ice"}}))["id"]
    ids: dict[str, str] = {}
    for code, level, parent, rtype, text, extra in w.REQS:
        body = {"study_id": sid, "code": code, "level": level, "text": text, "status": "draft", **extra}
        if rtype:
            body["req_type"] = rtype
        if parent:
            body["parent_id"] = ids[parent]
        ids[code] = ok(c.post("/api/requirements/", json=body))["id"]
    for code, level, rtype, parent, text in (POINTING, POINTING_CHILD):
        ids[code] = ok(c.post("/api/requirements/", json={"study_id": sid, "code": code, "level": level, "text": text,
                                                           "status": "draft", "req_type": rtype,
                                                           "parent_id": ids[parent]}))["id"]
    # week 2, where the first verification task opens (a solo study: anyone sets the week)
    ok(c.put(f"/api/guide/{sid}/stage", json={"week": 2, "unlocked": []}))
    if entries:
        for code, m, lv, stg, model, what, crit, role, kind in list(w.ENTRIES) + [(POINTING_CHILD[0],) + POINTING_CHILD_ENTRY]:
            ok(c.post(f"/api/requirements/{ids[code]}/verification", json={
                "method": m, "level": lv, "stage": stg, "item_model": model or None, "activity": what,
                "acceptance_criterion": crit, "role": role, "test_kind": kind, "facility": ""}))
    return sid
