"""Verification planning on every requirement (winter 2027; docs/plan_2027-01/SPACECDF_VERIFICATION.md).

A requirement carries any number of **verification entries** (``verification_items`` rows), each
with the method (test, analysis, review of design, inspection; a test may say which kind: unit,
integration or system test), the level at which it is done (unit, subsystem, spacecraft, system /
segment, in orbit), the stage (development, qualification, acceptance, pre-launch, in-orbit
commissioning), what will be done, the success criterion, the responsible role, the model or item,
the facility or tools, and a status (planned, defined, in progress, done with evidence, failed,
waived with a reason). Vocabulary after ECSS-E-ST-10-02C as books D2 §13.2 and V1 §2.1 give it.

Rules this module holds (pure functions, no database):

* **Only a person decides.** Entries with ``origin = "person"`` count. The V&V analysis' generated
  rows and the requirement record's own method fields are *offers*: shown, never counted, until a
  person accepts or changes them (the acceptance is logged as a decision by the router).
* **Offers** (:func:`offers`) come from the requirement's type and level, and from its record
  fields when an import or an earlier version of the form set them. They never fill an entry.
* **Complete**: at least one entry, or a recorded reason (a waived entry with its reason).
  A requirement whose only entry says "no method" is a requirement problem: the SMART check's
  "verifiable" line fails and the matrix asks for a rewrite.
* **Gaps** (:func:`gaps`): no verification; test with no success criterion; verification only
  at a level below the requirement's; a must-have need or mission requirement with no path to
  acceptance or in-orbit;
  done without evidence; waived without a reason; no responsible role; an offer not yet answered.
* **Roll-up** (:func:`rollup`): what the requirement's children add, by level and stage.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable

METHODS = ("T", "A", "R", "I")
METHOD_LABEL = {
    "T": {"en": "Test", "fr": "Essai"}, "A": {"en": "Analysis", "fr": "Analyse"},
    "R": {"en": "Review of design", "fr": "Revue de conception"}, "I": {"en": "Inspection", "fr": "Inspection"},
    "D": {"en": "Demonstration (a test)", "fr": "Démonstration (un essai)"},
}
TEST_KIND_LABEL = {
    "unit_test": {"en": "unit test", "fr": "essai unitaire"},
    "integration_test": {"en": "integration test", "fr": "essai d’intégration"},
    "system_test": {"en": "system test", "fr": "essai système"},
}
#: entry levels in product-tree order; ``system`` is the pre-2027 name of the spacecraft level
LEVELS = ("unit", "subsystem", "spacecraft", "segment", "in_orbit")
LEVEL_LABEL = {
    "unit": {"en": "unit", "fr": "équipement"}, "subsystem": {"en": "subsystem", "fr": "sous-système"},
    "spacecraft": {"en": "spacecraft", "fr": "véhicule spatial"}, "system": {"en": "spacecraft", "fr": "véhicule spatial"},
    "segment": {"en": "system / segment", "fr": "système / segment"}, "in_orbit": {"en": "in orbit", "fr": "en orbite"},
}
LEVEL_RANK = {"unit": 0, "subsystem": 1, "spacecraft": 2, "system": 2, "segment": 3, "in_orbit": 4}
#: the requirement's own level -> the entry level that sees it whole
REQ_LEVEL_RANK = {"unit": 0, "component": 0, "equipment": 0, "subsystem": 1, "interface": 2, "system": 2,
                  "segment": 3, "mission": 3, "stakeholder": 3}
REQ_LEVEL_TO_ENTRY = {"unit": "unit", "component": "unit", "equipment": "unit", "subsystem": "subsystem",
                      "interface": "spacecraft", "system": "spacecraft", "segment": "segment", "mission": "segment",
                      "stakeholder": "segment"}
STAGES = ("development", "qualification", "acceptance", "pre_launch", "in_orbit")
STAGE_LABEL = {
    "development": {"en": "development", "fr": "développement"},
    "qualification": {"en": "qualification", "fr": "qualification"},
    "acceptance": {"en": "acceptance", "fr": "recette"},
    "pre_launch": {"en": "pre-launch", "fr": "avant lancement"},
    "in_orbit": {"en": "in-orbit commissioning", "fr": "recette en orbite"},
}
STAGE_RANK = {s: i for i, s in enumerate(STAGES)}
#: the review at which an entry of this stage is expected to close (the VCD's "closes at")
STAGE_REVIEW = {"development": "CDR", "qualification": "QR", "acceptance": "AR", "pre_launch": "FRR", "in_orbit": "IOV"}
REVIEW_STAGE = {"PDR": "development", "CDR": "development", "QR": "qualification", "AR": "acceptance",
                "FRR": "pre_launch", "IOV": "in_orbit", "CRR": "in_orbit"}
STATUS_LABEL = {
    "planned": {"en": "planned", "fr": "prévue"}, "defined": {"en": "defined", "fr": "définie"},
    "in_progress": {"en": "in progress", "fr": "en cours"}, "passed": {"en": "done", "fr": "faite"},
    "failed": {"en": "failed", "fr": "échouée"}, "waived": {"en": "waived", "fr": "dérogée"},
}

#: needs and mission requirements with priority 1 need a path to acceptance or in orbit (owner ruling 11 Dec 2026)
MUST_HAVE_LEVELS = ("stakeholder", "mission")

GAP_TEXT = {
    "none": {"en": "No verification yet: say how this will be checked, or record why it cannot be.",
             "fr": "Aucune vérification : dites comment ce sera vérifié, ou consignez pourquoi ce n’est pas possible."},
    "unverifiable": {"en": "Recorded as not verifiable as written: rewrite the requirement so it can be checked.",
                     "fr": "Consignée comme non vérifiable telle qu’écrite : réécrivez l’exigence pour qu’elle puisse être vérifiée."},
    "test_no_criterion": {"en": "A test with no success criterion: write what result passes, from the requirement’s measure.",
                          "fr": "Un essai sans critère de réussite : écrivez quel résultat passe, à partir de la mesure de l’exigence."},
    "below_level": {"en": "Verified only below the level where the requirement lives: add a check at its own level or say why the lower check is enough.",
                    "fr": "Vérifiée seulement sous le niveau de l’exigence : ajoutez une vérification à son niveau ou dites pourquoi la vérification inférieure suffit."},
    "must_have_no_path": {"en": "A must-have need or mission requirement with no verification that reaches acceptance or in-orbit commissioning, here or in the requirements under it.",
                          "fr": "Un besoin ou une exigence de mission essentiels sans vérification qui atteint la recette ou la recette en orbite, ici ou dans les exigences qui en découlent."},
    "done_no_evidence": {"en": "Marked done with no evidence: name the report, record or run that shows it.",
                         "fr": "Marquée faite sans preuve : nommez le rapport, l’enregistrement ou le calcul qui la montre."},
    "waived_no_reason": {"en": "Waived with no reason: record the reason.", "fr": "Dérogée sans raison : consignez la raison."},
    "no_role": {"en": "No responsible role on an entry: name the role that produces the evidence.",
                "fr": "Aucun rôle responsable sur une entrée : nommez le rôle qui produit la preuve."},
    "offer_open": {"en": "A starting suggestion is waiting: accept it, change it or discard it.",
                   "fr": "Une suggestion de départ attend : acceptez-la, modifiez-la ou écartez-la."},
}
#: severity of each gap: alarm stops the PDR checklist line, caution and info do not
GAP_SEVERITY = {"none": "alarm", "unverifiable": "alarm", "must_have_no_path": "alarm", "test_no_criterion": "caution",
                "below_level": "caution", "done_no_evidence": "caution", "waived_no_reason": "caution",
                "no_role": "caution", "offer_open": "info"}
GAP_CODES = tuple(GAP_TEXT)


# ── small helpers ────────────────────────────────────────────────────────────

def norm_method(m: Any) -> str | None:
    s = str(m or "").strip().upper()[:1]
    if s == "D":
        return "T"          # ECSS: demonstration is a test with a qualitative criterion
    return s if s in METHODS else None


def entry_level(e: dict) -> str:
    lv = e.get("level") or ""
    return "spacecraft" if lv == "system" else lv


def counted(e: dict) -> bool:
    """A person's entry (written or accepted): the only kind that counts."""
    return e.get("origin") == "person" and not e.get("deleted_at")


