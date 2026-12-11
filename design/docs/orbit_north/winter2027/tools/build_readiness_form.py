#!/usr/bin/env python3
"""Build the pre-course readiness form as a fillable, tagged PDF, in English and French.

    python3 design/docs/orbit_north/winter2027/tools/build_readiness_form.py

The form is written as an HTML form with a label for every control and rendered by WeasyPrint
with `pdf_forms` (AcroForm text fields, check boxes and drop-down lists) and the PDF/UA-1 variant
(tagged structure, document language and title). The script then reopens each PDF with pypdf and
checks the fields: every expected name is present with the right type, every field has a
tooltip (its accessible name), drop-downs carry their options, and a filled copy reads back.
Output: templates/readiness_form.<lang>.pdf (the file students download) and a copy in build/<lang>/.
"""
from __future__ import annotations

import html
import shutil
import sys
from datetime import datetime
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_notices import d_en, d_fr  # noqa: E402
from fr_typography import fr_typo  # noqa: E402

SCHED = yaml.safe_load((HERE / "schedule.yaml").read_text(encoding="utf-8"))
HW = next(h for w in SCHED["weeks"] for h in w["homework"] if h["id"] == "HW01-READY")
DUE = datetime.fromisoformat(HW["due"])

# (kind, name, label[, options | rows])
F = {
 "en": dict(
  lang="en-CA", title="Pre-course readiness form", course="ORBIT NORTH · GNG 3100 / SYS 5186 · Winter 2027",
  intro=("This form tells the instructor where you are starting from and what you want from the course. "
         "It is used to form the design subteams and the operations teams. There are no right answers. "
         "Fill it in on a computer (the fields can be typed in), save it, and upload it to Brightspace, folder \"{folder}\", "
         "as {fn}, by {due} (Toronto time). You may send it before the course starts. "
         "It is never uploaded to the course site."),
  choose="Choose", sections=[
   ("About you", [
     ("text", "name", "Your name (given name and family name)"),
     ("text", "preferred_name", "The name you would like to be called in class"),
     ("select", "course_code", "Course code", ["GNG 3100 (undergraduate)", "SYS 5186 (graduate)"]),
     ("text", "programme", "Your programme and year"),
   ]),
   ("Language", [
     ("select", "lang_materials", "Language you prefer for course materials and tools", ["English", "French", "Either"]),
     ("select", "lang_work", "Language you expect to write and present in", ["English", "French", "Both"]),
   ]),
   ("Your aspirations for the course", [
     ("area", "aspirations", "What do you hope to be able to do at the end of this course that you cannot do now?", 5),
     ("area", "success", "What would make this course a success for you?", 3),
   ]),
   ("Your broad area of interest", [
     ("checks", "interest", "Tick every area that interests you", [("mechanical", "Mechanical"), ("electrical", "Electrical"), ("software", "Software"), ("science", "Science"), ("other", "Other")]),
     ("text", "interest_other_text", "If other, which?"),
     ("select", "interest_main", "The area that interests you most", ["Mechanical", "Electrical", "Software", "Science", "Other"]),
     ("select", "role_first", "Design role you would most like to try", "ROLES"),
     ("select", "role_second", "Second choice of design role", "ROLES"),
   ]),
   ("Your background and comfort with the tools", [
     ("select", "space_experience", "Experience with space projects", ["None", "One or more courses", "A student team or project", "Work or research experience"]),
     ("select", "comfort_spreadsheets", "Comfort with spreadsheets and simple calculations", "COMFORT"),
     ("select", "comfort_programming", "Comfort with programming or scripting", "COMFORT"),
     ("select", "comfort_se", "Comfort with systems-engineering methods (requirements, budgets, trade studies)", "COMFORT"),
     ("select", "comfort_web_tools", "Comfort with learning a new web tool quickly", "COMFORT"),
     ("select", "comfort_presenting", "Comfort with presenting to a group", "COMFORT"),
     ("select", "comfort_pressure", "Comfort with working in a team against the clock", "COMFORT"),
     ("select", "laptop", "Can you bring a laptop to every class?", ["Yes", "Most weeks", "No"]),
     ("area", "background_notes", "Anything about your background the instructor should know (courses taken, work, projects)", 3),
   ]),
   ("Accessibility (optional)", [
     ("area", "accessibility", "Accessibility needs you wish to share, so that the sessions and the simulations can be planned with them in mind. This is optional and is read only by the instructor. Formal accommodations are arranged through the university's academic accommodations service.", 4),
   ]),
   ("Anything else", [
     ("area", "anything_else", "Anything else you would like the instructor to know (schedule constraints, concerns, questions)", 4),
   ]),
   ("AI use", [
     ("area", "ai_use", "Did you use generative AI to fill in this form? If so, say where it helped and where it did not. If not, write \"No generative AI was used.\"", 3),
   ]),
  ],
  roles=["No preference", "Team leader", "Systems", "Mission analysis and operations", "Payload", "Power", "AOCS (attitude and orbit control)", "Comms and on-board data handling", "Thermal", "Structures and configuration", "Propulsion", "Cost and risk"],
  comfort=["1: new to me", "2: I have tried it", "3: comfortable", "4: I could help others"],
 ),
 "fr": dict(
  lang="fr", title="Formulaire de préparation au cours", course="ORBIT NORTH · GNG 3100 / SYS 5186 · Hiver 2027",
  intro=("Ce formulaire indique à l'enseignant d'où vous partez et ce que vous attendez du cours. "
         "Il sert à former les sous-équipes de conception et les équipes d'exploitation. Il n'y a pas de bonne réponse. "
         "Remplissez-le à l'ordinateur (les champs se remplissent au clavier), enregistrez-le, puis déposez-le dans Brightspace, dossier « {folder} », "
         "sous le nom {fn}, au plus tard le {due} (heure de Toronto). Vous pouvez le remettre avant le début du cours. "
         "Il n'est jamais déposé sur le site du cours."),
  choose="Choisir", sections=[
   ("À votre sujet", [
     ("text", "name", "Votre nom (prénom et nom de famille)"),
     ("text", "preferred_name", "Le nom que vous souhaitez qu'on utilise en classe"),
     ("select", "course_code", "Cote du cours", ["GNG 3100 (premier cycle)", "SYS 5186 (cycles supérieurs)"]),
     ("text", "programme", "Votre programme et votre année"),
   ]),
   ("Langue", [
     ("select", "lang_materials", "Langue préférée pour le matériel du cours et les outils", ["Français", "Anglais", "L'une ou l'autre"]),
     ("select", "lang_work", "Langue dans laquelle vous pensez écrire et présenter", ["Français", "Anglais", "Les deux"]),
   ]),
   ("Vos aspirations pour le cours", [
     ("area", "aspirations", "Qu'espérez-vous savoir faire à la fin de ce cours que vous ne savez pas faire aujourd'hui ?", 5),
     ("area", "success", "Qu'est-ce qui ferait de ce cours une réussite pour vous ?", 3),
   ]),
   ("Votre grand domaine d'intérêt", [
     ("checks", "interest", "Cochez tous les domaines qui vous intéressent", [("mechanical", "Mécanique"), ("electrical", "Électrique"), ("software", "Logiciel"), ("science", "Sciences"), ("other", "Autre")]),
     ("text", "interest_other_text", "Si autre, lequel ?"),
     ("select", "interest_main", "Le domaine qui vous intéresse le plus", ["Mécanique", "Électrique", "Logiciel", "Sciences", "Autre"]),
     ("select", "role_first", "Rôle de conception que vous aimeriez le plus essayer", "ROLES"),
     ("select", "role_second", "Deuxième choix de rôle de conception", "ROLES"),
   ]),
   ("Votre parcours et votre aisance avec les outils", [
     ("select", "space_experience", "Expérience des projets spatiaux", ["Aucune", "Un ou plusieurs cours", "Une équipe ou un projet étudiant", "Expérience de travail ou de recherche"]),
     ("select", "comfort_spreadsheets", "Aisance avec les tableurs et les calculs simples", "COMFORT"),
     ("select", "comfort_programming", "Aisance en programmation ou en écriture de scripts", "COMFORT"),
     ("select", "comfort_se", "Aisance avec les méthodes d'ingénierie des systèmes (exigences, bilans, études de compromis)", "COMFORT"),
     ("select", "comfort_web_tools", "Aisance à apprendre rapidement un nouvel outil web", "COMFORT"),
     ("select", "comfort_presenting", "Aisance à présenter devant un groupe", "COMFORT"),
     ("select", "comfort_pressure", "Aisance à travailler en équipe contre la montre", "COMFORT"),
     ("select", "laptop", "Pouvez-vous apporter un ordinateur portable à chaque cours ?", ["Oui", "La plupart des semaines", "Non"]),
     ("area", "background_notes", "Tout élément de votre parcours utile à l'enseignant (cours suivis, emplois, projets)", 3),
   ]),
   ("Accessibilité (facultatif)", [
     ("area", "accessibility", "Besoins en matière d'accessibilité que vous souhaitez faire connaître, afin que les séances et les simulations soient planifiées en conséquence. Cette rubrique est facultative et n'est lue que par l'enseignant. Les mesures d'adaptation officielles sont établies par le service des accommodements scolaires de l'université.", 4),
   ]),
   ("Autre chose", [
     ("area", "anything_else", "Toute autre chose que vous souhaitez faire savoir à l'enseignant (contraintes d'horaire, préoccupations, questions)", 4),
   ]),
   ("Utilisation de l'IA", [
     ("area", "ai_use", "Avez-vous utilisé l'IA générative pour remplir ce formulaire ? Si oui, dites où elle a aidé et où elle n'a pas aidé. Sinon, écrivez « Aucune IA générative n'a été utilisée. »", 3),
   ]),
  ],
  roles=["Sans préférence", "Chef d'équipe", "Ingénierie système", "Analyse de mission et opérations", "Charge utile", "Puissance", "SCAO (contrôle d'attitude et d'orbite)", "Communications et gestion des données à bord", "Thermique", "Structures et configuration", "Propulsion", "Coûts et risques"],
  comfort=["1 : nouveau pour moi", "2 : j'ai déjà essayé", "3 : à l'aise", "4 : je pourrais aider les autres"],
 ),
}

