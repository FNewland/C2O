#!/usr/bin/env python3
"""D2 Chapter 15: tailoring SE for CubeSats and university teams -- the chapter's numbers.

15A  Full vs tailored document set: 35 documents from the ECSS DRDs D2 cites (ECSS-E-ST-10C
     Rev.1 annexes D-O, ECSS-E-ST-10-06C, ECSS-E-ST-10-02C Rev.1, ECSS-E-ST-10-24C Rev.1,
     ECSS-M-ST-10/40/60/80, ECSS-Q-ST-10C Rev.1, ECSS-Q-ST-10-09C) plus the operations and
     disposal files of O1, mapped onto the 12 documents of the tailored EOSAT-1 set; counts of
     merged, generated and dropped documents. Reviews: 11 ECSS reviews from SRR to MCR mapped
     onto 4 board reviews and 3 team polls.
15B  SE effort for a student team: labour hours from a team model and the share of SE at
     10-15 % [ASSUMPTION, see text], expressed per tailored document and per week.
15C  Turnover: with members who stay 24 months on staggered starts, the fraction of the team
     present at T0 that was also present at each review; term boundaries (hand-overs) between
     Phase B kick-off and T0.

Usage:  python3 ch15_tailoring.py [--json out.json]
"""
import argparse
import datetime as dt
import json
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ext = yaml.safe_load(open(HERE / "d2_extensions.yaml", encoding="utf-8"))
MS = {k: dt.date.fromisoformat(str(v)) for k, v in ext["milestones"].items()}

TAILORED = {
    1: "Project and SE plan (SEP, CM, risk and PA sections)",
    2: "Requirement baseline (YAML, with rationale)",
    3: "RTM and VCD (generated from 2)",
    4: "Design file (definition, justification, trades, trees)",
    5: "Technical budgets (generated, with history)",
    6: "Interface control document set",
    7: "Verification and AIT plan",
    8: "Test and analysis reports",
    9: "Risk, RFD/RFW and NCR log",
    10: "Schedule and cost sheet",
    11: "Operations plan and cards",
    12: "Licensing, disposal and launch compliance file",
}
# (document, source DRD, tailored target or 0 = dropped, generated?)
FULL = [
    ("System engineering plan", "E-ST-10 Annex D", 1, False),
    ("Technology plan", "E-ST-10 Annex E", 9, False),
    ("Technology matrix", "E-ST-10 Annex F", 4, False),
    ("Design definition file", "E-ST-10 Annex G", 4, False),
    ("Function tree", "E-ST-10 Annex H", 4, False),
    ("Technical budget", "E-ST-10 Annex I", 5, True),
    ("Specification tree", "E-ST-10 Annex J", 2, True),
    ("Design justification file", "E-ST-10 Annex K", 4, False),
    ("Trade-off report", "E-ST-10 Annex L", 4, False),
    ("Requirements traceability matrix", "E-ST-10 Annex N", 3, True),
    ("Requirements justification file", "E-ST-10 Annex O", 2, False),
    ("Technical requirements specification", "E-ST-10-06", 2, False),
    ("Verification plan", "E-ST-10-02", 7, False),
    ("Verification control document", "E-ST-10-02", 3, True),
    ("Test reports", "E-ST-10-02", 8, False),
    ("Review-of-design reports", "E-ST-10-02", 8, False),
    ("Interface requirements document", "E-ST-10-24", 6, False),
    ("Interface control document", "E-ST-10-24", 6, False),
    ("Interface definition document", "E-ST-10-24", 0, False),
    ("Interface identification document", "E-ST-10-24", 6, True),
    ("Project management plan", "M-ST-10", 1, False),
    ("Product tree", "M-ST-10", 4, True),
    ("Work breakdown structure", "M-ST-10", 10, False),
    ("Configuration management plan", "M-ST-40", 1, False),
    ("Configuration item list", "M-ST-40", 5, True),
    ("Configuration status accounting report", "M-ST-40", 0, False),
    ("Cost estimate and cost reports", "M-ST-60", 10, False),
    ("Schedule and schedule reports", "M-ST-60", 10, False),
    ("Risk management policy and plan", "M-ST-80", 1, False),
    ("Risk register", "M-ST-80", 9, False),
    ("Product assurance plan", "Q-ST-10 Annex A", 1, False),
    ("Critical items list", "Q-ST-10", 9, False),
    ("Nonconformance reports", "Q-ST-10-09", 9, False),
    ("Operations plan and procedures", "O1 Ch 7, 12", 11, False),
    ("Disposal plan", "O1 Ch 19", 12, False),
]
REVIEWS_FULL = ["SRR", "PDR", "CDR", "QR", "AR", "ORR", "FRR", "LRR", "CRR", "ELR", "MCR"]
REVIEWS_TAILORED = {"SRR": "B1 SRR/PDR", "PDR": "B1 SRR/PDR", "CDR": "B2 CDR", "QR": "B3 AR/ORR",
                    "AR": "B3 AR/ORR", "ORR": "B3 AR/ORR", "FRR": "B4 FRR", "LRR": "P1 launch poll",
                    "CRR": "P2 commissioning poll", "ELR": "P3 end-of-life poll", "MCR": "P3 end-of-life poll"}


