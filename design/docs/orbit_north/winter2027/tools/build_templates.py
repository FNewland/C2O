#!/usr/bin/env python3
"""Build the student-facing templates, briefs and the syllabus from their Markdown sources.

    python3 design/docs/orbit_north/winter2027/tools/build_templates.py            # everything
    python3 design/docs/orbit_north/winter2027/tools/build_templates.py --only pdr_brief

Sources: templates/<name>.<lang>.md and syllabus_winter2027.<lang>.md. Placeholders are filled from
schedule.yaml and from design/configs/outcomes/mse_clo_rubrics.yaml, so dates, folders, file
names, weights and rubric wording have one source each:

    {{due:HW06-PDRREP}}      the deadline of that homework item, written out
    {{class:6}}              the class date of that week, written out
    {{submit:HW06-PDRREP}}   the full "where and when to submit" sentence
    {{weight:A4}}            the weights for both course codes
    {{rubric:1.2,3.1}}       the programme rubric rows, five levels each, with the expected levels
    {{ai}}                   the AI-use note every deliverable carries
    {{calendar}}             the 12-week calendar table (syllabus)
    {{weights_table}}        the assessment table (syllabus)
    {{grad:A4}}              what differs for graduate students in that assessment (every brief)
    {{grad_table}}           the same for all nine assessments, as one table (syllabus)
    {{rows:A4}}              the rubric rows of an assessment with the share of the course grade each carries
    {{prep_table}}           required watching and reading per week, with the minutes (syllabus)

A block quote that opens with "Did you know?" (« Le saviez-vous ? ») becomes a tinted box in the PDF.
The syllabus PDF carries the banner image (templates/img/orbit_north_banner.svg) with its alt text.

Built files go to build/<lang>/: the resolved Markdown, a .docx (pandoc) for templates students
fill in, and a tagged PDF (pandoc to HTML, then WeasyPrint, PDF/UA-1).
"""
from __future__ import annotations

import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_notices import d_en, d_fr  # noqa: E402
from fr_typography import fr_typo  # noqa: E402

SCHED = yaml.safe_load((HERE / "schedule.yaml").read_text(encoding="utf-8"))
RUB = yaml.safe_load((REPO / "design/configs/outcomes/mse_clo_rubrics.yaml").read_text(encoding="utf-8"))
HW = {h["id"]: h for w in SCHED["weeks"] for h in w["homework"]}
WEEKS = {w["week"]: w for w in SCHED["weeks"]}
FMT = {"en": d_en, "fr": d_fr}

