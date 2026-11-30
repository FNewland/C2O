# Signals from Orbit — Edition 2, revision 4 (November 2026): changes

## 1. New layout, after *Because we need you!* (2025)
- 6.14 × 9.21 in trim (KDP standard). Optional 0.125 in bleed: put `\def\sfobleedopt{}` before `\usepackage{sfo}` in main.tex.
- Cream page (#FFFDE9). Crimson Text 10.2 pt body on 15 pt leading (the reference uses 19.8 pt; reduced at the author's
  request to keep the book within KDP's 828-page limit), ragged right with no hyphenation, 9 pt between paragraphs.
- Headings: chapters in Montserrat Bold 13.3 pt (#333) as "Chapter n: Title"; sections in Montserrat Regular; subsections in
  Crimson Text Italic (#434343), unnumbered.
- Running heads centred: "Signals from Orbit" on recto, the subtitle on verso. Folios "- n -".
- Reference-style title page; a new colophon page; "Table of contents" with chapters in bold, sections indented and no
  leaders. Appendices are listed without their sections.
- Fonts ship in `fonts/` (SIL OFL), so the build no longer depends on system fonts. Montserrat is cut into static
  Regular, Medium and Bold files from the variable font.
- Callout boxes, code and tables are recoloured for the cream page. Code blocks break long lines (URLs included).
- All plots are multiply-tinted onto the page colour (`tools/tint_png.py`). Masters are in `fig_src/`, the print
  copies in `fig/`.
- Length: 492 A4 pages → 747 trade pages.

## 2. Diagrams (all 109 redrawn)
Every diagram was re-laid out for the 4.43 in text width. No label prints below 7.07 pt (most are 7.5–8.5 pt), and
there are no text collisions and no edge clipping, as checked by `tools/figcheck.py` and by eye on every render.
Editable SVG sources are now kept in `svgsrc/`. The eight diagrams changed in rev 2/3 after the HTML edition were
ported to them first.

Content errors corrected:
- ch01_d03: the inverse-square drawing was not to scale (arcs off-centre; the "2d" patch sat at 2.29 d with 4.9× the area).
- ch01_d06: the bandwidth definitions contradicted themselves (no dB axis; the −3 dB marker at 87 % of the peak). Redrawn as an exact MSK spectrum in dB.
- ch03_d05: a row labelled "channel bits" showed bits before the rate-½ code. Renamed, and the rows reordered.
- ch04_d01: the velocity arrow was 5° off tangent and the satellite sat off its orbit.
- ch04_d05: the line-of-sight components were drawn as long as the velocity (a projection must be shorter).
- ch07_d02: the crossed-Yagi boom did not point along its lobe (28.6° against 38°). The dish was already correct.
- ch07_d03: the Faraday ψ arc marked the wrong quadrant. Rotation-sense arrowheads added.
- ch11_d04: dechirped-tone label (the burst-centre frequency f0 + kT/2).
- ch12_d02: Gardner strobes now exactly half a symbol apart.
- ch10_d05, ch12_d06: symbol columns misaligned.
- ch16_d07: AO-40 block 5132 + 65 = 5197; 3 spare symbols make 5200 (text corrected too).
- ch17_d07: the reporting checklist's logic was backwards ("interval larger than the gain → report it").
- ch15_d06: address field "≥ 14 bytes".
- appD_d02: about 16 % of the frame was shown missing; the measured figure is 4–6 %.
- appD_d04: Vorbis q0.4 was drawn as a step after q1.0; they are alternatives.
- appE_d01: the dataset split arrow now reaches every branch.

## 3. Plots
121 theory and simulation plots were regenerated at 4.43 in, 8 pt text and 300 dpi. Each has a script in
`scripts_rev4/<part>/`, and its caption now names that script. All the numbers the text quotes were reproduced,
except where noted below.

Errors corrected in plots and captions:
- ch01 Fig 2.4 caption: at β = 2 the carrier keeps 5 % of the power (J₀(2)²); it has not "almost vanished".
- ch02 downlink table: LoRa chirps show as horizontal smears on the waterfall, not "diagonal stripes".
- ch08_drops: 16 × 819 samples = 131 ms, so 2.13 s and 6.1 % (not 2.14 s, 6.3 %).
- ch08_real_vs_complex: the spectral line now sits at +5 Hz.
- ch09_envelope_pa: QPSK/OQPSK were drawn at twice GMSK's bit rate.
- ch09_rc_pulses: a raised cosine is zero at *all* other symbol times, not every other one.
- ch10_correlator: with the sync word inside random data, the off-peak statistic averages 1 + Es/N0. The stated 14.5
  threshold then false-alarms in about 28 % of searches, not 0.1 %. The example now places the word in noise, with
  new numbers (1.34, 1.53, peak 17.4), and the text explains the data case.
- ch10_roc: the promised simulation dots added to the right panel.
- ch10_pd_vs_cn0: the Gaussian approximation drawn 0.2 dB from the exact curve, as the formula gives.
- ch12_costas: narrow-loop jitter 1.2°, not 1.0°; lock times updated.
- ch17_sun_yfactor: the 435 MHz curve now uses the 30 sfu of Worked example 17.4.
- lab01: the bursts cross 0 Hz about 58 s before closest approach, because of the −6.09 kHz oscillator offset.
- lab08_alias: caption +6.6 kHz to match the figure.
- appE_cls_confusion_hi: "≥ 0.99 outside QAM/APSK" corrected (BPSK_FM 0.97, BPSK_PM 0.95, QPSK_FM 0.98).
- appD_overturned: caption and table now agree with each other, but both give the GMSK loss as 3.51 dB = 3.14 + 0.29 dB,
  which sums to 3.43 dB. Unresolved: check against the project's RESULTS records. The bar also needs redrawing from data.
- appD_cambridge_oct: redrawn as a horizontal bar chart. The text now says the ROBUSTA-3A pass that gave nothing
  was the low 14° pass, not the 85° pass in the figure.

Not regenerated (86 plots, listed in `PLOTS_NEEDING_SOURCE.txt`): plots drawn from the recordings or datasets, plus a
few simulations whose exact numbers the text quotes and that could not be re-run without the original scripts.
These still print at about 4.5–6 pt. Two re-creations were made and set aside because they moved published numbers:
ch13_pitfalls (72 % → 79 %) and ch14_mc_detectors (47 → 45 of 48). Re-run the book's own scripts instead.

## 4. Originality (three independent passes)
About 170,000 words were read in full, with about 180 targeted web searches, about 33 side-by-side comparisons, and
an automated overlap check of the glossary and appendices against a downloaded corpus (Wikipedia, PySDR, tool docs,
the RML24 paper).
- Verbatim copying: none found.
- Close paraphrase: 1 (the ch06 opening definition of a link budget). Reworded.
- Unattributed borrowed example: 1 (Fig 16.3 reuses the Wikipedia CRC worked example). Now credited, with an
  Appendix G entry.
- Quotations: the appE RML24 SNR definition restored to the paper's exact words; one phrase that was not a
  quotation lost its quotation marks; the RML24-digitised figures E-3/E-4 now credit Zhang et al.
- Limits: printed textbooks cannot be searched in full text, so "no hit" is evidence, not proof.

## 5. References (every item checked)
214 URLs, 42 DOIs and 13 ISBNs were checked, and the CCSDS 131.0-B-5/-B-6 and 401.0-B-32 texts were read.
- Chapter 15 (the 11 Nov audit items, all confirmed):
  - CCSDS 131.0-B-5 makes the 131071-bit x¹⁷+x¹⁴+1 randomiser the standard, and keeps the 255-bit one for backward
    compatibility. The text, table, summary, caption and reading list are updated.
  - Differential-coding penalty is 0.545 / 0.392 / 0.305 dB at 10⁻³ / 10⁻⁴ / 10⁻⁵.
  - Frame-survival exponent 677 (660 without the scrambler).
  - Bi-phase-L (Manchester) is what CCSDS 401.0-B recommends for residual-carrier links, not "rarely used".
  - The transition-density drop from 0.74 to 0.50 is now explained.
- Standards: notes added that CCSDS 131.0-B-6 (Apr 2026) and 732.0-B-5 (Oct 2025) supersede the cited issues;
  ECSS-E-ST-50C is now Rev.2 (Dec 2024); the ITU-R P.531 title is corrected.
- Dead links: Rowe (rowetel.com) and the GomSpace AX100 manual now point to Internet Archive snapshots.
- Metadata corrected for the Wyglinski ASEE 2011, Auburn 2014, Wage 2002 and Colorado entries; three redirecting
  links updated; Shannon 1948, the LMR-240-UF datasheet and the Cortex CRT datasheet added as sources.
- Could not be verified: Rice and New SMAD chapter numbers, SatDump 1.2.2, SatNOGS client 2.1.4, FCAN 72.78 %, the
  Nooelec LaNA specs, and the uOttawa course numbers.

## 6. Other
- The AI disclosure gains a "Revision 4" paragraph.
- Appendix G: "links checked" date updated; straight quotes typeset properly.
- Tables now break across pages (xltabular) with their header repeated, and code blocks break inside worked examples.
  No text or image runs below the text block (checked on every page with tools/bottom_scan.py).

## Note on length
At the reference's 19.8 pt leading the book ran to 835 pages, over KDP's 828-page paperback limit; at the author's
request the leading is 15 pt (747 pages). Cover wrap: 747 pages on white paper, spine 1.68 in. Regenerate it with
`python3 cover/make_series_cover.py <pages> white|cream` if the page count changes.

## Revision 4, second pass (27 Nov 2026, after independent review)
- Figure 1.1 redrawn in oblique 3-D with an axis key, shaded field planes and shared rungs, so E and H are clearly in
  phase (E × H along the direction of travel). Caption updated. Generator: tools/diagram_geometry/ch01_d01_v2.py.
- Tables of 10 rows or more (and Table C.1) break across pages with repeated headers; shorter tables are ordinary tables.
- Code blocks are unboxed (left rule), so long listings break inside worked examples (Labs 10, 14 were cut off before).
- Box text is ragged right (removes stretched spaces around "=" in worked examples). Headings use Montserrat at the
  spec sizes and are kept with the following text.
- CCSDS 131.0-B-5 is kept as the citation, with a note that 131.0-B-6 (April 2026) supersedes it.

## Revision 4, series pass (28 Nov 2026): open space book series alignment
Following the series guide note in satlink-rx and the series kit (C2O/build_oer.py).

Page and type
- Page 6.14 × 9.21 in, margins 0.95 / 0.86 / 1.0 in, page colour #FFFCE9 (plots re-tinted to match).
- Body Crimson Text 10.6 pt on 15 pt leading (kept, for KDP's 828-page limit: the book is now 732 pages).
- Headings in Montserrat at the series sizes: parts "PART I — …" in capitals, chapters "Chapter N — Title",
  numbered h3 in Crimson italic. Running heads: book title on the verso, chapter on the recto; folios "- n -".
- Tables in the series style: header cells Montserrat SemiBold, a light rule under every row (tools/series_tables.py).
  Table C.1's caption no longer repeats (and no longer duplicates its label) on continuation pages.
- Captions "Figure 1.4 — …" with the label in Montserrat SemiBold; callout boxes with a coloured left rule.

Front and back matter
- Credits page: CC BY 4.0, AIA logo (Peters 2023, CC BY-NC-SA), "ISBN to be assigned", "Published by Franz Newland".
- "In this series" page. Contents in the series style.
- New back matter: Licence (with a third-party material section: SatNOGS-based figures and the CRC example are
  CC BY-SA 4.0; RML24 CC BY 4.0; gr-satellites corpus public domain; AIA logo NC), Acknowledgement of generative
  AI (moved from the front, with a Revision 4 entry), Colophon.

Figures
- All 109 diagrams redrawn in the series figure style (Montserrat, series palette, no monospace) and checked again:
  RHCP/LHCP arrowheads in Figures 1.10 and 7.6 corrected; the downward-opening dish in Figure 5.7 and the receive
  dish in Figure 6.1 now open upward; misplaced hats fixed. tools/figcheck.py: 108 pass, ch14_d02's
  two "collisions" are the hat over θ (checked by eye).
- 184 of 208 plots rebuilt in the series style by scripts now in scripts/ (README there); each caption names its
  script. 24 were not rebuilt: see PLOTS_NEEDING_SOURCE.txt.
- Numbers corrected where a rebuild showed an error: Appendix D GMSK row (first measurement 3.51 dB; matched
  3.60 = 3.14 + 0.29 + 0.17 dB) and the overturned-claims bar; "3–8 points"; "q0.4 leaves 9–12 dB"; units check
  "within 0.06 dB"; WE 15.3 offset 8.68 (was 9.55); non-coherent FSK Monte Carlo and white-noise values; Lab 8
  "exactly zero"; Lab 4 TLE date; Lab 3 listing (median 387, control 380/343). The public-overlap figure in
  Appendix D is now a table. Lab 5's noise-floor figure is split in two.
- Held as originals (rebuild did not reproduce the quoted value): ch16_ber_curves (WE 16.5's 2.18 dB is a formula
  value), ch08_tms_spectrum, ch17_noise_floor, ch14_gmsk_demods.
- Figure E.14 is redrawn from values digitised from the checker's reports (the JSON was not kept); its caption says so.

Text
- Labs 6, 10, 11, 12 point to the verbatim lab scripts in scripts/labs-recordings/ and say how to run them.
- Rights attributions added to captions (SatNOGS observations, RML24, gr-satellites corpus); five pointers to the
  other books in the series; "Records:" for internal project records in Appendix D.
- Small fixes for lines running into the margin (Chapters 4, 6, 12, 17, Appendices B, C).
- Back cover blurb no longer claims every figure has a published script.

Still open (author decisions): see the delivery note.

### After the independent review (V2, 28 Nov 2026)
- Chapter 17's Vorbis q0.4 figure now matches Appendix D (9–12 dB); Figure 14.16's caption and text say top/bottom.
- Credits page, colophon and AI acknowledgement no longer claim that every plot has a published script; the
  colophon describes the fonts as actually used (caption text in Crimson Text, maths symbols in Computer Modern).
- Captions and text that name a script not in scripts/ now say "not yet published" (list in PLOTS_NEEDING_SOURCE.txt).
  Figure E.14's caption says it is redrawn from digitised values. Leftover path fragments removed (Figures 2.10, A.17).
- Chapter 8 notes that its 230.5 s of signal-free rows is a different cut from Chapter 5's 229.9 s.
- Tables: command names in Appendix C and the CRC names in Chapter 16 no longer print over the next column; Table C.1
  no longer leaves one row at a page foot.
- Contents lists APPENDICES once; blank pages carry no running head or folio; four "What you should see" headings
  are kept with their figures; a machine path removed from Lab 13's code.
- 733 pages; cover wrap regenerated (spine for 733 pages, white paper).

### Author's decisions of 28 Nov (evening)
- The student whose dataset Appendices D and E discuss is not named anywhere in the printed book (the checker is
  called tools/dataset_check.py in the text). Her written permission is still to be obtained.
- ISBN placeholders on the credits page: print (this copy) and electronic, 978-X-XXXXXXX-X-X.
- Figure 16.3 is now the book's own CRC example (message 11001010111110, remainder 101), drawn by
  tools/diagram_geometry/ch16_d02_crc.py, which also checks it; it no longer uses the Wikipedia example and is
  CC BY 4.0 like the rest of the book. Appendix G keeps the Wikipedia article as further reading.
- Figure D.15 checked against the benchmark data: 114 observations (42 + 48 + 7 + 17), 650 against 942 frames,
  235/228 (9600 Bd, q1.0) and 18/235 (q0.4), 8 frames in 39 empty observations, all as in the text. The caption
  now says the axes are log(1 + n) and the points are jittered. It stays CC BY-SA (built from SatNOGS data); the
  Licence page points to the observation list in the satlink-rx repository, which will be public.
- Consistency: the TLE is "the TLE fetched on 5 October (epoch 4 October)" throughout; the Chapter 2 gallery now has
  time running down like every other waterfall; one edition wording ("Edition 2, revision 4") on title page,
  credits and cover; "In this series" wording; small wording fixes in Chapters 9 and 15, Labs 5 and 14; scripts use
  the repository's data layout (data/recordings/waterfalls).
- Labs stay in the book (assumption, pending the author's answer).
- The screen edition (Signals_from_Orbit_ed2_rev4_series.pdf, 735 pages) now opens with the front cover and a blank
  verso, as in the series; the print interior (bleed PDF, 733 pages) has no cover, since the printer takes the
  cover wrap separately.

### Style pass (29 Nov 2026): series writing rules
About 60 sentences rewritten in context against the series writing rules (tools/style_scan.py counts the patterns).
- The 30 "Key idea" boxes are now titled "In short", and their slogan lines are rewritten as plain statements.
- Reused slogans removed: "…is a rumour" (Appendix A, Chapter 17), "an inference, not a measurement" (Chapter 8,
  Appendix D), "a candidate, not a frame" (Chapter 16), "not a law" (Chapters 6, 12), "a hint, not a measurement",
  "a floor, not a truth", "research code, not a product", "Gain is not free power", "a line … is not a line".
- "That is why… / This is why…" paragraph closers: 18 to 0. Announced counts not followed by a list: 6 to 0.
  Label-colon reveals: 2 to 0. "X is not A; it is B": 2 to 0. "silently", "vital", "essential": 11 to 0
  ("robust" kept where it is the statistical term).
- Em dashes were already within the rule (0.78 per 1,000 words, no sentence with two pairs) and are unchanged.
  The remaining 86 "…, not B" contrasts each prevent a likely misreading (e.g. "baud counts symbols, not bits").
- 732 pages in print (734 on screen with the cover); cover wrap regenerated for 732 pages.

### ISBNs (29 Nov 2026)
- Credits page: ISBN 978-1-0697553-6-0 (print) and 978-1-0697553-7-7 (electronic), with "— this copy" on the print
  ISBN in the print PDF and on the electronic ISBN in the screen PDF.
- Back cover: EAN-13 barcode of the print ISBN in the barcode box (cover/make_barcodes.py, from the series kit).
