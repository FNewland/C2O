#!/usr/bin/env python3
"""L1 Chapter 2: launching States, liability regime and claim timelines for EOSAT-1.

Liability Convention (UN-LIAB) Art. I(c): a launching State is
  (i)  a State which launches or procures the launching of a space object;
  (ii) a State from whose territory or facility a space object is launched.
The script applies the four tests (L launches, P procures, T territory, F facility)
to each launch scenario, lists the launching States, and gives the regime for each
damage case (Arts II, III, IV, V, VII). It also computes the longest timeline from
damage to a Claims Commission award that the Convention's own time limits allow
(Arts X, XIV, XV, XIX), and records treaty participation as at 1 January 2026
(A/AC.105/C.2/2026/CRP.9/Rev.1) for the figure.

The attribution of a private actor's conduct to its State (who "procures" when a
university buys a rideshare through a broker) is a legal judgement; the script
encodes the reading used in the chapter and flags each contestable attribution.
Writes ch02_launching_states.json.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Each actor: (role, State of nationality, tests it supplies, contestable?)
SCENARIOS = {
    "S1 E-2 baseline: US rideshare from a US site, US broker": [
        ("launch provider", "United States", "L", False),
        ("launch site (US federal range)", "United States", "T F", False),
        ("operator buys the slot through the broker", "Canada", "P", True),
        ("broker (US company)", "United States", "P", True),
    ],
    "S2 Indian launch from Sriharikota, contract with the Indian launch company": [
        ("launch provider", "India", "L", False),
        ("launch site", "India", "T F", False),
        ("operator buys the slot directly", "Canada", "P", True),
    ],
    "S3 Canadian launcher from a Canadian site (Bill C-28 in force)": [
        ("launch provider", "Canada", "L", False),
        ("launch site", "Canada", "T F", False),
        ("operator buys the slot", "Canada", "P", False),
    ],
    "S4 US-built launcher operated by a US company from a Canadian site": [
        ("launch provider", "United States", "L", False),
        ("launch site", "Canada", "T F", False),
        ("operator buys the slot", "Canada", "P", True),
    ],
    "S5 US rideshare from a US site, broker incorporated in a third State X": [
        ("launch provider", "United States", "L", False),
        ("launch site", "United States", "T F", False),
        ("operator buys the slot through the broker", "Canada", "P", True),
        ("broker", "State X", "P", True),
    ],
    "S6 D1 Problem 3.8: Indian launch, contract brokered by a Dutch company": [
        ("launch provider", "India", "L", False),
        ("launch site", "India", "T F", False),
        ("operator buys the slot through the broker", "Canada", "P", True),
        ("broker (Dutch company)", "Netherlands", "P", True),
    ],
}

out_s = {}
for name, actors in SCENARIOS.items():
    states = {}
    for role, st, tests, cont in actors:
        d = states.setdefault(st, {"tests": set(), "contestable_only": True})
        d["tests"].update(tests.split())
        if not cont:
            d["contestable_only"] = False
    out_s[name] = {
        "launching_states": sorted(states),
        "basis": {s: "".join(sorted(v["tests"])) for s, v in sorted(states.items())},
        "rests_only_on_contestable_attribution": sorted(s for s, v in states.items() if v["contestable_only"]),
        "n_launching_states_certain": sum(1 for v in states.values() if not v["contestable_only"]),
        "n_launching_states_max": len(states),
    }

DAMAGE = {
    "D1 fragment of EOSAT-1 damages property in a third State Z (party)": "Art. II absolute; Art. V joint and several among all launching States; claim by Z (Art. VIII) through diplomatic channels (Art. IX)",
    "D2 EOSAT-1 collides with a satellite of State Y in orbit": "Art. III fault-based; Y must prove fault of the launching State or of persons for whom it is responsible",
    "D3 debris from D2 falls on State Z": "Art. IV(1)(a) absolute and joint-and-several for the launching States of both satellites; burden shared by fault (Art. IV(2))",
    "D4 fragment damages a Canadian farm (Canada a launching State)": "Art. VII(a): Convention does not apply to damage to nationals of that launching State; domestic law governs",
}

# Longest Convention timeline from damage to a Claims Commission award (calendar arithmetic)
damage = dt.date(2027, 1, 1)                    # illustrative damage date
def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return d.replace(year=d.year + y, month=mo + 1)
claim_by = add_months(damage, 12)               # Art. X(1): one year after damage (or identification)
commission_request = add_months(claim_by, 12)   # Art. XIV: one year of diplomatic negotiation
chair_by = add_months(commission_request, 6)    # Art. XV(2): 4 months to agree a chair + 2 months for the SG
award_by = add_months(chair_by, 12)             # Art. XIX(3): award within one year of establishment
timeline = {
    "illustrative_damage_date": damage.isoformat(),
    "latest_claim_presentation": claim_by.isoformat(),
    "earliest_commission_request_if_no_settlement": commission_request.isoformat(),
    "commission_established_at_latest": chair_by.isoformat(),
    "award_due_at_latest": award_by.isoformat(),
    "total_months": 12 + 12 + 6 + 12,
    "total_days": (award_by - damage).days,
    "check_years": round((award_by - damage).days / 365.25, 2),
}

# Treaty participation as at 1 January 2026 (A/AC.105/C.2/2026/CRP.9/Rev.1, 17 April 2026)
STATUS_2026 = {
    "OST":  {"adopted": "1966-12-19", "in_force": "1967-10-10", "R": 118, "S": 23},
    "ARRA": {"adopted": "1967-12-19", "in_force": "1968-12-03", "R": 100, "S": 23},
    "LIAB": {"adopted": "1971-11-29", "in_force": "1972-09-01", "R": 100, "S": 18},
    "REG":  {"adopted": "1974-11-12", "in_force": "1976-09-15", "R": 77, "S": 3},
    "MOON": {"adopted": "1979-12-05", "in_force": "1984-07-11", "R": 17, "S": 4},
}
STATUS_2025 = {"OST": 116, "ARRA": 100, "LIAB": 100, "REG": 76, "MOON": 17}   # UN-STATUS-25
change = {k: STATUS_2026[k]["R"] - STATUS_2025[k] for k in STATUS_2025}
COUNTRY_ROWS_2026 = {   # R = party, S = signature only, - = neither (OST, ARRA, LIAB, REG, MOON)
    "Canada": "R R R R -", "United States": "R R R R -", "United Kingdom": "R R R R -",
    "Denmark": "R R R R -", "Norway": "R R R R -", "India": "R R R R S", "Australia": "R R R R R",
    "Chile": "R R R R R",
}
# years from adoption to entry into force
lag = {k: round((dt.date.fromisoformat(v["in_force"]) - dt.date.fromisoformat(v["adopted"])).days / 365.25, 2)
       for k, v in STATUS_2026.items()}

out = {"scenarios": out_s, "damage_cases": DAMAGE, "claims_timeline": timeline,
       "status_2026": STATUS_2026, "status_2025_parties": STATUS_2025, "change_2025_to_2026": change,
       "adoption_to_force_years": lag, "country_rows_2026": COUNTRY_ROWS_2026}
(HERE / "ch02_launching_states.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=1))