AI = {
    "en": """## AI use

Generative AI is allowed in this course under the AIG transparency framework (Peters, 2023, Logos IA, CC BY-NC-SA 4.0). Using it is fine; using it without saying so is an academic-integrity matter. Add this note to the deliverable, even if you used none:

1. **Tools.** Which tools and versions you used (a chatbot, a coding assistant, the SpaceCDF AI coach, a translator), or "No generative AI was used."
2. **For what.** Ideas, outline, drafting, analysis, code, figures, translation or editing, and for which parts.
3. **Where it helped.** One or two concrete examples.
4. **Where it did not help.** What was wrong, shallow or misleading, and how you noticed.
5. **How you checked it, and what stayed yours.** What you verified against sources, calculations or the tools, and the decisions you made yourself.

For a team deliverable one note covers the team; say who used what.""",
    "fr": """## Utilisation de l'IA

L'IA générative est permise dans ce cours selon le cadre de transparence GIA (Peters, 2023, Logos IA, CC BY-NC-SA 4.0). L'utiliser est acceptable ; l'utiliser sans le dire relève de l'intégrité académique. Ajoutez cette note au livrable, même si vous n'en avez pas utilisé :

1. **Outils.** Quels outils et quelles versions vous avez utilisés (un agent conversationnel, un assistant de programmation, le coach IA de SpaceCDF, un traducteur), ou « Aucune IA générative n'a été utilisée. »
2. **Pour quoi.** Idées, plan, rédaction, analyse, code, figures, traduction ou révision, et pour quelles parties.
3. **Là où elle a aidé.** Un ou deux exemples concrets.
4. **Là où elle n'a pas aidé.** Ce qui était faux, superficiel ou trompeur, et comment vous l'avez remarqué.
5. **Comment vous avez vérifié, et ce qui reste à vous.** Ce que vous avez contrôlé à partir de sources, de calculs ou des outils, et les décisions que vous avez prises vous-mêmes.

Pour un livrable d'équipe, une seule note suffit ; indiquez qui a utilisé quoi.""",
}
T = {
    "en": dict(level="Level", row="Rubric row", expect="**Levels expected.** GNG 3100 work is expected at level 3 (Deeper engagement). SYS 5186 work is expected at level 4 (First leadership). Levels 1 and 2 show where the path starts; level 5 shows where it leads.",
               gng="expected of GNG 3100", sys="expected of SYS 5186", differs="What differs for graduate students", task="The work", lvl="Level expected", wt="Weight",
               same="The same for both codes", adds="What SYS 5186 adds", l3="Level 3 here (GNG 3100)", l4="Level 4 here (SYS 5186)",
               share="Share of the course grade", marked="Marked in", parts={"presentation": "presentation and report", "reflection": "individual reflection"},
               prep=("Week", "Class", "Required video", "Required: what to watch or read"), minutes="min", none_v="none", one="one of {n} videos",
               submit="Submit in Brightspace, folder \"{folder}\", file name `{fn}`, by **{due}** (Toronto time). Nothing is submitted on the course site.",
               week="Week", date="Class", theme="What we do", hw="Homework (due Thursday 23:59 unless stated)", none="No class", ass="Assessment", total="Total",
               plo="programme outcome"),
    "fr": dict(level="Niveau", row="Ligne de la grille", expect="**Niveaux attendus.** Le travail de GNG 3100 est attendu au niveau 3 (engagement approfondi). Le travail de SYS 5186 est attendu au niveau 4 (premier leadership). Les niveaux 1 et 2 montrent où commence le parcours ; le niveau 5 montre où il mène.",
               gng="attendu de GNG 3100", sys="attendu de SYS 5186", differs="Ce qui diffère aux cycles supérieurs", task="Le travail", lvl="Niveau attendu", wt="Pondération",
               same="Commun aux deux cotes", adds="Ce que SYS 5186 ajoute", l3="Le niveau 3 ici (GNG 3100)", l4="Le niveau 4 ici (SYS 5186)",
               share="Part de la note du cours", marked="Noté dans", parts={"presentation": "la présentation et le rapport", "reflection": "la réflexion individuelle"},
               prep=("Semaine", "Cours", "Vidéo obligatoire", "Obligatoire : à regarder ou à lire"), minutes="min", none_v="aucune", one="une vidéo parmi {n}",
               submit="À remettre dans Brightspace, dossier « {folder} », nom de fichier `{fn}`, au plus tard le **{due}** (heure de Toronto). Rien n'est remis sur le site du cours.",
               week="Semaine", date="Cours", theme="Ce que nous faisons", hw="Travail à remettre (le jeudi à 23 h 59, sauf indication contraire)", none="Pas de cours", ass="Évaluation", total="Total",
               plo="résultat d'apprentissage du programme"),
}
PLO = yaml.safe_load((REPO / "design/configs/outcomes/orbit_north_outcomes.yaml").read_text(encoding="utf-8"))["plos"]


def rubric(rows: str, lang: str) -> str:
    out = []
    for k in [r.strip() for r in rows.split(",")]:
        c = RUB["clos"][k]
        plo = PLO[c["plo"]][lang]
        out += [f"**{k} {c['name'][lang]}** ({T[lang]['plo']} {c['plo']}, {plo}). {c['description'][lang]}.", "",
                f"| {T[lang]['level']} | |", "|---|---|"]
        for lv in range(1, 6):
            mark = {3: f" ({T[lang]['gng']})", 4: f" ({T[lang]['sys']})"}.get(lv, "")
            out.append(f"| {lv} {RUB['levels'][lv][lang]}{mark} | {c['levels'][lv][lang]} |")
        out.append("")
    out.append(T[lang]["expect"])
    return "\n".join(out)


