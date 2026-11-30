#!/usr/bin/env python3
"""Generate the online Appendix B of *Spacecraft Mission Operations*:
the EOSAT-1 telemetry, monitoring and FDIR reference.

Everything in the output is read from the simulator configuration
(sim/configs/eosat1/); nothing is typed in by hand, so the appendix can be
re-generated whenever the configuration changes (for example after the PUS
renumbering to ECSS-E-ST-70-41C). Telecommand service and subtype numbers are
printed from the command catalogue, and telemetry report numbers are taken
from the catalogue's own descriptions, so they follow the configuration.

House rules (BRIEF.md): parameter, event and command NAMES only; no hex
parameter IDs, event IDs, function IDs or SIDs. PUS notation TC[s,st]/TM[s,st].

Usage (from books/O1-spacecraft-mission-operations/):
    python3 scripts/gen_appendix_b.py                 # writes online/appendix_b_tm_fdir.md
    python3 scripts/gen_appendix_b.py --lang fr       # writes online/appendix_b_tm_fdir_fr.md
    python3 scripts/gen_appendix_b.py --out FILE      # elsewhere
    python3 scripts/gen_appendix_b.py --check         # consistency checks only, writes nothing

French edition (--lang fr): headings, column labels and prose are French; the
descriptions (parameters, events, monitors, rules, FDIR, commands) are taken
from the simulator's French overlay (sim/configs/eosat1/i18n/fr/db.yaml) when
the entry is translated and not stale, otherwise from MANUAL_FR below, and
otherwise left in English and listed as a CHECK line. Names and IDs are never
translated. Numbers for reading take a decimal comma and French spacing.

Consistency findings (rule triggers with no monitor, unknown functions,
descriptions that disagree with the action) go to stderr; they are for the
reviewers, not for the published page.

Reads only; never writes under sim/.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent
REPO = BOOK.parents[1]
SIM = REPO / "sim"
CFG = SIM / "configs" / "eosat1"
OPS_CARDS = BOOK / "cards"
DEFAULT_OUT = BOOK / "online" / "appendix_b_tm_fdir.md"
DEFAULT_OUT_FR = BOOK / "online" / "appendix_b_tm_fdir_fr.md"
FR_DB = CFG / "i18n" / "fr" / "db.yaml"

WARNINGS: list[str] = []
LANG = "en"          # set in main(): "en" or "fr"
FRDB: dict = {}      # overlay key -> {"en": ..., "fr": ..., "ok": bool}
FR_FALLBACK: list[str] = []
NBSP, NNBSP = "\u00a0", "\u202f"


def tr(en: str, fr: str) -> str:
    """The French or English form of a fixed string of this script."""
    return fr if LANG == "fr" else en


# Descriptions the French overlay does not (yet) translate, keyed by the English text.
MANUAL_FR: dict[str, str] = {
    "Attitude-error limit validity: 1 = wheel-controlled hold (NOMINAL, FINE_POINT, INERTIAL), "
    "the 0x0217 limits and its S12 monitor are checked; 0 = unchecked (DETUMBLE, COARSE_SUN, SAFE, DESAT, SLEW)":
        "Validité de la limite d'erreur d'attitude : 1 = maintien sur roues (NOMINAL, FINE_POINT, INERTIAL), "
        "les limites de 0x0217 et sa surveillance S12 sont contrôlées ; 0 = non contrôlée (DETUMBLE, COARSE_SUN, "
        "SAFE, DESAT, SLEW)",
    "Nadir unit vector in body frame X (from the estimated attitude)":
        "Vecteur unitaire nadir en repère satellite X (d'après l'attitude estimée)",
}


def load_frdb() -> None:
    """Read the French overlay; an entry is usable when it is translated, its English is the
    current configuration text and it is not stale (en_hash matches, as the simulator's i18n tool checks)."""
    if not FR_DB.is_file():
        warn(f"French overlay {FR_DB} not found: descriptions stay in English")
        return
    text_hash = None
    try:
        sys.dont_write_bytecode = True        # read-only on sim/
        sys.path.insert(0, str(SIM))
        from tools.i18n.textutil import text_hash  # the simulator's own staleness hash
    except Exception as e:  # noqa: BLE001 - fall back to text comparison only
        warn(f"cannot import the simulator's i18n text_hash ({e}); staleness is checked by text only")
    finally:
        if sys.path and sys.path[0] == str(SIM):
            sys.path.pop(0)
    data = yaml.safe_load(FR_DB.read_text(encoding="utf-8")) or {}
    for e in data.get("entries") or []:
        en, fr = e.get("en"), e.get("fr")
        ok = bool(fr) and (text_hash is None or text_hash(en or "", en=True) == e.get("en_hash"))
        FRDB[e["key"]] = {"en": (en or "").strip(), "fr": fr, "ok": ok}


def loc(key: str, en):
    """French text for overlay key `key` whose current English is `en` (English when not French)."""
    if LANG != "fr" or en is None or not str(en).strip():
        return en
    e = FRDB.get(key)
    if e and e["ok"] and e["en"] == str(en).strip():
        return e["fr"]
    if str(en).strip() in MANUAL_FR:
        return MANUAL_FR[str(en).strip()]
    FR_FALLBACK.append(f"{key}{' (stale)' if e and e['fr'] else ''}: {str(en)[:70]}")
    return en


def warn(msg: str) -> None:
    WARNINGS.append(msg)


def load(rel: str):
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


def raw(rel: str) -> str:
    return (CFG / rel).read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------

UNIT_MAP = {
    "C": "°C", "deg": "°", "deg/s": "°/s", "uNm": "µN·m", "Nms": "N·m·s", "Nm": "N·m",
    "Am2": "A·m²", "Am^2": "A·m²", "RPM": "rpm", "bps": "bit/s", "B": "byte", "x": "×",
    "arcsec": "arcsec", "g": "g",
}


UNIT_MAP_FR = {"RPM": "tr/min", "rpm": "tr/min", "B": "octet", "bytes": "octets", "MB": "Mo",
               "ratio": "rapport"}


def unit(u) -> str:
    if u is None or u == "":
        return "—"
    if LANG == "fr" and str(u) in UNIT_MAP_FR:
        return UNIT_MAP_FR[str(u)]
    return UNIT_MAP.get(str(u), str(u))


def sp() -> str:
    """The space between a number and its unit: no-break in French."""
    return NBSP if LANG == "fr" else " "


def fr_typo(s: str) -> str:
    """French typography on generated text (no effect in English): narrow no-break space before
    ; : ! ? and inside guillemets, no-break space before % and between a number and its unit."""
    if LANG != "fr" or not s:
        return s
    parts = re.split(r"(`[^`]*`|https?://\S+)", s)
    out = []
    for i, p in enumerate(parts):
        if i % 2 == 0:
            p = re.sub(r"(?<=\S) ?([;!?])(?=\s|$)", NNBSP + r"\1", p)
            p = re.sub(r"(?<=[^\s:]) :(?=\s|$)", NNBSP + ":", p)
            p = p.replace("...", "…")
            p = re.sub(r"(?<=[A-Za-zÀ-ÿ)\]»]):(?= )", NNBSP + ":", p)
            p = re.sub(r"« ?", "«" + NNBSP, p)
            p = re.sub(r" ?»", NNBSP + "»", p)
            p = re.sub(r"(?<=\d) (?=(?:%|°C|V|A|W|Wh|s|ms|min|h|km|kg|g|bar|dB|MHz|GHz|kbps|bit/s|Mo|K)(?![\w/]))",
                       NBSP, p)
        out.append(p)
    return "".join(out)


def cell(text) -> str:
    """Make text safe for a Markdown table cell."""
    if text is None:
        return "—"
    s = str(text).strip().replace("\n", " ").replace("|", "/")
    s = re.sub(r"\s+", " ", s)
    s = strip_hex(s)
    return fr_typo(s) or "—"


HEX_RE = re.compile(r"\b0x[0-9A-Fa-f]+\b")
CFG_REF = None
TABLE_OFFSET = 1  # set in main(): lets strip_hex resolve ids to names


def _pid(h: str):
    try:
        return int(h, 16)
    except ValueError:
        return None


def strip_hex(s: str) -> str:
    """Remove numeric identifiers left in free-text descriptions (house rule):
    hex parameter/event ids become names or disappear, function numbers and
    SIDs are dropped. Hex VALUES (bitmasks, failure codes) are kept."""
    H = r"0x[0-9A-Fa-f]{3,4}"
    # S2 device ids, S8 function numbers, SIDs
    s = re.sub(rf"\s*\(S2 devices? {H}(?:\s*-\s*{H})?\)", "", s)
    s = re.sub(rf"\s*\((?:S2 )?(?:équipements?|devices?) {H}(?:\s*-\s*{H})?\)", "", s)
    s = re.sub(rf"\s*S2 devices? {H}(?:\s*-\s*{H})?", tr(" S2 device", " équipement S2"), s)
    s = re.sub(r",?\s*\bS8(?:\.1)? func \d+\b", "", s)
    s = re.sub(r",?\s*\bfunc \d+\b", "", s)
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"\b(?:HK SID|SID HK) \d+\b", tr("an HK packet", "un paquet HK"), s)
    s = re.sub(r"\bthe SIDs\b", "the HK packets", s)
    s = re.sub(r"\bles SID\b", "les paquets HK", s)
    s = re.sub(r"\bSIDs\b", tr("HK packets", "paquets HK"), s)
    s = re.sub(r"\bS19 ea (\d+)", tr(r"event-action rule \1", r"règle d'événement-action \1"), s)
    s = re.sub(r"\bS5 0x[0-9A-Fa-f]+\b", tr("S5 event", "événement S5"), s)
    s = tm_refs(s)
    s = re.sub(r"\bS1\.1\b", tr("TC acceptance", "acceptation de la TC"), s)
    # a bare four-digit id in parentheses after a name: drop
    s = re.sub(r"\s*\(0x[0-9A-Fa-f]{4}\)", "", s)
    # ranges of ids: drop
    s = re.sub(rf"\s*\(?{H}\s*-\s*(?:{H}|[0-9A-Fa-f]{{2}})\b\)?(?: stay as duty\))?", "", s)
    # name followed or preceded by its id: drop the id
    s = re.sub(rf"([a-z]\w*\.[\w/]+),?\s+{H}\b", r"\1", s)
    s = re.sub(rf"\b([A-Z][A-Z0-9_]{{3,}})\s+{H}\b", r"\1", s)
    s = re.sub(rf"\b(?:event\s+|événement\s+)?{H}\s+([A-Z][A-Z0-9_]{{3,}})\b", tr(r"event \1", r"événement \1"), s)
    s = re.sub(rf"\b{H}\s+(arm_inhibit_mask)\b", r"prop.\1", s)
    s = re.sub(rf"\b(?<!\.)(arm_inhibit_mask)\s+{H}\b", r"prop.\1", s)
    s = re.sub(rf"\s*\(équipements? S2 {H}(?:\s*-\s*{H})?\)", "", s)

    def ref(m):
        pid = _pid(m.group(2))
        name = None
        if CFG_REF is not None and pid is not None:
            p = CFG_REF.p_by_id.get(pid)
            name = p["name"] if p else None
        return f"{m.group(1)}{name}" if name else m.group(0)
    s = re.sub(rf"(?<!\w)(see |mirror of |reason at |reason in |in |at |from |the |telemetry |dv in |\(|"
               rf"voir |copie de |dans |à |de |du |la |le |sur |en |compte |télémesure |motif dans ){'('}{H}{')'}\b",
               ref, s)
    # simulator-internal references: config file names, work-package tags
    s = re.sub(r"\s*\((?:subsystems/)?\w+\.yaml\)", "", s)
    s = re.sub(r"\blimits\.yaml\s+", tr("ground ", "sol "), s)
    s = re.sub(r"\bvs ground_stations\.yaml\b", tr("against the station list", "par rapport à la liste des stations"), s)
    s = re.sub(r"\binto orbit\.yaml ground_stations\b", tr("into the station list", "dans la liste des stations"), s)
    s = re.sub(r"\bdans orbit\.yaml ground_stations\b", "dans la liste des stations", s)
    s = re.sub(r"\bdans ground_stations de orbit\.yaml\b", "dans la liste des stations", s)
    s = re.sub(r"\s+de (?:subsystems/)?\w+\.yaml\b", "", s)
    s = re.sub(r"\bthe (\w+)\.yaml\s+", r"the \1 ", s)
    s = re.sub(r"\b(?:subsystems/)?\w+\.yaml\s+", "", s)
    s = re.sub(r"\bPhase [A-G]\d?(?: WP-\d+)?:\s*", "", s)
    s = re.sub(r"\s+[—-]+\s+[A-Z]{2}\d+(?:/[A-Z]{2}\d+)*\s*$", "", s)
    s = re.sub(r"\s{2,}", " ", s).replace(" ;", ";").replace(" ,", ",").replace("( ", "(")
    return s


