"""Test plan builder (winter 2027; docs/plan_2027-01/SPACECDF_VERIFICATION.md §4).

Verification entries are grouped into **campaigns**; a campaign is an ``ait_tests`` row (the AIT
test matrix the W8a panel and the verification-plan document already read), with the extra
columns of ``models_ait.AitTestRow``: ``group_key``, ``owner_role``, ``depends_on_json``,
``plan_json`` and ``agreements_json``.

The tool assembles and orders; the team decides. :func:`propose_groups` is pure: it reads the
entries and returns proposed campaigns, each with the reason it was formed. Grouping rules:

1. **Family by method.** Tests, analyses, reviews of design and inspections never share a campaign.
2. **Kind of test**, read from what will be done, the facility, the model and the requirement:
   vibration and shock, thermal vacuum, RF compatibility and EMC, end-to-end with the ground
   segment, deployment, mass properties and fit check, flat-sat software integration (or any test
   with a software kind), calibration, in-orbit commissioning (stage or level in orbit), otherwise a
   functional test at its level.
3. **Same level, same stage, same model** (an EM thermal-vacuum test and a PFM one are two
   campaigns; qualification and acceptance are two campaigns unless the team merges them).
4. Analyses and reviews are grouped by level and by the review at which they close; inspections by
   stage.

Order (:func:`order_key`): development work first; then hardware from unit up to system, with
qualification before acceptance before pre-launch on each level; in orbit last; inside one level
and stage, the environmental sequence of V1 §4.2
(functional baseline, mass properties and deployment, vibration, thermal vacuum, RF and EMC,
end-to-end). Proposed dependencies chain the tests in that order; analyses and reviews run beside
them. A campaign shared by several roles is **agreed** when every role with an entry in it (and
its owner role) has agreed after its last change.
"""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

from .verification_entries import (LEVEL_LABEL, LEVEL_RANK, METHOD_LABEL, STAGE_LABEL, STAGE_RANK, STAGE_REVIEW,
                           entry_level, label)

FAMILY = {"T": "test", "A": "analysis", "R": "review", "I": "inspection"}
FAMILY_ORDER = {"analysis": 0, "review": 1, "test": 2, "inspection": 3}

#: (key, keywords, EN name, FR name, sequence rank in V1 §4.2, ait category)
KINDS: list[tuple[str, tuple[str, ...], str, str, int, str]] = [
    ("commissioning", (), "In-orbit commissioning", "Recette en orbite", 90, "mission"),
    ("vibration", ("vibration", "shaker", "sine", "random vib", "shock", "quasi-static", "acoustic"),
     "Vibration and shock", "Vibrations et chocs", 40, "environmental"),
    ("tvac", ("thermal vacuum", "thermal-vacuum", "tvac", "thermal cycl", "thermal balance", "vide thermique", "vacuum"),
     "Thermal vacuum", "Vide thermique", 50, "environmental"),
    ("emc", ("emc", "rf compatib", "emission", "self-compat", "susceptib", "magnetic clean"),
     "RF compatibility and EMC", "Compatibilité RF et CEM", 60, "emc"),
    ("e2e", ("end-to-end", "end to end", "ground station", "mission control", "with the ground", "bout en bout", "station sol"),
     "End-to-end with the ground segment", "Bout en bout avec le segment sol", 70, "end_to_end"),
    ("deployment", ("deploy", "déploi", "burn wire", "release"), "Deployment", "Déploiement", 30, "deployment"),
    ("mass", ("mass propert", "centre of", "center of", "envelope", "fit check", "dimension", "cds", "rail"),
     "Mass properties and fit check", "Propriétés de masse et ajustement", 20, "physical"),
    ("flatsat", ("flat-sat", "flatsat", "flat sat", "software", "logiciel", "firmware", "banc à plat"),
     "Flat-sat software integration", "Intégration logicielle sur banc à plat", 15, "functional"),
    ("calibration", ("calibrat", "étalonn"), "Calibration", "Étalonnage", 25, "performance"),
]
KIND_BY_KEY = {k[0]: k for k in KINDS}
FUNCTIONAL = ("functional", (), "Functional test", "Essai fonctionnel", 10, "functional")


def _hay(e: dict) -> str:
    return " ".join(str(e.get(k) or "") for k in ("activity", "facility", "item_model", "requirement_text",
                                                  "acceptance_criterion", "notes")).lower()