def grad(code: str, lang: str) -> str:
    """What differs for graduate students in one assessment (repeated on its brief)."""
    t, a = T[lang], SCHED["assessments"][code]
    d = {k: v[lang] for k, v in a["differs"].items()}
    lv = RUB["levels"]
    return "\n".join([
        f"**{t['differs']}**", "",
        "| | GNG 3100 | SYS 5186 |", "|---|---|---|",
        f"| {t['wt']} | {a['weight']['GNG3100']} % | {a['weight']['SYS5186']} % |",
        f"| {t['task']} | {d['same']} | {d['same']} {d['adds']} |" if d["adds"] not in ("Nothing.", "Rien.") else f"| {t['task']} | {d['same']} | {d['same']} |",
        f"| {t['lvl']} | 3 {lv[3][lang]}. {d['l3']} | 4 {lv[4][lang]}. {d['l4']} |"])


def grad_table(lang: str) -> str:
    t, a = T[lang], SCHED["assessments"]
    out = [f"| {t['ass']} ({t['wt'].lower()} GNG 3100 / SYS 5186) | {t['same']} | {t['adds']} | {t['l3']} | {t['l4']} |", "|---|---|---|---|---|"]
    for k in sorted(x for x in a if x != "status"):
        d = {f: v[lang] for f, v in a[k]["differs"].items()}
        out.append(f"| **{k}** {a[k]['title'][lang]} ({a[k]['weight']['GNG3100']} % / {a[k]['weight']['SYS5186']} %) | {d['same']} | {d['adds']} | {d['l3']} | {d['l4']} |")
    return "\n".join(out)


def rows(code: str, lang: str) -> str:
    t, a = T[lang], SCHED["assessments"][code]
    total = sum(a["rubric_rows"].values())
    w = a["weight"]["GNG3100"]
    out = [f"| {t['row']} | | {t['share']} | {t['marked']} |", "|---|---|---:|---|"]
    for r, pts in a["rubric_rows"].items():
        c = RUB["clos"][r]
        part = t["parts"]["reflection" if r == "6.2" and code == "A4" else "presentation"]
        out.append(f"| {r} | {c['name'][lang]} ({c['plo']}) | {pts * w / total:g} % | {part} |")
    out.append(f"| | **{t['total']}** | **{w} %** | |")
    return "\n".join(out)


_TITLES: dict = {}


def vtitle(vid: str, lang: str) -> str:
    if not _TITLES:
        for f in (REPO / "video" / "storyboards").glob("*.yaml"):
            d = yaml.safe_load(f.read_text(encoding="utf-8"))
            _TITLES[d["id"]] = d["title"]
    return _TITLES[vid][lang]


def prep_table(lang: str) -> str:
    t = T[lang]
    mins = SCHED["video_minutes"]
    out = ["| " + " | ".join(t["prep"]) + " |", "|---|---|---:|---|"]
    for w in SCHED["weeks"]:
        v = w["videos"]
        items = [f"{vtitle(x, lang)} ({mins[x]['min']} {t['minutes']})" for x in v["required"]]
        if v["required_one_of"]:
            one = v["required_one_of"]
            items.append(f"{one['label'][lang]} ({t['one'].format(n=len(one['videos']))}, {max(mins[x]['min'] for x in one['videos'])} {t['minutes']})")
        items += [r[lang] for r in w["required_reading"]]
        d = datetime.fromisoformat(w["class"]["date"])
        m = f"{v['required_minutes']} {t['minutes']}" if v["required_minutes"] else t["none_v"]
        out.append(f"| {w['week']} | {FMT[lang](d, False)} | {m} | {'; '.join(items)} |")
    return "\n".join(out)