def dec(s: str) -> str:
    """French number for reading: decimal comma, thousands grouped by a narrow no-break
    space from five digits (no effect in English)."""
    if LANG != "fr":
        return s

    def one(m):
        i, f = m.group(1), m.group(2) or ""
        if len(i) >= 5:
            i = re.sub(r"(?<=\d)(?=(\d{3})+$)", NNBSP, i)
        return i + ("," + f[1:] if f else "")
    return re.sub(r"(?<![\w.])(\d+)(\.\d+)?(?![\w.])", one, s)


def num(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, float):
        if v == int(v) and abs(v) < 1e6:
            return dec(f"{int(v)}" if abs(v) >= 100 else f"{v:g}")
        return dec(f"{v:g}")
    return dec(str(v))


def minus(s: str) -> str:
    """Typographic minus for negative numbers."""
    return re.sub(r"(?<![\w.])-(?=\d)", "−", s)


def band(lo, hi) -> str:
    if lo is None and hi is None:
        return "—"
    return minus(f"{num(lo)} {tr('to', 'à')} {num(hi)}")


def pus(kind: str, s, st) -> str:
    return f"{kind}[{s},{st}]"


def tm_refs(text: str) -> str:
    """Rewrite TM(a,b) / TC(a,b) to the book's TM[a,b] notation."""
    return re.sub(r"\b(TM|TC)\((\d+),\s*(\d+)\)", r"\1[\2,\3]", text or "")


def humanise(ident: str) -> str:
    s = str(ident).replace("_", " ").strip()
    s = re.sub(r"\b(eps|aocs|tcs|obc|obdh|ttc|rw\d|pa|tx|fpa|soc|can)\b",
               lambda m: m.group(1).upper(), s)
    return s[:1].upper() + s[1:]


ENUM_RE = re.compile(r"(-?\d+)\s*=\s*([A-Za-z][\w\- /+.]*?)(?=\s*(?:,|;|\)|$|\s-?\d+\s*=))")


def enum_from(desc: str) -> dict[int, str]:
    """Parse '0=OFF, 1=ON' style codes out of a description."""
    out = {}
    for m in ENUM_RE.finditer(desc or ""):
        try:
            out[int(m.group(1))] = m.group(2).strip()
        except ValueError:
            pass
    return out


# --------------------------------------------------------------------------
# Configuration model
# --------------------------------------------------------------------------

