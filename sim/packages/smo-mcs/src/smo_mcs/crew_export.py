"""Exports of a class session (WP5): the observer's observation log and the
operator's console log, print-ready (HTML, A4) and machine-readable (JSON,
CSV), in English and International French; and the page shown outside a
person's slot.

The observation log follows WP1's template
(design/docs/orbit_north/winter2027/templates/observation_log.*.md): name,
team, position observed, operators observed; one row per timed comment with
time, card and step, what happened, what the operator did or said, effect and
tag; the tag legend; the three end-of-session questions. The console log
gives what the first-pass log and the decision log ask for: every command the
person sent (with its verification), procedure steps, alarms acknowledged,
poll answers, notes, and their own decisions and notes from their logbook.

File names follow BRIGHTSPACE_FOLDERS.md: ``ON27_W08_OBS_Familyname_Givenname``
(print to PDF from the browser) and ``ON27_W08_DL_…`` for the console log, which
is the operations-week decision log (it carries the person's logbook decisions;
integration pass, winter 2027: one file per folder, as the course pack names it).
"""
from __future__ import annotations

import csv
import io
import re
import unicodedata
from datetime import datetime, timezone
from html import escape as e
from typing import Optional

from . import crew as C

SCHEMA_OBS = "c2o.observation-log/1"
SCHEMA_CON = "c2o.console-log/1"

POS = {
    "flight_director": ("Flight Director", "Direction de vol"),
    "eps_tcs": ("Power & Thermal", "Puissance et thermique"),
    "aocs": ("Flight Dynamics (FDYN)", "Dynamique du vol (FDYN)"),
    "ttc": ("TT&C", "TT&C"),
    "payload_ops": ("Payload Operations", "Opérations charge utile"),
    "fdir_systems": ("FDIR / Systems", "FDIR / Systèmes"),
    "propulsion": ("Propulsion", "Propulsion"),
}

