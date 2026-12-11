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
    "en": dict(level="Level", row="Rubric row", expect="**Levels expected.** GNG 3100: level 3 (Deeper engagement) is the target for an A. SYS 5186: level 3 is the baseline, and an A shows a good deal of level 4 (First leadership). Levels 1 and 2 show where the path starts; level 5 shows where it leads.",
               submit="Submit in Brightspace, folder \"{folder}\", file name `{fn}`, by **{due}** (Toronto time). Nothing is submitted on the course site.",
               week="Week", date="Class", theme="What we do", hw="Homework (due Thursday 23:59 unless stated)", none="No class", ass="Assessment", total="Total",
               plo="programme outcome"),
    "fr": dict(level="Niveau", row="Ligne de la grille", expect="**Niveaux attendus.** GNG 3100 : le niveau 3 (engagement approfondi) est la cible d'un A. SYS 5186 : le niveau 3 est le niveau de base, et un A montre une bonne part de niveau 4 (premier leadership). Les niveaux 1 et 2 montrent où commence le parcours ; le niveau 5 montre où il mène.",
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
            out.append(f"| {lv} {RUB['levels'][lv][lang]} | {c['levels'][lv][lang]} |")
        out.append("")
    out.append(T[lang]["expect"])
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
        if key == "weights_table":
            return weights_table(lang)
        raise SystemExit(f"unknown placeholder {m.group(0)}")
    return re.sub(r"\{\{([a-z_]+(?::[^}]+)?)\}\}", rep, text)


CSS = """
@page { size: Letter; margin: 20mm 18mm 20mm 18mm; @bottom-center { content: "ORBIT NORTH · GNG 3100 / SYS 5186 · %s · " counter(page); font: 8pt "DejaVu Sans", sans-serif; color: #444; } }
body { font: 10.5pt/1.45 "DejaVu Sans", "Liberation Sans", sans-serif; color: #111; }
h1 { font-size: 18pt; color: #8f001a; margin: 0 0 6pt; } h2 { font-size: 13pt; margin: 14pt 0 4pt; color: #222; border-bottom: 1px solid #8f001a; padding-bottom: 2pt; }
h3 { font-size: 11pt; margin: 10pt 0 3pt; } table { border-collapse: collapse; width: 100%%; margin: 6pt 0 10pt; font-size: 9.5pt; }
th, td { border: 1px solid #666; padding: 3pt 5pt; vertical-align: top; text-align: left; } th { background: #eee; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 9pt; } blockquote { border-left: 3px solid #8f001a; margin: 6pt 0; padding: 2pt 10pt; color: #333; }
tr { break-inside: avoid; } h2, h3 { break-after: avoid; }
"""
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
    md.write_text(text, encoding="utf-8")
    title = next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), name)
    meta = ["-M", f"title={title}", "-M", f"lang={'en-CA' if lang == 'en' else 'fr'}"]
    body = "\n".join(ln for ln in text.splitlines() if not ln.startswith("# ") or ln[2:].strip() != title)
    subprocess.run(["pandoc", "-f", "gfm", "-t", "docx", "-o", str(out_dir / f"{name}.docx"), *meta], input=body, text=True, check=True)
    html = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "-s", *meta, "--metadata", "pagetitle=" + title],
                          input=body, text=True, check=True, capture_output=True).stdout
    html = re.sub(r"<style>.*?</style>", "<style>" + CSS % TERM[lang] + "</style>", html, count=1, flags=re.S)
    weasyprint.HTML(string=html).write_pdf(str(out_dir / f"{name}.pdf"), pdf_variant="pdf/ua-1")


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