def kind_of(e: dict) -> tuple[str, tuple[str, ...], str, str, int, str]:
    """The kind of test an entry belongs to (rule 2)."""
    if e.get("stage") == "in_orbit" or entry_level(e) == "in_orbit":
        return KIND_BY_KEY["commissioning"]
    hay = _hay(e)
    if e.get("test_kind") in ("unit_test", "integration_test") and entry_level(e) in ("unit", "subsystem", "spacecraft"):
        if not any(w in hay for k in ("vibration", "tvac", "emc", "e2e") for w in KIND_BY_KEY[k][1]):
            return KIND_BY_KEY["flatsat"]
    for k in KINDS[1:]:
        if any(w in hay for w in k[1]):
            return k
    return FUNCTIONAL


def _model(e: dict) -> str:
    return re.sub(r"\s+", " ", str(e.get("item_model") or "").strip())


def group_key(e: dict) -> str:
    """Rules 1 to 4 as a key: entries with the same key are proposed together."""
    fam = FAMILY.get(e.get("method") or "", "test")
    lv = entry_level(e) or "spacecraft"
    st = e.get("stage") or "development"
    if fam == "test":
        k = kind_of(e)[0]
        if k == "commissioning":
            return f"test|commissioning|in_orbit|in_orbit|"
        return f"test|{k}|{lv}|{st}|{_model(e).upper()}"
    if fam in ("analysis", "review"):
        return f"{fam}||{lv}|{STAGE_REVIEW.get(st, 'CDR')}|"
    return f"inspection||{lv}|{st}|"


def _parse_key(key: str) -> dict:
    fam, kind, lv, st, model = (key.split("|") + ["", "", "", "", ""])[:5]
    return {"family": fam, "kind": kind, "level": lv, "stage": st, "model": model}


def campaign_name(key: str, lang: str = "en") -> str:
    k = _parse_key(key)
    lv = label(LEVEL_LABEL, k["level"], lang)
    if k["family"] == "test":
        kind = KIND_BY_KEY.get(k["kind"], FUNCTIONAL)
        name = kind[3] if lang == "fr" else kind[2]
        if k["kind"] == "commissioning":
            return name
        st = label(STAGE_LABEL, k["stage"], lang)
        model = f", {k['model']}" if k["model"] else ""
        return f"{name}, {lv} ({st}{model})" if lang == "en" else f"{name}, {lv} ({st}{model})"
    if k["family"] == "analysis":
        return (f"Analyses at {lv} level, closed at {k['stage']}" if lang == "en"
                else f"Analyses au niveau {lv}, closes à la {k['stage']}")
    if k["family"] == "review":
        return (f"Review of design at {lv} level, {k['stage']}" if lang == "en"
                else f"Revue de conception au niveau {lv}, {k['stage']}")
    st = label(STAGE_LABEL, k["stage"], lang)
    return f"Inspection at {lv} level ({st})" if lang == "en" else f"Inspection au niveau {lv} ({st})"


def stage_of_key(key: str) -> str:
    k = _parse_key(key)
    if k["family"] in ("analysis", "review"):
        return "development"
    return k["stage"] or "development"


def _phase(stage: str) -> int:
    """Development first, then the hardware stages, in orbit last."""
    return 0 if stage == "development" else 2 if stage == "in_orbit" else 1


def order_key(c: dict) -> tuple:
    """Development work first; then hardware from unit up to system (qualification before
    acceptance before pre-launch on each level); in orbit last. Inside one level and stage, the
    environmental sequence of V1 §4.2; analyses and reviews before tests, inspections after."""
    key = c.get("group_key") or ""
    k = _parse_key(key) if key else {"family": c.get("family") or "test", "kind": c.get("kind") or "functional",
                                     "level": c.get("level") or "spacecraft", "stage": c.get("stage") or "development"}
    stage = (c.get("stage") or stage_of_key(key)) if key else (c.get("stage") or "development")
    seq = KIND_BY_KEY.get(k["kind"], FUNCTIONAL)[4] if k["family"] == "test" else 0
    return (_phase(stage), LEVEL_RANK.get(k["level"], 9), STAGE_RANK.get(stage, 9), FAMILY_ORDER.get(k["family"], 9), seq,
            str(c.get("name") or ""))


