"""Controlled Goods Program (Canada): screening rules for parts and propulsion.

The *Defence Production Act* schedule (s. 35) decides what is a controlled good. This module applies
the reading set out in L1, *Space Law, Licensing and Export Control*, §8.3.4 and §8.7.1, and in
``docs/compliance/CGP_EXPORT_REVIEW.md`` (2026-12-04):

* s. 2: US-origin ITAR defence articles (USML), and goods made with ITAR technical data;
* s. 4: item 5504 without spacecraft, payloads and ground stations (1-9.A.4 read as launch vehicles
  only), but with 5504.2.g radiation-hardened microcircuits and with 1-9.A.5 to 1-9.A.11 kept in full,
  so a liquid rocket propulsion system containing a 1-9.A.6 component (1-9.A.6.f: capillary or
  positive-expulsion propellant storage) is a controlled good whatever its thrust;
* s. 5: Group 6 propellants (6-4.C.2.a/b/g, 6-4.C.4.a.1, a.3-a.6, b.2, b.4) and the tanks specially
  designed for them (6-3.A.8); HAN (6-4.C.3) and N2O4 (6-4.C.4.a.2) are excluded.

Screening only: the determination belongs to the compliance office and, where in doubt, to PSPC.
The KB carries a ``cgp`` field per part (``not_listed``, ``controlled_good`` with schedule section and
ECL item, or ``to_verify``); this module reads it and supplies the rules for parts that lack it.
"""
from __future__ import annotations

import re
from typing import Any

CGP_STATUSES = ("not_listed", "controlled_good", "to_verify")

#: 5504.2.g needs ALL of these; the KB usually publishes only the first.
TID_5504G_KRAD = 500.0
#: USML XV(e)(11)(iv): electric propulsion above 300 mN AND 1 500 s, or above 15 kW input.
EP_THRUST_N = 0.300
EP_ISP_S = 1500.0
EP_POWER_W = 15_000.0
#: USML XV(e)(12): mono- or bipropellant thrusters above 150 lbf.
CHEM_THRUST_N = 667.23

# (keywords, ECL item, label). Matching is on whole words of the lower-cased propellant name.
_GROUP6: list[tuple[tuple[str, ...], str, str]] = [
    (("hydrazine", "n2h4"), "6-4.C.2.a", "hydrazine (concentration above 70 %)"),
    (("mmh", "monomethylhydrazine", "methylhydrazine", "udmh", "hehn"), "6-4.C.2.b", "hydrazine derivative"),
    (("dmaz",), "6-4.C.2.g", "DMAZ"),
    (("mon", "mon-1", "mon-3", "mon-25", "mixed oxides of nitrogen"), "6-4.C.4.a.4", "mixed oxides of nitrogen (MON)"),
    (("adn", "ammonium dinitramide", "lmp-103s", "lmp103s", "fln-106", "hpgp"), "6-4.C.4.b.2",
     "ADN or an ADN-based blend"),
    (("hnf",), "6-4.C.4.b.4", "HNF"),
]
_EXCLUDED_LIQUID: list[tuple[tuple[str, ...], str, str]] = [
    (("han", "hydroxylammonium nitrate", "af-m315e", "ascent", "shp163"), "6-4.C.3",
     "HAN-based (6-4.C.3, excluded from the schedule by s. 5)"),
    (("n2o4", "nto", "nitrogen tetroxide", "dinitrogen tetroxide"), "6-4.C.4.a.2",
     "N2O4 (6-4.C.4.a.2, excluded from the schedule by s. 5)"),
]
_LIQUEFIED_GAS = ("butane", "isobutane", "propane", "r-236fa", "r236fa", "r-134a", "r134a", "ammonia",
                  "sulfur hexafluoride", "sf6")
_SOLID = ("iodine", "iodine_solid", "indium", "ptfe", "teflon")
_GAS = ("nitrogen", "n2", "gn2", "xenon", "krypton", "argon", "helium")