def calendar(lang: str) -> str:
    t = T[lang]
    out = [f"| {t['week']} | {t['date']} | {t['theme']} | {t['hw']} |", "|---|---|---|---|"]
    gaps = {g["date"]: g["reason"][lang] for g in SCHED["no_class"]}
    for w in SCHED["weeks"]:
        d = datetime.fromisoformat(w["class"]["date"])
        hw = "; ".join(h["title"][lang] + ("" if datetime.fromisoformat(h["due"]).weekday() == 3 and (datetime.fromisoformat(h["due"]).date() - d.date()).days == 3
                                           else f" ({FMT[lang](datetime.fromisoformat(h['due']))})") for h in w["homework"])
        out.append(f"| {w['week']} | {FMT[lang](d, False)} | {w['theme'][lang]} | {hw} |")
        g = w["notice"]["no_class_next_monday"]
        if g:
            out.append(f"| | {FMT[lang](datetime.fromisoformat(g['date']), False)} | *{t['none']} : {gaps[g['date']]}* | |".replace(" :", ":" if lang == "en" else " :"))
    return "\n".join(out)


def weights_table(lang: str) -> str:
    out = [f"| | {T[lang]['ass']} | GNG 3100 | SYS 5186 |", "|---|---|---:|---:|"]
    a = SCHED["assessments"]
    for k in sorted(x for x in a if x != "status"):
        out.append(f"| {k} | {a[k]['title'][lang]} | {a[k]['weight']['GNG3100']} % | {a[k]['weight']['SYS5186']} % |")
    out.append(f"| | **{T[lang]['total']}** | **100 %** | **100 %** |")
    return "\n".join(out)


def expand(text: str, lang: str) -> str:
    def rep(m):
        key, _, arg = m.group(1).partition(":")
        if key == "due":
            return FMT[lang](datetime.fromisoformat(HW[arg]["due"]))
        if key == "class":
            return FMT[lang](datetime.fromisoformat(WEEKS[int(arg)]["class"]["date"]), False)
        if key == "portfolio":
            return FMT[lang](datetime.fromisoformat(SCHED["portfolio_due"]))
        if key == "submit":
            h = HW[arg]
            return T[lang]["submit"].format(folder=h["submit"]["folder"], fn=h["submit"]["filename"], due=FMT[lang](datetime.fromisoformat(h["due"])))
        if key == "weight":
            w = SCHED["assessments"][arg]["weight"]
            return f"{w['GNG3100']} % (GNG 3100), {w['SYS5186']} % (SYS 5186)"
        if key in ("wg", "ws"):
            return f"{SCHED['assessments'][arg]['weight']['GNG3100' if key == 'wg' else 'SYS5186']} %"
        if key == "rubric":
            return rubric(arg, lang)
        if key == "ai":
            return AI[lang]
        if key == "calendar":
            return calendar(lang)
        if key == "grad":
            return grad(arg, lang)
        if key == "grad_table":
            return grad_table(lang)
        if key == "rows":
            return rows(arg, lang)
        if key == "prep_table":
            return prep_table(lang)
        if key == "weights_table":
            return weights_table(lang)
        raise SystemExit(f"unknown placeholder {m.group(0)}")
    return re.sub(r"\{\{([a-z_]+(?::[^}]+)?)\}\}", rep, text)


