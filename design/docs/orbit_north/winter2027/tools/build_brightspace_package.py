#!/usr/bin/env python3
"""Brightspace: the submission folders of the course as one package to import.

    python3 tools/build_brightspace_package.py            # writes build/brightspace/
    python3 tools/build_brightspace_package.py --check    # fails if the folders differ from BRIGHTSPACE_FOLDERS.md

Reads schedule.yaml (the same source as BRIGHTSPACE_FOLDERS.md) and writes:

  ORBIT_NORTH_W27_submissions.imscc   IMS Common Cartridge 1.3, one module per week, one assignment
                                      per folder (title = the folder name the notices use; bilingual
                                      instructions: what to hand in, the file name, the format, the due time)
  ORBIT_NORTH_W27_dates.csv           folder, opens, due, individual or team, assessment, points: the
                                      settings a cartridge cannot carry, to set in Brightspace afterwards
  IMPORT_EN.md                        the steps, and what to check after the import

Common Cartridge has no field for a due date, an availability date, a group or a rubric, so those
stay a manual step (Assignments, Bulk Edit sets the dates of all folders on one screen).

No student data is involved: this is the empty structure only.
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "build" / "brightspace"
NAME = "ORBIT_NORTH_W27_submissions"

# points where the marking key gives a total; rubric-marked folders get their grade item by hand
POINTS = {"A1": 1, "A3": 3, "A5": 3}
MONTHS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
DAYS_FR = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def when_en(iso: str) -> str:
    d = datetime.fromisoformat(iso)
    return f"{d:%A} {d.day} {d:%B %Y}, {d:%H:%M} (Ottawa time)"


def when_fr(iso: str) -> str:
    d = datetime.fromisoformat(iso)
    return f"{DAYS_FR[d.weekday()]} {d.day} {MONTHS_FR[d.month - 1]} {d.year}, {d.hour} h {d.minute:02d} (heure d'Ottawa)"


def folders(data: dict) -> list[dict]:
    """One entry per Brightspace folder, in schedule order (the rule of build_schedule.py)."""
    out, seen = [], set()
    weeks = data["weeks"]
    for w in weeks:
        for h in w["homework"]:
            f = h["submit"]["folder"]
            if not f or f in seen:
                continue
            seen.add(f)
            if h["id"] == "HW06-PDRDECK":
                opens = weeks[4]["notice"]["send_at"]
            elif h["id"] == "HW01-READY":
                opens = weeks[0]["release"]["opens_at"]
            else:
                opens = w["notice"]["send_at"]
            a = h.get("assessment") or ""
            out.append({"week": w["week"], "folder": f, "who": h["who"], "opens": opens, "due": h["due"],
                        "filename": h["submit"]["filename"], "format": h["submit"].get("format", "PDF"),
                        "what": h["submit"]["what"], "title": h["title"], "assessment": a,
                        "assessment_title": (data["assessments"].get(a) or {}).get("title", {}),
                        "adds": ((data["assessments"].get(a) or {}).get("differs") or {}).get("adds", {})})
    return out


def body(f: dict) -> str:
    e = html.escape
    who_en = "Each student hands in their own file." if f["who"] == "individual" else "One file per team, handed in by one member."
    who_fr = "Chaque étudiante ou étudiant remet son propre fichier." if f["who"] == "individual" else "Un fichier par équipe, remis par un membre."

    def block(lang: str) -> str:
        en = lang == "en"
        rows = [
            ("What to hand in" if en else "À remettre", e(f["what"][lang])),
            ("File name" if en else "Nom du fichier", f"<code>{e(f['filename'])}</code>"),
            ("Format", e(f["format"])),
            ("Due" if en else "Échéance", e(when_en(f["due"]) if en else when_fr(f["due"]))),
            ("Who" if en else "Qui", who_en if en else who_fr),
        ]
        if f["assessment_title"]:
            rows.append(("Counts towards" if en else "Compte pour", e(f"{f['assessment']}: {f['assessment_title'][lang]}")))
        if f["adds"]:
            rows.append(("SYS 5186 adds" if en else "En plus pour SYS 5186", e(f["adds"][lang])))
        head = e(f["title"][lang])
        return (f'<div lang="{lang}"><h3>{head}</h3><table>'
                + "".join(f"<tr><th scope=\"row\" style=\"text-align:left;vertical-align:top;padding-right:1em\">{k}</th><td>{v}</td></tr>" for k, v in rows)
                + "</table></div>")
    return block("en") + "<hr>" + block("fr")


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def cartridge(fs: list[dict], data: dict) -> bytes:
    e = html.escape
    course = f"{' / '.join(data['course']['codes'])} {data['course']['name']}, {data['course']['term']}"
    items, resources, files = [], [], {}
    by_week: dict[int, list[dict]] = {}
    for f in fs:
        by_week.setdefault(f["week"], []).append(f)
    for wk in sorted(by_week):
        sub = []
        for f in by_week[wk]:
            rid = "a_" + slug(f["folder"])
            path = f"{rid}/assignment.xml"
            pts = POINTS.get(f["assessment"])
            grad = f'<gradable points_possible="{pts}">true</gradable>' if pts else "<gradable>true</gradable>"
            files[path] = (
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<assignment xmlns="http://www.imsglobal.org/xsd/imscc_extensions/assignment" '
                'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                'xsi:schemaLocation="http://www.imsglobal.org/xsd/imscc_extensions/assignment '
                'http://www.imsglobal.org/profile/cc/cc_extensions/cc_extresource_assignmentv1p0_v1p0.xsd" '
                f'identifier="{rid}">\n'
                f"  <title>{e(f['folder'])}</title>\n"
                f"  <text texttype=\"text/html\">{e(body(f))}</text>\n"
                f"  <instructor_text texttype=\"text/plain\">{e('Opens ' + when_en(f['opens']) + '. Due ' + when_en(f['due']) + '. ' + f['who'].capitalize() + '. Assessment ' + (f['assessment'] or 'none') + '.')}</instructor_text>\n"
                f"  {grad}\n"
                "  <submission_formats><format type=\"file\"/></submission_formats>\n"
                "</assignment>\n")
            sub.append(f'<item identifier="i_{rid}" identifierref="{rid}"><title>{e(f["folder"])}</title></item>')
            resources.append(f'<resource identifier="{rid}" type="assignment_xmlv1p0" href="{path}"><file href="{path}"/></resource>')
        items.append(f'<item identifier="m_w{wk:02d}"><title>{e(f"Week {wk} / Semaine {wk}: submissions / remises")}</title>' + "".join(sub) + "</item>")
    manifest = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<manifest identifier="{NAME}" '
        'xmlns="http://www.imsglobal.org/xsd/imsccv1p3/imscp_v1p1" '
        'xmlns:lom="http://ltsc.ieee.org/xsd/imsccv1p3/LOM/resource" '
        'xmlns:lomimscc="http://ltsc.ieee.org/xsd/imsccv1p3/LOM/manifest" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
        'xsi:schemaLocation="http://www.imsglobal.org/xsd/imsccv1p3/imscp_v1p1 http://www.imsglobal.org/profile/cc/ccv1p3/ccv1p3_imscp_v1p2_v1p0.xsd '
        'http://ltsc.ieee.org/xsd/imsccv1p3/LOM/resource http://www.imsglobal.org/profile/cc/ccv1p3/LOM/ccv1p3_lomresource_v1p0.xsd '
        'http://ltsc.ieee.org/xsd/imsccv1p3/LOM/manifest http://www.imsglobal.org/profile/cc/ccv1p3/LOM/ccv1p3_lommanifest_v1p0.xsd">\n'
        "  <metadata><schema>IMS Common Cartridge</schema><schemaversion>1.3.0</schemaversion>\n"
        f"    <lomimscc:lom><lomimscc:general><lomimscc:title><lomimscc:string language=\"en-CA\">{e(course + ': submission folders')}</lomimscc:string></lomimscc:title></lomimscc:general></lomimscc:lom>\n"
        "  </metadata>\n"
        '  <organizations><organization identifier="org_1" structure="rooted-hierarchy"><item identifier="root">\n    '
        + "\n    ".join(items) + "\n  </item></organization></organizations>\n"
        "  <resources>\n    " + "\n    ".join(resources) + "\n  </resources>\n</manifest>\n")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in [("imsmanifest.xml", manifest)] + sorted(files.items()):
            zi = zipfile.ZipInfo(name, date_time=(2026, 12, 12, 0, 0, 0))      # fixed date: the same input gives the same file
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, text.encode("utf-8"))
    return buf.getvalue()


def dates_csv(fs: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["Folder", "Week", "Individual or team", "Start date (available from)", "Due date", "File name", "Assessment", "Points (where the key gives a total)"])
    for f in fs:
        o, d = datetime.fromisoformat(f["opens"]), datetime.fromisoformat(f["due"])
        w.writerow([f["folder"], f["week"], f["who"], f"{o:%Y-%m-%d %H:%M}", f"{d:%Y-%m-%d %H:%M}", f["filename"], f["assessment"], POINTS.get(f["assessment"], "")])
    return buf.getvalue()


IMPORT = """# Importing the submission folders into Brightspace