def reason_text(key: str, n: int, roles: list[str], lang: str = "en") -> str:
    """Why the proposer put these entries together (shown on the proposal)."""
    k = _parse_key(key)
    lv = label(LEVEL_LABEL, k["level"], lang)
    st = label(STAGE_LABEL, k["stage"], lang) if k["family"] in ("test", "inspection") else k["stage"]
    if lang == "fr":
        base = ({"test": "essais", "analysis": "analyses", "review": "revues de conception", "inspection": "inspections"} if n > 1 else
                {"test": "essai", "analysis": "analyse", "review": "revue de conception", "inspection": "inspection"})[k["family"]]
        txt = f"{n} {base} au niveau {lv}, étape {st}"
        if k["model"]:
            txt += f", sur le modèle {k['model']}"
        if len(roles) > 1:
            txt += f" ; {len(roles)} rôles doivent s’accorder"
        return txt + "."
    base = ({"test": "tests", "analysis": "analyses", "review": "reviews of design", "inspection": "inspections"} if n > 1 else
            {"test": "test", "analysis": "analysis", "review": "review of design", "inspection": "inspection"})[k["family"]]
    txt = f"{n} {base} at {lv} level, stage {st}"
    if k["model"]:
        txt += f", on the {k['model']}"
    if len(roles) > 1:
        txt += f"; {len(roles)} roles must agree"
    return txt + "."


def propose_groups(entries: list[dict], lang: str = "en") -> list[dict]:
    """Proposed campaigns for ``entries`` (pure). Each: group_key, name (EN, FR), entry ids, roles,
    level, stage, model, facility, kind, family, reason, order, depends_on (proposed keys)."""
    groups: dict[str, list[dict]] = defaultdict(list)
    for e in entries:
        if e.get("status") == "waived" or not e.get("method"):
            continue
        groups[group_key(e)].append(e)
    out = []
    for key, es in groups.items():
        k = _parse_key(key)
        roles = sorted({e["role"] for e in es if e.get("role")})
        facilities = sorted({str(e.get("facility")).strip() for e in es if str(e.get("facility") or "").strip()})
        out.append({
            "group_key": key, "name": campaign_name(key, "en"), "name_fr": campaign_name(key, "fr"),
            "entry_ids": [e["id"] for e in es], "roles": roles, "family": k["family"],
            "kind": k["kind"] or k["family"], "level": k["level"], "stage": stage_of_key(key),
            "model": k["model"] or (_model(es[0]) if k["family"] == "test" else ""),
            "facility": "; ".join(facilities)[:160],
            "reason": {"en": reason_text(key, len(es), roles, "en"), "fr": reason_text(key, len(es), roles, "fr")},
            "owner_role": roles[0] if len(roles) == 1 else None,
        })
    out.sort(key=order_key)
    for i, c in enumerate(out):
        c["order"] = i + 1
    _propose_dependencies(out)
    return out


def _propose_dependencies(cs: list[dict]) -> None:
    """Tests on one model in sequence (each needs the previous test on that model); the first test of
    a model in a stage needs the last test of the stage before; analyses and reviews run beside them;
    inspections of a stage come after the tests of that stage."""
    prev_by_model: dict[str, str] = {}
    last_by_stage: dict[str, str] = {}
    for c in cs:
        c["depends_on"] = []
        if c["family"] != "test":
            continue
        m = (c.get("model") or "").upper()
        dep = prev_by_model.get(m)
        if dep is None:
            earlier = [s for s in last_by_stage if STAGE_RANK.get(s, 0) < STAGE_RANK.get(c["stage"], 0)]
            if earlier:
                dep = last_by_stage[max(earlier, key=lambda s: STAGE_RANK.get(s, 0))]
        if dep:
            c["depends_on"] = [dep]
        prev_by_model[m] = c["group_key"]
        last_by_stage[c["stage"]] = c["group_key"]
    for c in cs:
        if c["family"] == "inspection" and c["stage"] in last_by_stage:
            c["depends_on"] = [last_by_stage[c["stage"]]]


def involved_roles(campaign: dict, entries: list[dict]) -> list[str]:
    roles = {e["role"] for e in entries if e.get("role")}
    if campaign.get("owner_role"):
        roles.add(campaign["owner_role"])
    return sorted(roles)


def agreement_state(campaign: dict, entries: list[dict]) -> dict:
    roles = involved_roles(campaign, entries)
    agreed = campaign.get("agreements") or {}
    missing = [r for r in roles if r not in agreed]
    return {"roles": roles, "agreed": sorted(agreed), "missing": missing,
            "complete": bool(roles) and not missing, "shared": len(roles) > 1}


