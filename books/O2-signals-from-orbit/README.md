# Signals from Orbit: LaTeX edition

To build the book, run this in this folder:

    latexmk

`latexmkrc` selects XeLaTeX and writes the output to `build/main.pdf`. A full build runs three or four passes and takes a few minutes. LuaLaTeX also works: `latexmk -lualatex`.

## What you need

- A full TeX Live or MacTeX installation, 2023 or newer.
- These packages, all part of TeX Live:
  fontspec, mathpazo, amsmath, mathtools, newunicodechar, tcolorbox, fvextra, titlesec, fancyhdr, booktabs, tabularx, enumitem, caption, hyperref, cleveref, needspace.
- These fonts: TeX Gyre Pagella and TeX Gyre Heros (both in TeX Live), and DejaVu Sans Mono and DejaVu Serif (the TeX Live `dejavu` package). If a font is missing, the style falls back to Latin Modern.

## Layout

| File or folder | Contents |
|---|---|
| `main.tex` | Book structure: four parts with 17 chapters, then appendices A–G. The 17 labs sit inside Appendix A. |
| `sfo.sty` | All styling: fonts, colours, headings, and the callout boxes (`keybox`, `pitfallbox`, `trybox`, `workedbox`). |
| `chapters/` | One file per chapter, lab and appendix. |
| `fig/` | Plots (PNG). |
| `svg/` | Diagrams as vector PDFs. |
| `tools/` | The HTML-to-LaTeX converter used to create the first draft. The chapter files have been hand-edited since, so do not re-run it over them. |

## Cross-reference labels

| Label | Points to |
|---|---|
| `page:chNN`, `page:labNN`, `page:appX` | A whole chapter, lab or appendix |
| `fig:<page>-<n>` | A figure |
| `eq:<page>-<name>` | An equation |
| `<page>:<anchor>` | An HTML anchor, e.g. `lab08:step-3` |

## Editing (after the October 2026 review)

The `chapters/*.tex` files were converted from the HTML edition once and then hand-polished: real maths,
labels, layout and the review fixes. **Do not re-run `tools/html2tex.py` over them.** That would discard the
polish. Edit the `.tex` files directly and mirror each change in the HTML edition.