class Config:
    def __init__(self) -> None:
        self.params = load("telemetry/parameters.yaml")["parameters"]
        self.p_by_id = {p["id"]: p for p in self.params}
        self.p_by_name = {p["name"]: p for p in self.params}
        try:
            self.derived = load("telemetry/derived.yaml").get("derived_parameters", [])
        except FileNotFoundError:
            self.derived = []
        for d in self.derived:
            self.p_by_id.setdefault(d["id"], d)
        self.hk = load("telemetry/hk_structures.yaml")["structures"]
        self.limits = {l["param_id"]: l for l in load("mcs/limits.yaml")["limits"]}
        self.s12 = load("monitoring/s12_definitions.yaml")["s12_definitions"]
        self.s19 = load("monitoring/s19_rules.yaml")["s19_rules"]
        self.events = load("events/event_catalog.yaml")["events"]
        self.e_by_id = {e["id"]: e for e in self.events}
        self.tc = load("commands/tc_catalog.yaml")["commands"]
        self.fdir = load("subsystems/fdir.yaml")
        self.fprop = load("fdir/fault_propagation.yaml")
        self.sim = load("simulation.yaml")
        self.sim_raw = raw("simulation.yaml")
        self.eps = load("subsystems/eps.yaml")
        try:
            self.alarm_map = load("mcs/alarm_procedures.yaml")["alarm_procedures"]
        except FileNotFoundError:
            self.alarm_map = {}
        try:
            self.aocs_modes = {int(k): v["name"] for k, v in
                               load("aocs/aocs_mode_codes.yaml")["modes"].items()}
        except FileNotFoundError:
            self.aocs_modes = {}
        self.fdir_procs = {}
        pdir = CFG / "fdir" / "procedures"
        if pdir.is_dir():
            for f in sorted(pdir.glob("*.yaml")):
                self.fdir_procs[f.name] = yaml.safe_load(f.read_text(encoding="utf-8"))
        # S8 functions: func_id -> command (service 8 entries carrying func_id)
        self.func = {}
        for c in self.tc:
            if "func_id" in c:
                if c["func_id"] in self.func:
                    warn(f"function number used twice in tc_catalog: "
                         f"{self.func[c['func_id']]['name']} and {c['name']}")
                    continue
                self.func[c["func_id"]] = c
        self.cmd_by_name = {c["name"]: c for c in self.tc}
        # HK structure membership: param id -> [structure names]
        self.hk_of = defaultdict(list)
        for s in self.hk:
            for e in s.get("parameters", []):
                self.hk_of[e["param_id"]].append(s["name"])
        # power-line index -> name (order of eps.yaml power_lines)
        self.lines = list((self.eps.get("power_lines") or {}).keys())
        # card titles
        self.card_title = {}
        for f in sorted(OPS_CARDS.glob("*.yaml")):
            try:
                d = yaml.safe_load(f.read_text(encoding="utf-8"))
                t = d.get("title", {})
                self.card_title[d["id"]] = ((t.get(LANG) or t.get("en")) if isinstance(t, dict) else t)
            except Exception:  # noqa: BLE001 - a broken card must not stop the appendix
                pass
        # phase codes from the spacecraft_phase parameter description
        sp = self.p_by_name.get("eps.spacecraft_phase")
        self.phases = enum_from(sp.get("description", "")) if sp else {}

    # ---- lookups --------------------------------------------------------
    def pname(self, pid) -> str:
        p = self.p_by_id.get(pid)
        if p is None:
            warn(f"parameter id {pid:#06x} referenced but not in parameters.yaml/derived.yaml")
            return "(unknown parameter)"
        return p["name"]

    def ename(self, eid) -> str:
        e = self.e_by_id.get(eid)
        if e is None:
            warn(f"event id {eid:#06x} referenced but not in event_catalog.yaml")
            return "(unknown event)"
        return e["name"]

    def card_for_param(self, pid):
        return (self.alarm_map.get("by_parameter") or {}).get(pid)

    def card_for_event(self, eid):
        return (self.alarm_map.get("by_event") or {}).get(eid)

    def card_ref(self, cid) -> str:
        if not cid:
            return "—"
        t = self.card_title.get(cid)
        return f"{cid}" if not t else f"{cid} {t}"

    SIZES = {"uint8": ("B", 1), "int8": ("b", 1), "uint16": ("H", 2), "int16": ("h", 2),
             "uint32": ("I", 4), "int32": ("i", 4), "float32": ("f", 4)}

    def decode_args(self, cmd, data) -> str:
        """Render argument bytes as 'field: value' using the catalogue field types."""
        import struct
        if not data:
            return ""
        buf = bytes(int(b) & 0xFF for b in data)
        fields = cmd.get("fields") or []
        parts, pos = [], 0
        for f in fields:
            if pos >= len(buf):
                break
            fmt, size = self.SIZES.get(str(f.get("type", "uint8")), ("B", 1))
            if pos + size > len(buf):
                warn(f"{cmd['name']}: argument bytes too short for field {f.get('name')}")
                break
            val = struct.unpack(">" + fmt, buf[pos:pos + size])[0]
            pos += size
            if isinstance(val, float):
                val = round(val, 3)
                val = int(val) if val == int(val) else val
            parts.append(self._arg(cmd, f, val))
        if pos < len(buf):
            warn(f"{cmd['name']}: {len(buf) - pos} argument byte(s) beyond the catalogue fields")
        return ", ".join(parts)

    def _arg(self, cmd, f, val) -> str:
        fname = str(f.get("name", "arg"))
        label = None
        if fname in ("line_index", "line") and isinstance(val, int) and 0 <= val < len(self.lines):
            label = self.lines[val]
        elif cmd["name"] == "AOCS_SET_MODE" and fname == "mode":
            label = self.aocs_modes.get(val)
        elif "wheel" in fname and isinstance(val, int):
            label = tr("all wheels", "toutes les roues") if val == 255 else tr(f"wheel {val + 1}", f"roue {val + 1}")
        if label is None and isinstance(val, int):
            label = enum_from(f.get("description", "")).get(val)
        if "wheel" in fname and label:
            return label
        pct = fname.endswith("_pct")
        shown = fname.replace("_idx", "").replace("_index", "").replace("_pct", "").replace("_", " ")
        if fname == "on":
            shown = "state"
        if LANG == "fr":
            shown = ARG_FR.get(shown, shown)
            if label is not None:
                label = VALUE_FR.get(str(label), label)
        v = label if label is not None else (dec(str(val)) if isinstance(val, float) else val)
        return f"{shown} {v}" + (sp() + "%" if pct and label is None else "")

    def phase_name(self, n) -> str:
        if n is None:
            return tr("all phases", "toutes les phases")
        return tr(f"from phase {n} ({self.phases.get(n, '?')})", f"dès la phase {n} ({self.phases.get(n, '?')})")


# French names of decoded command arguments (field names are humanised identifiers) and of the
# few argument values that are English words rather than identifiers or enum names.
ARG_FR = {"line": "ligne", "state": "état", "mode": "mode", "unit": "unité", "bus": "bus", "target rpm": "consigne tr/min",
          "circuit": "circuit", "max duty": "rapport cyclique max.", "stage": "niveau", "level": "niveau", "rate": "débit",
          "branch": "branche", "power": "puissance", "duration": "durée"}
VALUE_FR = {"off": "arrêt", "on": "marche", "standby": "veille", "safe": "survie", "both": "les deux",
            "battery": "batterie"}


# --------------------------------------------------------------------------
# Sections
# --------------------------------------------------------------------------

SUBSYS_TITLE_EN = OrderedDict([
    ("eps", "Electrical power (EPS)"),
    ("aocs", "Attitude and orbit control (AOCS)"),
    ("tcs", "Thermal control (TCS)"),
    ("obdh", "On-board data handling (OBDH)"),
    ("ttc", "Telemetry, tracking and command (TT&C)"),
    ("payload", "Payload"),
    ("prop", "Propulsion"),
    ("spacecraft", "Spacecraft-level status"),
    ("fdir", "FDIR status"),
    ("sys", "System"),
])
SUBSYS_TITLE_FR = OrderedDict([
    ("eps", "Puissance électrique (EPS)"),
    ("aocs", "Contrôle d'attitude et d'orbite (SCAO)"),
    ("tcs", "Contrôle thermique (TCS)"),
    ("obdh", "Gestion de bord (OBDH)"),
    ("ttc", "Télémesure, poursuite et télécommande (TT&C)"),
    ("payload", "Charge utile"),
    ("prop", "Propulsion"),
    ("spacecraft", "État au niveau du satellite"),
    ("fdir", "État FDIR"),
    ("sys", "Système"),
])
SUBSYS_TITLE = SUBSYS_TITLE_EN      # the key order; titles come from subsys_title()


def subsys_title(sub: str) -> str:
    return (SUBSYS_TITLE_FR if LANG == "fr" else SUBSYS_TITLE_EN).get(sub, sub.upper())


SEVERITY_FR = {"High": "Élevée", "Medium": "Moyenne", "Low": "Faible", "Info": "Info",
               "Warning": "Avertissement", "Alarm": "Alarme", "Critical": "Critique"}


def sev(s: str) -> str:
    return SEVERITY_FR.get(s, s) if LANG == "fr" else s


# French for the FDIR action identifiers that the English edition humanises
FDIR_ACTION_FR = {
    "payload_poweroff": "Mise hors tension de la charge utile", "safe_mode_eps": "Mode survie EPS",
    "safe_mode_aocs": "Mode survie SCAO", "safe_mode_obc": "Mode survie OBC",
    "heater_off_battery": "Réchauffeur batterie à l'arrêt", "heater_auto_battery": "Réchauffeur batterie en automatique",
    "spacecraft_emergency": "Urgence satellite", "pa_off": "Arrêt du PA",
    "disable_rw1": "Désactivation RW1", "disable_rw2": "Désactivation RW2",
    "disable_rw3": "Désactivation RW3", "disable_rw4": "Désactivation RW4",
}


def action_name(ident) -> str:
    if LANG == "fr" and ident in FDIR_ACTION_FR:
        return FDIR_ACTION_FR[ident]
    if LANG == "fr" and ident not in (None, "—"):
        FR_FALLBACK.append(f"FDIR action identifier {ident} (humanised in English)")
    return humanise(ident)