def flow_order(campaigns: list[dict]) -> list[dict]:
    """Campaigns in the team's order (``order``), dependency-checked: a campaign that depends on one
    placed after it is reported (the team set the order; the tool only says what it sees)."""
    cs = sorted(campaigns, key=lambda c: (c.get("order") or 0, order_key(c)))
    pos = {c["id"]: i for i, c in enumerate(cs)}
    out = []
    for c in cs:
        late = [d for d in (c.get("depends_on") or []) if d in pos and pos[d] > pos[c["id"]]]
        out.append({**c, "order_problems": late})
    return out


def stage_problems(campaigns: list[dict]) -> list[dict]:
    """Ordering problems the builder and the draft list (never fixed by the tool): on one level,
    a later stage before an earlier one (acceptance before qualification); in-orbit work before
    ground work; development work after hardware work; and among hardware campaigns, a higher
    level before a lower one (spacecraft before unit)."""
    cs = sorted(campaigns, key=lambda c: c.get("order") or 0)
    found = []
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            if a.get("family") != "test" or b.get("family") != "test":
                continue
            sa, sb = a.get("stage") or "development", b.get("stage") or "development"
            la, lb = LEVEL_RANK.get(a.get("level") or "", 0), LEVEL_RANK.get(b.get("level") or "", 0)
            if STAGE_RANK.get(sa, 0) > STAGE_RANK.get(sb, 0) and (la == lb or sa == "in_orbit" or sb == "development"):
                found.append({"code": "stage_order", "first": a["id"], "then": b["id"]})
            elif _phase(sa) == _phase(sb) == 1 and la > lb:
                found.append({"code": "level_order", "first": a["id"], "then": b["id"]})
    return found


# ── draft test plan document ────────────────────────────────────────────────

PHILOSOPHY = {
    "protoflight": {"en": "Protoflight: one flight model tested at qualification levels for acceptance durations, with engineering models or a flat-sat for the electrical and software tests.",
                    "fr": "Protovol : un seul modèle de vol essayé aux niveaux de qualification pour des durées de recette, avec des modèles d’ingénierie ou un banc à plat pour les essais électriques et logiciels."},
    "prototype": {"en": "Prototype: a qualification model tested at qualification levels, then a flight model tested at acceptance levels.",
                  "fr": "Prototype : un modèle de qualification essayé aux niveaux de qualification, puis un modèle de vol essayé aux niveaux de recette."},
    "hybrid": {"en": "Hybrid: qualification models for the units that need them, a protoflight approach for the rest.",
               "fr": "Hybride : des modèles de qualification pour les équipements qui en ont besoin, une approche protovol pour le reste."},
}

