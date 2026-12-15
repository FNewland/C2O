#!/usr/bin/env python3
"""Appendix B -- EOSAT-1 verification control document with status at the acceptance review.

Takes the 30 requirements and 15 verification events of ch02_vcd_eosat1.py (the VCD prototype of
Chapter 2), adds R31 (thermal model correlation, Chapter 2 revision), and assigns each requirement a
status at AR from its events and the findings of Chapters 2-15:
  closed      all events complete before AR (V01-V13) and no open finding;
  open-LS     an event at the launch site (V14) remains: closes before the launch readiness review;
  open-orbit  closes in orbit (V15): the O1 card named closes it;
  finding     a design-review finding or non-compliance governs the status (named).
Checks: every requirement receives exactly one status; the counts add to 31; every open-orbit
requirement names an O1 card.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
with contextlib.redirect_stdout(io.StringIO()):
    import ch02_vcd_eosat1 as vcd     # noqa: E402

OVERRIDE = {
    "R17": ("finding", "Closed by test with zero margin to the CDS 30 min rule, or timer changed (V1-DR-07)"),
    "R18": ("finding", "Non-compliant: beacon at about 31 min; modified configuration or launch-provider waiver (V1-X16, V1-DR-02)"),
    "R25": ("finding", "Closed by the alternative of V1-X08 (battery-out system bake + separate battery bake) with a deviation from LSP-317 for the battery (V1-DR-03)"),
    "R27": ("finding", "Open: UHF beacon has two physical RF inhibits unless the deployment switches count as three (V1-DR-18)"),
    "R04": ("closed", "Closed against the 100 Wh floor; the 6U specification states the same figure as a ceiling and S3 computes 100.8 Wh (V1-DR-20)"),
    "R05": ("closed", "Closed by analysis validated by the solar-array illumination test added to V05 (Chapter 2 revision)"),
    "R22": ("finding", "S1's stowed first-mode goal is 100 Hz, below 150 Hz: the requirement may not be met and the sine test is restored (V1-DR-12); closes on the measured signature"),
    "R23": ("finding", "Closed at the capped test temperatures, with the OBC cold shortfall (V1-DR-04), the two-zone chamber condition (V1-DR-13) and the cycle-count decision (V1-DR-14) recorded"),
    "R11": ("closed", "Set points demonstrated in the hot thermal balance case, not at the hot cycling plateau (V1-DR-15)"),
    "R01": ("open-LS", "Measured mass closed at AR; final weighing at the launch site (V14); CDS 6U 12.00 kg exceedance carried as a waiver by V2"),
}
ORBIT_CARD = {"R08": "COM-006", "R14": "COM-005", "R15": "LEOP-005", "R19": "LEOP-004"}
STAGE = {"Q": "Qualification/PF", "A": "Acceptance", "P": "Pre-launch", "O": "In-orbit"}


def main():
    reqs = list(vcd.R) + [("R31", "Thermal model correlated to balance test data", "T", "S", "Q", ["V09"], None, None)]
    rows = []
    for r in reqs:
        rid, text, meth, lvl, stg, ev = r[0], r[1], r[2], r[3], r[4], r[5]
        card = ORBIT_CARD.get(rid, "")
        if rid in OVERRIDE:
            status, note = OVERRIDE[rid]
        elif "V15" in ev:
            status, note = "open-orbit", f"Ground events complete; closes in orbit with {card}"
        elif "V14" in ev:
            status, note = "open-LS", "Ground events complete except launch-site check (V14)"
        else:
            status, note = "closed", ""
        if status == "open-orbit":
            assert card, rid
        rows.append({"id": rid, "text": text, "methods": ", ".join(meth), "level": "System" if lvl == "S" else "Equipment",
                     "stage": STAGE[stg], "events": ", ".join(ev), "status": status, "note": note, "card": card})
    counts = {}
    for x in rows:
        counts[x["status"]] = counts.get(x["status"], 0) + 1
    assert sum(counts.values()) == len(rows) == 31
    out = {"n": len(rows), "counts": counts, "rows": rows, "events": vcd.EVENTS + [("V09", "Thermal balance (traced by R31)")]}
    (HERE / "ch92_vcd_status.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("counts:", counts)
    if "--md" in sys.argv:
        lab = {"closed": "Closed", "open-LS": "Open, launch site", "open-orbit": "Open, in orbit", "finding": "Finding"}
        print("| ID | Requirement | Methods | Level | Stage | Events | Status at AR | Note |")
        print("|---|---|---|---|---|---|---|---|")
        for x in rows:
            print(f"| {x['id']} | {x['text']} | {x['methods']} | {x['level']} | {x['stage']} | {x['events']} | {lab[x['status']]} | {x['note']} |")


if __name__ == "__main__":
    main()
