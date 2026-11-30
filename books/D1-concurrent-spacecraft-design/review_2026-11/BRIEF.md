# Review brief — Concurrent Spacecraft Design (OER), Nov 2026

Author: Franz Newland (Assoc. Prof., uOttawa; space systems engineer, fluent in ECSS / CCSDS / PUS-C).
Repo clone: `/home/claude/fnewland/c2o` (branch `oer-book-design`). Book sources: `design/docs/oer/`.

## Layout
- English chapters: `design/docs/oer/chapters/NN_*.md` (00 front matter … 24 back matter).
- French edition (international/European French, kept 1:1 with English, same headings count): `design/docs/oer/fr/chapters/NN_*.md`.
- Figures: `design/docs/assets/figures/fig_<name>.py` → `fig_<name>.png` (EN) and `fig_<name>_fr.png` (FR, strings from `i18n_fr_strings.py` via `i18n_fig.py`). Shared style `oer_style.py` (now Montserrat, bundled in `design/docs/assets/fonts/`). Regenerate only your figures: `cd design/docs/assets/figures && python3 make_all.py <name> [<name>…]` (both languages; it fails if a French string is missing).
- Inline SVG diagrams live inside `<svg>…</svg>` blocks in the chapter Markdown (EN and FR copies).
- Earlier review trail: `FIGURE_QA.md`, `XREF_NOTES.md`, `INTEGRATION_RULINGS.md`, `OER_PROOFREAD.md` (read for context; do not redo what is already right).

## Book facts (do not change)
- Licence CC BY 4.0; neutral brand (no uOttawa/course wording); Canadian context; R_E = 6378.137 km.
- Running examples: EOSat-3U (3U EO CubeSat, no propulsion, 500 km) and UniSat-1 (1U demonstrator). 16 engineering positions.
- The book declares generative-AI assistance (back matter). That is exactly why provenance matters: AI-drafted prose can reproduce source text near-verbatim and can invent references.

## Rules for everyone
- Edit with exact, minimal replacements (Edit tool). Other agents work in the same tree at the same time, on other files/regions: never rewrite a whole file, never reformat, never touch `build_oer.py`, `book*.md` or `../pdf/`. Do NOT run `build_oer.py` (the lead builds).
- Text agents: do not edit inside `<svg>` blocks or image lines. Figure agents: in chapter files edit only inside `<svg>` blocks, figure captions, or the sentence that states a figure's value if the figure was wrong.
- Every change to English prose/captions must be mirrored in the matching French chapter (same meaning, European French; identifiers, mnemonics and standard numbers stay as is).
- `i18n_fr_strings.py` is shared by both figure agents: re-read it immediately before each edit and add/replace single entries only.
- Do not change engineering numbers unless you have verified they are wrong; if you change one, grep for every other occurrence (text, tables, problems, other chapters, figures) and list them in your report rather than editing other agents' chapters — the lead will reconcile.
- Write your report to `design/docs/oer/review_2026-11/<YOUR-ID>.md`: a table of findings (location, problem, evidence/source URL, action taken: FIXED / PROPOSED / NO CHANGE), then a short list of anything that needs the author's judgment. Keep it factual and terse.
- Final message to the lead: ≤ 250 words summary + counts + the open author questions.