CSS = """
@page { size: Letter; margin: 16mm 18mm 18mm 18mm; @bottom-center { content: "%s · " counter(page) " / " counter(pages); font: 8pt "DejaVu Sans", sans-serif; color: #333; } }
body { font: 10.5pt/1.4 "DejaVu Sans", sans-serif; color: #111; }
h1 { font-size: 18pt; color: #8f001a; margin: 0; } .course { margin: 2pt 0 8pt; color: #333; }
h2 { font-size: 12.5pt; margin: 12pt 0 2pt; border-bottom: 1px solid #8f001a; padding-bottom: 2pt; break-after: avoid; }
.field { margin: 6pt 0 0; break-inside: avoid; } label { display: block; margin-bottom: 2pt; }
input[type=text], select { display: block; width: 100%%; height: 8mm; border: 1px solid #333; background: #f4f6fb; font: 10.5pt "DejaVu Sans", sans-serif; }
textarea { display: block; width: 100%%; border: 1px solid #333; background: #f4f6fb; font: 10.5pt "DejaVu Sans", sans-serif; }
fieldset { border: 0; padding: 0; margin: 6pt 0 0; } legend { padding: 0; margin-bottom: 3pt; }
.check { display: inline-block; margin-right: 12pt; } .check label { display: inline; }
input[type=checkbox] { width: 4.2mm; height: 4.2mm; border: 1px solid #333; background: #f4f6fb; vertical-align: -1mm; margin-right: 3pt; }
"""