L = {
    "en": {
        "obs_title": "Observation log", "con_title": "Console log",
        "name": "Name", "team": "My team", "pos_obs": "Position observed",
        "ops_obs": "Operators observed", "session": "Session", "positions": "Positions",
        "time": "Time", "sim": "sim", "wall": "local", "card": "Card and step",
        "happened": "What happened (what the telemetry or the team showed)",
        "did": "What the operator did or said", "effect": "Effect", "tag": "Tag",
        "tags": "Tags", "end": "At the end of the session",
        "q1": "The moment I learned most from watching.",
        "q2": "One thing this position did that I will copy.",
        "q3": "One thing I would suggest they try differently, and why.",
        "none": "No comments in this session yet.",
        "kept": "The server keeps this session's comments and console records until {date}, then deletes them. "
                "Save this page as a PDF for your submission.",
        "print": "Print or save as PDF", "file": "Suggested file name",
        "what": "What", "position": "Position", "result": "Result",
        "acts": "Commands, procedure steps, acknowledgements and notes",
        "notes": "My decisions and notes (from my logbook)",
        "no_acts": "Nothing recorded under your name in this session.",
        "no_notes": "No logbook entries in this session.",
        "for_dl": "For the decision log: pick the decisions you took or advised, and for each say what you "
                  "saw in telemetry, the options, your choice and its result.",
        "step": "step", "role_op": "operator", "role_obs": "observer",
        "k_tc": "Command sent", "k_proc": "Procedure step", "k_proc_load": "Procedure loaded",
        "k_ack": "Alarm acknowledged", "k_gonogo": "Poll answer", "k_poll": "Poll started",
        "k_note": "Note", "k_key": "Command key", "k_breakpoint": "Breakpoint loaded",
        "k_pause": "Paused", "k_resume": "Resumed", "k_console": "Console teams changed",
        "k_policy": "Command rule changed", "k_failure": "Instructor mark",
        "garnet": "Garnet", "grey": "Grey", "unknown": "unknown",
        "gate_title": "Not your session", "gate_body": "Mission control opens for you during your timetabled slot.",
        "gate_next": "Your next session: {when}.", "gate_none": "No session of yours is planned.",
        "gate_back": "Back to the welcome page",
    },
    "fr": {
        "obs_title": "Journal d’observation", "con_title": "Journal de console",
        "name": "Nom", "team": "Mon équipe", "pos_obs": "Poste observé",
        "ops_obs": "Opérateurs observés", "session": "Séance", "positions": "Postes",
        "time": "Heure", "sim": "sim.", "wall": "locale", "card": "Fiche et étape",
        "happened": "Ce qui s’est passé (ce que la télémesure ou l’équipe a montré)",
        "did": "Ce que l’opérateur a fait ou dit", "effect": "Effet", "tag": "Étiquette",
        "tags": "Étiquettes", "end": "À la fin de la séance",
        "q1": "Le moment où j’ai le plus appris en regardant.",
        "q2": "Une chose que ce poste a faite et que je reprendrai.",
        "q3": "Une chose que je leur suggérerais d’essayer autrement, et pourquoi.",
        "none": "Aucun commentaire dans cette séance pour l’instant.",
        "kept": "Le serveur conserve les commentaires et les relevés de console de cette séance jusqu’au {date}, "
                "puis les supprime. Enregistrez cette page en PDF pour votre remise.",
        "print": "Imprimer ou enregistrer en PDF", "file": "Nom de fichier suggéré",
        "what": "Quoi", "position": "Poste", "result": "Résultat",
        "acts": "Télécommandes, étapes de procédure, acquittements et notes",
        "notes": "Mes décisions et notes (de mon journal de bord)",
        "no_acts": "Rien n’est enregistré à votre nom dans cette séance.",
        "no_notes": "Aucune entrée de journal de bord dans cette séance.",
        "for_dl": "Pour le journal de décisions : choisissez les décisions que vous avez prises ou "
                  "conseillées et, pour chacune, indiquez ce que vous avez vu en télémesure, les options, "
                  "votre choix et son résultat.",
        "step": "étape", "role_op": "opérateur", "role_obs": "observateur",
        "k_tc": "Télécommande envoyée", "k_proc": "Étape de procédure", "k_proc_load": "Procédure chargée",
        "k_ack": "Alarme acquittée", "k_gonogo": "Réponse au scrutin", "k_poll": "Scrutin lancé",
        "k_note": "Note", "k_key": "Clé de commande", "k_breakpoint": "Point de reprise chargé",
        "k_pause": "Pause", "k_resume": "Reprise", "k_console": "Équipes en console modifiées",
        "k_policy": "Règle de commande modifiée", "k_failure": "Marque de l’enseignant",
        "garnet": "Grenat", "grey": "Gris", "unknown": "inconnue",
        "gate_title": "Ce n’est pas votre séance",
        "gate_body": "Le contrôle de mission s’ouvre pour vous pendant votre créneau à l’horaire.",
        "gate_next": "Votre prochaine séance : {when}.", "gate_none": "Aucune séance n’est prévue pour vous.",
        "gate_back": "Retour à la page d’accueil",
    },
}

_FR_MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
              "septembre", "octobre", "novembre", "décembre"]


def _toronto(dt: datetime) -> datetime:
    from zoneinfo import ZoneInfo
    return dt.astimezone(ZoneInfo("America/Toronto"))


def fmt_date(iso: Optional[str], lang: str) -> str:
    d = C._parse(iso)
    if d is None:
        return ""
    d = _toronto(d)
    if lang == "fr":
        return f"{d.day} {_FR_MONTHS[d.month - 1]} {d.year}"
    return d.strftime("%d %B %Y").lstrip("0")


def fmt_wall(iso: Optional[str]) -> str:
    d = C._parse(iso)
    return _toronto(d).strftime("%H:%M:%S") if d else ""


def fmt_sim(ts) -> str:
    try:
        return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%H:%M:%S UTC")
    except (TypeError, ValueError, OSError):
        return ""


def pos_label(p: str, lang: str) -> str:
    v = POS.get(p)
    return v[1 if lang == "fr" else 0] if v else p


def team_label(t: Optional[str], lang: str) -> str:
    return L[lang].get(t or "", "") if t else ""


