"""Read a class list (CSV or XLSX) and plan what importing it would do.

Exports from university systems differ in column names, language, order, encoding and
delimiter, and carry columns the registry must not keep (student numbers, programme codes). This
module finds the columns it needs by name (English or French, accents and case ignored), keeps
only given name, family name, contact address, language and level, and drops the rest as it
reads. The file itself is read in memory and never written anywhere.

    rows = read(data, filename)          # [{"row", "given", "family", "contact", "lang", "level", "notes"}]
    plan = preview(rows, cls, taken=..., domain=...)
"""
from __future__ import annotations

import csv
import io
import re
import unicodedata
import zipfile
from xml.etree import ElementTree as ET

from . import usernames

MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 500
MAX_UNZIPPED = 20 * 1024 * 1024


class ListError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _key(h: str) -> str:
    s = unicodedata.normalize("NFKD", str(h or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


HEADERS = {
    "given": {"first", "first name", "firstname", "given", "given name", "given names", "preferred first name",
              "preferred name", "preferred given name", "prenom", "prenoms", "prenom usuel", "prenom prefere",
              "forename", "first names"},
    "family": {"last", "last name", "lastname", "family", "family name", "surname", "nom", "nom de famille",
               "nom famille", "family names", "last names"},
    "name": {"name", "full name", "student name", "student", "nom complet", "nom et prenom", "etudiant",
             "etudiante", "nom de l etudiant", "nom de l etudiante", "nom prenom", "participant"},
    "contact": {"email", "e mail", "courriel", "preferred email", "preferred e mail", "email address",
                "e mail address", "adresse courriel", "adresse electronique", "courriel prefere",
                "uottawa email", "university email", "contact", "contact email", "mail", "courriel uottawa",
                "adresse de courriel"},
    "lang": {"language", "langue", "preferred language", "langue preferee", "langue de correspondance",
             "correspondence language", "lang", "langue d enseignement", "language of instruction"},
    "level": {"level", "niveau", "career", "academic career", "carriere", "carriere academique",
              "program level", "cycle", "niveau d etudes", "study level", "degree level"},
    "hint": {"program", "programme", "course", "cours", "class", "section", "plan", "academic plan",
             "programme d etudes", "degree", "diplome"},
}
_LOOKUP = {h: field for field, names in HEADERS.items() for h in names}

LANG_VALUES = {"en": "en", "eng": "en", "english": "en", "anglais": "en", "a": "en", "e": "en", "ang": "en",
               "fr": "fr", "fra": "fr", "fre": "fr", "french": "fr", "francais": "fr", "f": "fr"}
UG = ("ug", "undergraduate", "undergrad", "1er cycle", "premier cycle", "bachelor", "baccalaureat", "basc",
      "bsc", "ugrd", "1st cycle", "first cycle", "bac")
GRAD = ("grad", "graduate", "2e cycle", "deuxieme cycle", "3e cycle", "master", "masters", "maitrise", "meng",
        "masc", "msc", "phd", "doctorat", "grd", "2nd cycle", "second cycle", "doctoral", "ma sc", "m eng")


def _level(v: str) -> str | None:
    k = _key(v)
    if not k:
        return None
    if k in UG or any(re.search(rf"\b{re.escape(u)}\b", k) for u in UG if len(u) > 3):
        return "ug"
    if k in GRAD or any(re.search(rf"\b{re.escape(g)}\b", k) for g in GRAD):
        return "grad"
    return None


def _level_hint(v: str) -> str | None:
    """A course code (SYS5186 -> graduate, GNG3100 -> undergraduate) or a degree name."""
    m = re.search(r"\b[A-Za-z]{3}\s?([0-9])[0-9]{3}\b", str(v or ""))
    if m:
        return "grad" if int(m.group(1)) >= 5 else "ug"
    return _level(v)


# ── reading ───────────────────────────────────────────────────────────

def _decode(data: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1")


def _csv_rows(text: str) -> list[list[str]]:
    sample = text[:4096]
    first = sample.splitlines()[0] if sample else ""
    counts = {d: first.count(d) for d in (",", ";", "\t")}
    delim = max(counts, key=counts.get) if any(counts.values()) else ","
    return [[c.strip() for c in r] for r in csv.reader(io.StringIO(text), delimiter=delim)]


_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
       "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
       "pr": "http://schemas.openxmlformats.org/package/2006/relationships"}


def _col(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def _xlsx_rows(data: bytes) -> list[list[str]]:
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise ListError("bad-file", "this is not a readable XLSX file") from None
    if sum(i.file_size for i in z.infolist()) > MAX_UNZIPPED:
        raise ListError("too-big", "the spreadsheet is too large")
    names = set(z.namelist())
    shared: list[str] = []
    if "xl/sharedStrings.xml" in names:
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root.findall("m:si", _NS):
            shared.append("".join(t.text or "" for t in si.iter(f"{{{_NS['m']}}}t")))
    sheet = "xl/worksheets/sheet1.xml"
    try:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        first = wb.find("m:sheets/m:sheet", _NS)
        rid = first.get(f"{{{_NS['r']}}}id") if first is not None else None
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        for rel in rels.findall("pr:Relationship", _NS):
            if rel.get("Id") == rid:
                tgt = rel.get("Target").lstrip("/")
                sheet = tgt if tgt.startswith("xl/") else "xl/" + tgt
    except (KeyError, ET.ParseError, AttributeError):
        pass
    if sheet not in names:
        raise ListError("bad-file", "the spreadsheet has no worksheet")
    root = ET.fromstring(z.read(sheet))
    rows = []
    for r in root.iter(f"{{{_NS['m']}}}row"):
        vals: dict[int, str] = {}
        for i, c in enumerate(r.findall("m:c", _NS)):
            ref = c.get("r")
            idx = _col(ref) if ref else i
            t = c.get("t")
            if t == "inlineStr":
                v = "".join(x.text or "" for x in c.iter(f"{{{_NS['m']}}}t"))
            else:
                ve = c.find("m:v", _NS)
                v = ve.text if ve is not None and ve.text is not None else ""
                if t == "s":
                    try:
                        v = shared[int(v)]
                    except (ValueError, IndexError):
                        v = ""
                elif t == "b":
                    v = "TRUE" if v == "1" else "FALSE"
                elif re.fullmatch(r"-?\d+\.0", v):
                    v = v[:-2]
            vals[idx] = v.strip()
        if vals:
            rows.append([vals.get(i, "") for i in range(max(vals) + 1)])
        if len(rows) > MAX_ROWS + 20:
            break
    return rows


def _find_header(rows: list[list[str]]) -> tuple[int, dict[str, int]]:
    for i, row in enumerate(rows[:15]):
        cols: dict[str, int] = {}
        for j, cell in enumerate(row):
            f = _LOOKUP.get(_key(cell))
            if f and f not in cols:
                cols[f] = j
        if ("given" in cols and "family" in cols) or "name" in cols:
            return i, cols
    raise ListError("no-header", "no header row with the names was found: the list needs columns for the "
                                 "given and family names (or one name column)")


def _split_name(v: str) -> tuple[str, str]:
    v = " ".join(str(v or "").split())
    if "," in v:
        fam, giv = v.split(",", 1)
        return giv.strip(), fam.strip()
    parts = v.split(" ")
    if len(parts) < 2:
        return v, ""
    return " ".join(parts[:-1]), parts[-1]


def read(data: bytes, filename: str = "") -> list[dict]:
    """The people in a class list, in file order, with only the fields the registry keeps."""
    if len(data) > MAX_BYTES:
        raise ListError("too-big", "the class list is larger than 2 MB")
    if data[:2] == b"PK" or filename.lower().endswith((".xlsx", ".xlsm")):
        rows = _xlsx_rows(data)
    elif filename.lower().endswith(".xls") or data[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise ListError("old-excel", "save the list as .xlsx or .csv first (the old .xls format is not read)")
    else:
        rows = _csv_rows(_decode(data))
    hi, cols = _find_header(rows)
    out = []
    for n, row in enumerate(rows[hi + 1:], start=hi + 2):
        def cell(f):
            j = cols.get(f)
            return row[j].strip() if j is not None and j < len(row) else ""
        if not any(c.strip() for c in row):
            continue
        given, family = cell("given"), cell("family")
        if (not given or not family) and cell("name"):
            g2, f2 = _split_name(cell("name"))
            given, family = given or g2, family or f2
        notes = []
        raw_lang = cell("lang")
        lang = LANG_VALUES.get(_key(raw_lang)) if raw_lang else None
        if lang is None:
            notes.append("lang-default" if not raw_lang else "lang-unknown")
            lang = "en"
        level = _level(cell("level")) or _level_hint(cell("hint"))
        if level is None:
            notes.append("level-default" if not cell("level") else "level-unknown")
            level = "ug"
        contact = cell("contact").lower()
        if contact and not re.fullmatch(r"[^@\s]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,}", contact):
            notes.append("contact-invalid")
            contact = ""
        out.append({"row": n, "given": " ".join(given.split())[:120], "family": " ".join(family.split())[:120],
                    "contact": contact, "lang": lang, "level": level, "notes": notes})
        if len(out) > MAX_ROWS:
            raise ListError("too-many", f"more than {MAX_ROWS} people in one list")
    return out


# ── planning ──────────────────────────────────────────────────────────

def preview(rows: list[dict], cls: dict, *, taken: set[str], domain: str,
            accounts: dict[int, str] | None = None) -> dict:
    """What importing ``rows`` into ``cls`` would do. Each row gets ``status`` (new, exists,
    duplicate, check, error), ``notes`` and the proposed ``account``. ``taken``: account
    addresses already used anywhere (registry, directory). ``accounts``: row -> account local
    part chosen by hand (for names with no Latin letters)."""
    taken = {t.lower() for t in taken}
    by_contact = {(p.get("contact") or "").lower(): p for p in cls.get("people") or [] if p.get("contact")}
    by_name = {}
    for p in cls.get("people") or []:
        by_name.setdefault((usernames.fold(p["given"]), usernames.fold(p["family"])), []).append(p)
    seen_contact: dict[str, int] = {}
    seen_name: dict[tuple, list[dict]] = {}
    out = []
    accounts = accounts or {}
    for r in rows:
        r = dict(r, notes=list(r.get("notes") or []))
        nk = (usernames.fold(r["given"]), usernames.fold(r["family"]))
        if not r["given"] or not r["family"]:
            r.update(status="error", account="")
            r["notes"].append("name-missing")
            out.append(r)
            continue
        if r["contact"] and r["contact"] in by_contact:
            r.update(status="exists", account=by_contact[r["contact"]].get("account", ""),
                     match=by_contact[r["contact"]]["id"])
            out.append(r)
            continue
        same = by_name.get(nk) or []
        same_unclear = [p for p in same if not r["contact"] or not p.get("contact")]
        if same_unclear:
            r.update(status="exists", account=same_unclear[0].get("account", ""), match=same_unclear[0]["id"])
            out.append(r)
            continue
        if r["contact"] and r["contact"] in seen_contact:
            r.update(status="duplicate", account="", duplicate_of=seen_contact[r["contact"]])
            out.append(r)
            continue
        twins = seen_name.get(nk) or []
        if any(not t["contact"] or not r["contact"] for t in twins):
            r.update(status="duplicate", account="", duplicate_of=twins[0]["row"])
            out.append(r)
            continue
        if same or twins:
            r["notes"].append("same-name")
        manual = (accounts.get(r["row"]) or "").strip().lower()
        if manual:
            local = manual.split("@", 1)[0]
            if not usernames.valid_local(local) or f"{local}@{domain}" in taken or local in usernames.RESERVED:
                r.update(status="error", account="")
                r["notes"].append("account-unusable")
                out.append(r)
                continue
            acct = f"{local}@{domain}"
        else:
            acct = usernames.make(r["given"], r["family"], taken, domain=domain)
        if not acct:
            r.update(status="check", account="")
            r["notes"].append("needs-account")
        else:
            taken.add(acct)
            r["account"] = acct
            if usernames.base(r["given"], r["family"]) != acct.split("@")[0]:
                r["notes"].append("account-numbered")
            r["status"] = "check" if any(n in ("lang-unknown", "level-unknown", "contact-invalid", "same-name")
                                         for n in r["notes"]) else "new"
        if r["contact"]:
            seen_contact[r["contact"]] = r["row"]
        seen_name.setdefault(nk, []).append(r)
        out.append(r)
    counts = {k: sum(1 for r in out if r["status"] == k) for k in ("new", "check", "exists", "duplicate", "error")}
    return {"rows": out, "counts": counts}