def _has(text: str, word: str) -> bool:
    return re.search(rf"(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])", text) is not None


def classify_propellant(name: Any) -> dict[str, Any]:
    """Class of a propellant name: ``group6`` (with its ECL item), ``excluded_liquid``,
    ``liquefied_gas``, ``solid``, ``gas`` or ``unknown``, and the storage it implies."""
    text = str(name or "").strip().lower().replace("_", " ")
    if not text:
        return {"class": "unknown", "ecl": "", "label": "", "storage": None}
    for words, ecl, label in _GROUP6:
        if any(_has(text, w) for w in words):
            return {"class": "group6", "ecl": ecl, "label": label, "storage": "liquid"}
    for words, ecl, label in _EXCLUDED_LIQUID:
        if any(_has(text, w) for w in words):
            return {"class": "excluded_liquid", "ecl": ecl, "label": label, "storage": "liquid"}
    if any(_has(text, w) for w in _LIQUEFIED_GAS):
        return {"class": "liquefied_gas", "ecl": "", "label": "gas stored as a liquid", "storage": "liquid"}
    if any(_has(text, w.replace("_", " ")) for w in _SOLID):
        return {"class": "solid", "ecl": "", "label": "solid-stored propellant", "storage": "solid"}
    if any(_has(text, w) for w in _GAS):
        return {"class": "gas", "ecl": "", "label": "gas-stored propellant", "storage": "gas"}
    return {"class": "unknown", "ecl": "", "label": "", "storage": None}


def normalise(value: Any) -> dict[str, str] | None:
    """A ``cgp`` field as stored in the KB or on an element (a status string or a mapping) as
    ``{status, schedule, ecl, note}``; ``None`` when absent or not a known status."""
    if isinstance(value, str):
        value = {"status": value}
    if not isinstance(value, dict):
        return None
    status = str(value.get("status") or "").strip().lower()
    if status not in CGP_STATUSES:
        return None
    return {"status": status, "schedule": str(value.get("schedule") or ""),
            "ecl": str(value.get("ecl") or ""), "note": str(value.get("note") or "")}