def card_text(card: Optional[dict], lang: str) -> str:
    if not card:
        return ""
    proc = card.get("procedure") or ""
    st = card.get("step")
    s = proc
    if st is not None and st != "" and int(st) >= 0:
        s += f", {L[lang]['step']} {int(st) + 1}"
    if card.get("step_text"):
        s += f": {card['step_text']}"
    return s


def _ascii(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "", s.title()) or "Name"


def _week(slot: Optional[dict]) -> str:
    m = re.match(r"w(\d{1,2})", str((slot or {}).get("id") or ""))
    return f"W{int(m.group(1)):02d}" if m else "Wxx"


def _person_names(hub, pid: str, fallback: str) -> tuple[str, str]:
    crew = hub.crew_for(pid, instructor=False) if hub.source is not None else {}
    p = (crew or {}).get("person") or {}
    if p.get("family"):
        return p.get("given", ""), p["family"]
    parts = (fallback or "").split()
    return (" ".join(parts[:-1]), parts[-1]) if len(parts) > 1 else (fallback, "")


def file_name(doc: dict, kind: str, lang: str) -> str:
    code = "OBS" if kind == "observation" else "DL"
    return f"ON27_{doc.get('week', 'Wxx')}_{code}_{_ascii(doc.get('family', ''))}_{_ascii(doc.get('given', ''))}"


def _operators_of(hub, slot: Optional[dict], team: Optional[str], position: str) -> list[str]:
    if hub.source is None or not slot or not team:
        return []
    cls = (hub.source.snapshot().get("classes") or {}).get(slot.get("class")) or {}
    ids = (((cls.get("ops") or {}).get(team) or {}).get(position) or {}).get("operators", [])
    names = {p["id"]: f"{p.get('given', '')} {p.get('family', '')}".strip() for p in cls.get("people") or []}
    return [names.get(i, i) for i in ids]


def observation_doc(hub, s: C.Session, *, pid: str, name: str, crew: dict, comments: list[dict]) -> dict:
    slot = s.meta.get("slot")
    given, family = _person_names(hub, pid, name)
    observed = sorted({(c.get("observed_team"), c.get("position")) for c in comments if c.get("position")})
    seats = [x for x in crew.get("seats", []) if x["role"] == "observer"]
    if not observed:
        observed = [(x["team"], x["position"]) for x in seats]
    return {
        "schema": SCHEMA_OBS, "session": s.key, "title": s.meta.get("title"),
        "date": (slot or {}).get("date"), "week": _week(slot), "delete_after": s.meta.get("delete_after"),
        "name": name, "given": given, "family": family, "team": crew.get("team"),
        "observed": [{"team": t, "position": p, "operators": _operators_of(hub, slot, t, p)}
                     for t, p in observed],
        "tags": {k: {"en": v[0], "fr": v[1]} for k, v in C.TAG_LABELS.items()},
        "comments": [{k: c.get(k) for k in ("id", "wall", "sim", "card", "phase", "position",
                                            "observed_team", "happened", "did", "effect", "tag")}
                     for c in sorted(comments, key=lambda c: c["wall"])],
    }


def console_doc(hub, s: C.Session, *, pid: str, name: str, crew: dict, logbook: list[dict]) -> dict:
    slot = s.meta.get("slot")
    given, family = _person_names(hub, pid, name)
    acts = [a for a in s.acts if a.get("by") == pid]
    verif = {}
    try:
        for row in list(getattr(hub, "verification_rows", lambda: [])()):
            verif[row.get("seq")] = row
    except Exception:  # noqa: BLE001
        verif = {}
    rows = []
    for a in acts:
        d = dict(a.get("detail") or {})
        if a.get("kind") == "tc" and d.get("seq") in verif:
            v = verif[d["seq"]]
            d["state"] = v.get("state")
            if v.get("error_text"):
                d["error"] = v.get("error_text")
        rows.append({"wall": a.get("wall"), "sim": a.get("sim"), "kind": a.get("kind"),
                     "position": a.get("position"), "team": a.get("team"), "role": a.get("role"),
                     "detail": d})
    pos = sorted({a.get("position") for a in acts if a.get("position")})
    return {"schema": SCHEMA_CON, "session": s.key, "title": s.meta.get("title"),
            "date": (slot or {}).get("date"), "week": _week(slot), "delete_after": s.meta.get("delete_after"),
            "name": name, "given": given, "family": family, "team": crew.get("team"),
            "positions": pos or [x["position"] for x in crew.get("seats", []) if x["role"] == "operator"],
            "records": rows, "logbook": logbook}


