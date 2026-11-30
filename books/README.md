# The open space book series

Open textbooks by Franz Newland (and co-authors), each free to read, share and adapt under CC BY 4.0, all in one
house style. This folder holds every volume's sources, the shared series kit and the one register that every build
reads. The plan for the whole series (about 22 volumes) is in the SpaceMissionSimulation Claude project,
`series/Proposed full suite of volumes.md`; the style guide is `series/Open space book series - shared look and feel.md`.

## Numbering

Each volume has a strand letter and a number within the strand. The number is printed on the spine, on the back
cover and on every book's "In this series" page. A new volume takes the next number in its strand.

| Strand | Covers |
|---|---|
| D | Design and systems |
| S | Spacecraft subsystems |
| P | Payloads |
| V | Verification and launch |
| O | Operations |
| L | Law and sustainability |

## Volumes in this folder

| No. | Folder | Title | Languages | Source | Build |
|---|---|---|---|---|---|
| D1 | `D1-concurrent-spacecraft-design/` | Concurrent Spacecraft Design | EN, FR | Markdown | `python3 build_oer.py [--lang fr] [--print]` |
| O1 | `O1-spacecraft-mission-operations/` | Spacecraft Mission Operations | EN, FR | Markdown + YAML ops cards | `python3 build_ops.py [--lang fr] [--print]` |
| O2 | `O2-signals-from-orbit/` | Signals from Orbit | EN | LaTeX (XeLaTeX) | `python3 ../kit/build_latex.py O2` |
| O3 | `O3-space-situational-awareness-analysis/` | Space Situational Awareness Analysis | EN | LaTeX (XeLaTeX) | `python3 ../kit/build_latex.py O3` |

The code each book is written around stays in its own repository: the EOSAT-1 simulator and SpaceCDF in this repo
(`sim/`, `design/`), Orrery in `C2O/orrery/` and satlink-rx in `C2O/satlink-rx/`. Those two are nested here on disk
for convenience, are ignored by this repo's Git, and keep their own GitHub repositories.

## Editions

Every volume, in every language, has two editions. All PDFs are written to `design/docs/pdf/`, where the Moodle
manifest, the simulator's downloads page and the course builds already look.

| Edition | What it is | File |
|---|---|---|
| E-book | Front and back cover inside the PDF, no bleed, cream page. The back cover carries the e-book ISBN barcode. | `<stem>.pdf` |
| Print interior | 0.125 in bleed on every page, TrimBox = 6.14 × 9.21 in, no crop marks, white page, no covers, padded with blank pages to a multiple of 4. | `<stem>_print.pdf` |
| Print cover wrap | Back + hinge + spine + hinge + front with the printer's wrap; strand number on the spine; print ISBN barcode. | `<stem>_cover_<printer>_<format>_<W>x9.21[_wrapN].pdf` |

Every copy's credits page lists all of that volume's ISBNs, with the one for this copy marked.

Cover wraps (Mixam hardcover, 50lb uncoated, 0.8 in wrap, 0.2 in hinges):

    cd kit/cover
    python3 make_series_cover.py D1 en --pdf ../../../design/docs/pdf/Concurrent_Spacecraft_Design_OER_print.pdf \
        --printer mixam --format hardcover --spine W        # W = Mixam's spine for this page count
    python3 check_cover.py ../../../design/docs/pdf/<wrap>.pdf --spine W --hinge 0.2 --bleed 0.8 --png preview.png

Until Mixam's own spine figures are in, the wraps use `--spine-ref 732:1.67`, Mixam's 14.35 in cover for a 732-page
book scaled linearly to each page count.

## Shared kit (`kit/`)

| File | What it does |
|---|---|
| `../series.yaml` | The register: titles, authors, strand numbers, accents, ISBNs, PDF names. Edit here, then rebuild. |
| `paths.py` | Shared locations (fonts and figure style in `design/docs/assets`, outputs in `design/docs/pdf`). |
| `series.py` | Register as HTML/LaTeX: the "In this series" page and the ISBN lines. `python3 series.py check` validates every ISBN. |
| `build_latex.py` | E-book and print builds for the LaTeX volumes, with their cover panels. |
| `cover/make_series_cover.py` | Print cover wraps and e-book cover panels for every volume. |
| `cover/check_cover.py` | Reports a wrap's PDF boxes to 0.001 in and checks text against folds, hinges and trim. |
| `cover/make_barcodes.py` | EAN-13 barcode SVGs from an ISBN. |
| `cover/make_cover.py` | D1's front-cover generator (the layout every volume follows). |
| `style/ai_tells_scan.py`, `style/PROSE_REWRITE_BRIEF.md` | The prose-style scan and rewrite brief for every volume. |

## Adding a volume

1. Add it to `series.yaml` (ISBNs as `null` until assigned).
2. Create `<ID>-<slug>/` from the nearest existing volume (Markdown: copy D1's build; LaTeX: add it to `kit/build_latex.py`).
3. Give it a motif in `kit/cover/make_series_cover.py` (`spec_for`), and a back-cover blurb.
4. Build the e-book and print editions, then the wrap, then run `check_cover.py`.
