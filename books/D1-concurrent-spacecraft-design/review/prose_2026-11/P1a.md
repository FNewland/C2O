# Prose rewrite P1a: Book 1 English, front matter and Chapters 1–8

Agent P1a, 29 Nov 2026, following `design/docs/style/PROSE_REWRITE_BRIEF.md`. Files edited: `design/docs/oer/chapters/00_front_matter.md` to `08_architecture_interfaces_budgets.md`. Each changed file has a log here (`<file>.log.md`) that quotes every changed sentence in full, before and after, in document order, for the French pass. No builds were run and nothing was committed.

## Scanner counts, before and after

Output of `python3 design/docs/style/ai_tells_scan.py <file>`. Only categories with a hit in either column are shown; all other categories were 0 before and after.

| File | Edits | Words (wc) | A | B | C | D | E | J | Scanner dash rate /1000 |
|------|------:|-----------|---|---|---|---|---|---|------------------------|
| 00_front_matter | 7 | 1389 → 1378 (−0.8 %) | – | – | – | – | – | – | 14.40 → 5.81 |
| 01_concurrent_design | 23 | 6114 → 6124 (+0.2 %) | 2 → 0 | – | – | – | – | – | 9.98 → 3.62 |
| 02_canadian_ecosystem | 13 | 4984 → 4971 (−0.3 %) | – | – | 2 → 0 | 1 → 0 | – | 4 → 4 * | 6.73 → 2.11 |
| 03_international_standards | 14 | 6151 → 6151 (0.0 %) | 1 → 0 | – | – | 1 → 0 | – | – | 7.18 → 1.56 |
| 04_mission_needs_conops | 30 | 6996 → 6978 (−0.3 %) | 1 → 0 | – | 3 → 0 | – | – | 3 → 1 * | 11.48 → 3.84 |
| 05_requirements | 22 | 3815 → 3809 (−0.2 %) | – | – | 2 → 0 | – | – | – | 12.00 → 5.21 |
| 06_functional_decomposition | 12 | 3032 → 3025 (−0.2 %) | – | 1 → 0 | – | – | – | – | 7.44 → 2.99 |
| 07_orbit_and_environment | 19 | 7819 → 7813 (−0.1 %) | – | 1 → 0 | – | – | 1 → 0 | – | 7.66 → 4.64 |
| 08_architecture_interfaces_budgets | 12 | 5684 → 5670 (−0.2 %) | – | – | 1 → 0 | – | – | 1 → 1 * | 7.19 → 4.51 |

\* The J hits that remain are deliberate:
- Ch 2: "partnership leverage ratio" appears three times (it is a defined term), and the heading "2.8.1 The export control landscape" has to stay because headings are frozen.
- Ch 4: "**robust**" in §4.5.6 is used in its decision-analysis sense (NASA SEH §6.8 "robustness of the recommendation"). The non-technical "robust" in §4.9 was removed.
- Ch 8: "crucial" is inside a direct quotation from the NASA SEH.

## Em-dash rate per 1000 prose words

The scanner's rate counts every em dash on a non-table line. The second column below counts only dashes in running prose. It leaves out the following:
- house-style caption dashes ("**Table N.M** —", "**Figure N.M** —") and the bold Part names in the front matter ("**Part I — …**", which match the Part headings);
- headings, which are frozen;
- the YAML title and version lines;
- document titles in reference entries and source lines;
- SVG figure text;
- the bold box labels "**Worked example — …**", "**Step N — …**" and "**Key equation(s) — …**".

| File | Dashes, scanner basis | Running-prose dashes | Running-prose rate /1000 |
|------|----------------------|----------------------|--------------------------|
| 00_front_matter | 20 → 8 | 13 → 1 | 9.36 → 0.73 |
| 01_concurrent_design | 33 → 12 | 21 → 0 | 6.35 → 0.00 |
| 02_canadian_ecosystem | 16 → 5 | 11 → 0 | 4.63 → 0.00 |
| 03_international_standards | 23 → 5 | 18 → 0 | 5.62 → 0.00 |
| 04_mission_needs_conops | 51 → 17 | 34 → 0 | 7.65 → 0.00 |
| 05_requirements | 30 → 13 | 17 → 0 | 6.80 → 0.00 |
| 06_functional_decomposition | 15 → 6 | 9 → 0 | 4.47 → 0.00 |
| 07_orbit_and_environment | 43 → 26 | 17 → 0 | 3.03 → 0.00 |
| 08_architecture_interfaces_budgets | 24 → 15 | 9 → 0 | 2.70 → 0.00 |

The one running-prose dash left in the front matter is in the document title "NPR 7123.1D — Systems Engineering Processes and Requirements".

## What was changed

