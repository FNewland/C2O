Signals from Orbit — plot scripts (edition 2, revision 4)

Each plotted figure's caption names the script that draws it, e.g.
"Source: scripts/ch01-09/ch01_fspl.py".

Folders
  ch01-09/                   Chapters 1-9 (simulations and worked numbers)
  ch10-17-labs-appendices/   Chapters 10-17, labs and appendices (simulations)
  chapters-recordings/       Chapter figures drawn from recordings
  labs-recordings/           Lab figures drawn from recordings
  appD-E-records/            Appendices D and E (project records and benchmarks)

Shared style: tools/sfo_series_style.py (fonts, palette, sizes).
Diagrams are not drawn by these scripts: their sources are the SVG files in
svgsrc/, converted to fig/*.pdf by tools/svg2pdf.py.

How to run
  1. Run from the book's root folder, e.g.
       python3 scripts/ch01-09/ch01_fspl.py
     Each script writes its PNG next to itself.
  2. Scripts that use recordings expect them in data/recordings/ and the
     waterfalls in data/recordings/waterfalls/, as in the satlink-rx
     repository (see Appendix B for where each recording comes from). The lab
     scripts also accept another folder in the environment variable
     SATLINK_REC_DIR.
     SatNOGS audio is CC BY-SA 4.0; RML24 is CC BY 4.0.
  3. Copy the PNG into fig_src/, then make the print copy on the cream page:
       python3 tools/tint_png.py fig_src/<name>.png fig/<name>.png
  4. Rebuild the book with latexmk.

Requirements: Python 3.10+, numpy, scipy, matplotlib, skyfield (orbit
figures). Fonts: Montserrat (bundled in fonts/), DejaVu Sans as fallback.

Simulations use fixed seeds, so a rerun reproduces the plotted figure and
the numbers quoted with it. Plots listed in PLOTS_NEEDING_SOURCE.txt have
no published script yet.