class Writer:
    def __init__(self) -> None:
        self.lines: list[str] = []
        # Table B.1 is the contents table of the printed stub (chapters/21_...),
        # so the online tables are numbered on from B.2.
        self.tab = TABLE_OFFSET

    def __call__(self, s: str = "") -> None:
        self.lines.append(fr_typo(s) if not s.startswith("|") else s)

    def table(self, caption: str, header: list[str], rows: list[list[str]]) -> None:
        self.tab += 1
        self(f"**{tr('Table', 'Tableau')} B.{self.tab}** — {caption}")
        self()
        self("| " + " | ".join(header) + " |")
        self("|" + "|".join("---" for _ in header) + "|")
        for r in rows:
            self("| " + " | ".join(cell(c) for c in r) + " |")
        self()


def sec_intro(w: Writer, cfg: Config, prov: str) -> None:
    w(tr("# Appendix B — Telemetry, Monitoring and FDIR Reference",
         "# Annexe B — Référence de télémesure, de surveillance et de FDIR"))
    w()
    w(tr("*Online appendix to* Spacecraft Mission Operations. *Generated from the EOSAT-1 "
         "simulator configuration; do not edit by hand.*",
         "*Annexe en ligne de* Exploitation des missions spatiales. *Produite à partir de la configuration "
         "du simulateur d'EOSAT-1 ; ne pas modifier à la main.*"))
    w()
    w(tr(f"Configuration baseline: {prov}.", f"Configuration de référence : {prov}."))
    w()
    w(tr("This appendix lists, for EOSAT-1, every downlinked telemetry parameter with its unit, "
         "meaning and ground limits; every event the spacecraft reports; every on-board monitoring "
         "definition (PUS service 12); every event-action rule (service 19); and the on-board fault "
         "detection, isolation and recovery (FDIR) logic, from the threshold rules to the escalation "
         "ladder. The chapters explain how these are used: Chapter 6 (limits, staleness and alarms), "
         "Chapter 17 (on-board FDIR and the anomaly method) and Chapter 18 (contingency cards). "
         "Parameters, events and commands are named by their EOSAT-1 identifiers; numeric identifiers "
         "are deliberately left out.",
         "Cette annexe recense, pour EOSAT-1, chaque paramètre de télémesure transmis au sol avec son unité, "
         "sa signification et ses limites sol ; chaque événement que rapporte le satellite ; chaque définition "
         "de surveillance de bord (service PUS 12) ; chaque règle d'événement-action (service 19) ; et la "
         "logique de bord de détection, isolation et reprise des pannes (FDIR), des règles de seuil jusqu'à "
         "l'échelle d'escalade. Les chapitres expliquent comment s'en servir : chapitre 6 (limites, péremption "
         "et alarmes), chapitre 17 (FDIR de bord et méthode de traitement des anomalies) et chapitre 18 "
         "(fiches de contingence). Les paramètres, les événements et les commandes sont désignés par leurs "
         "identifiants EOSAT-1 ; les identifiants numériques sont volontairement omis."))
    w()
    w(tr("## How to read the tables", "## Comment lire les tableaux"))
    w()
    w(tr("- **Yellow** and **red** are the ground limits checked by the mission control system. "
         "A value outside the yellow band is a warning; outside the red band, the operator acts. "
         "A dash means the parameter has no ground limit.",
         "- **Jaune** et **Rouge** sont les limites sol contrôlées par le système de contrôle de mission. "
         "Une valeur hors de la bande jaune est un avertissement ; hors de la bande rouge, l'opérateur agit. "
         "Un tiret signifie que le paramètre n'a pas de limite sol."))
    w(tr("- **Packet** names the housekeeping packet that carries the parameter periodically. "
         "*On request* means the parameter is not in a periodic packet and is read with a "
         "parameter-management request when needed.",
         "- **Paquet** désigne le paquet de servitude qui transporte périodiquement le paramètre. "
         "*Sur demande* signifie que le paramètre ne figure dans aucun paquet périodique et qu'il est lu, "
         "au besoin, par une requête de gestion des paramètres."))
    w(tr("- **Card** is the operations card the mission control system offers when the parameter "
         "or event raises an alarm. Card IDs match Appendix A.",
         "- **Fiche** est la fiche d'exploitation que propose le système de contrôle de mission lorsque le "
         "paramètre ou l'événement déclenche une alarme. Les identifiants de fiche sont ceux de l'annexe A."))
    w(tr("- Telecommands are written TC[service,subtype] and telemetry reports TM[service,subtype], "
         "as in the book; the numbers are taken from the EOSAT-1 command catalogue.",
         "- Les télécommandes sont notées TC[service,sous-type] et les rapports de télémesure "
         "TM[service,sous-type], comme dans le livre ; les numéros proviennent du catalogue de commandes "
         "d'EOSAT-1."))
    w()


def is_sim_only(p) -> bool:
    """Simulator-only values: instructor visibility, or flagged as such in the description."""
    return p.get("visibility") == "instructor" or "instructor-facing" in str(p.get("description", ""))


def is_ground(p) -> bool:
    """Computed on the ground: ground-derived visibility, or the procedure-runner state."""
    return p.get("visibility") == "ground_derived" or str(p["name"]).startswith("proc.")


def pdesc(p) -> str:
    return loc(f"tm:{p['name']}:description", p.get("description")) or "—"


def sec_params(w: Writer, cfg: Config) -> None:
    w(tr("## B.1 Telemetry parameters", "## B.1 Paramètres de télémesure"))
    w()
    hidden = [p for p in cfg.params if is_sim_only(p)]
    stubs = [p for p in cfg.params if p.get("stub")]
    gder = [p for p in cfg.params if is_ground(p)]
    shown = [p for p in cfg.params if not (is_sim_only(p) or is_ground(p) or p.get("stub"))]
    w(tr(f"EOSAT-1 defines {len(shown)} spacecraft telemetry parameters, grouped below by subsystem. "
         f"A further {len(gder) + len(cfg.derived)} quantities are computed on the ground and are listed in B.2. "
         f"Simulator-only values (model coefficients visible to an instructor, {len(hidden)} in all) and "
         f"{len(stubs)} reserved placeholders are not spacecraft telemetry and are omitted.",
         f"EOSAT-1 définit {len(shown)} paramètres de télémesure du satellite, regroupés ci-dessous par "
         f"sous-système. {len(gder) + len(cfg.derived)} autres grandeurs sont calculées au sol et figurent en B.2. "
         f"Les valeurs propres au simulateur (coefficients de modèle visibles par l'instructeur, {len(hidden)} au "
         f"total) et {len(stubs)} emplacements réservés ne sont pas de la télémesure du satellite et sont omis."))
    w()
    by_sub = defaultdict(list)
    for p in shown:
        by_sub[p["subsystem"]].append(p)
    order = list(SUBSYS_TITLE) + sorted(set(by_sub) - set(SUBSYS_TITLE))
    for sub in order:
        ps = by_sub.get(sub)
        if not ps:
            continue
        title = subsys_title(sub)
        w(f"### {title}")
        w()
        rows = []
        for p in sorted(ps, key=lambda x: x["name"]):
            lim = cfg.limits.get(p["id"], {})
            y = band(lim.get("yellow_low"), lim.get("yellow_high")) if lim else "—"
            r = band(lim.get("red_low"), lim.get("red_high")) if lim else "—"
            if lim.get("valid_when"):
                vw = lim["valid_when"]
                y += tr(f" (checked only while {cfg.pname(vw['param_id'])} allows)",
                        f" (contrôlée seulement lorsque {cfg.pname(vw['param_id'])} le permet)")
            hk = ", ".join(cfg.hk_of.get(p["id"], [])) or tr("On request", "Sur demande")
            rows.append([p["name"], unit(p.get("units")), pdesc(p),
                         y, r, hk, cfg.card_for_param(p["id"]) or "—"])
        w.table(tr(f"{title}: telemetry parameters", f"{title} : paramètres de télémesure"),
                tr(["Parameter", "Unit", "Description", "Yellow", "Red", "Packet", "Card"],
                   ["Paramètre", "Unité", "Description", "Jaune", "Rouge", "Paquet", "Fiche"]), rows)