- **Key insight / Think about it.** Five blocks in these files became ordinary sentences:
  - Ch 1 §1.1.4 "Think about it";
  - Ch 1 §1.2.1 "The key insight is…";
  - Ch 1 §1.2.4 "**Key insight:**", merged with the "not a schedule" point already made in §1.2.1;
  - Ch 4 §4.1.4 "Think about it" (also "silently" removed);
  - Ch 6 §6.3.2 "Think about it".
- **Label-colon reveals.** These were removed and written into the paragraph:
  - "The core idea:" (Ch 1);
  - "The lesson:" (Ch 2 Kepler box; Ch 3 Mars Climate Orbiter box);
  - "**Key principle:**" and "**Rationale:**" (Ch 5);
  - "**Key lesson:**" (Ch 4 §4.9);
  - "**Key architectural insight:**" (Ch 8 §8.5).
- **Reversal frames.** These were rewritten to say what the thing is:
  - "is not a project schedule — it is a logical model" (Ch 1);
  - "is not technical — it is solving the wrong problem" (Ch 4);
  - "is not optional —" (Ch 2);
  - "not bureaucratic overhead — they are mission-critical" (Ch 3);
  - "not by optimisation but by access" (Ch 7);
  - "not explicitly stated … but necessary" (Ch 6);
  - several "A, not B" tails, including the "not endorsements" disclaimers.

  A contrast stays only where it teaches a real distinction (WHAT/HOW in Chapters 4–5, KDP versus technical review in Ch 1, operational versus development phases in Ch 4), and each is stated once.
- **Announced counts and closers.**
  - Ch 7's "Three lessons follow. First … Second … Third …" became three plain statements.
  - These closers were joined to the reasoning: "This eliminates…", "This prevents…" (Ch 1), "which is why…" (Ch 2, Ch 6, Ch 7), "This is one of the luxuries…" (Ch 8) and "One licensed commercial system thus served…" (Ch 2).
- **Aphorisms and cadence.**
  - "finding every interface before it finds you" (Ch 8) now says what the N² matrix catches.
  - "every gram, every milliwatt, and every cubic centimetre matters" (Ch 1) became the concrete 1U limits: 1.33 kg, about 2 W orbit average and just over a litre.
  - The fragment triplet in the Ch 5 "Key difference from 3U" box was folded into one sentence.
- **Em dashes.** Parenthetical dash pairs became commas, parentheses or colons. The "**Term** — explanation" list items became "**Term**: explanation" or "**Term**, by …". A few dash and stock-word fixes were also made inside table text:
  - summary rows in Ch 2, 4, 5, 6, 7 and 8;
  - the 4.3.1 and 4.3.2 tables and the §4.9 criteria row in Ch 4;
  - the Ch 3 legal-principles table;
  - the Ch 8 mass-margin rows.

Headings, equations, numbers, identifiers, table and figure numbers, cross-references, card directives, image lines, SVG and references are untouched. A heading-by-heading comparison with the pre-edit copies is identical for all nine files.

## Points for the integrator

1. **Box labels.** "**Worked example — …**", "**Step N — …**", "**Key equation(s) — …**", "**Real example — …**" and "**Example — …**" are a pattern throughout Book 1. I kept the first three as house-style labels, since the brief keeps "Key equation" headings, and left them out of my running-prose count. I changed the one-off inline labels to parentheses or colons:
   - Ch 4 "**Example — GOOD/BAD:**" became "**Good example:**" and "**Bad example:**";
   - Ch 6 "**Real example (Planet SuperDove):**", "**Real example (Astrocast, IoT):**" and "**Example ("Downlink…"):**";
   - Ch 7 "**Corollary:**", "**Check:**" and "**Example (…):**";
   - Ch 8 "**N² matrix, drastically reduced:**".

   If the series decision is to remove the dash from Worked-example and Step labels as well, it should be applied to all chapters at once so that they stay consistent.
2. **Source lines.** The `[Source: …]` lines still contain a few em dashes: Ch 4 §4.5.1 has a dash pair, and there is one each in Ch 4 §4.5.3, Ch 6 and Ch 8. Ch 7 §7.3 also has one, as does the front matter's "NPR 7123.1D —" title. The brief puts source lines off limits, but the scanner counts them.
3. **Content inconsistency (pre-existing, not changed).** Ch 3 Problem 6(b) quotes the "ballistic-coefficient statement in the same section ("~1–3 years")". §3.6.4 now says "roughly 9 months — between about 3 months and 2 years" (after this pass, "roughly 9 months (between about 3 months and 2 years …)"). The problem's quotation needs updating by whoever owns content.
4. **SVG figure text.** Ch 4 Figure 4.2 has seven em dashes in its `<text>` labels. These count in the scanner rate for Ch 4 but are figure content, so I left them.
