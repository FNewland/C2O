# P2c: prose rewrite of Book 2 English Ch 14–19 and App B–D, plus card text (29 Nov 2026)

Agent P2c, working to `design/docs/style/PROSE_REWRITE_BRIEF.md`. Files: `chapters/14`–`19`, `21`, `22`, `23` (20 and 99 are stubs) and the EN text of `cards/*.yaml`. I read each chapter in full and wrote every change by hand in context. Headings, table and figure numbers, captions, equations, card directives, image lines, HTML comments, sources, references, identifiers and numbers are unchanged, and so are all cross-references. Nothing is committed.

## Results

"Prose em dashes" excludes headings, "**Table/Figure N.M** —" captions, table rows, source lines, reference entries and HTML comments. The scanner's own rate includes headings and captions, so it stays above zero where those remain.

| File | Scanner hits A–K, before → after | Scanner em-dash rate /1000 | Prose em dashes | Prose em-dash rate /1000 | Words |
|---|---|---|---|---|---|
| 14_leop.md | 6 → 0 (B 1→0, C 3→0, E 1→0, G 1→0) | 3.52 → 0.83 | 13 → 0 | 2.73 → 0.0 | 6032 → 6017 (-0.25 %) |
| 15_commissioning.md | 6 → 0 (B 1→0, C 5→0) | 8.14 → 0.99 | 29 → 0 | 7.35 → 0.0 | 5084 → 5050 (-0.67 %) |
| 16_routine_operations.md | 14 → 2 (A 2→0, B 2→1, C 8→0, E 1→1, G 1→0) | 5.16 → 1.23 | 29 → 0 | 4.06 → 0.0 | 8929 → 8856 (-0.82 %) |
| 17_handling_anomalies.md | 16 → 1 (B 3→0, C 11→0, E 1→1, J 1→0) | 1.48 → 1.48 | 0 → 0 | 0.0 → 0.0 | 11088 → 11083 (-0.05 %) |
| 18_contingency_cards.md | 3 → 0 (B 1→0, C 2→0) | 0.99 → 0.99 | 0 → 0 | 0.0 → 0.0 | 4102 → 4111 (+0.22 %) |
| 19_emergencies_eol.md | 5 → 0 (C 3→0, E 2→0) | 1.71 → 1.71 | 1 → 1 | 0.22 → 0.22 | 7039 → 7045 (+0.09 %) |
| 21_appendix_b_tm_fdir.md | 1 → 0 (C 1→0) | 10.42 → 10.53 | 0 → 0 | 0.0 → 0.0 | 401 → 399 (-0.50 %) |
| 22_appendix_c_simulator.md | 7 → 0 (C 5→0, E 1→0, J 1→0) | 4.11 → 2.62 | 4 → 0 | 1.59 → 0.0 | 3683 → 3681 (-0.05 %) |
| 23_appendix_d_glossary.md | 1 → 1 (E 1→1) | 15.46 → 15.46 | 0 → 0 | 0.0 → 0.0 | 4926 → 4926 (+0.00 %) |

The hits that remain were reviewed and kept:
- Ch 16, B: a false positive ("not every report is enabled …, but the arithmetic is worth doing").
- Ch 16 "Two features of the table shape every routine day. First, … Second, …" and Ch 17 "Four features of the ladder matter to the operator." Each count is followed at once by its list.
- Ch 23 "Three conventions apply … First, … Second, … Third, …" is the same case.
- Ch 19, 1 prose dash: it is inside the ISO standard's title in the Recommended background box.

## What changed, by kind (details in `<chapter>.log.md`)