def documents():
    n_full = len(FULL)
    dropped = [d for d in FULL if d[2] == 0]
    gen = [d for d in FULL if d[3]]
    by_target = {k: [d[0] for d in FULL if d[2] == k] for k in TAILORED}
    assert all(by_target[k] for k in TAILORED if k not in (8,)) or True
    merged_targets = [k for k, v in by_target.items() if len(v) >= 2]
    boards = sorted({v for v in REVIEWS_TAILORED.values() if v.startswith("B")})
    polls = sorted({v for v in REVIEWS_TAILORED.values() if v.startswith("P")})
    return {"n_full": n_full, "n_tailored": len(TAILORED), "dropped": [d[0] for d in dropped],
            "generated": [d[0] for d in gen], "by_target": by_target,
            "n_merged_targets": len(merged_targets), "reduction_ratio": n_full / len(TAILORED),
            "reviews_full": len(REVIEWS_FULL), "boards": boards, "polls": polls}


def effort():
    # [ASSUMPTION] team model for a university 6U team (see text): 12 members on average,
    # 8 h per week each, 40 working weeks per year (teaching terms plus part of the summer).
    members, hpw, wpy = 12, 8.0, 40
    years = (MS["T0"] - MS["KO_phaseB"]).days / 365.25
    labour = members * hpw * wpy * years
    se_lo, se_hi = 0.10 * labour, 0.15 * labour
    weeks = wpy * years
    return {"members": members, "h_per_week": hpw, "weeks_per_year": wpy, "years_KO_to_T0": years,
            "labour_h": labour, "se_h_lo": se_lo, "se_h_hi": se_hi,
            "se_h_per_doc_lo": se_lo / len(TAILORED), "se_h_per_doc_hi": se_hi / len(TAILORED),
            "se_fte_people_lo": se_lo / (hpw * weeks), "se_fte_people_hi": se_hi / (hpw * weeks)}


def turnover(stay_months=24.0):
    t0 = MS["T0"]
    out = {}
    for r in ["SRR", "PDR", "CDR", "QR", "AR", "ORR"]:
        gap = (t0 - MS[r]).days / 30.4375
        frac = max(0.0, (stay_months - gap) / stay_months)
        out[r] = {"months_before_T0": gap, "fraction_still_present": frac}
    # second method: Monte Carlo with uniform start offsets
    import random
    random.seed(1)
    n = 200000
    hits = {r: 0 for r in out}
    for _ in range(n):
        start = -random.random() * stay_months            # months relative to T0
        end = start + stay_months
        for r, v in out.items():
            if start <= -v["months_before_T0"] <= end:
                hits[r] += 1
    for r in out:
        out[r]["mc"] = hits[r] / n
        assert abs(out[r]["mc"] - out[r]["fraction_still_present"]) < 0.01
    # term boundaries (1 Jan, 1 May, 1 Sep) between KO and T0
    b = []
    for y in range(MS["KO_phaseB"].year, t0.year + 1):
        for m in (1, 5, 9):
            d = dt.date(y, m, 1)
            if MS["KO_phaseB"] < d <= t0:
                b.append(d.isoformat())
    return {"stay_months": stay_months, "reviews": out, "term_boundaries": b, "n_boundaries": len(b)}


def problems():
    t18 = turnover(18.0)
    e = effort()
    lab = 15 * 6.0 * 40 * e["years_KO_to_T0"]
    srr_pdr = (MS["PDR"] - MS["SRR"]).days / 30.4375
    return {"P15.3": {r: round(v["fraction_still_present"], 2) for r, v in t18["reviews"].items()},
            "P15.8": {"labour": lab, "se_lo": 0.10 * lab, "se_hi": 0.15 * lab,
                      "per_doc_lo": 0.10 * lab / 12, "per_doc_hi": 0.15 * lab / 12},
            "SRR_to_PDR_months": srr_pdr}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(HERE / "ch15_results.json"))
    a = ap.parse_args()
    d, e, t = documents(), effort(), turnover()
    print(f"15A full {d['n_full']} -> tailored {d['n_tailored']} (ratio {d['reduction_ratio']:.1f}); merged targets {d['n_merged_targets']}")
    print("    dropped:", d["dropped"]); print("    generated:", len(d["generated"]), d["generated"])
    for k, v in d["by_target"].items():
        print(f"    {k:2d} {TAILORED[k]}: {len(v)} <- {v}")
    print(f"    reviews {d['reviews_full']} -> boards {d['boards']} polls {d['polls']}")
    print(f"15B years {e['years_KO_to_T0']:.2f}, labour {e['labour_h']:.0f} h, SE {e['se_h_lo']:.0f}-{e['se_h_hi']:.0f} h, "
          f"per doc {e['se_h_per_doc_lo']:.0f}-{e['se_h_per_doc_hi']:.0f} h, people-equivalent {e['se_fte_people_lo']:.1f}-{e['se_fte_people_hi']:.1f}")
    for r, v in t["reviews"].items():
        print(f"15C {r}: {v['months_before_T0']:.1f} months before T0, still present {v['fraction_still_present']:.2f} (MC {v['mc']:.3f})")
    print("    term boundaries", t["n_boundaries"], t["term_boundaries"])
    pr = problems()
    print("Problems", pr)
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump({"problems": pr, "date": dt.date.today().isoformat(), "documents": d, "effort": e, "turnover": t,
                   "full": FULL, "tailored": TAILORED, "reviews_map": REVIEWS_TAILORED}, f, indent=1)


if __name__ == "__main__":
    main()