def is_no_method(e: dict) -> bool:
    """The "cannot be verified as written" record: a waived entry with no method."""
    return counted(e) and e.get("status") == "waived" and not e.get("method")


def parents_of(r: dict) -> list[str]:
    out = [p for p in [r.get("parent_id"), r.get("derived_from_requirement_id"), *(r.get("parent_ids") or [])] if p]
    return list(dict.fromkeys(out))


def children_map(reqs: Iterable[dict]) -> dict[str, list[str]]:
    kids: dict[str, list[str]] = defaultdict(list)
    for r in reqs:
        for p in parents_of(r):
            if r["id"] not in kids[p]:
                kids[p].append(r["id"])
    return kids


def descendants(rid: str, kids: dict[str, list[str]]) -> list[str]:
    out, stack, seen = [], list(kids.get(rid, [])), {rid}
    while stack:
        c = stack.pop()
        if c in seen:
            continue
        seen.add(c)
        out.append(c)
        stack.extend(kids.get(c, []))
    return out


def must_have(r: dict) -> bool:
    return r.get("priority") == 1 or bool(r.get("must_have"))


def measure_of(r: dict) -> str:
    """The requirement's measure as text: acceptance, threshold, else empty."""
    acc = str(r.get("acceptance") or r.get("measure") or "").strip()
    if acc:
        return acc
    path, op, val = r.get("threshold_param_path"), r.get("threshold_op"), r.get("threshold_value")
    if path and op and val not in (None, ""):
        unit = f" {r['threshold_unit']}" if r.get("threshold_unit") else ""
        return f"{path.rpartition('.')[2].replace('_', ' ')} {op} {val}{unit}"
    return ""