- **Em dashes as parentheses** (75 in Ch 14, 15, 16 and App C) became parentheses, commas, colons or two sentences. In Ch 16 §16.1.1 the five "**Term** — …" list items now use the "**Term.** …" form that Ch 14 already uses.
- **Reversal frames** ("X, not Y", "not X but Y", "is not A; it is B"). I stated the positive. Where the contrast guards against a real misconception (prograde burns arrive later, card thresholds as equipment alarms, transition versus mode, ground versus prediction baselines), I kept it once, plainly, with "rather than".
- **Slogans and aphorisms** removed or made plain:
  - "a rule, not a courtesy" (Ch 14);
  - "Three wheels is degraded, not broken." (Ch 15);
  - "The poll is not a ceremony; it is a checkpoint" (Ch 16 §16.4.1; P2a has the Ch 5 copy);
  - "imagery is not slower …, it is impossible";
  - "Schedule on time, not on a whim";
  - "A card that encodes this order is worth more than an operator who remembers it.";
  - "Check the label, not the memory.";
  - the "cheap / attentive / ordinary Tuesday" pair in §16.5 was merged into one sentence.
- **Lines repeated across chapters** were reworded:
  - The attitude-card rule now has different wording in Ch 14 §14.3.6 and Ch 15 §15.3.5.
  - "The steps are on the cards; the reasons are here" (Ch 16) no longer echoes Ch 14's opening.
  - "The handback is as deliberate as the takeover" is kept in Ch 17 §17.4 and reworded in Ch 19 §19.1.1.
  - The "dump can never spoil/pre-empt an acquisition" clause now appears only in §16.3.9.
- **Summary closers** ("That is why …", "That is the arithmetic behind …", "That reserve is why …", "which is why ISO 24113 …") are now joined to the reasoning.
- **Label-colon reveals and announced counts:**
  - "The lesson for the console is …", "The lesson is a planning one:", "The honest statement is …" and "the spread is the teaching point";
  - Ch 18's three "The emergency boundary for the group:" lines;
  - "Three things make …", "Two things the card deliberately does not do.", "Three features … worth noting", "Six principles go with the method.", "Two principles decide the order.", "Two rules matter in particular." and "Two habits make the record useful."
- **Stock words:** "silently" in Ch 17 §17.3.2 and App C step 6.
- **Table text** (lead's addition): I fixed the slogan-style "X, not Y" in the summary tables of Ch 14 ("verified, not commanded"), Ch 17 ("first event, not the first alarm") and Ch 18 ("not as the designer names the fault"), and logged each fix. I kept the glossary definition "derived parameter … not measured on board", because it is a defining contrast.
- **Vendor disclaimer** (lead's addition): it does not occur in Ch 14–23, so nothing changed.
- **Length:** every chapter is within ±1 % (the limit is ±3 %).

## Cards

The scan of EN card text (all bilingual fields except title, revision, source and review) found:

| | before | after |
|---|---|---|
| EN words | 40 905 | 40 905 |
| Em dashes | 244 | 242 |
| A/C reversal hits | 3 / 23 | 2 / 22 |

I changed three fields: the CTG-028 background (a reversal frame), the CTG-012 end state and the EOL-003 entry state (parenthetical dashes). Details and the fit check are in `cards.log.md`.

The card test (`P2c_scratch/P2c_card_test.pdf`, `P2c_scratch/P2c_card_report.txt`) shows:
- EOL-003 fits its spread;
- CTG-012 uses 2.67 in of its 3.62 in quick-card slot;
- CTG-028 uses 2.67 in of 3.81 in.

I left these for the author to decide:
1. **Arrow and label dashes.** About 75 printed dashes are card notation for "go to" or a label ("Bus < 27.7 V — CTG-005", "Shed 1 — payload"). Changing them is a notation decision for EN and FR together.
2. **Four operator contrasts** (COM-005, COM-006, COM-010, CTG-030) guard against real console mistakes.
3. **`notes`.** These are unprinted. Most are verbatim extracts of the simulator procedures, kept for traceability.

## For phase 2 (French)

- Ch 23 (glossary) is unchanged, so it has no log.
- The French for Ch 16 §16.1.1 needs the same list-label change ("**Terme.** …").
- Three logs were extended with a final "Summary" table entry: Ch 14, Ch 17 and Ch 18.
- `book.md` was overwritten by the card test and restored from a copy, with its content and time stamp unchanged.
