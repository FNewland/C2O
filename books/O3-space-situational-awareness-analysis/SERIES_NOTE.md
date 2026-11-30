# Note for the next rebuild: join the open space book series

Written 28 Nov 2026 from the C2O session. This book, *Space Situational Awareness Analysis*, is one volume of a planned series of open space textbooks by Franz Newland. The other volumes are:
- *Concurrent Spacecraft Design* (Book 1, EN+FR, ISBNs issued);
- *Mission Operations* (Book 2, in production for Winter 2027);
- *Signals from Orbit* (the RF chain, built from satlink-rx and the SatGroundSegment project).

The full style guide is in the SpaceMissionSimulation Claude project: `series/Open space book series - shared look and feel.md`. The reference implementation is `C2O/design/docs/oer/build_oer.py`.

The book does not need to leave LaTeX. It already matches the series on several points:
- trim 442.08 × 663.12 bp;
- cream page #fffde9 (Book 1 uses #fffce9; pick one);
- Crimson Text and Montserrat;
- folio "- n -" centred at the foot;
- a print job with 9 bp bleed.

## To do when you rebuild

### Licence and disclosure
- [ ] **State the licence.** Put CC BY 4.0 on the imprint page if that is the intent; no licence is stated anywhere yet. Keep the Space-Track aggregates note.
- [ ] **AI disclosure.** Add the AI Attribution (AIA) statement and logo on the imprint page, plus an "About this book" section in the back matter. That section should name the AI tool, say it is a tool and not an author, and list what the AI did and what the author did. It also needs a corrections-and-contributions paragraph. Adapt the wording from Book 1, Chapter 24.
- [ ] **Author line.** Settle co-authorship before the ISBN application. `main.tex` currently lists only Franz Newland.

### Front matter and covers
- [ ] **ISBNs.** Apply for one ISBN per format and language. Every edition's ISBN goes on the imprint page, with "— this copy" against the one in hand.
- [ ] **Imprint line.** Use "Published by Franz Newland · edition · date".
- [ ] **"In this series" page.** Add it after the imprint page and list all the volumes.
- [ ] **Cover.** Use the series layout from `C2O/design/docs/assets/cover/make_cover.py`, with its own motif: a debris-density or conjunction map. Keep the same title block and series mark as Book 1, and give the book its own accent colour.
- [ ] **Back cover.** Add a blurb and an EAN-13 barcode made with `C2O/design/docs/assets/cover/make_barcodes.py`, on a verso.

### Typesetting
- [ ] **Body leading.** This book sets 10.2 bp on 19.85 bp (about 1.95); Book 1 sets 10.6 pt at 1.72. Use the series value once Franz chooses it.
- [ ] **Running heads.** The series puts the book title on the verso and the chapter title on the recto. This book currently uses the title and the subtitle.
- [ ] **Callout boxes.** Map them onto the series colours:

  | Series role | This book's box |
  |---|---|
  | Learning outcomes = blue | `outcomes` |
  | Worked example = white with a blue frame | `workedexample` |
  | Hole or caution = red | `holebox` |
  | Tool box = grey | `orrerybox` |

  Keep the shapes and rule weights the same as Book 1's. The accent blue (#1F6FEB) can stay.
- [ ] **Figures.** Run the scripts in `figures/scripts` through `C2O/design/docs/assets/figures/oer_style.py`: Montserrat, the series palette, and nothing smaller than 6.5 pt. Then check that no text overlaps and every number matches the text.
- [ ] **Code listings.** These are the only legitimate monospace. Everything else that is tabular goes into book-font tables.

### Content
- [ ] **Series boundaries.** This book keeps conjunction analysis, the population, fragmentation, drag and re-entry. *Mission Operations* covers the operator's response to a conjunction warning: who decides, which cards, the manoeuvre and its verification. Cross-refer to it by title only, never by page or section.
- [ ] **Reference check.** Before release, check every citation against its source. Earlier AI-assisted drafts in this series contained invented citations.