def sec_derived(w: Writer, cfg: Config) -> None:
    w(tr("## B.2 Ground-derived quantities", "## B.2 Grandeurs calculées au sol"))
    w()
    w(tr("These values are not measured on board. The ground computes them from received telemetry, "
         "the orbit prediction, the station's receiver or the procedure runner, and displays them "
         "beside the telemetry. "
         "They can be limit-checked on the ground, but no on-board monitor or rule can use them.",
         "Ces valeurs ne sont pas mesurées à bord. Le sol les calcule à partir de la télémesure reçue, de la "
         "prévision d'orbite, du récepteur de la station ou de l'exécuteur de procédures, et les affiche à côté "
         "de la télémesure. Elles peuvent faire l'objet d'un contrôle de limites au sol, mais aucune surveillance "
         "ni aucune règle de bord ne peut les utiliser."))
    w()
    rows = []
    for p in sorted([p for p in cfg.params if is_ground(p) and not is_sim_only(p)] + list(cfg.derived),
                    key=lambda x: x["name"]):
        lim = cfg.limits.get(p["id"], {})
        rows.append([p["name"], unit(p.get("units")), pdesc(p),
                     band(lim.get("yellow_low"), lim.get("yellow_high")) if lim else "—",
                     band(lim.get("red_low"), lim.get("red_high")) if lim else "—"])
    w.table(tr("Ground-derived quantities", "Grandeurs calculées au sol"),
            tr(["Quantity", "Unit", "Description", "Yellow", "Red"],
               ["Grandeur", "Unité", "Description", "Jaune", "Rouge"]), rows)


def sec_hk(w: Writer, cfg: Config) -> None:
    w(tr("## B.3 Housekeeping packets", "## B.3 Paquets de servitude"))
    w()
    w(tr("Periodic housekeeping is grouped into the packets below (PUS service 3). The interval is "
         "the default generation period; the ground can change it, and the downlink rate decides "
         "how much of it reaches the ground during a pass.",
         "La télémesure de servitude périodique est regroupée dans les paquets ci-dessous (service PUS 3). "
         "L'intervalle est la période de génération par défaut ; le sol peut la modifier, et le débit de la "
         "liaison descendante détermine la part qui parvient au sol pendant un passage."))
    w()
    rows = []
    for s in cfg.hk:
        rows.append([s["name"], f"{num(s.get('interval_s'))}{sp()}s" if s.get("interval_s") else "—",
                     str(len(s.get("parameters", [])))])
    w.table(tr("Housekeeping packets", "Paquets de servitude"),
            tr(["Packet", "Default interval", "Parameters"], ["Paquet", "Intervalle par défaut", "Paramètres"]), rows)


def sec_events(w: Writer, cfg: Config) -> None:
    w(tr("## B.4 Events", "## B.4 Événements"))
    w()
    w(tr("Events are reported by PUS service 5 with one of four severities: information, and low, "
         "medium or high. A high-severity event raises an alarm on the ground. Events are also the "
         "triggers of many event-action rules (B.6).",
         "Les événements sont rapportés par le service PUS 5 avec l'une de quatre gravités : information, "
         "puis faible, moyenne ou élevée. Un événement de gravité élevée déclenche une alarme au sol. Les "
         "événements sont aussi les déclencheurs de nombreuses règles d'événement-action (B.6)."))
    w()
    by_sub = defaultdict(list)
    for e in cfg.events:
        if is_sim_only(e):
            continue
        by_sub[e.get("subsystem", "other")].append(e)
    rows = []
    order = ["orbital"] + list(SUBSYS_TITLE) + sorted(set(by_sub) - set(SUBSYS_TITLE) - {"orbital"})
    for sub in order:
        for e in by_sub.get(sub, []):
            rows.append([e["name"], sub.upper() if sub != "orbital" else tr("Orbit", "Orbite"),
                         sev(e.get("severity", "—").capitalize() if e.get("severity") != "INFO" else "Info"),
                         loc(f"evt:{e['name']}:description", e.get("description")) or "—",
                         cfg.card_for_event(e["id"]) or "—"])
    w.table(tr("Events", "Événements"),
            tr(["Event", "Subsystem", "Severity", "Meaning", "Card"],
               ["Événement", "Sous-système", "Gravité", "Signification", "Fiche"]), rows)


def s12_index(cfg: Config):
    idx = defaultdict(list)
    for d in cfg.s12:
        idx[d["param_id"]].append(d)
    return idx


def sec_s12(w: Writer, cfg: Config) -> None:
    w(tr("## B.5 On-board monitoring (PUS service 12)", "## B.5 Surveillance de bord (service PUS 12)"))
    w()
    w(tr(f"The on-board software checks {len(cfg.s12)} monitoring definitions once a second. An "
         "*absolute* check tests the value against a low and a high limit; a *delta* check tests the "
         "change since the previous check. *Repetition* is the number of consecutive out-of-limit "
         "checks needed before the monitor reports; a *validity* condition means the monitor is "
         "checked only while another parameter says the check makes sense (for example, only while "
         "the solar-array string is lit). A crossing is reported to the ground as a check-transition "
         "report and an event; where a rule in B.6 is armed on the parameter, the spacecraft also "
         "acts on its own.",
         f"Le logiciel de bord contrôle {len(cfg.s12)} définitions de surveillance une fois par seconde. Un "
         "contrôle *absolu* compare la valeur à une limite basse et à une limite haute ; un contrôle *delta* "
         "examine la variation depuis le contrôle précédent. La *répétition* est le nombre de contrôles "
         "consécutifs hors limites nécessaires avant que la surveillance ne le signale ; une condition de "
         "*validité* signifie que la surveillance n'est contrôlée que lorsqu'un autre paramètre indique que le "
         "contrôle a un sens (par exemple, seulement lorsque la chaîne du générateur solaire est éclairée). Un "
         "franchissement est signalé au sol par un rapport de transition de contrôle et un événement ; "
         "lorsqu'une règle de B.6 est armée sur le paramètre, le satellite agit aussi de lui-même."))
    w()
    armed = defaultdict(list)
    for r in cfg.s19:
        t = r.get("trigger") or {}
        if t.get("kind") == "param":
            armed[t["id"]].append(str(r["ea_id"]))
    rows = []
    for i, d in enumerate(cfg.s12, 1):
        cond = []
        if d.get("repetition"):
            cond.append(tr(f"repetition {d['repetition']}", f"répétition {d['repetition']}"))
        if d.get("validity"):
            v = d["validity"]
            cond.append(tr(f"valid only while {cfg.pname(v['param_id'])} matches",
                           f"valide seulement si {cfg.pname(v['param_id'])} concorde"))
        rows.append([str(i), loc(f"s12:{d['param_id']}.{i - 1}:name", d.get("name")) or "—",
                     cfg.pname(d["param_id"]),
                     tr("Delta", "Delta") if d.get("check_type") == 1 else tr("Absolute", "Absolu"),
                     minus(num(d.get("low_limit"))), minus(num(d.get("high_limit"))),
                     unit(cfg.p_by_id.get(d["param_id"], {}).get("units")),
                     sev(str(d.get("severity", "—")).capitalize()),
                     "; ".join(cond) or "—",
                     ", ".join(armed.get(d["param_id"], [])) or "—",
                     cfg.card_for_param(d["param_id"]) or "—"])
    w.table(tr("On-board monitoring definitions", "Définitions de surveillance de bord"),
            tr(["#", "Monitor", "Parameter", "Check", "Low", "High", "Unit", "Severity",
                "Conditions", "Arms rule", "Card"],
               ["N°", "Surveillance", "Paramètre", "Contrôle", "Bas", "Haut", "Unité", "Gravité",
                "Conditions", "Règle armée", "Fiche"]), rows)


SYN = {"ttc": {"transponder", "tx", "pa", "ttc"}, "pa": {"pa", "tx", "transponder"},
       "power": {"off", "power", "shed"}, "off": {"off", "stop", "shed", "standby"},
       "mode": {"mode", "safe", "standby"}, "st": {"st2", "st1", "st", "tracker"},
       "select": {"switch", "fallback", "select"}, "desaturate": {"desaturation"},
       "disable": {"disable"}, "switch": {"switch"}, "scrub": {"scrub"},
       "abort": {"abort"}, "disarm": {"disarm"}, "iso": {"isolate"}, "close": {"isolate"},
       "set": set(), "eps": set(), "aocs": set(), "obc": set(), "payload": set(), "prop": set()}


def action_matches(desc: str, cmd: str, args: str = "") -> bool:
    """Crude check that a rule's stated response and its command (or its decoded
    arguments, e.g. "mode off") share a word."""
    target = desc.split("->")[-1].lower()
    words = set(re.findall(r"[a-z0-9]+", target))
    for tok in cmd.lower().split("_") + re.findall(r"[a-z0-9]+", (args or "").lower()):
        if tok in words or SYN.get(tok, set()) & words:
            if SYN.get(tok) == set():
                continue
            return True
    return False