# ── offers: a starting suggestion, never an entry ────────────────────────────

_SW_WORDS = ("software", "logiciel", "firmware", "on-board computer", "onboard computer", "command", "telecommand",
             "fdir", "safe mode", "mode transition", "autonom")


def _offer(method: str, level: str, stage: str, why_en: str, why_fr: str, test_kind: str | None = None,
           source: str = "rules") -> dict:
    return {"method": method, "level": level, "stage": stage, "test_kind": test_kind,
            "why": {"en": why_en, "fr": why_fr}, "source": source}


def offers(req: dict) -> list[dict]:
    """A starting suggestion for a requirement with no entry yet, from its type and level (and its
    record's own method fields when an import set them). The person accepts or changes each line;
    nothing here is stored."""
    level = (req.get("level") or "system").lower()
    rtype = (req.get("req_type") or "").lower()
    lv = REQ_LEVEL_TO_ENTRY.get(level, "spacecraft")
    text = f" {(req.get('text') or '').lower()} "
    out: list[dict] = []

    rec = [norm_method(m) for m in (req.get("verification_methods") or [req.get("verification_method")]) if m]
    rec = [m for m in dict.fromkeys(rec) if m]
    if rec:
        stage = REVIEW_STAGE.get(str(req.get("verification_phase") or "").upper(), "development")
        rec_lv = req.get("verification_level") if req.get("verification_level") in LEVEL_RANK else lv
        for m in rec:
            out.append(_offer(m, "spacecraft" if rec_lv == "system" else rec_lv, stage,
                              "The requirement record already names this method (an import or an earlier form).",
                              "La fiche de l’exigence nomme déjà cette méthode (une importation ou un formulaire antérieur).",
                              source="record"))
        return out

    software = any(w in text for w in _SW_WORDS)
    if level == "stakeholder":
        out.append(_offer("T", "in_orbit", "in_orbit",
                          "A need is checked when the mission is used: a check in commissioning that the products meet its measure.",
                          "Un besoin se vérifie quand la mission sert : une vérification en recette en orbite que les produits atteignent sa mesure."))
        out.append(_offer("R", "segment", "development",
                          "Before flight, a review shows the mission requirements that flow from the need cover it.",
                          "Avant le vol, une revue montre que les exigences de mission issues du besoin le couvrent."))
        return out
    if rtype == "regulatory":
        out.append(_offer("R", lv, "development",
                          "A licence or rule is met by the design and the filing: a review of design against the condition.",
                          "Une licence ou une règle est respectée par la conception et le dossier : une revue de conception face à la condition."))
        out.append(_offer("I", lv, "acceptance",
                          "Inspection of the documents (the licence granted, the registration sent) before shipment.",
                          "Inspection des documents (licence accordée, immatriculation envoyée) avant l’expédition."))
        return out
    if rtype == "process":
        out.append(_offer("R", lv, "development", "A process requirement is shown by its records: a review.",
                          "Une exigence de processus se montre par ses enregistrements : une revue."))
        return out
    if software:
        out.append(_offer("T", "unit", "development", "Software is first tested piece by piece.",
                          "Le logiciel est d’abord essayé pièce par pièce.", "unit_test"))
        out.append(_offer("T", "subsystem" if REQ_LEVEL_RANK.get(level, 2) <= 1 else "spacecraft", "qualification",
                          "Then integrated with the hardware it drives, on the flat-sat.",
                          "Puis intégré au matériel qu’il pilote, sur le banc à plat.", "integration_test"))
        if REQ_LEVEL_RANK.get(level, 2) >= 2:
            out.append(_offer("T", lv, "qualification", "Then the whole system in its operating modes.",
                              "Puis le système entier dans ses modes d’exploitation.", "system_test"))
        return out
    if rtype == "interface" or level == "interface":
        out.append(_offer("R", lv, "development", "Both sides of the interface are checked against the ICD.",
                          "Les deux côtés de l’interface sont vérifiés par rapport au DCI."))
        out.append(_offer("T", lv, "qualification", "An integration test where the two sides first meet.",
                          "Un essai d’intégration là où les deux côtés se rencontrent.", "integration_test"))
        return out
    has_number = bool(req.get("threshold_param_path") or measure_of(req))
    if level in ("mission", "segment"):
        if has_number:
            out.append(_offer("A", lv, "development", "A number at mission level: an analysis shows it on the design.",
                              "Un nombre au niveau mission : une analyse le montre sur la conception."))
        out.append(_offer("T", "in_orbit", "in_orbit", "Only orbit shows some mission results: a check in commissioning.",
                          "Seule l’orbite montre certains résultats de mission : une vérification en recette en orbite."))
        if not has_number:
            out.append(_offer("T", "segment", "qualification", "An end-to-end test with the ground segment.",
                              "Un essai de bout en bout avec le segment sol."))
        return out
    if rtype == "performance" or has_number:
        out.append(_offer("A", lv, "development", "A number on the design: an analysis shows it before hardware exists.",
                          "Un nombre sur la conception : une analyse le montre avant que le matériel existe."))
        out.append(_offer("T", lv, "qualification", "A test confirms it on hardware and validates the analysis.",
                          "Un essai le confirme sur le matériel et valide l’analyse."))
        return out
    if level in ("unit", "component", "equipment"):
        out.append(_offer("T", "unit", "acceptance", "A unit is tested when it is received.",
                          "Un équipement est essayé à sa réception."))
        out.append(_offer("I", "unit", "acceptance", "Its mass, marking and workmanship are inspected.",
                          "Sa masse, son marquage et sa fabrication sont inspectés."))
        return out
    out.append(_offer("T", lv, "qualification", "A function is shown by making it happen: a functional test.",
                      "Une fonction se montre en la faisant se produire : un essai fonctionnel."))
    out.append(_offer("R", lv, "development", "Before hardware, a review of design shows the function is there.",
                      "Avant le matériel, une revue de conception montre que la fonction existe."))
    return out