def act_text(r: dict, lang: str) -> tuple[str, str]:
    """(what, result) of one console record, in the language."""
    T = L[lang]
    k, d = r.get("kind"), r.get("detail") or {}
    what = T.get(f"k_{k}", k or "")
    if k == "tc":
        what += f": {d.get('command', '')}"
        if d.get("seq") is not None:
            what += f" (#{d['seq']})"
        res = d.get("state") or ""
        if d.get("error"):
            res += f" ({d['error']})"
        return what, res
    if k in ("proc", "proc_load"):
        what += f": {d.get('procedure', '')}"
        if d.get("step") is not None and d.get("step") != "":
            what += f", {T['step']} {int(d['step']) + 1}"
        if d.get("step_text"):
            what += f": {d['step_text']}"
        return what, str(d.get("result") or d.get("action") or "")
    if k == "ack":
        return f"{what}: {d.get('label') or d.get('alarm') or ''}", ""
    if k in ("gonogo", "poll"):
        return f"{what}: {d.get('label', '')}", str(d.get("response") or "")
    if k == "note":
        return f"{what}: {d.get('text', '')}", ""
    if k in ("breakpoint", "failure"):
        return f"{what}: {d.get('label', '')}", ""
    return what, ""


# ── HTML ──────────────────────────────────────────────────────────────

_CSS = """
*{box-sizing:border-box}body{font:11pt/1.4 "IBM Plex Sans",system-ui,sans-serif;color:#111;background:#fff;margin:24px}
h1{font-size:18pt;margin:0 0 4px}h2{font-size:12pt;margin:18px 0 6px}
.meta{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px 24px;margin:8px 0 12px}
.meta div b{font-weight:600}
table{width:100%;border-collapse:collapse;font-size:9.5pt}
th,td{border:1px solid #666;padding:4px 6px;vertical-align:top;text-align:left}
th{background:#eee;font-weight:600}
td.t{white-space:nowrap;font-family:"IBM Plex Mono",ui-monospace,monospace}
.tag{font-weight:700}
.legend{font-size:9.5pt}
.q{border:1px solid #666;min-height:60px;margin:4px 0 10px;padding:6px}
.note{font-size:9pt;color:#333;border-left:3px solid #666;padding-left:8px;margin-top:16px}
.bar{display:flex;gap:12px;align-items:center;margin-bottom:12px;font-size:10pt}
button{font:inherit;padding:4px 10px;border:1px solid #333;background:#fff;color:#111;border-radius:3px;cursor:pointer}
button:focus-visible{outline:2px solid #1a56db;outline-offset:2px}
@page{size:A4 landscape;margin:12mm}
@media print{.bar{display:none}body{margin:0}}
"""