def propulsion(*, propellant: Any = None, storage: str | None = None,
               propellant_management: bool | None = None, us_origin: bool = False,
               thrust_n: float | None = None, isp_s: float | None = None,
               power_w: float | None = None, kind: str | None = None) -> dict[str, Any]:
    """CGP status of a propulsion system or thruster from its propellant and storage.

    ``propellant_management``: True if the tank has a diaphragm, bladder or surface-tension device
    (1-9.A.6.f); ``None`` (unknown) is treated as True for liquids, since small-satellite liquid
    systems need one to feed in weightlessness. Returns ``{status, schedule, ecl, note, rules}``,
    ``rules`` naming the BOM rules (``EC-CGP-PROP``, ``EC-CGP-PROPELLANT``, ``EC-CGP-ITAR``) that fire.
    """
    pc = classify_propellant(propellant)
    store = (storage or pc["storage"] or "").lower() or None
    pmd = True if propellant_management is None else bool(propellant_management)
    rules: list[str] = []
    schedule: list[str] = []
    ecl: list[str] = []
    notes: list[str] = []
    status = "not_listed"
    if pc["class"] == "group6":
        status = "controlled_good"
        schedule.append("s. 5")
        ecl += [pc["ecl"], "6-3.A.8 (tank)"]
        rules.append("EC-CGP-PROPELLANT")
        notes.append(f"{pc['label']} is a Group 6 propellant kept in the schedule by s. 5")
    if store == "liquid" and pc["class"] in ("group6", "excluded_liquid", "unknown"):
        if pmd:
            status = "controlled_good"
            schedule.append("s. 4(2)(a)")
            ecl += ["1-9.A.5", "1-9.A.6.f"]
            rules.append("EC-CGP-PROP")
            notes.append("liquid rocket propulsion with capillary or positive-expulsion storage (1-9.A.5 via 1-9.A.6.f)")
        elif status != "controlled_good":
            status = "to_verify"
            notes.append("liquid propulsion without propellant management: check the other 1-9.A.6 components")
        if pc["class"] == "excluded_liquid":
            notes.append(f"propellant {pc['label']}")
    elif pc["class"] == "liquefied_gas":
        status = "to_verify"
        notes.append("gas stored as a liquid, often behind a capillary device: 1-9.A.6.f may apply although the "
                     "system is not a rocket engine burning a liquid propellant (screening review question C2)")
    elif pc["class"] == "unknown" and store is None:
        status = "to_verify"
        notes.append("propellant and storage not known")
    elif pc["class"] in ("solid", "gas"):
        notes.append(f"{pc['label']}: no liquid rocket propulsion and no Group 6 substance")

    k = (kind or "").lower()
    electric = pc["class"] in ("solid", "gas") and any(w in k for w in ("electric", "ion", "hall", "feep", "plasma")) \
        or (isp_s or 0) > 1000
    if us_origin and electric and (((thrust_n or 0) > EP_THRUST_N and (isp_s or 0) > EP_ISP_S)
                                   or (power_w or 0) > EP_POWER_W):
        status = "controlled_good"
        schedule.append("s. 2")
        ecl.append("USML XV(e)(11)(iv)")
        rules.append("EC-CGP-ITAR")
        notes.append("US-origin electric propulsion above USML XV(e)(11)(iv)")
    elif electric:
        notes.append("below USML XV(e)(11)(iv) (> 300 mN and > 1 500 s, or > 15 kW)")
    if us_origin and not electric and (thrust_n or 0) > CHEM_THRUST_N:
        status = "controlled_good"
        schedule.append("s. 2")
        ecl.append("USML XV(e)(12)")
        rules.append("EC-CGP-ITAR")
        notes.append("US-origin thruster above 667.23 N (USML XV(e)(12))")
    return {"status": status, "schedule": "; ".join(dict.fromkeys(schedule)),
            "ecl": "; ".join(dict.fromkeys(e for e in ecl if e)), "note": "; ".join(notes),
            "rules": list(dict.fromkeys(rules))}


def rules_for(cgp: dict[str, str] | None) -> list[str]:
    """BOM rule ids implied by a stored ``controlled_good`` entry (by its schedule section and ECL item)."""
    if not cgp or cgp.get("status") != "controlled_good":
        return []
    text = f"{cgp.get('schedule', '')} {cgp.get('ecl', '')}".lower()
    out = []
    if "1-9.a.5" in text or "1-9.a.6" in text:
        out.append("EC-CGP-PROP")
    if "6-4.c" in text or "6-3.a.8" in text:
        out.append("EC-CGP-PROPELLANT")
    if "5504.2.g" in text:
        out.append("EC-CGP-5504G")
    if "s. 2" in text or "s.2" in text or "usml" in text or "itar" in text:
        out.append("EC-CGP-ITAR")
    return out


def tid_krad(part: dict | None) -> float | None:
    """Published total-dose rating of a part in krad(Si), from its performance block."""
    perf = (part or {}).get("performance")
    perf = perf if isinstance(perf, dict) else {}
    for key in ("tid_krad", "tid_krad_si", "radiation_krad", "rad_tolerance_krad"):
        v = perf.get(key, (part or {}).get(key))
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
    return None


def is_itar(export_control: dict | None) -> bool:
    """True when a part's export-control data names the ITAR / USML as its jurisdiction."""
    ec = export_control if isinstance(export_control, dict) else {}
    text = " ".join(str(ec.get(k) or "") for k in ("eccn", "jurisdiction", "regime")).lower()
    return bool(re.search(r"\bitar\b|\busml\b", text)) and "not itar" not in text