def sec_s19(w: Writer, cfg: Config) -> None:
    w(tr("## B.6 Event-action rules (PUS service 19)", "## B.6 Règles d'événement-action (service PUS 19)"))
    w()
    n_on = sum(1 for r in cfg.s19 if r.get("enabled", True))
    w(tr(f"An event-action rule links an on-board condition to one function that the spacecraft "
         f"executes at once, with no operator in the loop. EOSAT-1 carries {len(cfg.s19)} rules, "
         f"{n_on} enabled at launch. A rule is triggered either by an event (B.4) or by an on-board "
         f"monitor (B.5) leaving its limits; *side* says whether only the high or only the low "
         f"crossing arms it. The rule number is the event-action definition number the ground uses "
         f"to enable, disable or report the rule. *Card* is the card the ground uses when the "
         f"trigger raises an alarm.",
         f"Une règle d'événement-action relie une condition de bord à une fonction que le satellite exécute "
         f"aussitôt, sans opérateur dans la boucle. EOSAT-1 embarque {len(cfg.s19)} règles, dont {n_on} "
         f"activées au lancement. Une règle est déclenchée soit par un événement (B.4), soit par une "
         f"surveillance de bord (B.5) qui sort de ses limites ; le *côté* indique si seul le franchissement "
         f"haut ou seul le franchissement bas l'arme. Le numéro de règle est le numéro de définition "
         f"d'événement-action que le sol utilise pour activer, désactiver ou faire rapporter la règle. La "
         f"*fiche* est celle qu'utilise le sol lorsque le déclencheur provoque une alarme."))
    w()
    idx = s12_index(cfg)
    rows = []
    for r in cfg.s19:
        t = r.get("trigger") or {}
        kind = t.get("kind", "event" if "event_type" in r else "?")
        tid = t.get("id", r.get("event_type"))
        if kind == "param":
            trig = tr(f"Monitor on {cfg.pname(tid)}", f"Surveillance de {cfg.pname(tid)}")
            card = cfg.card_for_param(tid)
            if tid not in idx:
                warn(f"S19 rule {r['ea_id']}: parameter trigger {cfg.pname(tid)} has no S12 monitor")
            side = t.get("limit", "any")
            side = {"any": tr("either", "les deux"), "high": tr("high", "haut"),
                    "low": tr("low", "bas")}.get(side, side)
        else:
            trig = tr(f"Event {cfg.ename(tid)}", f"Événement {cfg.ename(tid)}")
            card = cfg.card_for_event(tid)
            side = "—"
        fid = r.get("action_func_id")
        cmd = cfg.func.get(fid)
        if cmd is None:
            warn(f"S19 rule {r['ea_id']}: action function {fid} not in tc_catalog")
            act = tr("(unknown function)", "(fonction inconnue)")
            cmd = None
        else:
            args = cfg.decode_args(cmd, r.get("action_data"))
            act = f"{cmd['name']}" + (f" ({args})" if args else "")
        tcs = pus('TC', cmd.get('service'), cmd.get('subtype')) if cmd else "—"
        if LANG == "en" and cmd is not None and not action_matches(
                r.get("description", ""), cmd["name"], cfg.decode_args(cmd, r.get("action_data")) or ""):
            warn(f"S19 rule {r['ea_id']}: description '{r.get('description')}' may not match "
                 f"its action {cmd['name']}")
        purpose = r.get("description", r.get("name", "—"))
        if r.get("description"):
            purpose = loc(f"s19:{r.get('name')}:description", purpose)
        rows.append([str(r["ea_id"]), purpose.replace("->", "→"),
                     trig, side, act, tcs, tr("Yes", "Oui") if r.get("enabled", True) else tr("No", "Non"),
                     card or "—"])
    w.table(tr("Event-action rules", "Règles d'événement-action"),
            tr(["Rule", "Purpose", "Trigger", "Side", "Action", "PUS", "Enabled", "Card"],
               ["Règle", "Objet", "Déclencheur", "Côté", "Action", "PUS", "Activée", "Fiche"]), rows)
    w(tr("The *Purpose* column is the rule's own description; the *Action* column is what the rule "
         "actually commands. Where the two disagree, the action is what the spacecraft does.",
         "La colonne *Objet* est la description propre de la règle ; la colonne *Action* est ce que la règle "
         "commande réellement. Lorsque les deux divergent, c'est l'action que le satellite exécute."))
    w()