def _page(title: str, body: str, lang: str) -> str:
    return (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title><style>{_CSS}</style></head><body><main>{body}</main></body></html>')


def _bar(doc: dict, kind: str, lang: str) -> str:
    T = L[lang]
    return (f'<div class="bar"><button type="button" onclick="window.print()">{e(T["print"])}</button>'
            f'<span>{e(T["file"])}{_colon(lang)}<code>{e(file_name(doc, kind, lang))}.pdf</code></span></div>')


def observation_html(doc: dict, lang: str) -> str:
    T = L[lang]
    obs = doc.get("observed") or []
    pos_txt = "; ".join(f"{pos_label(o['position'], lang)} ({team_label(o['team'], lang)})" for o in obs)
    ops_txt = "; ".join(", ".join(o.get("operators") or []) for o in obs if o.get("operators"))
    rows = "".join(
        f'<tr><td class="t">{e(fmt_wall(c["wall"]))}<br>{e(fmt_sim(c.get("sim")))}</td>'
        f'<td>{e(card_text(c.get("card"), lang))}</td><td>{e(c.get("happened") or "")}</td>'
        f'<td>{e(c.get("did") or "")}</td><td>{e(c.get("effect") or "")}</td>'
        f'<td class="tag" title="{e(C.TAG_LABELS[c["tag"]][1 if lang == "fr" else 0])}">{e(c["tag"])}</td></tr>'
        for c in doc.get("comments") or [])
    if not rows:
        rows = f'<tr><td colspan="6">{e(T["none"])}</td></tr>'
    legend = "; ".join(f'<b>{k}</b> {e(v[1 if lang == "fr" else 0])}' for k, v in C.TAG_LABELS.items())
    sess = f'{doc.get("title", {}).get(lang) if isinstance(doc.get("title"), dict) else (doc.get("title") or doc.get("session"))}'
    body = (_bar(doc, "observation", lang) +
            f'<h1>{e(T["obs_title"])}</h1>'
            f'<div class="meta"><div><b>{e(T["name"])}</b>{_colon(lang)}{e(doc.get("name", ""))}</div>'
            f'<div><b>{e(T["team"])}</b>{_colon(lang)}{e(team_label(doc.get("team"), lang))}</div>'
            f'<div><b>{e(T["pos_obs"])}</b>{_colon(lang)}{e(pos_txt)}</div>'
            f'<div><b>{e(T["ops_obs"])}</b>{_colon(lang)}{e(ops_txt)}</div>'
            f'<div><b>{e(T["session"])}</b>{_colon(lang)}{e(sess)}, {e(fmt_date(doc.get("date") and doc["date"] + "T12:00:00Z", lang))}</div></div>'
            f'<table><caption class="legend" style="text-align:left;caption-side:bottom;padding-top:6px">'
            f'{e(T["tags"])}{_colon(lang)}{legend}</caption><thead><tr>'
            f'<th scope="col">{e(T["time"])} ({e(T["wall"])} / {e(T["sim"])})</th><th scope="col">{e(T["card"])}</th>'
            f'<th scope="col">{e(T["happened"])}</th><th scope="col">{e(T["did"])}</th>'
            f'<th scope="col">{e(T["effect"])}</th><th scope="col">{e(T["tag"])}</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>'
            f'<h2>{e(T["end"])}</h2>'
            + "".join(f'<p>{i}. {e(T[q])}</p><div class="q"></div>' for i, q in enumerate(("q1", "q2", "q3"), 1))
            + f'<p class="note">{e(T["kept"].format(date=fmt_date(doc.get("delete_after"), lang)))}</p>')
    return _page(f'{T["obs_title"]}: {doc.get("name", "")}', body, lang)


def _colon(lang: str) -> str:
    return "&nbsp;: " if lang == "fr" else ": "


def console_html(doc: dict, lang: str) -> str:
    T = L[lang]
    rows = []
    for r in doc.get("records") or []:
        what, res = act_text(r, lang)
        role = T["role_op"] if r.get("role") == "operator" else (T["role_obs"] if r.get("role") == "observer" else "")
        rows.append(f'<tr><td class="t">{e(fmt_wall(r.get("wall")))}<br>{e(fmt_sim(r.get("sim")))}</td>'
                    f'<td>{e(pos_label(r.get("position") or "", lang))}{(" (" + e(role) + ")") if role else ""}</td>'
                    f'<td>{e(what)}</td><td>{e(res)}</td></tr>')
    acts = "".join(rows) or f'<tr><td colspan="4">{e(T["no_acts"])}</td></tr>'
    notes = "".join(f'<tr><td class="t">{e(fmt_wall(n.get("ts")))}<br>{e(fmt_sim(n.get("sim_ts")) if n.get("sim_ts") else "")}</td>'
                    f'<td>{e(n.get("kind") or "")}</td><td colspan="2">{e(n.get("text") or "")}</td></tr>'
                    for n in doc.get("logbook") or []) or f'<tr><td colspan="4">{e(T["no_notes"])}</td></tr>'
    sess = doc.get("title", {}).get(lang) if isinstance(doc.get("title"), dict) else (doc.get("title") or doc.get("session"))
    pos_txt = ", ".join(pos_label(p, lang) for p in doc.get("positions") or [])
    head = (f'<tr><th scope="col">{e(T["time"])} ({e(T["wall"])} / {e(T["sim"])})</th>'
            f'<th scope="col">{e(T["position"])}</th><th scope="col">{e(T["what"])}</th>'
            f'<th scope="col">{e(T["result"])}</th></tr>')
    body = (_bar(doc, "console", lang) + f'<h1>{e(T["con_title"])}</h1>'
            f'<div class="meta"><div><b>{e(T["name"])}</b>{_colon(lang)}{e(doc.get("name", ""))}</div>'
            f'<div><b>{e(T["team"])}</b>{_colon(lang)}{e(team_label(doc.get("team"), lang))}</div>'
            f'<div><b>{e(T["positions"])}</b>{_colon(lang)}{e(pos_txt)}</div>'
            f'<div><b>{e(T["session"])}</b>{_colon(lang)}{e(sess or "")}, {e(fmt_date(doc.get("date") and doc["date"] + "T12:00:00Z", lang))}</div></div>'
            f'<h2>{e(T["acts"])}</h2><table><thead>{head}</thead><tbody>{acts}</tbody></table>'
            f'<h2>{e(T["notes"])}</h2><table><tbody>{notes}</tbody></table>'
            f'<p class="note">{e(T["for_dl"])}</p>'
            f'<p class="note">{e(T["kept"].format(date=fmt_date(doc.get("delete_after"), lang)))}</p>')
    return _page(f'{T["con_title"]}: {doc.get("name", "")}', body, lang)


def to_csv(doc: dict, kind: str, lang: str) -> str:
    T = L[lang]
    buf = io.StringIO()
    w = csv.writer(buf)
    if kind == "observation":
        w.writerow(["wall_time", "sim_time", "card", "position", "observed_team", "happened", "did",
                    "effect", "tag"])
        for c in doc.get("comments") or []:
            w.writerow([c.get("wall"), fmt_sim(c.get("sim")), card_text(c.get("card"), lang),
                        c.get("position"), c.get("observed_team"), c.get("happened"), c.get("did"),
                        c.get("effect"), c.get("tag")])
    else:
        w.writerow(["wall_time", "sim_time", "position", "role", "kind", "what", "result"])
        for r in doc.get("records") or []:
            what, res = act_text(r, lang)
            w.writerow([r.get("wall"), fmt_sim(r.get("sim")), r.get("position"), r.get("role"),
                        r.get("kind"), what, res])
    del T
    return buf.getvalue()


def gate_page(crew: dict, request) -> str:
    """Shown on the operations hosts outside a person's slot when the setting is ``blocked``."""
    lang = (request.query.get("lang") or request.cookies.get("c2o_lang") or "")[:2]
    if lang not in ("en", "fr"):
        al = (request.headers.get("Accept-Language") or "").lower()
        lang = "fr" if al.startswith("fr") else "en"
    T = L[lang]
    nxt = crew.get("next")
    if nxt:
        title = (nxt.get("title") or {}).get(lang) if isinstance(nxt.get("title"), dict) else ""
        when = f"{fmt_date(nxt.get('starts_at'), lang)}, {nxt.get('start')} to {nxt.get('end')}" if lang == "en" \
            else f"{fmt_date(nxt.get('starts_at'), lang)}, de {nxt.get('start')} à {nxt.get('end')}"
        line = T["gate_next"].format(when=when + (f" ({title})" if title else ""))
    else:
        line = T["gate_none"]
    host = request.url.host or ""
    parts = host.split(".")
    is_ip = host.replace(".", "").isdigit() or ":" in host
    back = f"https://app.{'.'.join(parts[1:])}/" if len(parts) >= 3 and not is_ip else "/"
    body = (f'<h1>{e(T["gate_title"])}</h1><p>{e(T["gate_body"])}</p><p>{e(line)}</p>'
            f'<p><a href="{e(back)}">{e(T["gate_back"])}</a></p>')
    return _page(T["gate_title"], body, lang)