DOC_L = {
    "en": {"title": "Test plan (draft)", "draft": "DRAFT FOR THE TEAM TO REVIEW. SpaceCDF assembled and ordered this plan from the verification entries and the campaigns the team edited. The team decides: every section below needs a person to read it, correct it and sign it.",
           "study": "Study", "date": "Assembled", "s1": "Purpose and scope", "s2": "Model philosophy", "s3": "Test flow",
           "s4": "Campaigns", "s5": "Requirements-to-test cross-reference", "s6": "Open verification gaps",
           "purpose": "This plan says how the requirements of {study} will be shown to be met: which campaigns, in which order, on which models, with which facilities and who is responsible. It covers {n} requirements and {e} verification entries in {c} campaigns.",
           "scope": "Methods follow ECSS-E-ST-10-02C (test, analysis, review of design, inspection); levels run from unit to system and in orbit; stages are development, qualification, acceptance, pre-launch and in-orbit commissioning (books D2 §13.2, V1 §2.1).",
           "phil_none": "Not decided yet. The team records the model philosophy as a decision before the PDR (V1 §3.1).",
           "phil_by": "Decided by {by} on {at}.", "rationale": "Reason",
           "flow_note": "Order set by the team; an arrow means the next campaign needs the one before it. Tests run in the sequence of V1 §4.2: a functional test brackets each environmental test.",
           "objectives": "Objectives", "closes": "Requirements it closes", "setup": "Set-up", "success": "Success criteria",
           "role": "Responsible role", "facilities": "Facilities and tools", "risks": "Risks", "model": "Model or item",
           "stage": "Stage", "level": "Level", "depends": "Needs first", "agreed": "Agreed by", "not_agreed": "Not yet agreed by",
           "to_write": "[TO BE WRITTEN BY THE TEAM]", "req": "Requirement", "campaigns": "Campaigns", "method": "Method",
           "gaps_none": "No open gaps.", "unassigned": "Entries in no campaign", "problems": "Order to check",
           "stage_order": "{a} (a later stage) comes before {b}.", "level_order": "{a} (a higher level) comes before {b}.",
           "entries": "entries"},
    "fr": {"title": "Plan d’essais (ébauche)", "draft": "ÉBAUCHE À REVOIR PAR L’ÉQUIPE. SpaceCDF a assemblé et ordonné ce plan à partir des entrées de vérification et des campagnes que l’équipe a modifiées. L’équipe décide : chaque section ci-dessous doit être lue, corrigée et signée par une personne.",
           "study": "Étude", "date": "Assemblé le", "s1": "Objet et domaine", "s2": "Philosophie des modèles", "s3": "Enchaînement des essais",
           "s4": "Campagnes", "s5": "Correspondance exigences-essais", "s6": "Lacunes de vérification ouvertes",
           "purpose": "Ce plan dit comment on montrera que les exigences de {study} sont satisfaites : quelles campagnes, dans quel ordre, sur quels modèles, avec quelles installations et sous quelle responsabilité. Il couvre {n} exigences et {e} entrées de vérification dans {c} campagnes.",
           "scope": "Les méthodes suivent l’ECSS-E-ST-10-02C (essai, analyse, revue de conception, inspection) ; les niveaux vont de l’équipement au système et à l’orbite ; les étapes sont le développement, la qualification, la recette, l’avant-lancement et la recette en orbite (livres D2 §13.2, V1 §2.1).",
           "phil_none": "Pas encore décidée. L’équipe consigne la philosophie des modèles comme une décision avant la PDR (V1 §3.1).",
           "phil_by": "Décidée par {by} le {at}.", "rationale": "Raison",
           "flow_note": "Ordre fixé par l’équipe ; une flèche signifie que la campagne suivante a besoin de la précédente. Les essais suivent la séquence de V1 §4.2 : un essai fonctionnel encadre chaque essai d’environnement.",
           "objectives": "Objectifs", "closes": "Exigences qu’elle clôt", "setup": "Montage", "success": "Critères de réussite",
           "role": "Rôle responsable", "facilities": "Installations et outils", "risks": "Risques", "model": "Modèle ou article",
           "stage": "Étape", "level": "Niveau", "depends": "A besoin d’abord de", "agreed": "Acceptée par", "not_agreed": "Pas encore acceptée par",
           "to_write": "[À RÉDIGER PAR L’ÉQUIPE]", "req": "Exigence", "campaigns": "Campagnes", "method": "Méthode",
           "gaps_none": "Aucune lacune ouverte.", "unassigned": "Entrées hors campagne", "problems": "Ordre à vérifier",
           "stage_order": "{a} (étape ultérieure) vient avant {b}.", "level_order": "{a} (niveau supérieur) vient avant {b}.",
           "entries": "entrées"},
}