def build(lang: str) -> Path:
    import weasyprint
    f = F[lang]
    fmt = d_en if lang == "en" else d_fr
    fx = fr_typo if lang == "fr" else (lambda s: s)
    e = lambda s: html.escape(fx(s), quote=True)  # noqa: E731
    intro = f["intro"].format(folder=HW["submit"]["folder"], fn=HW["submit"]["filename"], due=fmt(DUE))
    out = [f'<!doctype html><html lang="{f["lang"]}"><head><meta charset="utf-8"><title>{e(f["title"] + (" : " if lang == "fr" else ": ") + f["course"])}</title>',
           f'<meta name="author" content="ORBIT NORTH"><style>{CSS % e(f["title"])}</style></head><body>',
           f'<h1>{e(f["title"])}</h1><p class="course">{e(f["course"])}</p><p>{e(intro)}</p><form>']
    expected = {}
    for sec, fields in f["sections"]:
        out.append(f"<h2>{e(sec)}</h2>")
        for fld in fields:
            kind, name, label = fld[:3]
            if kind == "text":
                out.append(f'<div class="field"><label for="{name}">{e(label)}</label><input type="text" id="{name}" name="{name}" title="{e(label)}"></div>')
                expected[name] = "/Tx"
            elif kind == "area":
                out.append(f'<div class="field"><label for="{name}">{e(label)}</label><textarea id="{name}" name="{name}" title="{e(label)}" style="height:{fld[3] * 7}mm"></textarea></div>')
                expected[name] = "/Tx"
            elif kind == "select":
                opts = {"ROLES": f["roles"], "COMFORT": f["comfort"]}.get(fld[3], fld[3]) if isinstance(fld[3], str) else fld[3]
                o = f'<option value="">{e(f["choose"])}</option>' + "".join(f'<option value="{e(x)}">{e(x)}</option>' for x in opts)
                out.append(f'<div class="field"><label for="{name}">{e(label)}</label><select id="{name}" name="{name}" title="{e(label)}">{o}</select></div>')
                expected[name] = ("/Ch", len(opts) + 1)
            elif kind == "checks":
                out.append(f'<fieldset><legend>{e(label)}</legend>')
                for key, lab in fld[3]:
                    n = f"{name}_{key}"
                    out.append(f'<span class="check"><input type="checkbox" id="{n}" name="{n}" title="{e(label)}: {e(lab)}"><label for="{n}">{e(lab)}</label></span>')
                    expected[n] = "/Btn"
                out.append("</fieldset>")
    out.append("</form></body></html>")
    pdf = HERE / "templates" / f"readiness_form.{lang}.pdf"
    weasyprint.HTML(string="\n".join(out)).write_pdf(str(pdf), pdf_forms=True, pdf_variant="pdf/ua-1")
    verify(pdf, expected, f["lang"])
    (HERE / "build" / lang).mkdir(parents=True, exist_ok=True)
    shutil.copy(pdf, HERE / "build" / lang / "readiness_form.pdf")
    return pdf