def sec_fdir(w: Writer, cfg: Config) -> None:
    w(tr("## B.7 FDIR logic and escalation ladder", "## B.7 Logique FDIR et échelle d'escalade"))
    w()
    w(tr("On-board FDIR works in layers, from the narrowest response to the widest. Monitors (B.5) "
         "and event-action rules (B.6) handle single conditions. Above them, the FDIR threshold rules "
         "below assign each fault a level: level 1 is a local response inside one unit or subsystem, "
         "level 2 puts a subsystem or the spacecraft into a safe configuration, and level 3 is a "
         "spacecraft emergency. Under falling power, a fixed ladder of protections sheds load in a "
         "set order. If a response does not clear the fault, a recovery sequence escalates.",
         "La FDIR de bord fonctionne par couches, de la réponse la plus étroite à la plus large. Les "
         "surveillances (B.5) et les règles d'événement-action (B.6) traitent des conditions isolées. Au-dessus, "
         "les règles de seuil FDIR ci-dessous attribuent un niveau à chaque panne : le niveau 1 est une réponse "
         "locale, à l'intérieur d'un équipement ou d'un sous-système ; le niveau 2 place un sous-système ou le "
         "satellite dans une configuration sûre ; et le niveau 3 est une urgence satellite. Lorsque la puissance "
         "baisse, une échelle fixe de protections déleste les charges dans un ordre établi. Si une réponse "
         "n'élimine pas la panne, une séquence de reprise passe au niveau supérieur."))
    w()

    # ---- threshold rules ------------------------------------------------
    w(tr("### FDIR threshold rules", "### Règles de seuil FDIR"))
    w()
    rows = []
    op_word = {"<": ("below", "inférieur à"), ">": ("above", "supérieur à"), "<=": ("at or below", "inférieur ou égal à"),
               ">=": ("at or above", "supérieur ou égal à"), "==": ("==", "égal à")}
    for r in cfg.fdir.get("rules", []):
        p = cfg.p_by_name.get(r["parameter"])
        u = unit(p.get("units")) if p else ""
        cond = str(r.get("condition", "")).strip()
        m = re.match(r"([<>]=?|==)", cond)
        op = m.group(1) if m else cond
        if LANG == "fr":
            val = minus(num(r.get('threshold')))
            thr = f"{op_word.get(op, (op, op))[1]} {val}" + (("" if u == "°" else sp()) + u if u and u != '—' else "")
        else:
            thr = f"{op} {minus(num(r.get('threshold')))} {u if u != '—' else ''}".strip()
            thr = (thr.replace("<", "below").replace(">", "above")
                   .replace("below=", "at or below").replace("above=", "at or above"))
        extra = []
        if r.get("persist_s"):
            extra.append(tr(f"held {num(r['persist_s'])} s", f"maintenu {num(r['persist_s'])}{sp()}s"))
        if r.get("on_clear"):
            extra.append(tr(f"on clear: {humanise(r['on_clear']).lower()}",
                            f"à la disparition : {action_name(r['on_clear']).lower()}"))
        rows.append([r["parameter"], thr,
                     str(r.get("level", "—")), action_name(r.get("action", "—")),
                     cfg.phase_name(r.get("min_phase")) if r.get("min_phase") is not None else tr("All", "Toutes"),
                     "; ".join(extra) or "—"])
    w.table(tr("FDIR threshold rules", "Règles de seuil FDIR"),
            tr(["Parameter", "Condition", "Level", "Response", "Armed", "Notes"],
               ["Paramètre", "Condition", "Niveau", "Réponse", "Armée", "Remarques"]), rows)

    # ---- power protection ladder ----------------------------------------
    eps_sim = cfg.sim.get("eps", {})
    bp = eps_sim.get("bus_protection", {})
    ls = eps_sim.get("load_shed", {})
    soc_comment = {}
    for key in bp:
        m = re.search(rf"^\s*{key}:\s*[\d.]+\s*#\s*([\d.]+)\s*%\s*[—-]+\s*(.*)$", cfg.sim_raw, re.M)
        if m:
            soc_comment[key] = (m.group(1), m.group(2).strip())
    named = {
        "uv_v": tr("Bus under-voltage: warning event, on-board monitor warning, ground yellow; the spacecraft starts shedding load",
                   "Sous-tension du bus : événement d'avertissement, avertissement de la surveillance de bord, jaune au sol ; "
                   "le satellite commence à délester"),
        "eps_safe_v": tr("EPS safe mode (FDIR level 2): alarm event, on-board monitor alarm, ground red",
                         "Mode survie EPS (FDIR niveau 2) : événement d'alarme, alarme de la surveillance de bord, rouge au sol"),
        "aocs_safe_v": tr("AOCS to the sun-safe hold (FDIR level 2)",
                          "SCAO en maintien de sécurité pointé Soleil (FDIR niveau 2)"),
        "cascade_v": tr("Under-voltage fault cascade: AOCS safe, payload off, non-essential heaters off",
                        "Cascade de pannes de sous-tension : SCAO en survie, charge utile arrêtée, réchauffeurs non "
                        "essentiels arrêtés"),
    }
    steps = []
    for k, v in bp.items():
        if k == "ov_v":
            continue
        txt = named.get(k, humanise(k))
        if LANG == "fr" and k not in named:
            FR_FALLBACK.append(f"bus-protection level {k} (humanised in English)")
        steps.append((float(v), txt, soc_comment.get(k, ("", ""))[0]))
    for line, v in (ls.get("levels_v") or {}).items():
        steps.append((float(v), tr(f"Load shed: {line} line switched off", f"Délestage : ligne {line} coupée"), ""))
    steps.sort(key=lambda x: -x[0])
    w(tr("### Power protection ladder", "### Échelle de protection électrique"))
    w()
    w(tr("As the bus voltage falls, the protections act in the order below, highest voltage first. "
         "Each line is shed only when the bus reaches its own level, so the ground can shed a line "
         "before the spacecraft does. Shed lines are restored one at a time, in reverse order, once "
         f"the bus recovers {num(ls.get('restore_hysteresis_v'))} V above the under-voltage level"
         + ("" if ls.get("auto_restore", True) else " (automatic restore is disabled)") + ".",
         "Quand la tension du bus baisse, les protections agissent dans l'ordre ci-dessous, en commençant par "
         "la tension la plus haute. Chaque ligne n'est délestée que lorsque le bus atteint son propre niveau : "
         "le sol peut donc délester une ligne avant le satellite. Les lignes délestées sont rétablies une à une, "
         f"dans l'ordre inverse, dès que le bus remonte de {num(ls.get('restore_hysteresis_v'))} V au-dessus du "
         "niveau de sous-tension"
         + ("" if ls.get("auto_restore", True) else " (le rétablissement automatique est désactivé)") + "."))
    w()
    w.table(tr("Bus-voltage protection ladder", "Échelle de protection en tension du bus"),
            tr(["Bus voltage", "Approx. state of charge", "What happens"],
               ["Tension du bus", "État de charge approx.", "Ce qui se passe"]),
            [[f"{dec(f'{v:.1f}')}{sp()}V", f"{dec(s)}{sp()}%" if s else "—", t] for v, t, s in steps])

    # ---- SoC load-shed stages -------------------------------------------
    st = cfg.fprop.get("load_shedding_stages", {})
    thr = eps_sim.get("load_shed", {}).get("soc_stage_thresholds_pct") or []
    cmd_fr = {"mode": "mode", "heater duty": "rapport cyclique des réchauffeurs", "power level": "niveau de puissance"}
    rows = []
    for i, (k, s) in enumerate(st.items()):
        if k == "stage_0":
            continue
        n = int(k.split("_")[1])
        soc = thr[n - 1] if n - 1 < len(thr) else s.get("soc_threshold")
        if thr and n - 1 < len(thr) and s.get("soc_threshold") not in (None, thr[n - 1]):
            warn(f"load-shed {k}: fault_propagation soc_threshold {s.get('soc_threshold')} "
                 f"differs from simulation.yaml {thr[n - 1]}")
        lines = ", ".join(pl["line"] for pl in s.get("power_lines", [])) or "—"
        cmds = []
        for c in s.get("subsystem_commands", []):
            val = c.get("value")
            if c["subsystem"] == "aocs" and c["command"] == "mode":
                val = cfg.aocs_modes.get(val, val)
            elif c["subsystem"] == "payload" and c["command"] == "mode":
                val = {0: tr("off", "arrêt"), 1: tr("standby", "veille")}.get(val, val)
            elif c["command"] == "heater_duty":
                val = f"{int(float(val) * 100)}{sp()}%"
            cname = c["command"].replace("_", " ")
            if LANG == "fr":
                cname = cmd_fr.get(cname, cname)
            cmds.append(f"{c['subsystem'].upper()} {cname} {val}")
        rows.append([str(n), loc(f"loadshed:{k}:name", s.get("name")) or "—",
                     tr(f"below {num(soc)} %", f"sous {num(soc)}{sp()}%"), lines, "; ".join(cmds) or "—"])
    w(tr("### Load-shed stages (battery state of charge)", "### Paliers de délestage (état de charge de la batterie)"))
    w()
    w(tr("Independently of the bus-voltage ladder, FDIR enters a load-shed stage when the battery "
         "state of charge falls below each threshold.",
         "Indépendamment de l'échelle en tension du bus, la FDIR passe à un palier de délestage lorsque l'état "
         "de charge de la batterie descend sous chaque seuil."))
    w()
    w.table(tr("Load-shed stages", "Paliers de délestage"),
            tr(["Stage", "Name", "Entry", "Lines switched off", "Subsystem commands"],
               ["Palier", "Nom", "Entrée", "Lignes coupées", "Commandes aux sous-systèmes"]), rows)

    # ---- fault cascades -------------------------------------------------
    rows = []
    for f in cfg.fprop.get("fault_cascades", []):
        cond = f.get("condition", "")
        if cond == "bitset":
            trig = tr(f"{f['primary_param']} flag set", f"indicateur {f['primary_param']} positionné")
        else:
            p = cfg.p_by_name.get(f["primary_param"])
            u = unit(p.get("units")) if p else "—"
            word = {"<": tr("below", "inférieur à"), ">": tr("above", "supérieur à"),
                    "==": tr("equals", "égal à")}.get(cond, cond)
            trig = f"{f['primary_param']} {word} {minus(num(f.get('threshold')))}" + (
                (("" if u == "°" and LANG == "fr" else sp()) + u) if u != "—" else "")
        if f.get("persist_s"):
            trig += tr(f" for {num(f['persist_s'])} s", f" pendant {num(f['persist_s'])}{sp()}s")
        parts = []
        for c in f.get("cascades", []):
            ckey = f"fdircascade:{f['fault_id']}.{c['target_subsystem']}.{c['action']}:description"
            cdesc = loc(ckey, c.get("description")) or humanise(c["action"])
            parts.append(f"{c['target_subsystem'].upper()}{tr(': ', ' : ')}{cdesc} (+{num(c.get('delay_s'))}{sp()}s)")
        casc = "; ".join(parts)
        rows.append([loc(f"fdir:{f['fault_id']}:description", f.get("description")) or f["fault_id"], trig, casc,
                     humanise(f["recovery"]).replace(" recovery", "") if f.get("recovery") else "—"])
    w(tr("### Fault cascades", "### Cascades de pannes"))
    w()
    w(tr("A fault cascade models the secondary responses that one primary fault sets off in other "
         "subsystems, each after a short delay.",
         "Une cascade de pannes modélise les réponses secondaires qu'une panne primaire déclenche dans "
         "d'autres sous-systèmes, chacune après un court délai."))
    w()
    w.table(tr("Fault cascades", "Cascades de pannes"),
            tr(["Fault", "Detected when", "Secondary responses", "Recovery sequence"],
               ["Panne", "Détectée lorsque", "Réponses secondaires", "Séquence de reprise"]), rows)

    # ---- recovery escalation --------------------------------------------
    re_ = cfg.fprop.get("recovery_escalation", {})
    delays = re_.get("escalation_delays", {})
    rows = []
    for seq, levels in (re_.get("recovery_actions") or {}).items():
        for lvl, a in levels.items():
            n = lvl.split("_")[-1]
            proc = cfg.fdir_procs.get(a.get("procedure", ""), {})
            pid = proc.get("procedure_id") or a.get("procedure", "").replace(".yaml", "")
            pname = loc(f"fdirproc:{pid}:name", proc.get("name")) if proc.get("name") else action_name(a.get("action", "—"))
            rows.append([humanise(seq).replace(" recovery", ""), n, pname,
                         f"{num(delays.get(lvl, {}).get('delay_s'))}{sp()}s" if delays.get(lvl) else "—"])
            if a.get("procedure") and a["procedure"] not in cfg.fdir_procs:
                warn(f"recovery {seq} {lvl}: procedure {a['procedure']} not found in fdir/procedures/")
    w(tr("### Recovery escalation", "### Escalade de la reprise"))
    w()
    w(tr(f"If the response at one level does not clear the fault, FDIR waits and then escalates to the "
         f"next level, up to level {len(delays) or 3}, which is final. A sequence is attempted at most "
         f"{re_.get('max_attempts', '—')} times.",
         f"Si la réponse d'un niveau n'élimine pas la panne, la FDIR attend, puis passe au niveau suivant, "
         f"jusqu'au niveau {len(delays) or 3}, qui est le dernier. Une séquence est tentée au plus "
         f"{re_.get('max_attempts', '—')} fois."))
    w()
    w.table(tr("Recovery escalation sequences", "Séquences d'escalade de la reprise"),
            tr(["Sequence", "Level", "On-board procedure", "Wait before escalating"],
               ["Séquence", "Niveau", "Procédure de bord", "Attente avant escalade"]), rows)

    # ---- on-board FDIR procedures ---------------------------------------
    w(tr("### On-board FDIR procedures", "### Procédures FDIR de bord"))
    w()
    w(tr("Each on-board procedure is a short, fixed sequence of functions that the spacecraft runs "
         "on its own when FDIR calls it.",
         "Chaque procédure de bord est une séquence courte et fixe de fonctions que le satellite exécute de "
         "lui-même lorsque la FDIR l'appelle."))
    w()
    rows = []
    for fname, p in cfg.fdir_procs.items():
        pid = p.get("procedure_id") or fname.replace(".yaml", "")
        steps = []
        for s in p.get("steps", []):
            prm = s.get("params", {}) or {}
            fid = prm.get("func_id")
            cmd = cfg.func.get(fid) if fid is not None else None
            if cmd is not None:
                args = cfg.decode_args(cmd, prm.get("data"))
                steps.append(f"{s.get('step_id', '')}. {cmd['name']}" + (f" ({args})" if args else ""))
            else:
                if fid is not None:
                    warn(f"FDIR procedure {fname}: function {fid} not in tc_catalog")
                sname = loc(f"fdirstep:{pid}.{s.get('step_id', '')}:name", s.get("name")) if s.get("name") else "—"
                steps.append(f"{s.get('step_id', '')}. {sname}")
        rows.append([loc(f"fdirproc:{pid}:name", p.get("name")) or fname,
                     loc(f"fdirproc:{pid}:description", p.get("description")) or "—", "; ".join(steps),
                     f"{num(p.get('timeout_s'))}{sp()}s" if p.get("timeout_s") else "—"])
    w.table(tr("On-board FDIR procedures", "Procédures FDIR de bord"),
            tr(["Procedure", "Purpose", "Steps", "Time-out"], ["Procédure", "Objet", "Étapes", "Délai"]), rows)