# ── roll-up and gaps ─────────────────────────────────────────────────────────

def rollup(rid: str, reqs_by_id: dict[str, dict], kids: dict[str, list[str]],
           entries_by_req: dict[str, list[dict]]) -> dict:
    """How the requirement's children verify it: per child, its entries by level and stage."""
    children = []
    for cid in kids.get(rid, []):
        c = reqs_by_id.get(cid)
        if c is None:
            continue
        es = [e for e in entries_by_req.get(cid, []) if counted(e) and not is_no_method(e)]
        children.append({"id": cid, "code": c.get("code") or cid, "level": c.get("level"), "entries": len(es),
                         "methods": sorted({e.get("method") for e in es if e.get("method")}),
                         "levels": sorted({entry_level(e) for e in es if e.get("level")}, key=lambda x: LEVEL_RANK.get(x, 9)),
                         "stages": sorted({e.get("stage") for e in es if e.get("stage")}, key=lambda x: STAGE_RANK.get(x, 9))})
    below = [e for d in descendants(rid, kids) for e in entries_by_req.get(d, []) if counted(e) and not is_no_method(e)]
    return {"children": children, "children_total": len(children),
            "children_verified": sum(1 for c in children if c["entries"]),
            "below_levels": sorted({entry_level(e) for e in below if e.get("level")}, key=lambda x: LEVEL_RANK.get(x, 9)),
            "below_stages": sorted({e.get("stage") for e in below if e.get("stage")}, key=lambda x: STAGE_RANK.get(x, 9)),
            "below_entries": len(below)}


