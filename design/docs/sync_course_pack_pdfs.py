#!/usr/bin/env python3
"""Copy the student PDFs of the winter 2027 course pack into a tracked folder, for c2o.live.

    python3 design/docs/orbit_north/winter2027/tools/build_templates.py    # the pack's own build (build/ is git-ignored)
    python3 design/docs/sync_course_pack_pdfs.py                            # copy into design/docs/pdf/course/{en,fr}/
    (cd sim && python3 -m smo_common.downloads sizes)                       # refresh the sizes in downloads.yaml

Why: design/.gitignore ignores every build/ folder, so the pack's PDFs are not in Git, and the
image (sim/docker/Dockerfile, build context `course_pdfs` = design/docs/pdf) and the open site
(deploy/public_site) copy exactly the files that smo_common/downloads.yaml lists from the
repository. The copies here are those files. `--check` exits 1 when a copy differs from the pack's
current build (or the build is missing), so a stale copy is noticed before a release.

The list below is the student set only. Session plans, the runbook, the weights and the open
questions are instructor material and never come here.
"""
from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent
PACK = DOCS / "orbit_north" / "winter2027"
OUT = DOCS / "pdf" / "course"
PREFIX = "ORBIT_NORTH_2027W_"

#: name in design/docs/pdf/course/<lang>/  ->  file in the course pack ({lang} = en | fr)
FILES = {
    "Syllabus": "build/{lang}/syllabus_winter2027.pdf",
    "Setup_Guide": "build/{lang}/setup_guide.pdf",
    "Readiness_Form": "templates/readiness_form.{lang}.pdf",
    "Decision_Log_Guide": "build/{lang}/decision_log_guide.pdf",
    "MCR_Brief": "build/{lang}/mcr_brief.pdf",
    "Reflection_Template": "build/{lang}/reflection_week6.pdf",
    "PDR_Brief": "build/{lang}/pdr_brief.pdf",
    "First_Pass_Log": "build/{lang}/first_pass_log.pdf",
    "Observation_Log": "build/{lang}/observation_log.pdf",
    "Observer_Critique": "build/{lang}/observer_critique.pdf",
    "Mission_Review_Brief": "build/{lang}/mission_review_brief.pdf",
    "Portfolio_Brief_UG": "build/{lang}/portfolio_brief_ug.pdf",
    "Portfolio_Brief_Grad": "build/{lang}/portfolio_brief_grad.pdf",
}


def pairs():
    for lang in ("en", "fr"):
        for name, src in FILES.items():
            yield PACK / src.format(lang=lang), OUT / lang / f"{PREFIX}{name}_{lang.upper()}.pdf"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if a copy differs from the pack's build")
    args = ap.parse_args(argv)
    bad = 0
    for src, dst in pairs():
        if not src.is_file():
            print(f"missing in the pack: {src.relative_to(DOCS.parent.parent)} (run the pack's build)")
            bad += 1
            continue
        with open(src, "rb") as f:
            if f.read(5) != b"%PDF-":
                print(f"not a PDF: {src}")
                bad += 1
                continue
        same = dst.is_file() and filecmp.cmp(src, dst, shallow=False)
        if args.check:
            if not same:
                print(f"stale: {dst.relative_to(DOCS.parent.parent)}")
                bad += 1
            continue
        if not same:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            print(f"copied {dst.relative_to(DOCS.parent.parent)}")
    if args.check:
        print("course pack PDFs current" if not bad else f"{bad} course pack PDF(s) to refresh")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