# uOttawa garnet #8F001A and grey #80746C. Text colours keep a contrast of 7:1 or more on their
# background (garnet on white 9.6:1; white on garnet 9.6:1; #222 on the tints 13:1 or more).
CSS = """
@page { size: Letter; margin: 20mm 18mm 20mm 18mm; @bottom-center { content: "ORBIT NORTH · GNG 3100 / SYS 5186 · %s · " counter(page); font: 8pt "DejaVu Sans", sans-serif; color: #444; } }
body { font: 10.5pt/1.45 "DejaVu Sans", "Liberation Sans", sans-serif; color: #111; }
h1 { font-size: 18pt; color: #8f001a; margin: 0 0 6pt; } h2 { font-size: 13pt; margin: 14pt 0 4pt; color: #222; border-bottom: 1px solid #8f001a; padding-bottom: 2pt; }
h3 { font-size: 11pt; margin: 10pt 0 3pt; } table { border-collapse: collapse; width: 100%%; margin: 6pt 0 10pt; font-size: 9.5pt; }
th, td { border: 1px solid #666; padding: 3pt 5pt; vertical-align: top; text-align: left; } th { background: #eee; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 9pt; } blockquote { border-left: 3px solid #8f001a; margin: 6pt 0; padding: 2pt 10pt; color: #333; }
tr { break-inside: avoid; } h2, h3 { break-after: avoid; } img { max-width: 100%%; max-height: 95mm; border: 1px solid #999; }
aside.dyk { background: #f3efec; border-left: 6pt solid #8f001a; border-radius: 3pt; margin: 9pt 0; padding: 6pt 10pt; color: #222; break-inside: avoid; }
aside.dyk p { margin: 0; } aside.dyk strong:first-child { color: #8f001a; }
"""
# The syllabus only: a banner, garnet table heads, the calendar tinted by block of the course.
CSS_SYLLABUS = """
header.banner { margin: 0 0 8pt; } header.banner img { width: 100%%; max-height: none; border: 0; display: block; }
h1 { font-size: 22pt; } h2 { color: #8f001a; border-bottom: 2pt solid #80746c; font-size: 14pt; margin-top: 16pt; }
h3 { color: #4a433e; } th { background: #8f001a; color: #fff; border-color: #8f001a; } td { border-color: #80746c; }
table.glance td:first-child { background: #f3efec; width: 26%%; } table.glance th { display: none; }
tr.blk1 td:first-child, tr.blk1 td:nth-child(2) { background: #f7e4e7; } tr.blk2 td:first-child, tr.blk2 td:nth-child(2) { background: #e2ecf7; }
tr.blk3 td:first-child, tr.blk3 td:nth-child(2) { background: #e3f1e5; } tr.blk4 td:first-child, tr.blk4 td:nth-child(2) { background: #fbeed6; }
tr.blk5 td:first-child, tr.blk5 td:nth-child(2) { background: #e9e6e3; } tr.gap td { background: #f6f6f6; color: #333; }
@page gradp { margin: 13mm 15mm 16mm 15mm; } section.gradpage { page: gradp; break-before: page; break-after: page; } section.gradpage h2 { margin-top: 0; } table.grad { font-size: 7.2pt; line-height: 1.25; margin-top: 2pt; } table.grad td, table.grad th { padding: 1.3pt 3pt; }
table.grad td:first-child { background: #f3efec; } table.grad { table-layout: fixed; }
table.grad th:nth-child(1) { width: 15%%; } table.grad th:nth-child(2) { width: 18%%; } table.grad th:nth-child(3) { width: 25%%; }
table.grad th:nth-child(4), table.grad th:nth-child(5) { width: 21%%; }
"""
DYK = {"en": "Did you know?", "fr": "Le saviez-vous ?"}
BANNER_ALT = {"en": "ORBIT NORTH: a small satellite on an orbit that passes over the North, above the curve of the Earth, in the garnet and grey of the University of Ottawa.",
              "fr": "ORBIT NORTH : un petit satellite sur une orbite qui passe au-dessus du Nord, au-dessus de la courbe de la Terre, aux couleurs grenat et gris de l'Université d'Ottawa."}
GRAD_H2 = {"en": "What Differs for Graduate Students", "fr": "Ce qui diffère aux cycles supérieurs"}
CAL_H2 = {"en": "Course Calendar", "fr": "Calendrier du cours"}
GLANCE_H2 = {"en": "The course at a glance", "fr": "Le cours en un coup d'œil"}


def boxes(html: str, lang: str) -> str:
    """Block quotes that open with "Did you know?" become <aside class="dyk"> (a note, read in place)."""
    pat = re.compile(r"<blockquote>\s*(<p><strong>" + re.escape(DYK[lang]).replace(r"\ ", "[ \u00a0\u202f]") + r"</strong>.*?)</blockquote>", re.S)
    return pat.sub(lambda m: f'<aside class="dyk" role="note">{m.group(1)}</aside>', html)


def _table_after(html: str, h2_text: str):
    """(start, end) of the first table after the h2 with that text, or None."""
    m = re.search(r"<h2[^>]*>" + re.escape(h2_text).replace(r"\ ", "[ \u00a0\u202f]").replace("'", "(?:'|’|&#39;)") + r"</h2>", html)
    if not m:
        return None
    a = html.find("<table", m.end())
    b = html.find("</table>", a) + len("</table>")
    return (a, b) if a > 0 else None