def reaches_closure(es: Iterable[dict]) -> bool:
    """An entry that closes at acceptance or in orbit (stage, or level in orbit)."""
    return any(e.get("stage") in ("acceptance", "in_orbit") or entry_level(e) == "in_orbit" for e in es)


def gaps(req: dict, own: list[dict], below: list[dict], has_offer: bool) -> list[str]:
    """Gap codes of one requirement. ``own``: its entries (any origin); ``below``: the counted
    entries of every requirement under it."""
    mine = [e for e in own if counted(e)]
    real = [e for e in mine if not is_no_method(e)]
    out: list[str] = []
    if not mine:
        out.append("none")
    elif not real:
        out.append("unverifiable")
    active = [e for e in real if e.get("status") != "waived"]
    if any(e.get("method") == "T" and not str(e.get("acceptance_criterion") or "").strip() for e in active):
        out.append("test_no_criterion")
    rank = REQ_LEVEL_RANK.get((req.get("level") or "system").lower(), 2)
    if active and all(LEVEL_RANK.get(entry_level(e), 2) < rank for e in active if e.get("level")) \
            and any(e.get("level") for e in active):
        out.append("below_level")
    if (req.get("level") in MUST_HAVE_LEVELS and must_have(req)
            and not reaches_closure([e for e in active] + [e for e in below if e.get("status") != "waived"])):
        out.append("must_have_no_path")
    if any(e.get("status") == "passed" and not str(e.get("evidence_ref") or "").strip() for e in real):
        out.append("done_no_evidence")
    if any(e.get("status") == "waived" and not str(e.get("waiver_reason") or e.get("notes") or "").strip() for e in mine):
        out.append("waived_no_reason")
    if any(not e.get("role") for e in active):
        out.append("no_role")
    if has_offer and not mine:
        out.append("offer_open")
    return out


def complete(gap_codes: list[str]) -> bool:
    """At least one entry or a recorded reason (``none`` absent)."""
    return "none" not in gap_codes


def verifiable(entries: list[dict]) -> bool | None:
    """The SMART check's "verifiable: how?" line: True with a counted entry that has a method,
    False when the only record says it cannot be verified, None when nothing is said yet."""
    mine = [e for e in entries if counted(e)]
    if not mine:
        return None
    return any(not is_no_method(e) for e in mine)


def entry_complete(e: dict) -> bool:
    """``defined``: method, level, stage, what, criterion and role all written."""
    return bool(e.get("method") and e.get("level") and e.get("stage") and str(e.get("activity") or "").strip()
                and str(e.get("acceptance_criterion") or "").strip() and e.get("role"))


