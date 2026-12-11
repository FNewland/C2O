#!/usr/bin/env python3
"""Build the 5-slide MCR template (16:9 .pptx) in English and French with python-pptx.

    python3 design/docs/orbit_north/winter2027/tools/build_mcr_template.py

Each slide has a real title placeholder (so screen readers and the merged deck's outline work),
one body placeholder with the prompt to replace, and speaker notes with the timing.
Output: templates/mcr_template.<lang>.pptx, copied to build/<lang>/.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fr_typography import fr_typo  # noqa: E402

S = {
 "en": dict(name="Your name", foot="ORBIT NORTH · Mission Concept Review · 1 minute, 5 slides, 12 seconds each",
  note="Twelve seconds. Replace the grey text. Keep to what can be read in 12 seconds. Export as PDF (16:9) and upload to Brightspace, folder \"W01 MCR slides\". Put your AI-use note in the comment box of the submission.",
  slides=[
   ("1. What is the purpose of the mission?", ["One sentence.", "One image or number that makes it concrete."]),
   ("2. Who needs it?", ["The people or organisations who would notice if it did not exist."]),
   ("3. What are the key needs?", ["Three at most.", "Each with a measure."]),
   ("4. Who are the key stakeholders?", ["Include one who pays.", "Include one who could stop the mission."]),
   ("5. How might it be put together?", ["A very high-level picture: space, ground, launch, users.", "Boxes and arrows are enough."]),
  ]),
 "fr": dict(name="Votre nom", foot="ORBIT NORTH · Revue de concept de mission · 1 minute, 5 diapositives, 12 secondes chacune",
  note="Douze secondes. Remplacez le texte gris. Limitez-vous à ce qui se lit en 12 secondes. Exportez en PDF (16:9) et déposez le fichier dans Brightspace, dossier « W01 MCR slides ». Placez votre note sur l'utilisation de l'IA dans la zone de commentaire de la remise.",
  slides=[
   ("1. À quoi sert la mission ?", ["Une phrase.", "Une image ou un chiffre qui la rend concrète."]),
   ("2. Qui en a besoin ?", ["Les personnes ou les organismes qui remarqueraient son absence."]),
   ("3. Quels sont les besoins clés ?", ["Trois au plus.", "Chacun avec une mesure."]),
   ("4. Qui sont les parties prenantes clés ?", ["Incluez-en une qui paie.", "Incluez-en une qui pourrait arrêter la mission."]),
   ("5. Comment pourrait-elle être assemblée ?", ["Une vue de très haut niveau : espace, sol, lancement, utilisateurs.", "Des boîtes et des flèches suffisent."]),
  ]),
}
GARNET = RGBColor(0x8F, 0x00, 0x1A)
GREY = RGBColor(0x55, 0x55, 0x55)


def build(lang: str) -> Path:
    fx = fr_typo if lang == "fr" else (lambda s: s)
    d = S[lang]
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    prs.core_properties.title = fx(d["foot"])
    prs.core_properties.language = "fr-CA" if lang == "fr" else "en-CA"
    layout = prs.slide_layouts[1]  # title and content
    for title, prompts in d["slides"]:
        s = prs.slides.add_slide(layout)
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.7), Inches(0.5), Inches(11.9), Inches(1.2)
        t.text = fx(title)
        p = t.text_frame.paragraphs[0]
        p.runs[0].font.size, p.runs[0].font.bold, p.runs[0].font.color.rgb = Pt(40), True, GARNET
        body = s.placeholders[1]
        body.left, body.top, body.width, body.height = Inches(0.7), Inches(1.9), Inches(11.9), Inches(4.4)
        tf = body.text_frame
        for i, line in enumerate(prompts):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.text = fx(line)
            para.runs[0].font.size, para.runs[0].font.color.rgb = Pt(28), GREY
        foot = s.shapes.add_textbox(Inches(0.7), Inches(6.75), Inches(11.9), Inches(0.4))
        foot.name = "Footer"
        r = foot.text_frame.paragraphs[0].add_run()
        r.text = fx(f"{d['name']} · {d['foot']}")
        r.font.size, r.font.color.rgb = Pt(12), GREY
        s.notes_slide.notes_text_frame.text = fx(d["note"])
    out = HERE / "templates" / f"mcr_template.{lang}.pptx"
    prs.save(str(out))
    chk = Presentation(str(out))
    assert len(chk.slides) == 5 and all(sl.shapes.title.text for sl in chk.slides)
    assert abs(chk.slide_width / chk.slide_height - 16 / 9) < 0.01
    (HERE / "build" / lang).mkdir(parents=True, exist_ok=True)
    shutil.copy(out, HERE / "build" / lang / "mcr_template.pptx")
    print(f"{out.name}: 5 slides, 16:9, titles: {[sl.shapes.title.text for sl in chk.slides][:2]} …")
    return out


if __name__ == "__main__":
    for lg in ("en", "fr"):
        build(lg)