def style_syllabus(html: str, lang: str) -> str:
    """Banner with alt text, the at-a-glance table, the calendar tinted by block, the one-page graduate table."""
    def block(week: int) -> int:
        return 1 if week <= 2 else 2 if week <= 6 else 3 if week <= 9 else 4 if week <= 11 else 5
    span = _table_after(html, CAL_H2[lang])
    assert span, "calendar table not found"
    tbl = html[span[0]:span[1]]

    def row(m):
        first = re.search(r"<td[^>]*>(.*?)</td>", m.group(0), re.S)
        num = (first.group(1).strip() if first else "")
        cls = f"blk{block(int(num))}" if num.isdigit() else "gap"
        return re.sub(r"<tr[^>]*>", f'<tr class="{cls}">', m.group(0), count=1)
    tbl = re.sub(r"<tr[^>]*>\s*<td.*?</tr>", row, tbl, flags=re.S)
    html = html[:span[0]] + tbl + html[span[1]:]
    for h2, cls in ((GLANCE_H2[lang], "glance"), (GRAD_H2[lang], "grad")):
        span = _table_after(html, h2)
        assert span, f"table after {h2} not found"
        html = html[:span[0]] + html[span[0]:span[1]].replace("<table", f'<table class="{cls}"', 1) + html[span[1]:]
    m = re.search(r"<h2[^>]*>" + re.escape(GRAD_H2[lang]).replace(r"\ ", "[ \u00a0\u202f]") + r"</h2>", html)
    end = html.find("</table>", m.end()) + len("</table>")
    html = html[:m.start()] + '<section class="gradpage">' + html[m.start():end] + "</section>" + html[end:]
    banner = f'<header class="banner"><img src="templates/img/orbit_north_banner.svg" alt="{BANNER_ALT[lang]}"></header>'
    return html.replace("<body>", "<body>\n" + banner, 1)


TERM = {"en": "Winter 2027", "fr": "Hiver 2027"}


def build_one(src: Path, lang: str, out_dir: Path) -> None:
    import weasyprint
    name = src.name.rsplit(".", 2)[0]
    text = expand(src.read_text(encoding="utf-8"), lang)
    if lang == "fr":
        text = fr_typo(text)
    left = re.findall(r"\{\{[^}]*\}\}", text)
    assert not left, (src, left)
    md = out_dir / f"{name}.md"
    md.write_text(text.replace("](img/", "](../../templates/img/"), encoding="utf-8")
    is_syllabus = name.startswith("syllabus")
    title = next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), name)
    meta = ["-M", f"title={title}", "-M", f"lang={'en-CA' if lang == 'en' else 'fr'}"]
    body = "\n".join(ln for ln in text.splitlines() if not ln.startswith("# ") or ln[2:].strip() != title)
    subprocess.run(["pandoc", "-f", "gfm", "-t", "docx", "--resource-path", str(src.parent), "-o", str(out_dir / f"{name}.docx"), *meta], input=body, text=True, check=True)
    html = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "-s", "--wrap=none", *meta, "--metadata", "pagetitle=" + title],
                          input=body, text=True, check=True, capture_output=True).stdout
    html = re.sub(r"<style>.*?</style>", lambda m: "<style>" + CSS % TERM[lang] + (CSS_SYLLABUS.replace("%%", "%") if is_syllabus else "") + "</style>", html, count=1, flags=re.S)
    html = boxes(html, lang)
    if is_syllabus:
        html = style_syllabus(html, lang)
    weasyprint.HTML(string=html, base_url=str(src.parent) + "/").write_pdf(str(out_dir / f"{name}.pdf"), pdf_variant="pdf/ua-1")


def main() -> int:
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    n = 0
    for lang in ("en", "fr"):
        out_dir = HERE / "build" / lang
        out_dir.mkdir(parents=True, exist_ok=True)
        srcs = sorted((HERE / "templates").glob(f"*.{lang}.md")) + [HERE / f"syllabus_winter2027.{lang}.md"]
        for src in srcs:
            if not src.exists() or (only and only not in src.name):
                continue
            build_one(src, lang, out_dir)
            n += 1
    print(f"built {n} documents (md, docx, pdf) under build/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