def build_matrix(reqs: list[dict], entries: list[dict], *, element_of: dict[str, list[str]] | None = None,
                 only: set[str] | None = None) -> list[dict]:
    """One row per live requirement, in level then code order: its counted entries, the offers
    waiting, the roll-up from its children and its gaps. ``only``: the rows of these requirement
    ids alone (the whole study is still read for the roll-up and the gaps), so a route answering
    for one requirement does not compute every row of the study."""
    live = [r for r in reqs if r.get("status") != "retired"]
    by_id = {r["id"]: r for r in live}
    kids = children_map(live)
    by_req: dict[str, list[dict]] = defaultdict(list)
    for e in entries:
        if not e.get("deleted_at") and e.get("requirement_id") in by_id:
            by_req[e["requirement_id"]].append(e)
    order = {lv: i for i, lv in enumerate(("stakeholder", "mission", "segment", "system", "interface", "subsystem", "unit"))}
    rows = []
    for r in sorted(live, key=lambda x: (order.get(x.get("level") or "", 9), str(x.get("code") or x["id"]))):
        if only is not None and r["id"] not in only:
            continue
        own = by_req.get(r["id"], [])
        person = [e for e in own if counted(e)]
        generated = [e for e in own if not counted(e)]
        offer_list = [] if person else (offers(r) if not generated else [
            {"method": norm_method(g.get("method")), "level": entry_level(g) or None,
             "stage": REVIEW_STAGE.get(str(g.get("phase") or "").upper()), "test_kind": None,
             "why": {"en": "Offered by the V&V analysis run.", "fr": "Proposée par le calcul V&V."},
             "source": "generated", "item_id": g["id"]} for g in generated])
        below = [e for d in descendants(r["id"], kids) for e in by_req.get(d, []) if counted(e) and not is_no_method(e)]
        g = gaps(r, own, below, bool(offer_list))
        rows.append({
            "id": r["id"], "code": r.get("code") or r["id"], "text": r.get("text") or "", "level": r.get("level"),
            "req_type": r.get("req_type"), "owner_role": r.get("responsible_position"), "must_have": must_have(r),
            "measure": measure_of(r), "parents": parents_of(r), "element_ids": (element_of or {}).get(r["id"], []),
            "entries": sorted(person, key=lambda e: (LEVEL_RANK.get(entry_level(e), 9), STAGE_RANK.get(e.get("stage") or "", 9))),
            "offers": offer_list, "rollup": rollup(r["id"], by_id, kids, by_req),
            "gaps": g, "complete": complete(g), "verifiable": verifiable(own),
        })
    return rows


def filter_rows(rows: list[dict], *, level: str | None = None, role: str | None = None, method: str | None = None,
                stage: str | None = None, gaps_only: bool = False) -> list[dict]:
    out = []
    for r in rows:
        if level and r["level"] != level:
            continue
        es = r["entries"]
        if role and r.get("owner_role") != role and not any(e.get("role") == role for e in es):
            continue
        if method and not any(e.get("method") == method for e in es):
            continue
        if stage and not any(e.get("stage") == stage for e in es):
            continue
        if gaps_only and not [g for g in r["gaps"] if GAP_SEVERITY[g] != "info"]:
            continue
        out.append(r)
    return out


def summary(rows: list[dict]) -> dict:
    """Counts for the matrix header, the guide and the PDR checklist."""
    es = [e for r in rows for e in r["entries"]]
    gap_counts = {g: sum(1 for r in rows if g in r["gaps"]) for g in GAP_CODES}
    needs = [r for r in rows if r["level"] == "stakeholder"]
    return {
        "requirements": len(rows), "complete": sum(1 for r in rows if r["complete"]),
        "entries": len(es), "defined": sum(1 for e in es if e.get("status") in ("defined", "in_progress", "passed")),
        "done": sum(1 for e in es if e.get("status") == "passed"), "waived": sum(1 for e in es if e.get("status") == "waived"),
        "needs": len(needs), "needs_complete": sum(1 for r in needs if r["complete"]),
        "by_method": {m: sum(1 for e in es if e.get("method") == m) for m in METHODS},
        "by_level": {lv: sum(1 for e in es if entry_level(e) == lv) for lv in LEVELS},
        "by_stage": {s: sum(1 for e in es if e.get("stage") == s) for s in STAGES},
        "gaps": gap_counts,
        "alarm": sum(1 for r in rows if any(GAP_SEVERITY[g] == "alarm" for g in r["gaps"])),
        "in_campaign": sum(1 for e in es if e.get("campaign_id")),
    }


def label(table: dict, key: Any, lang: str) -> str:
    v = table.get(key) if key is not None else None
    return (v or {}).get(lang) or (v or {}).get("en") or (str(key) if key else "")