def draft_model(*, study_name: str, campaigns: list[dict], entries: list[dict], rows: list[dict], plan: dict,
                role_label, lang: str = "en", assembled: str = "") -> dict:
    """The draft test plan as data (sections), read by the Markdown and PDF renderers."""
    from .verification_entries import GAP_SEVERITY, GAP_TEXT
    L = DOC_L[lang]
    by_id = {e["id"]: e for e in entries}
    code_of = {r["id"]: r["code"] for r in rows}
    cs = flow_order(campaigns)
    name = (lambda c: (c.get("name_fr") or c.get("name")) if lang == "fr" else c.get("name"))
    secs: list[dict] = []
    secs.append({"title": L["s1"], "paragraphs": [
        L["purpose"].format(study=study_name, n=len(rows), e=len(entries), c=len(cs)), L["scope"]]})
    ph = plan.get("philosophy")
    p2 = [PHILOSOPHY[ph][lang]] if ph in PHILOSOPHY else [L["phil_none"]]
    if ph in PHILOSOPHY and plan.get("decided_by"):
        who = plan["decided_by"]
        if role_label(plan.get("decided_role") or ""):
            who = f"{who} ({role_label(plan['decided_role'])})"
        p2.append(L["phil_by"].format(by=who, at=str(plan.get("decided_at") or "")[:10]))
    if plan.get("rationale"):
        p2.append(f"{L['rationale']}: {plan['rationale']}" if lang == "en" else f"{L['rationale']} : {plan['rationale']}")
    secs.append({"title": L["s2"], "paragraphs": p2})
    flow = [{"id": c["id"], "label": f"{c.get('code') or ''} {name(c)}".strip(), "stage": c.get("stage") or "development",
             "depends_on": [d for d in (c.get("depends_on") or []) if any(x["id"] == d for x in cs)]} for c in cs]
    probs = []
    names = {c["id"]: f"{c.get('code') or ''} {name(c)}".strip() for c in cs}
    for p in stage_problems(cs):
        probs.append(L[p["code"]].format(a=names.get(p["first"], p["first"]), b=names.get(p["then"], p["then"])))
    for c in cs:
        for d in c.get("order_problems") or []:
            probs.append(f"{names[c['id']]} → {names.get(d, d)}")
    secs.append({"title": L["s3"], "paragraphs": [L["flow_note"]], "flow": flow, "problems": probs})
    camp_secs = []
    for c in cs:
        es = [by_id[i] for i in c.get("entry_ids") or [] if i in by_id]
        p = c.get("plan") or {}
        reqs = sorted({code_of.get(e["requirement_id"], e["requirement_id"]) for e in es})
        crit = [f"{code_of.get(e['requirement_id'], '')}: {e.get('acceptance_criterion')}" for e in es
                if str(e.get("acceptance_criterion") or "").strip()]
        what = [f"{code_of.get(e['requirement_id'], '')}: {e.get('activity')}" for e in es if str(e.get("activity") or "").strip()]
        ag = c.get("agreement") or {}
        rows_c = [
            (L["objectives"], p.get("objectives") or ("\n".join(what) if what else L["to_write"])),
            (L["closes"], ", ".join(reqs) or "-"),
            (L["stage"] + " / " + L["level"], f"{label(STAGE_LABEL, c.get('stage'), lang)} / {label(LEVEL_LABEL, c.get('level'), lang)}"),
            (L["model"], c.get("model") or "-"),
            (L["setup"], p.get("setup") or L["to_write"]),
            (L["success"], p.get("success") or ("\n".join(crit) if crit else L["to_write"])),
            (L["role"], role_label(c.get("owner_role") or "") or L["to_write"]),
            (L["facilities"], c.get("facility") or L["to_write"]),
            (L["risks"], p.get("risks") or L["to_write"]),
            (L["depends"], ", ".join(names.get(d, d) for d in c.get("depends_on") or []) or "-"),
            (L["agreed"], ", ".join(role_label(r) for r in ag.get("agreed") or []) or "-"),
        ]
        if ag.get("missing"):
            rows_c.append((L["not_agreed"], ", ".join(role_label(r) for r in ag["missing"])))
        camp_secs.append({"title": names[c["id"]], "rows": rows_c})
    secs.append({"title": L["s4"], "subsections": camp_secs})
    camp_of_entry = {i: names[c["id"]] for c in cs for i in c.get("entry_ids") or []}
    xref = []
    for r in rows:
        es = r["entries"]
        if not es:
            continue
        xref.append([r["code"], ", ".join(sorted({label(METHOD_LABEL, e.get("method"), lang) for e in es if e.get("method")})),
                     "; ".join(sorted({camp_of_entry.get(e["id"], L["unassigned"]) for e in es}))])
    secs.append({"title": L["s5"], "table": {"columns": [L["req"], L["method"], L["campaigns"]], "rows": xref}})
    gap_lines = []
    for r in rows:
        serious = [g for g in r["gaps"] if GAP_SEVERITY[g] != "info"]
        if serious:
            gap_lines.append(f"{r['code']}: " + " ".join(GAP_TEXT[g][lang] for g in serious))
    loose = [e for e in entries if not e.get("campaign_id") and e.get("method") and e.get("status") != "waived"]
    if loose:
        gap_lines.append(f"{L['unassigned']}: " + ", ".join(sorted({code_of.get(e['requirement_id'], '') for e in loose})))
    secs.append({"title": L["s6"], "paragraphs": gap_lines or [L["gaps_none"]]})
    return {"title": L["title"], "draft": L["draft"], "study": study_name, "assembled": assembled, "lang": lang,
            "labels": {"study": L["study"], "date": L["date"]}, "sections": secs}


