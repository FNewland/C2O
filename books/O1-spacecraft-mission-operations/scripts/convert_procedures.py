#!/usr/bin/env python3
"""Convert the EOSAT-1 simulator procedures into Book 2 card YAML.

    python3 scripts/convert_procedures.py            # all 70 -> cards/<ID>.yaml, review/T1_conversion.md
    python3 scripts/convert_procedures.py CTG-001    # one card
    python3 scripts/convert_procedures.py --check    # parse only, print stats, write nothing

Reads (never writes) sim/configs/eosat1/:
  procedures/procedure_index.yaml           IDs, titles, positions, order
  procedures/<family>/<file>.md             English procedure
  i18n/fr/procedures/<family>/<file>.md     French procedure (paired section by section)
  telemetry/parameters.yaml, hk_structures.yaml, commands/tc_catalog.yaml, mcs/limits.yaml,
  i18n/fr/db.yaml                           names, labels, red lines, French labels

The schema is in cards/SCHEMA.md. The conversion is mechanical and faithful: it
re-files the procedure text into card fields, removes hex parameter IDs, SIDs and
function IDs (names are kept), rewrites PUS references as TC[s,st] / TM[s,st], and
flags what it could not map. It does not shorten or rewrite operational text; the
card agents do that, using the flags in each card's `review` block.

Each card is written with `generated: true`. Once a card agent edits a card it must
set `generated: false`; the converter then refuses to overwrite it (use --force).
"""
from __future__ import annotations

import argparse
import collections
import pathlib
import re
import subprocess
import sys
from dataclasses import dataclass, field

import yaml

OPS = pathlib.Path(__file__).resolve().parents[1]
REPO = OPS.parents[1]
CFG = REPO / "sim" / "configs" / "eosat1"
PROC = CFG / "procedures"
PROC_FR = CFG / "i18n" / "fr" / "procedures"
CARDS = OPS / "cards"
REVIEW = OPS / "review"

FAMILY = {"leop": "LEOP", "commissioning": "COM", "nominal": "NOM", "contingency": "CTG", "emergency": "EMG"}
PHASE = {"LEOP": ("LEOP", "LEOP"), "COM": ("Commissioning", "Mise en service"),
         "NOM": ("Routine operations", "Exploitation courante"), "CTG": ("Any", "Toute phase"),
         "EMG": ("Any", "Toute phase"), "EOL": ("End of life", "Fin de vie")}
# provisional console call-signs; Ch 4 owns the canonical position table
POS_ORDER = ["flight_director", "eps_tcs", "aocs", "ttc", "payload_ops", "fdir_systems", "propulsion"]