Files in this folder: `{name}.imscc` (the folders), `{name_dates}.csv` (their dates and settings).

This package has not been tried on a Brightspace site. Brightspace lists IMS Common Cartridge 1.1
to 1.3 among the packages it imports; whether your site turns the cartridge's assignments into
Assignments folders is what the first import shows. Try it in a sandbox or in the empty course
shell before students are enrolled.

1. Course Admin, Import/Export/Copy Components, Import Components, from a course package, Start.
2. Upload `{name}.imscc`. Choose Advanced Options to see what it found, then continue.
3. Open Assignments. There should be {n} folders, named as the weekly notices name them
   (`W01 Readiness form` to `W12 Portfolio`), each with instructions in English then French.
   Content should show one module per week that links to them.
4. Set what a cartridge cannot carry, from `{name_dates}.csv`:
   - start and due dates: Assignments, Bulk Edit, one screen for all folders;
   - the {teams} team folders: assignment type Group, once the Garnet and Grey groups exist;
   - grade items, categories and rubrics (see `BRIGHTSPACE_FOLDERS.md` for the rubric or key of each);
   - a grade item without a folder for A6, the operator session marked in class.
5. If the import brings the items in as content topics and no Assignments folders appear, delete the
   imported modules and say so: the alternative is a Brightspace-format package modelled on an
   export from your site (create one assignment by hand with dates and a grade item, export the
   course components as a Brightspace package, and send that file).

Names are not de-duplicated on import: importing twice gives every folder twice.
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    data = yaml.safe_load((HERE / "schedule.yaml").read_text(encoding="utf-8"))
    fs = folders(data)
    listed = re.findall(r"^\| (W\d\d [^|]+?) \|", (HERE / "BRIGHTSPACE_FOLDERS.md").read_text(encoding="utf-8"), re.M)
    if [f["folder"] for f in fs] != listed:
        print("folders differ from BRIGHTSPACE_FOLDERS.md: run tools/build_schedule.py first", file=sys.stderr)
        return 1
    if a.check:
        print(f"{len(fs)} folders, same as BRIGHTSPACE_FOLDERS.md")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{NAME}.imscc").write_bytes(cartridge(fs, data))
    (OUT / "ORBIT_NORTH_W27_dates.csv").write_text(dates_csv(fs), encoding="utf-8")
    (OUT / "IMPORT_EN.md").write_text(IMPORT.format(name=NAME, name_dates="ORBIT_NORTH_W27_dates", n=len(fs),
                                                    teams=sum(f["who"] == "team" for f in fs)), encoding="utf-8")
    print(f"{len(fs)} folders -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