def to_markdown(doc: dict) -> str:
    c = " :" if doc["lang"] == "fr" else ":"
    out = [f"# {doc['title']}: {doc['study']}" if doc["lang"] == "en" else f"# {doc['title']} : {doc['study']}", "",
           f"> **{doc['draft']}**", "", f"- {doc['labels']['study']}{c} {doc['study']}",
           f"- {doc['labels']['date']}{c} {doc['assembled']}", ""]
    for i, s in enumerate(doc["sections"], start=1):
        out += [f"## {i}. {s['title']}", ""]
        for p in s.get("paragraphs") or []:
            out += [p, ""]
        if s.get("flow"):
            out += ["```mermaid", "flowchart LR"]
            ids = {f["id"]: f"C{n}" for n, f in enumerate(s["flow"], start=1)}
            for f in s["flow"]:
                out.append(f'  {ids[f["id"]]}["{f["label"].replace(chr(34), "")}"]')
            for f in s["flow"]:
                for d in f["depends_on"]:
                    out.append(f"  {ids[d]} --> {ids[f['id']]}")
            out += ["```", ""]
            out += [f"{n}. {f['label']}" for n, f in enumerate(s["flow"], start=1)] + [""]
            if s.get("problems"):
                out += [f"- {p}" for p in s["problems"]] + [""]
        for j, sub in enumerate(s.get("subsections") or [], start=1):
            out += [f"### {i}.{j} {sub['title']}", "", "| | |", "|---|---|"]
            for k, v in sub["rows"]:
                out.append(f"| {k} | {str(v).replace('|', '/').replace(chr(10), '<br>')} |")
            out.append("")
        if s.get("table"):
            t = s["table"]
            out += ["| " + " | ".join(t["columns"]) + " |", "|" + "---|" * len(t["columns"])]
            out += ["| " + " | ".join(str(x).replace("|", "/") for x in row) + " |" for row in t["rows"]]
            out.append("")
    return "\n".join(out)


#: rows of four campaign boxes per drawing of the test flow (10 rows = 544 pt, under a LETTER frame)
FLOW_ROWS = 10