def sec_commands(w: Writer, cfg: Config) -> None:
    w(tr("## B.8 Managing monitoring and event-action rules from the ground",
         "## B.8 Gestion de la surveillance et des règles d'événement-action depuis le sol"))
    w()
    w(tr("The ground enables, disables, adds, deletes and reports monitoring definitions and "
         "event-action rules with the telecommands below. Changing, disabling or deleting a monitor or "
         "rule is a change to the spacecraft's configuration, made only from a card and with the flight "
         "director's authority (Chapters 4 and 17).",
         "Le sol active, désactive, ajoute, supprime et fait rapporter les définitions de surveillance et les "
         "règles d'événement-action au moyen des télécommandes ci-dessous. Modifier, désactiver ou supprimer une "
         "surveillance ou une règle est un changement de la configuration du satellite, effectué uniquement "
         "depuis une fiche et sous l'autorité du directeur de vol (chapitres 4 et 17)."))
    w()
    rows = []
    for c in cfg.tc:
        if c.get("service") in (12, 19) and "func_id" not in c:
            rows.append([c["name"], pus("TC", c["service"], c["subtype"]),
                         tm_refs(loc(f"tc:{c['name']}:description", c.get("description")) or "—")])
    rows.sort(key=lambda r: (int(re.search(r"\[(\d+),", r[1]).group(1)),
                             int(re.search(r",(\d+)\]", r[1]).group(1))))
    w.table(tr("Monitoring and event-action telecommands", "Télécommandes de surveillance et d'événement-action"),
            tr(["Command", "PUS", "Purpose"], ["Commande", "PUS", "Objet"]), rows)


def sec_cards(w: Writer, cfg: Config) -> None:
    w(tr("## B.9 From alarm to card", "## B.9 De l'alarme à la fiche"))
    w()
    w(tr("When no parameter- or event-specific card applies, the mission control system offers a "
         "starting card for the subsystem that raised the alarm.",
         "Lorsqu'aucune fiche propre au paramètre ou à l'événement ne s'applique, le système de contrôle de "
         "mission propose une fiche de départ pour le sous-système qui a déclenché l'alarme."))
    w()
    rows = [[k.upper() if k != "orbital" else tr("Orbit / contact", "Orbite / contact"), cfg.card_ref(v)]
            for k, v in (cfg.alarm_map.get("by_subsystem") or {}).items()]
    w.table(tr("Default card by subsystem", "Fiche par défaut par sous-système"),
            tr(["Subsystem", "Starting card"], ["Sous-système", "Fiche de départ"]), rows)
    used = set((cfg.alarm_map.get("by_parameter") or {}).values()) | \
        set((cfg.alarm_map.get("by_event") or {}).values()) | \
        set((cfg.alarm_map.get("by_subsystem") or {}).values())
    rows = [[c, cfg.card_title.get(c, "—")] for c in sorted(used)]
    w.table(tr("Cards named in this appendix", "Fiches citées dans cette annexe"),
            tr(["Card", "Title"], ["Fiche", "Titre"]), rows)


# --------------------------------------------------------------------------

def provenance() -> str:
    try:
        h = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True, timeout=20).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", "sim/configs"],
                               capture_output=True, text=True, timeout=20).stdout.strip()
        if not h:
            return tr("simulator configuration (commit unknown)", "configuration du simulateur (commit inconnu)")
        return tr(f"C2O commit {h}", f"commit C2O {h}") + (
            tr(" with uncommitted configuration changes", " avec des modifications de configuration non validées")
            if dirty else "")
    except Exception:  # noqa: BLE001
        return tr("simulator configuration (commit unknown)", "configuration du simulateur (commit inconnu)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--lang", choices=("en", "fr"), default="en",
                    help="fr: French edition, written to online/appendix_b_tm_fdir_fr.md")
    ap.add_argument("--check", action="store_true", help="run the checks only, write nothing")
    a = ap.parse_args()

    global CFG_REF, LANG
    LANG = a.lang
    if a.out is None:
        a.out = DEFAULT_OUT_FR if LANG == "fr" else DEFAULT_OUT
    if LANG == "fr":
        load_frdb()
    cfg = Config()
    CFG_REF = cfg
    w = Writer()
    sec_intro(w, cfg, provenance())
    sec_params(w, cfg)
    sec_derived(w, cfg)
    sec_hk(w, cfg)
    sec_events(w, cfg)
    sec_s12(w, cfg)
    sec_s19(w, cfg)
    sec_fdir(w, cfg)
    sec_commands(w, cfg)
    sec_cards(w, cfg)

    text = "\n".join(w.lines).rstrip() + "\n"
    if LANG == "fr":   # the book's single French typography and terminology pass (scripts/fr_typo.py)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import fr_typo
        text = fr_typo.process_markdown(text, "appendix_b_tm_fdir_fr.md", prose=False)
    leftover = HEX_RE.findall(text)
    if leftover:
        warn(f"{len(leftover)} hex value(s) left in descriptions (should be codes or bitmasks, "
             f"not identifiers): {sorted(set(leftover))}")
    if not a.check:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf-8")
        print(f"wrote {a.out} ({w.tab - TABLE_OFFSET} tables, {len(text.split())} words)")
    for m in dict.fromkeys(WARNINGS):
        print(f"CHECK: {m}", file=sys.stderr)
    if FR_FALLBACK:
        print(f"CHECK: {len(set(FR_FALLBACK))} description(s) left in English (no current French in the overlay "
              f"or MANUAL_FR):", file=sys.stderr)
        for m in dict.fromkeys(FR_FALLBACK):
            print(f"CHECK:   {m}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