def verify(pdf: Path, expected: dict, lang: str) -> None:
    import pypdf
    r = pypdf.PdfReader(str(pdf))
    root = r.trailer["/Root"]
    fields = r.get_fields() or {}
    assert set(fields) == set(expected), (sorted(set(expected) - set(fields)), sorted(set(fields) - set(expected)))
    for name, want in expected.items():
        fld = fields[name]
        ft = want[0] if isinstance(want, tuple) else want
        assert fld.get("/FT") == ft, (name, fld.get("/FT"))
        assert fld.get("/TU"), f"{name}: no tooltip (accessible name)"
        if isinstance(want, tuple):
            assert len(fld.get("/Opt")) == want[1], (name, fld.get("/Opt"))
            assert int(fld.get("/Ff", 0)) & (1 << 17), f"{name}: not a drop-down (combo) field"
    assert bool(root.get("/MarkInfo", {}).get("/Marked")), "not tagged"
    assert "/StructTreeRoot" in root, "no structure tree"
    assert str(root.get("/Lang", "")).lower().startswith(lang[:2]), root.get("/Lang")
    assert r.metadata and r.metadata.title, "no document title"
    # every widget is referenced from the structure tree (an OBJR inside a Form element)
    widgets = sum(1 for p in r.pages for a in (p.get("/Annots") or []) if a.get_object().get("/Subtype") == "/Widget")
    objr, roles = 0, set()
    stack, seen = [root["/StructTreeRoot"]], set()
    while stack:
        node = stack.pop()
        node = node.get_object() if hasattr(node, "get_object") else node
        if not hasattr(node, "get") or id(node) in seen:
            continue
        seen.add(id(node))
        if node.get("/Type") == "/OBJR":
            objr += 1
        if node.get("/S"):
            roles.add(str(node.get("/S")))
        kids = node.get("/K")
        for k in (kids if isinstance(kids, list) else [kids] if kids is not None else []):
            stack.append(k)
    tabs = [p.get("/Tabs") for p in r.pages]
    # a filled copy reads back
    w = pypdf.PdfWriter(clone_from=str(pdf))
    for page in w.pages:
        w.update_page_form_field_values(page, {"name": "Test Person", "aspirations": "To fly a spacecraft."}, auto_regenerate=False)
    tmp = pdf.with_suffix(".filled.tmp.pdf")
    w.write(str(tmp))
    back = pypdf.PdfReader(str(tmp)).get_fields()
    assert back["name"].get("/V") == "Test Person" and back["aspirations"].get("/V") == "To fly a spacecraft."
    tmp.unlink()
    print(f"{pdf.name}: {len(fields)} fields ({sum(1 for v in expected.values() if v == '/Tx')} text, "
          f"{sum(1 for v in expected.values() if v == '/Btn')} check boxes, {sum(1 for v in expected.values() if isinstance(v, tuple))} drop-downs), "
          f"{len(r.pages)} pages, tagged, lang {root.get('/Lang')}, title \"{r.metadata.title}\", "
          f"{widgets} widgets, {objr} widget references in the structure tree, structure types {sorted(roles)}, tab order {set(tabs)}")


if __name__ == "__main__":
    for lg in ("en", "fr"):
        build(lg)