def to_pdf(doc: dict) -> bytes:
    """The draft as PDF (reportlab; Helvetica, WinAnsi-safe text as the decision log does)."""
    import io

    from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    from ..seats.decision_log import _pdf_text
    ss = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=ss["BodyText"], fontName="Helvetica", fontSize=9.5, leading=12.5)
    small = ParagraphStyle("s", parent=body, fontSize=8.5, leading=11)
    lab = ParagraphStyle("l", parent=small, fontName="Helvetica-Bold")
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=16, leading=20, alignment=0)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=15, spaceBefore=8)
    h3 = ParagraphStyle("h3", parent=ss["Heading3"], fontName="Helvetica-Bold", fontSize=10, leading=13, spaceBefore=6)
    warn = ParagraphStyle("w", parent=body, fontName="Helvetica-Bold", textColor=colors.HexColor("#7a3e00"),
                          backColor=colors.HexColor("#fff4e0"), borderPadding=5, spaceAfter=6)
    buf = io.BytesIO()
    sep = " :" if doc["lang"] == "fr" else ":"
    pdf = SimpleDocTemplate(buf, pagesize=LETTER, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                            bottomMargin=16 * mm, title=f"{doc['title']} {doc['study']}", lang=doc["lang"])
    flow: list[Any] = [Paragraph(_pdf_text(f"{doc['title']}{sep} {doc['study']}"), h1),
                       Paragraph(_pdf_text(doc["draft"]), warn),
                       Paragraph(_pdf_text(f"{doc['labels']['date']}{sep} {doc['assembled']}"), small), Spacer(1, 4)]
    width = LETTER[0] - 36 * mm
    for i, s in enumerate(doc["sections"], start=1):
        flow.append(Paragraph(_pdf_text(f"{i}. {s['title']}"), h2))
        for p in s.get("paragraphs") or []:
            flow.append(Paragraph(_pdf_text(p), body))
        if s.get("flow"):
            nodes = s["flow"]
            nodes_idx = {f["id"]: i + 1 for i, f in enumerate(nodes)}
            needs_word = "a besoin de" if doc["lang"] == "fr" else "needs"
            per_row, bw, bh, gx, gy = 4, (width - 3 * 14) / 4, 40, 14, 14
            # one drawing per FLOW_ROWS rows, so a long plan (75 campaigns: 19 rows) runs over pages
            # instead of failing as one flowable taller than the frame; arrows join boxes of one row only
            chunk = per_row * FLOW_ROWS
            for c0 in range(0, len(nodes), chunk):
                part = nodes[c0:c0 + chunk]
                rows_n = (len(part) + per_row - 1) // per_row
                d = Drawing(width, rows_n * (bh + gy) + 4)
                pos = {}
                for k, f in enumerate(part):
                    n = c0 + k
                    r, col = divmod(k, per_row)
                    x, y = col * (bw + gx), d.height - (r + 1) * (bh + gy) + gy / 2
                    pos[f["id"]] = (x, y)
                    fill = {"development": "#e8f0fb", "qualification": "#fdf1dc", "acceptance": "#e6f4ea",
                            "pre_launch": "#efe8f7", "in_orbit": "#e0f3f6"}.get(f["stage"], "#f2f2f2")
                    d.add(Rect(x, y, bw, bh, fillColor=colors.HexColor(fill), strokeColor=colors.HexColor("#555555"), strokeWidth=0.6))
                    words, lines, cur = _pdf_text(f"{n + 1}. {f['label']}").split(), [], ""
                    prev = nodes[n - 1]["id"] if n % per_row else None
                    far = [nodes_idx[x] for x in f["depends_on"] if x != prev and x in nodes_idx]
                    for w in words:
                        if len(cur) + len(w) + 1 > 30:
                            lines.append(cur)
                            cur = w
                        else:
                            cur = f"{cur} {w}".strip()
                    lines.append(cur)
                    for li, ln in enumerate(lines[:3]):
                        d.add(String(x + 3, y + bh - 10 - li * 9, ln.replace("&amp;", "&"), fontName="Helvetica", fontSize=7))
                    if far:
                        d.add(String(x + 3, y + 2.5, f"{needs_word} {', '.join(str(i) for i in far)}", fontName="Helvetica-Oblique", fontSize=6.5))
                for k, f in enumerate(part):
                    # an arrow only to the box just before, in the same row; other needs are written in the box
                    n = c0 + k
                    prev = nodes[n - 1]["id"] if n % per_row else None
                    if prev and prev in f["depends_on"]:
                        (x1, y1), (x2, _y2) = pos[prev], pos[f["id"]]
                        sx, ex, yy = x1 + bw, x2, y1 + bh / 2
                        d.add(Line(sx, yy, ex - 1, yy, strokeColor=colors.HexColor("#333333"), strokeWidth=0.8))
                        d.add(Polygon([ex, yy, ex - 4, yy + 2.5, ex - 4, yy - 2.5], fillColor=colors.HexColor("#333333"), strokeWidth=0))
                flow += [Spacer(1, 4), d]
            for p in s.get("problems") or []:
                flow.append(Paragraph(_pdf_text("• " + p), small))
        for j, sub in enumerate(s.get("subsections") or [], start=1):
            tb = Table([[Paragraph(_pdf_text(k), lab), Paragraph(_pdf_text(str(v)), small)] for k, v in sub["rows"]],
                       colWidths=[40 * mm, None])
            tb.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1.5),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                                    ("LINEBELOW", (0, -1), (-1, -1), 0.25, colors.HexColor("#bbbbbb"))]))
            flow.append(KeepTogether([Paragraph(_pdf_text(f"{i}.{j} {sub['title']}"), h3), tb]))
        if s.get("table"):
            t = s["table"]
            data = [[Paragraph(_pdf_text(c), lab) for c in t["columns"]]] + \
                   [[Paragraph(_pdf_text(str(x)), small) for x in row] for row in t["rows"]]
            tb = Table(data, colWidths=[30 * mm, 40 * mm, None], repeatRows=1)
            tb.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#bbbbbb")),
                                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee"))]))
            flow.append(tb)
        flow.append(Spacer(1, 4))

    def _page(canvas, _d):
        canvas.saveState()
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(colors.HexColor("#7a3e00"))
        canvas.drawString(18 * mm, 10 * mm, _pdf_text(doc["title"]).replace("&amp;", "&"))
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.black)
        canvas.drawRightString(LETTER[0] - 18 * mm, 10 * mm, str(canvas.getPageNumber()))
        canvas.restoreState()

    pdf.build(flow, onFirstPage=_page, onLaterPages=_page)
    return buf.getvalue()