# =========================================================================== reference data
def _y(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


INDEX = _y("procedures/procedure_index.yaml")["procedures"]
BY_ID = {p["id"]: p for p in INDEX}
PARAMS = {p["name"]: p for p in _y("telemetry/parameters.yaml")["parameters"]}
PARAM_BY_HEX = {int(p["id"]): p["name"] for p in PARAMS.values()}
SIDS = {s["sid"]: s["name"] for s in _y("telemetry/hk_structures.yaml")["structures"]}
TCS = {c["name"]: c for c in _y("commands/tc_catalog.yaml")["commands"]}
TC_PAIRS = {(c["service"], c["subtype"]) for c in TCS.values()}
LIMITS = {}
for _l in _y("mcs/limits.yaml")["limits"]:
    if _l["param_id"] in PARAM_BY_HEX:
        LIMITS[PARAM_BY_HEX[_l["param_id"]]] = _l
_DB = _y("i18n/fr/db.yaml")["entries"]
FRDB = {e["key"]: e.get("fr") for e in _DB}
ENDB = {e["key"]: e.get("en") for e in _DB}
EVENTS = {}
try:
    for _e in _y("events/event_catalog.yaml").get("events", []):
        EVENTS[int(_e["id"])] = _e["name"]
except Exception:
    pass

SID_LABEL = {1: ("EPS", "EPS"), 2: ("AOCS", "AOCS"), 3: ("TCS", "TCS"), 4: ("platform", "plateforme"),
             5: ("payload", "charge utile"), 6: ("TT&C", "TT&C"), 7: ("AOCS determination", "détermination AOCS"),
             8: ("EPS power-management", "gestion de puissance EPS"), 9: ("propulsion", "propulsion"),
             11: ("beacon", "balise"), 12: ("GPS navigation", "navigation GPS")}

LEOP_ORDER = ["LEOP-001", "LEOP-002", "LEOP-004", "LEOP-007", "LEOP-005", "LEOP-006", "LEOP-003", "COM-001"]

# section titles (EN) -> role
SEC = {
    "purpose": "purpose", "objective": "purpose",
    "prerequisites": "prereq", "entry criteria": "prereq",
    "required telemetry": "tlm", "required commands": "cmds",
    "procedure steps": "steps",
    "off-nominal handling": "offnom", "contingency": "offnom", "deviations": "offnom",
    "post-conditions": "post", "exit state": "exit", "verification criteria": "verif", "exit criteria": "exit",
    "trigger conditions (any two or more)": "trigger",
}
HEADER_FR = {"Sous-système": "Subsystem", "Phase": "Phase", "Révision": "Revision", "Approuvé par": "Approved",
             "État d'entrée": "Entry state", "Catégorie": "Category", "Poste responsable": "Position Lead",
             "Postes associés": "Cross-Position", "Difficulté": "Difficulty", "Durée": "Duration"}
# step-level labels
L_TC = {"TC"}
L_VERIFY = {"Verify", "Monitor", "Check", "Evaluate", "Trend", "Track", "Expected", "Verify (after any abort)",
            "Pre-eclipse check", "Status", "Progress"}
L_ACTION = {"Action", "Record", "Log", "Notify", "Plan", "Sequence", "Wait", "Timing", "Timeout", "Duration",
            "Condition", "Trigger", "Stations", "Radar", "Gate", "Next", "Objective"}
L_CAUTION = {"Caution", "CAUTION", "Critical", "Flag"}
L_NOTE = {"Note", "Rationale", "Effect"}
L_DROP = {"Wire", "LABEL"}
LABEL_FR = {"Surveiller": "Monitor", "Évaluer": "Evaluate", "Contrôler": "Check", "Consigner": "Record",
            "Condition": "Condition", "Tendance": "Trend", "Signaler": "Flag", "Critique": "Critical",
            "Justification": "Rationale", "Déclencheur": "Trigger", "Attention": "Caution", "ATTENTION": "CAUTION",
            "Attendu": "Expected", "Effet": "Effect", "Délai maximal": "Timeout", "Chronologie": "Timing",
            "Séquence": "Sequence", "Suivre": "Track", "Suite": "Next", "Statut": "Status", "Octets émis": "Wire",
            "Durée": "Duration", "PROCÉDURE SUIVANTE": "NEXT"}


# =========================================================================== parsing
@dataclass
class Item:
    kind: str           # field | check | bullet | para | table | hr
    label: str = ""
    text: str = ""
    rows: list = field(default_factory=list)


@dataclass
class Sec:
    title: str
    level: int
    items: list = field(default_factory=list)
    subs: list = field(default_factory=list)


@dataclass
class Doc:
    h1: str = ""
    header: list = field(default_factory=list)     # [(label, text)]
    secs: list = field(default_factory=list)
    next_line: str = ""


FIELD_RE = re.compile(r"^\*\*([^*]{1,60}?)\s*:\s*\*\*\s*(.*)$")


def parse(path: pathlib.Path) -> Doc:
    d = Doc()
    cur_items = None        # list we append to
    last: Item | None = None
    in_header = True
    sec2 = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if line.startswith("# ") and not d.h1:
            d.h1 = line[2:].strip()
            continue
        m = re.match(r"^(#{2,4})\s+(.*)$", line)
        if m:
            in_header = False
            lvl = len(m.group(1))
            s = Sec(m.group(2).strip(), lvl)
            if lvl == 2 or sec2 is None:
                d.secs.append(s)
                sec2 = s
            else:
                sec2.subs.append(s)
            cur_items, last = s.items, None
            continue
        if not line.strip():
            last = None if (last and last.kind in ("para",)) else last
            if last and last.kind == "table":
                last = None
            continue
        fm = FIELD_RE.match(line.strip())
        if in_header:
            if fm:
                d.header.append([fm.group(1).strip(), fm.group(2).strip()])
            elif d.header:
                d.header[-1][1] += " " + line.strip()
            continue
        if fm and fm.group(1).strip() in ("NEXT", "PROCÉDURE SUIVANTE", "Next"):
            if fm.group(1).strip() != "Next" or cur_items is None:
                d.next_line = fm.group(2).strip()
                continue
        if cur_items is None:
            continue
        st = line.strip()
        if st.startswith(">"):
            body = st.lstrip("> ").strip()
            if last is not None and last.kind == "quote":
                last.text += " " + body
            else:
                last = Item("quote", text=body)
                cur_items.append(last)
        elif fm:
            last = Item("field", fm.group(1).strip(), fm.group(2).strip())
            cur_items.append(last)
        elif st.startswith("- [ ]") or st.startswith("- [x]"):
            last = Item("check", text=st[5:].strip())
            cur_items.append(last)
        elif re.match(r"^([-*]|\d+\.)\s+", st) and not line.startswith("      "):
            last = Item("bullet", text=re.sub(r"^([-*]|\d+\.)\s+", "", st))
            cur_items.append(last)
        elif st.startswith("|"):
            cells = [c.strip() for c in st.strip("|").split("|")]
            if last is None or last.kind != "table":
                last = Item("table")
                cur_items.append(last)
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                last.rows.append(cells)
        elif re.fullmatch(r"-{3,}|\*{3,}", st):
            last = None
        else:
            if last is not None and last.kind in ("field", "check", "bullet", "para"):
                last.text += " " + st
            else:
                last = Item("para", text=st)
                cur_items.append(last)
    return d


# =========================================================================== cleaning
FLAGS: list = []        # per-card flags, reset per card


def flag(kind, msg):
    FLAGS.append(f"{kind}: {msg}")


def pus(s, t):
    return f"TC[{s},{t}]" if (int(s), int(t)) in TC_PAIRS else f"TM[{s},{t}]"


def sid_name(n, lang):
    n = int(n)
    lab = SID_LABEL.get(n, (SIDS.get(n, f"SID {n}"),) * 2)
    return f"{lab[0]} HK" if lang == "en" else f"HK {lab[1]}"


def _sid_list(m, lang):
    nums = re.findall(r"\d+", m.group(0))
    names = [sid_name(n, lang) for n in nums]
    if len(names) == 1:
        return names[0]
    j = " and " if lang == "en" else " et "
    return ", ".join(names[:-1]) + j + names[-1]


def clean(text: str | None, lang: str = "en") -> str | None:
    if text is None:
        return None
    s = text
    # remove wire bytes and code / file references
    s = re.sub(r"\s*\((?:[^()]|\([^()]*\))*?(?:\.ya?ml|\.py|::|docs/)(?:[^()]|\([^()]*\))*\)", "", s)
    if re.search(r"`[^`]*(\.ya?ml|\.py|::)[^`]*`", s):
        flag("code-ref", re.search(r"`[^`]*(\.ya?ml|\.py|::)[^`]*`", s).group(0))
        s = re.sub(r"`[^`]*(\.ya?ml|\.py|::)[^`]*`(\s*`[^`]*`)?", "", s)
    s = re.sub(r"\s*(See|Voir)\s+`?docs/[^.]*\.(?:md)?`?[^.]*\.", "", s)
    # PUS service/subtype references
    s = re.sub(r"\s*\((?:Service|service)\s*(\d+),\s*(?:Subtype|sous-type)\s*(\d+)(?:,\s*func(?:_id)?\s*\d+)?\)", "", s)
    s = re.sub(r"\b(?:Service|service)\s*(\d+),\s*(?:Subtype|sous-type)\s*(\d+)",
               lambda m: pus(m.group(1), m.group(2)), s)
    s = re.sub(r"\bS(\d{1,2})\.(\d{1,3})\b", lambda m: pus(m.group(1), m.group(2)), s)
    s = re.sub(r"\bS(\d{1,2})\b(?=\s|[,.;)])", lambda m: f"service {m.group(1)}", s)
    # function ids
    s = re.sub(r",?\s*\bfunc(?:_id)?[ =]?\d+\b,?", "", s)
    s = re.sub(r"\(\s*,\s*", "(", s).replace("()", "")
    # SIDs
    sid_pat = r"\b(?:HK\s+)?SIDs?(?:\s+HK)?\s+\d+(?:\s*(?:\([A-Za-zé ]+\))?\s*(?:,|and|et|/|ou|or)\s*\d+)*"
    s = re.sub(r"\(" + sid_pat + r"(?:[^)]*)\)", lambda m: "(" + _sid_list(re.match(sid_pat, m.group(0)[1:]), lang) +
               m.group(0)[1 + len(re.match(sid_pat, m.group(0)[1:]).group(0)):], s)
    s = re.sub(sid_pat, lambda m: _sid_list(m, lang), s)
    s = re.sub(r"\bsid\s*=\s*(\d+)", lambda m: sid_name(m.group(1), lang), s)
    s = re.sub(r"\b(EPS|AOCS|TCS|TT&C|platform|payload|beacon|propulsion) HK \((EPS|AOCS|TCS|TTC|TT&C|Platform|Payload|Beacon|PROP|OBDH[^)]*)\)", r"\1 HK", s, flags=re.I)
    # hex ids: parameter ranges, parameter ids, event ids
    s = re.sub(r"\s*\(0x[0-9A-Fa-f]{3,4}\s*[-–]\s*0x[0-9A-Fa-f]{3,4}\)", "", s)
    s = re.sub(r"\s*\(0x[0-9A-Fa-f]{3,4}(?:,\s*0x[0-9A-Fa-f]{3,4})*\)", "", s)
    s = re.sub(r"\b0x[0-9A-Fa-f]{3,4}\s*[-–]\s*0x[0-9A-Fa-f]{3,4}\b", "", s)
    s = re.sub(r"`?\b0x[0-9A-Fa-f]{4}\b`?\s+(?=`?[A-Z][A-Z0-9_]{3,})", "", s)       # 0x0305 BOOT_FAILURE
    s = re.sub(r"\b(events?|événements?|évènements?)\s+`?0x([0-9A-Fa-f]{4})`?",
               lambda m: f"{m.group(1)} {EVENTS[int(m.group(2), 16)]}" if int(m.group(2), 16) in EVENTS else m.group(0), s)
    s = re.sub(r"\bparam_id\s*=\s*0x([0-9A-Fa-f]{4})\b",
               lambda m: PARAM_BY_HEX.get(int(m.group(1), 16), m.group(0)), s)
    def _hex(m):
        v = int(m.group(1), 16)
        before = s_[max(0, m.start() - 14):m.start()].lower()
        if re.search(r"=\s*$|code|error|erreur|refus|reject|tm\[1,8\]", before):
            return m.group(0)
        name = PARAM_BY_HEX.get(v)
        if not name:
            return m.group(0)
        if name in s_[max(0, m.start() - 70):m.start()]:
            return ""
        return f"`{name}`"
    s_ = s
    s = re.sub(r"`?\b0x([0-9A-Fa-f]{4})\b`?", _hex, s_)
    s = re.sub(r"\(\s*[,/;]\s*", "(", s)
    s = re.sub(r"\s*[,/;]\s*\)", ")", s)
    s = re.sub(r"(,\s*){2,}", ", ", s)
    s = re.sub(r"\s*\(\s*\)", "", s)
    if re.search(r"\b0x[0-9A-Fa-f]{2,4}\b", s):
        for h in re.findall(r"\b0x[0-9A-Fa-f]{2,4}\b", s):
            flag("hex-left", h)
    # typography
    s = re.sub(r"\s*---\s*", " — ", s)
    s = re.sub(r"(?<=\d)\s*deg-?C\b", " °C", s)
    s = re.sub(r"(?<=\d)\s*deg\b(?!/)", "°", s)
    s = s.replace("+/-", "±").replace("<=", "≤").replace(">=", "≥").replace("->", "→").replace("!=", "≠")
    s = re.sub(r"(?<![\w~])~\s?(?=\d)", "about " if lang == "en" else "environ ", s)
    s = re.sub(r"(?<=\d)(s|ms|min|V|W|dB|dBm|Hz|kHz|MHz|bps|kbps|Wh|rpm|Nms|mNms)\b", r" \1", s)
    s = re.sub(r"(?<=\d) (s|ms|min|V|W|dB|dBm|Hz|kHz|MHz|bps|kbps|Wh|rpm|Nms|mNms|°C|%|deg/s|bar|km|kg|N)(?=\W|$)", "\u00a0\\1", s)
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(r"\s+([,.;:)])", r"\1", s) if lang == "en" else re.sub(r"\s+([,.)])", r"\1", s)
    s = re.sub(r"\(\s*\)", "", s).strip()
    if re.search(r"\bSIDs?\b|sid\s*=", s):
        flag("sid-word", "the word SID (no number) left in the text: reword as housekeeping report")
    for ui in ("top bar", "button", " tab ", "page (ground)", "barre supérieure", "onglet"):
        if ui in s:
            flag("ui-ref", ui.strip())
    return s


def bi(en, fr):
    return {"en": clean(en, "en"), "fr": clean(fr, "fr") if fr is not None else None}


def words(s):
    return len(re.findall(r"\w+", s or ""))


def sentences(s):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý`])", s.strip())
    return [p for p in parts if p]


# =========================================================================== pairing helpers
def pair_items(en_items, fr_items, where):
    """Yield (en_item, fr_item|None); flag a mismatch."""
    if fr_items is None:
        return [(e, None) for e in en_items]
    if len(en_items) != len(fr_items) or any(a.kind != b.kind for a, b in zip(en_items, fr_items)):
        flag("fr-mismatch", f"{where}: EN {len(en_items)} items, FR {len(fr_items)}; FR dropped for this block")
        return [(e, None) for e in en_items]
    return list(zip(en_items, fr_items))


def fr_label(lbl):
    return LABEL_FR.get(lbl, lbl)


# =========================================================================== card build
CARD_REF = re.compile(r"\b(LEOP|COM|NOM|CTG|EMG|EOL)-\d{3}\b")


def positions_for(entry):
    req = entry.get("required_positions", [])
    lead = None
    roles = entry.get("position_roles", {})
    non_fd = [p for p in req if p != "flight_director"]
    if non_fd:
        lead = non_fd[0]
    else:
        lead = "flight_director"
    support = [p for p in req if p not in (lead, "flight_director")]
    return lead, support, roles


def who_for(tcs, lead, req):
    prefixes = [("EPS_", "eps_tcs"), ("FPA_", "eps_tcs"), ("HEATER", "eps_tcs"), ("TCS_", "eps_tcs"),
                ("AOCS_", "aocs"), ("GPS", "aocs"), ("S2_AOCS", "aocs"), ("TTC_", "ttc"), ("PAYLOAD_", "payload_ops"),
                ("OBC_", "fdir_systems"), ("MEM_", "fdir_systems"), ("SET_TIME", "fdir_systems"),
                ("PROP_", "propulsion"), ("SYS_", "flight_director")]
    for tc in tcs:
        for pre, pos in prefixes:
            if tc["name"].startswith(pre) and pos in req:
                return pos
    return lead


TC_RE = re.compile(r"`(?P<name>[A-Z][A-Z0-9_]+)(?:\((?P<args>[^`]*)\))?`\s*(?:\((?P<svc>[Ss]ervice\s*(?P<s>\d+),\s*(?:Subtype|sous-type)\s*(?P<t>\d+)[^)]*)\))?\s*(?P<rest>.*)$")


def parse_tc(en, fr):
    m = TC_RE.match(en)
    if not m:
        flag("tc-unparsed", en[:70])
        return None
    name = m.group("name")
    cat = TCS.get(name)
    if m.group("s"):
        s, t = int(m.group("s")), int(m.group("t"))
    elif cat:
        s, t = cat["service"], cat["subtype"]
    else:
        s = t = None
        flag("tc-unknown", name)
    args = m.group("args") or ""
    args_en = clean(args, "en")
    args_fr = clean(args, "fr")
    if len(re.findall(r"`[A-Z][A-Z0-9_]+(\(|`)", en)) > 1:
        flag("tc-multi", en[:70])
    rest_en = m.group("rest").strip().lstrip("—–-:").strip()
    rest_fr = None
    if fr:
        mf = TC_RE.match(fr)
        rest_fr = mf.group("rest").strip().lstrip("—–-:").strip() if mf else None
    desc_en = rest_en or (cat or {}).get("description", "")
    desc_fr = rest_fr or FRDB.get(f"tc:{name}:description") or None
    out = {"pus": f"TC[{s},{t}]" if s is not None else None, "name": name, "args": args_en or None,
           "text": {"en": clean(desc_en, "en"), "fr": clean(desc_fr, "fr")}}
    if args_fr and args_fr != args_en:
        out["args_fr"] = args_fr
    if cat and cat.get("criticality") in ("caution", "critical", "hazardous"):
        out["criticality"] = cat["criticality"]
    return out


def parse_branch(text):
    """`pred` -> GO `L1` | NO-GO `L2` (timeout 10 s)"""
    m = re.match(r"\s*`?(?P<pred>[^`]*?)`?\s*(?:->|→)\s*GO\s*`(?P<go>[^`]+)`\s*\|\s*NO-GO\s*`(?P<nogo>[^`]+)`\s*(?:\((?P<to>[^)]*)\))?", text)
    if not m:
        return None
    return m.group("pred").strip(), m.group("go"), m.group("nogo"), m.group("to")


def go_targets(text):
    m = re.search(r"(?:->|→)\s*GO\s*`([^`]+)`\s*\|\s*NO-GO\s*`([^`]+)`", text or "")
    return (m.group(1), m.group(2)) if m else None


def strip_targets(text):
    return re.sub(r"\s*(?:->|→)\s*GO\s*`[^`]+`\s*\|\s*NO-GO\s*`[^`]+`", "", text or "").strip()


def convert_steps(en_sec, fr_sec, lead, req, extra_title=None):
    """Return (rows, labels) — rows in card order; labels maps LABEL -> step n."""
    rows, labels = [], {}
    subs_fr = fr_sec.subs if fr_sec else None
    if subs_fr is not None and len(subs_fr) != len(en_sec.subs):
        flag("fr-mismatch", f"{en_sec.title}: {len(en_sec.subs)} EN steps, {len(subs_fr)} FR")
        subs_fr = None
    if en_sec.items:   # prose directly under the section
        for e, f in pair_items(en_sec.items, en_sec.items and (fr_sec.items if fr_sec else None), en_sec.title):
            if e.kind in ("para", "bullet") and words(e.text) > 0:
                rows.append({"row": "note", "text": bi(e.text, f.text if f else None)})
    if extra_title:
        rows.append({"row": "section", "text": extra_title})
    for i, st in enumerate(en_sec.subs):
        stf = subs_fr[i] if subs_fr else None
        m = re.match(r"^(?:Step|Recovery Action|Recovery Orbit|Action)\s*([\w+.-]*?)\s*(?:—|---|–|:|-)\s*(.*)$", st.title)
        mf = re.match(r"^(?:Étape|Action de reprise|Orbite de rétablissement|Action)\s*([\w+. -]*?)\s*(?:—|---|–|:|-)\s*(.*)$",
                      stf.title) if stf else None
        if m:
            n, title_en = m.group(1).replace(" ", ""), m.group(2)
        else:
            n, title_en = "", st.title
        if st.title.startswith("Recovery"):
            n = ("R" if st.title.startswith("Recovery Action") else "R+") + n.lstrip("R+")
        title_fr = (mf.group(2) if mf else stf.title) if stf else None
        if not m:
            flag("step-heading", f"non-step heading under steps: '{st.title}' (kept as a step without number)")
        cur = None
        sub_i = 0

        def new_step(nn, label=None, title=None):
            s = {"n": nn, "label": label, "title": title, "who": None, "action": [], "tc": [], "expected": [],
                 "go": None, "caution": [], "notes": []}
            rows.append(s)
            return s

        cur = new_step(n, None, bi(title_en, title_fr))
        pairs = pair_items(st.items, stf.items if stf else None, st.title)
        for e, f in pairs:
            ft = f.text if f else None
            if e.kind == "field":
                lbl = e.label
                if lbl == "LABEL":
                    lab = e.text.strip("` ")
                    if cur["tc"] or cur["expected"] or cur["action"]:
                        sub_i += 1
                        cur = new_step(f"{n}{chr(96 + sub_i)}", lab, None)
                    else:
                        cur["label"] = lab
                    labels[lab] = cur["n"]
                    continue
                if lbl in L_DROP:
                    continue
                if re.match(r"^(Step|Étape|Phase|Option|If |Si |Recovery|Reprise)\b", lbl) and lbl not in L_ACTION:
                    sub_i += 1
                    mm = re.match(r"^(?:Step|Étape)\s*(\d+[a-z]?)\s*(?:—|---|–|-|:)\s*(.*)$", lbl)
                    nn = mm.group(1) if mm else f"{n}{chr(96 + sub_i)}"
                    tt_en = mm.group(2) if mm else lbl
                    mf2 = re.match(r"^(?:Step|Étape)\s*\d+\s?[a-z]?\s*(?:—|---|–|-|:)\s*(.*)$", f.label) if f else None
                    tt_fr = (mf2.group(1) if mf2 else f.label) if f else None
                    cur = new_step(nn, None, bi(tt_en + (": " + e.text if e.text else ""),
                                               (tt_fr + (" : " + ft if ft else "")) if f else None))
                    continue
                if lbl in L_TC:
                    tc = parse_tc(e.text, ft)
                    if tc:
                        cur["tc"].append(tc)
                elif lbl == "BRANCH":
                    b = parse_branch(e.text)
                    if not b:
                        flag("branch-unparsed", e.text[:60])
                        cur["notes"].append(bi(e.text, ft))
                        continue
                    pred, go, nogo, to = b
                    rows.append({"row": "branch", "if": {"en": clean(pred, "en"), "fr": clean(pred, "fr")},
                                 "then": go, "else": nogo, "timeout": clean(to, "en") if to else None})
                elif lbl == "GO/NO-GO":
                    tg = go_targets(e.text)
                    cur["go"] = bi(strip_targets(e.text), strip_targets(ft) if ft else None)
                    if tg:
                        rows.append({"row": "branch", "if": {"en": "GO", "fr": "GO"}, "then": tg[0], "else": tg[1],
                                     "timeout": None, "from_go": True})
                elif lbl in L_VERIFY:
                    t = e.text if lbl == "Verify" else f"{lbl}: {e.text}"
                    tf = ft if (lbl == "Verify" or ft is None) else f"{fr_label(f.label)} : {ft}" if f else None
                    if lbl != "Verify" and f:
                        tf = f"{f.label} : {ft}"
                    cur["expected"].append(bi(t, tf))
                elif lbl in L_ACTION:
                    t = e.text if lbl == "Action" else f"{lbl}: {e.text}"
                    tf = None
                    if f:
                        tf = ft if lbl == "Action" else f"{f.label} : {ft}"
                    cur["action"].append(bi(t, tf))
                elif lbl in L_CAUTION:
                    cur["caution"].append(bi(e.text, ft))
                elif lbl in L_NOTE:
                    txt = e.text
                    if re.match(r"^(WARNING|CAUTION|CRITICAL|Do not|Never|DO NOT|NEVER)\b", txt.strip()):
                        cur["caution"].append(bi(txt, ft))
                    else:
                        cur["notes"].append(bi(txt, ft))
                else:
                    flag("label-unmapped", f"'{lbl}' in {st.title[:40]} (kept as a note)")
                    cur["notes"].append(bi(f"{lbl}: {e.text}", f"{f.label} : {ft}" if f else None))
            elif e.kind in ("para", "bullet", "check"):
                cur["action"].append(bi(e.text, ft))
            elif e.kind == "quote":
                cur["notes"].append(bi(e.text, ft))
                flag("quote-to-notes", st.title[:40])
            elif e.kind == "table":
                cur["notes"].append({"en": "table: " + " / ".join(" | ".join(r) for r in e.rows[:6]), "fr": None})
                flag("table-in-step", st.title[:50])
    # who + empties
    for s in rows:
        if "n" in s:
            s["who"] = who_for(s["tc"], lead, req)
            for k in ("action", "tc", "expected", "caution", "notes"):
                if not s[k]:
                    s.pop(k)
            if not s.get("go"):
                s.pop("go", None)
            if not s.get("label"):
                s.pop("label", None)
            if s.get("title") is None:
                s.pop("title", None)
    return rows, labels


def red_line(pname):
    l = LIMITS.get(pname)
    if not l:
        return None
    u = PARAMS[pname].get("units", "") or ""
    u = {"C": "°C", "deg": "°", "RPM": "rpm", "deg/s": "°/s"}.get(u, u)
    lo, hi = l.get("red_low"), l.get("red_high")
    parts = []
    trivial_lo = lo is None or (lo == 0.0 and (l.get("yellow_low") in (0, 0.0)))
    trivial_hi = hi is None or (u == "%" and hi >= 100)
    if not trivial_lo:
        parts.append(f"< {lo:g}")
    if not trivial_hi:
        parts.append(f"> {hi:g}")
    if not parts:
        return None
    return (" or ".join(parts) + (f" {u}" if u else "")).strip()


def param_label(pname, lang):
    p = PARAMS.get(pname)
    if not p:
        return None
    if lang == "fr":
        t = FRDB.get(f"tm:{pname}:description") or FRDB.get(f"tm:{pname}:label")
    else:
        t = p.get("description") or ENDB.get(f"tm:{pname}:description") or ENDB.get(f"tm:{pname}:label")
    if not t:
        return None
    t = re.split(r"\s\(|\.\s|\s—\s|;|:\s|, S\d", t)[0].strip().rstrip(".")
    if len(t) > 48:
        t = t[:46].rsplit(" ", 1)[0] + "…"
    return clean(t, lang)


def fr_title(cid):
    e = BY_ID.get(cid)
    if not e or not (PROC_FR / e["file"]).is_file():
        return None
    first = (PROC_FR / e["file"]).read_text(encoding="utf-8").splitlines()[0]
    return re.sub(r"^#\s*[A-Z]+-\d{3}\s*:\s*", "", first).strip() or None


def build_card(entry, rev_sha):
    FLAGS.clear()
    pid = entry["id"]
    fam = pid.split("-")[0]
    en_path = PROC / entry["file"]
    fr_path = PROC_FR / entry["file"]
    en = parse(en_path)
    fr = parse(fr_path) if fr_path.is_file() else None
    if fr is None:
        flag("fr-missing", str(fr_path.relative_to(REPO)))
    if fr and len(fr.secs) != len(en.secs):
        flag("fr-mismatch", f"section count EN {len(en.secs)} FR {len(fr.secs)}; FR dropped")
        fr = None
    # header
    hdr = {k: v for k, v in en.header}
    hdr_fr = {}
    if fr:
        for k, v in fr.header:
            hdr_fr[HEADER_FR.get(k, k)] = v
    title_en = re.sub(r"^[A-Z]+-\d{3}\s*:\s*", "", en.h1)
    title_fr = re.sub(r"^[A-Z]+-\d{3}\s*:\s*", "", fr.h1) if fr else None
    retired = "retired" in entry["name"].lower()
    lead, support, roles = positions_for(entry)
    req = entry.get("required_positions", [])
    card = {
        "schema": "ops-card/1",
        "id": pid,
        "family": fam,
        "severity": None,
        "format": None,
        "status": "retired" if retired else "active",
        "spacecraft": "EOSAT-1",
        "series_volume": 2,
        "title": bi(title_en, title_fr),
        "phase": {"en": PHASE[fam][0], "fr": PHASE[fam][1]},
        "lead": lead,
        "support": support,
        "go_authority": "flight_director" if fam != "EMG" else "fd_direct",
        "duration": {"en": clean(hdr.get("Duration"), "en"), "fr": clean(hdr_fr.get("Duration"), "fr")} if hdr.get("Duration") else None,
        "revision": None,
        "objective": None,
        "trigger": None,
        "entry_state": bi(hdr.get("Entry state"), hdr_fr.get("Entry state")) if hdr.get("Entry state") else None,
        "preconditions": [],
        "telemetry": [],
        "background": None,
        "abort": [],
        "off_nominal": [],
        "steps": [],
        "end_state": [],
        "next_card": None,
        "signoff": None,
        "notes": [],
        "position_roles": {k: v for k, v in roles.items()},
        "source": {"en": str(en_path.relative_to(REPO)), "fr": str(fr_path.relative_to(REPO)) if fr else None,
                   "baseline": rev_sha, "index_name": entry["name"]},
        "illustrative_limits": False,
        "generated": True,
    }
    rev = hdr.get("Revision")
    if rev:
        m = re.match(r"^\s*([\d.]+)\s*(?:—|---|-)?\s*(.*)$", rev)
        date = re.search(r"\b(20\d\d-\d\d(?:-\d\d)?[a-z]?)\b", rev)
        card["revision"] = {"id": m.group(1) if m else rev[:8], "date": date.group(1) if date else None,
                            "note": bi(m.group(2) if m and m.group(2) else None,
                                       re.sub(r"^\s*[\d.]+\s*(?:—|---|-)?\s*", "", hdr_fr.get("Revision", "")) or None)}
    else:
        flag("no-revision", "no Revision field")
    # sections
    fr_secs = fr.secs if fr else [None] * len(en.secs)
    labels_all = {}
    exit_items, post_items, verif_items = [], [], []
    extra_step_secs = []
    purpose_en = purpose_fr = None
    for es, fs in zip(en.secs, fr_secs):
        role = SEC.get(es.title.lower())
        if role is None:
            low = es.title.lower()
            if low.startswith("trigger"):
                role = "trigger"
            elif low.startswith(("recovery path", "recovery actions", "orbit-by-orbit", "recovery staging",
                                 "recovery timeline")):
                role = "extra_steps" if es.subs else "extra"
            else:
                role = "extra"
        for e, f in pair_items([i for i in es.items if i.kind == "quote"],
                               [i for i in fs.items if i.kind == "quote"] if fs else None, es.title):
            if role != "steps":
                card["notes"].append(bi(e.text, f.text if f else None))
                flag("quote-to-notes", es.title[:40])
        if role == "purpose":
            purpose_en = " ".join(i.text for i in es.items if i.kind in ("para", "bullet"))
            purpose_fr = " ".join(i.text for i in fs.items if i.kind in ("para", "bullet")) if fs else None
        elif role == "prereq":
            for e, f in pair_items(es.items, fs.items if fs else None, es.title):
                if e.kind in ("check", "bullet"):
                    card["preconditions"].append(bi(e.text, f.text if f else None))
                elif e.kind == "para":
                    card["notes"].append(bi(e.text, f.text if f else None))
            for j, sub in enumerate(es.subs):
                fsub = fs.subs[j] if fs and j < len(fs.subs) else None
                card["notes"].append({"en": f"[{sub.title}] " + " ".join(
                    (i.text if i.kind != "table" else " / ".join(" | ".join(r) for r in i.rows)) for i in sub.items),
                    "fr": None})
                flag("prereq-subsection", f"'{sub.title}' moved to notes (reference table: candidate for the background box)")
        elif role == "tlm":
            tab = next((i for i in es.items if i.kind == "table"), None)
            tabf = next((i for i in fs.items if i.kind == "table"), None) if fs else None
            if tab and tab.rows:
                head = [h.lower() for h in tab.rows[0]]
                for r_i, r in enumerate(tab.rows[1:]):
                    rf = tabf.rows[r_i + 1] if tabf and r_i + 1 < len(tabf.rows) else None
                    pname = r[0].strip("` ")
                    exp_i = next((k for k, h in enumerate(head) if "expect" in h or "nominal" in h or "value" in h), len(r) - 1)
                    card["telemetry"].append({
                        "parameter": pname if pname in PARAMS else None,
                        "label": {"en": param_label(pname, "en") or clean(r[0], "en"),
                                  "fr": param_label(pname, "fr") or (clean(rf[0], "fr") if rf else None)},
                        "expected": bi(r[exp_i] if exp_i < len(r) else "", rf[exp_i] if rf and exp_i < len(rf) else None),
                        "red_line": red_line(pname)})
                    if pname not in PARAMS:
                        flag("tlm-unknown-param", pname)
        elif role == "cmds":
            pass        # the TC chips in the steps carry the commands (plan §8.5)
        elif role == "steps":
            rows, labels = convert_steps(es, fs, lead, req)
            card["steps"].extend(rows)
            labels_all.update(labels)
        elif role == "extra_steps":
            extra_step_secs.append((es, fs))
        elif role == "offnom":
            for e, f in pair_items(es.items, fs.items if fs else None, es.title):
                if e.kind not in ("bullet", "para", "check"):
                    continue
                ft = f.text if f else None
                refs = sorted(set(CARD_REF.findall(e.text) and [m.group(0) for m in CARD_REF.finditer(e.text)]))
                mm = re.match(r"^\*\*(.+?)\*\*:?\s*(.*)$", e.text)
                mf = re.match(r"^\*\*(.+?)\*\*:?\s*(.*)$", ft) if ft else None
                if refs:
                    low = e.text.lower()
                    kind = "ABORT" if (any(r.startswith("EMG") for r in refs) or re.search(r"abort|emergency|immediately|escalat", low)) \
                        else "HOLD" if re.search(r"\bhold\b|next pass|wait|retry", low) else "IF"
                    card["abort"].append({"kind": kind, "text": bi(e.text, ft), "goto": refs})
                else:
                    card["off_nominal"].append(bi(e.text, ft))
        elif role in ("exit",):
            exit_items += pair_items(es.items, fs.items if fs else None, es.title)
        elif role == "post":
            post_items += pair_items(es.items, fs.items if fs else None, es.title)
        elif role == "verif":
            verif_items += pair_items(es.items, fs.items if fs else None, es.title)
        elif role == "trigger":
            items = pair_items(es.items, fs.items if fs else None, es.title)
            card["trigger"] = [bi(e.text, f.text if f else None) for e, f in items if e.kind in ("bullet", "check", "para")]
        else:
            body = " ".join((i.text if i.kind != "table" else "[table]") for i in es.items)
            card["notes"].append({"en": f"[{es.title}] {body}".strip(), "fr": None})
            for sub in es.subs:
                card["notes"].append({"en": f"[{es.title} / {sub.title}] " + " ".join(
                    i.text for i in sub.items if i.kind != "table"), "fr": None})
            flag("section-unmapped", f"'{es.title}' kept in notes")
    for es, fs in extra_step_secs:
        rows, labels = convert_steps(es, fs, lead, req, extra_title=bi(es.title, fs.title if fs else None))
        card["steps"].extend(rows)
        labels_all.update(labels)
    # objective / background / trigger
    if purpose_en:
        sen = sentences(purpose_en)
        sfr = sentences(purpose_fr) if purpose_fr else None
        card["objective"] = bi(sen[0], sfr[0] if sfr else None)
        rest_en = " ".join(sen[1:])
        rest_fr = " ".join(sfr[1:]) if sfr else None
        if rest_en:
            card["background"] = bi(rest_en, rest_fr)
        if fam in ("CTG", "EMG") and not card["trigger"]:
            idx = [k for k, x in enumerate(sen) if k > 0 and re.search(r"trigger|invoked|is entered|when |detect|if ", x, re.I)]
            if idx:
                keep = [k for k in range(1, len(sen)) if k not in idx]
                card["background"] = bi(" ".join(sen[k] for k in keep),
                                        " ".join(sfr[k] for k in keep) if sfr and len(sfr) == len(sen) else None) if keep else None
                card["trigger"] = [bi(" ".join(sen[k] for k in idx), " ".join(sfr[k] for k in idx) if sfr and len(sfr) == len(sen) else None)]
                flag("trigger-derived", "trigger taken from Purpose sentences; check")
    else:
        flag("no-objective", "no Purpose/Objective section")
    if fam in ("CTG", "EMG") and not card["trigger"]:
        flag("no-trigger", "contingency/emergency card without a trigger")
    if card["background"] and words(card["background"]["en"]) > 80:
        flag("background-long", f"{words(card['background']['en'])} words (spec ≤ 80)")
    # end state
    src_items = exit_items or post_items or verif_items
    for e, f in src_items:
        if e.kind in ("bullet", "check", "para"):
            card["end_state"].append(bi(e.text, f.text if f else None))
    if exit_items and post_items:
        card["notes"].append({"en": "Post-conditions: " + " / ".join(e.text for e, _ in post_items if e.kind != "field"), "fr": None})
    for e, f in src_items:
        if e.kind == "field" and e.label == "LABEL":
            labels_all[e.text.strip("` ")] = "END"
    # labels -> step numbers in branches
    for r in card["steps"]:
        if r.get("row") == "branch":
            for k in ("then", "else"):
                lab = r[k]
                if lab in ("STEP-END", "END"):
                    r[k] = {"end": True}
                elif lab in labels_all:
                    r[k] = {"end": True} if labels_all[lab] == "END" else {"step": labels_all[lab]}
                elif CARD_REF.fullmatch(lab or ""):
                    r[k] = {"card": lab}
                else:
                    mm = re.fullmatch(r"STEP-(\w+)", lab or "")
                    if mm:
                        r[k] = {"step": mm.group(1)}
                        flag("branch-label-guessed", f"{lab} → step {mm.group(1)}")
                    else:
                        flag("branch-target", f"unresolved {lab}")
                        r[k] = {"label": lab}
    # next card
    nl_en = en.next_line
    nl_fr = fr.next_line if fr else None
    nid = None
    if nl_en:
        m = CARD_REF.search(nl_en)
        nid = m.group(0) if m else None
    if not nid and pid in LEOP_ORDER and pid != LEOP_ORDER[-1]:
        nid = LEOP_ORDER[LEOP_ORDER.index(pid) + 1]
        flag("next-derived", f"{nid} from the LEOP execution order in procedure_index.yaml")
    if nid:
        t = BY_ID.get(nid, {}).get("name")
        card["next_card"] = {"id": nid, "title": {"en": t, "fr": fr_title(nid)}, "note": bi(nl_en, nl_fr) if nl_en else None}
    elif nl_en:
        card["next_card"] = {"id": None, "title": None, "note": bi(nl_en, nl_fr)}
        flag("next-no-id", nl_en[:60])
    else:
        flag("next-missing", "no NEXT line (spec: Next card box is mandatory)")
    # sign-off
    lead_name = lead
    card["signoff"] = {"lead": lead_name, "third": "anomaly" if fam in ("CTG", "EMG") else "pass"}
    if retired:
        card["format"] = "quick"
    # stats + recommendation
    steps = [s for s in card["steps"] if "n" in s]
    n_tc = sum(len(s.get("tc", [])) for s in steps)
    w_do = sum(words(" ".join((x["en"] or "") for x in s.get("action", []) + s.get("expected", []))) for s in steps)
    if not card["telemetry"]:
        seen = []
        for s in steps:
            for x in s.get("expected", []):
                for pn in re.findall(r"`([a-z]+\.[a-z0-9_]+)`", x["en"] or ""):
                    if pn in PARAMS and pn not in seen:
                        seen.append(pn)
        for pn in seen[:6]:
            card["telemetry"].append({"parameter": pn, "label": {"en": param_label(pn, "en"), "fr": param_label(pn, "fr")},
                                      "expected": None, "red_line": red_line(pn), "derived": True})
        if seen:
            flag("tlm-derived", f"{min(len(seen), 6)} of {len(seen)} parameters named in the Verify lines (no Required Telemetry table)")
    stats = {"steps": len(steps), "tc": n_tc, "branches": sum(1 for s in card["steps"] if s.get("row") == "branch"),
             "tlm_rows": len(card["telemetry"]), "do_words": w_do,
             "brief_words": words(" ".join(filter(None, [(card["objective"] or {}).get("en"), (card["background"] or {}).get("en")]
                                             + [p["en"] for p in card["preconditions"]] + [a["text"]["en"] for a in card["abort"]]
                                             + [o["en"] for o in card["off_nominal"]])))}
    rec, why = recommend(card, stats)
    if card["format"] is None:
        card["format"] = rec
    card["review"] = {"recommended_format": rec, "why": why, "stats": stats,
                      "flags": sorted(set(FLAGS), key=FLAGS.index)}
    return card


def recommend(card, st):
    """Plan §8.2: spread = any card with a full step table; one page = ≤ 5 steps, ≤ 4 TLM rows, no background;
    quick = outline contingency/emergency cards, handover, simple checks. The text size of the converted
    card is a second test, because the converted text is long."""
    if card["status"] == "retired":
        return "quick", "retired: pointer card"
    if st["tc"] == 0:
        return "quick", "commands nothing (advisory / ground-only): an outline card"
    if card["id"] == "NOM-012":
        return "quick", "shift handover (plan §8.2 names handover as a quick card)"
    if st["steps"] <= 5 and st["tlm_rows"] <= 4 and not card.get("background") and st["do_words"] <= 220:
        return "page", f"{st['steps']} steps, {st['tlm_rows']} TLM rows, no background"
    if card["family"] in ("CTG", "EMG") and st["steps"] <= 4 and st["tc"] <= 4:
        return "quick", f"short {card['family']} outline ({st['steps']} steps, {st['tc']} TCs)"
    return "spread", f"full step table ({st['steps']} steps, {st['tc']} TCs, {st['do_words']} words on the do side)"


QK = {
    "make_safe": r"safe|shed|suspend|halt|stop|disable|isolate|power off|switch off|inhibit|emergency|protect|reduce",
    "diagnose": r"assess|identify|evaluat|check|verif|diagnos|confirm|detect|capture|read|determin|analys|inspect|monitor|record|investigat",
}


def quick_block(card):
    """Outline for a half-page quick card, built from the step titles (plan §8.2 rows)."""
    steps = [s for s in card["steps"] if "n" in s and s.get("title")]
    rows = {"make_safe": [], "diagnose": [], "recover": []}
    for s in steps:
        t = s["title"]["en"] or ""
        key = "recover"
        if re.search(QK["make_safe"], t, re.I):
            key = "make_safe"
        elif re.search(QK["diagnose"], t, re.I):
            key = "diagnose"
        rows[key].append(s)

    def join(ss, lang):
        if not ss:
            return None
        parts = []
        for s in ss:
            t = (s["title"].get(lang) or s["title"]["en"] or "").rstrip(".")
            parts.append(f"{s['n']} {t}" if s["n"] else t)
        return " · ".join(parts)
    trig = card["trigger"][0] if card.get("trigger") else card.get("objective")
    end = card["end_state"][:2]
    qb = {"trigger": {"en": (trig or {}).get("en"), "fr": (trig or {}).get("fr")}}
    for k in ("make_safe", "diagnose", "recover"):
        qb[k] = {"en": join(rows[k], "en"), "fr": join(rows[k], "fr")}
    qb["end_state"] = {"en": " ".join(x["en"] or "" for x in end) or None,
                       "fr": " ".join(x["fr"] or "" for x in end) if all(x.get("fr") for x in end) and end else None}
    qb["generated"] = True
    return qb


def rank_contingencies(cards):
    """Plan §5 Ch 18: ~12 CTG spreads, quick cards for the rest. Importance proxy = how many other cards
    send the operator here (abort go-tos, branch targets, next-card links), then step count."""
    inc = collections.Counter()
    for c in cards:
        tgts = set()
        for a in c["abort"]:
            tgts.update(a["goto"])
        for r in c["steps"]:
            for k in ("then", "else"):
                if isinstance(r.get(k), dict) and r[k].get("card"):
                    tgts.add(r[k]["card"])
        if c.get("next_card") and c["next_card"].get("id"):
            tgts.add(c["next_card"]["id"])
        for x in c["off_nominal"] + c["preconditions"]:
            tgts.update(m.group(0) for m in CARD_REF.finditer(x["en"] or ""))
        tgts.discard(c["id"])
        for t in tgts:
            inc[t] += 1
    ctg = [c for c in cards if c["family"] == "CTG" and c["status"] == "active" and c["format"] != "quick"]
    # cards walked through in the course decks and videos (plan §6: L13, V-OPS) are kept as spreads
    course = {"CTG-001", "CTG-003", "CTG-019"}
    ctg.sort(key=lambda c: (c["id"] not in course, -inc[c["id"]], -c["review"]["stats"]["steps"]))
    for i, c in enumerate(ctg):
        c["review"]["incoming_refs"] = inc[c["id"]]
        if i >= 12:
            c["format"] = "quick"
            c["review"]["recommended_format"] = "quick"
            c["review"]["why"] = (f"Ch 18 rule: rank {i + 1} of {len(ctg)} CTG cards by incoming references "
                                  f"({inc[c['id']]}); spreads for the top 12 only")
        else:
            c["review"]["why"] += (f"; cited in the course decks/videos" if c["id"] in course else
                                   f"; CTG rank {i + 1} by incoming references ({inc[c['id']]})")
    for c in cards:
        c["review"].setdefault("incoming_refs", inc[c["id"]])
        if c["family"] in ("CTG", "EMG") or c["format"] == "quick":
            c["quick"] = quick_block(c)


# =========================================================================== YAML out
class Dumper(yaml.SafeDumper):
    pass


def _str(d, s):
    if "\n" in s or len(s) > 100:
        return d.represent_scalar("tag:yaml.org,2002:str", s, style=">" if "\n" not in s else "|")
    return d.represent_scalar("tag:yaml.org,2002:str", s)


Dumper.add_representer(str, _str)


def write_card(card, force=False):
    p = CARDS / f"{card['id']}.yaml"
    if p.is_file() and not force:
        old = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if old.get("generated") is False:
            return "kept (edited by hand: generated: false)"
    head = (f"# {card['id']} — generated by scripts/convert_procedures.py from {card['source']['en']}\n"
            f"# baseline {card['source']['baseline']}. Schema: cards/SCHEMA.md. Set `generated: false` once edited by hand.\n")
    p.write_text(head + yaml.dump(card, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
    return "written"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--force", action="store_true", help="overwrite cards marked generated: false")
    a = ap.parse_args()
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    CARDS.mkdir(exist_ok=True)
    REVIEW.mkdir(exist_ok=True)
    allc = [build_card(e, sha) for e in INDEX]
    rank_contingencies(allc)
    results = []
    for c in allc:
        if a.ids and c["id"] not in a.ids:
            continue
        st = write_card(c, a.force) if not a.check else "checked"
        results.append((c, st))
        print(f"{c['id']:9s} {c['format']:6s} steps {c['review']['stats']['steps']:2d} tc {c['review']['stats']['tc']:2d} "
              f"flags {len(c['review']['flags']):2d}  {st}")
    if not a.check and not a.ids:
        write_report(results, sha)


def write_report(results, sha):
    fam = collections.Counter(c["family"] for c, _ in results)
    fmt = collections.Counter(c["format"] for c, _ in results)
    kinds = collections.Counter(f.split(":")[0] for c, _ in results for f in c["review"]["flags"])
    L = ["# T1 conversion report (generated)", "",
         f"Generated by `scripts/convert_procedures.py` at baseline {sha}. {len(results)} procedures → `cards/*.yaml`.", "",
         "Families: " + ", ".join(f"{k} {v}" for k, v in fam.items()) + ".  ",
         "Recommended formats: " + ", ".join(f"{k} {v}" for k, v in fmt.items()) + ".", "",
         "## Flag totals", "", "| Flag | Count | Meaning |", "|---|---|---|"]
    meaning = {"code-ref": "simulator file or code reference removed from the text", "hex-left": "a hex value left in the text (error code or device id): card agent to reword",
               "ui-ref": "simulator UI wording (top bar, tab, page): App C only",
               "fr-mismatch": "French block did not pair with the English one; French dropped for that block",
               "fr-missing": "no French file", "tc-unparsed": "a TC line the parser could not read",
               "tc-unknown": "TC name not in commands/tc_catalog.yaml", "tc-multi": "more than one TC on one line",
               "branch-unparsed": "BRANCH line not in `pred` -> GO | NO-GO form", "branch-target": "branch label not found",
               "branch-label-guessed": "branch label resolved from its name", "label-unmapped": "unknown bold label kept as a note",
               "table-in-step": "table inside a step moved to notes", "prereq-subsection": "sub-section under Prerequisites moved to notes",
               "section-unmapped": "section with no card field, kept in notes", "trigger-derived": "trigger taken from the Purpose text",
               "no-trigger": "CTG/EMG card without a trigger", "background-long": "background over 80 words",
               "next-derived": "next card taken from the LEOP order", "next-missing": "no NEXT line", "next-no-id": "NEXT line names no card",
               "tlm-derived": "telemetry table built from the Verify lines", "tlm-unknown-param": "parameter not in telemetry/parameters.yaml",
               "step-heading": "heading under the steps that is not a step", "sid-word": "generic word SID left in the text",
               "quote-to-notes": "editorial blockquote in the source moved to notes", "no-revision": "no revision field", "no-objective": "no purpose"}
    for k, v in kinds.most_common():
        L.append(f"| {k} | {v} | {meaning.get(k, '')} |")
    L += ["", "## Per card", "",
          "| ID | Title | Format (recommended) | Why | Steps | TCs | Branches | TLM rows | Do-side words | Flags |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for c, _ in results:
        s = c["review"]["stats"]
        L.append(f"| {c['id']} | {c['title']['en']} | {c['format']} | {c['review']['why']} | {s['steps']} | {s['tc']} | "
                 f"{s['branches']} | {s['tlm_rows']} | {s['do_words']} | {len(c['review']['flags'])} |")
    L += ["", "## Flags by card", ""]
    for c, _ in results:
        if c["review"]["flags"]:
            L.append(f"**{c['id']}** — " + "; ".join(f.replace("|", "/") for f in c["review"]["flags"]) + "  ")
    (REVIEW / "T1_conversion.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
