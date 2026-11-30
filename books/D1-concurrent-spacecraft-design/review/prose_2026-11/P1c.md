# Prose rewrite P1c: Book 1 English, Chapters 13–19 and 21–24

Agent P1c, 29 Nov 2026, following `design/docs/style/PROSE_REWRITE_BRIEF.md`. Files edited: `design/docs/oer/chapters/13_equipment_and_bom.md` to `19_operations_rehearsal.md` and `21_position_reference.md` to `24_back_matter.md`. Each chapter was read in full and each change was made in context. Every changed file has a log here (`<file>.log.md`). The log quotes each changed sentence in full, before and after, in document order, with its H2 > H3 section, for the French pass. No builds were run and nothing was committed.

Headings, table and figure numbers, equations, image lines, card IDs, source lines, references and all numbers are unchanged. I checked this by script: heading lists are identical, the multiset of numbers is identical, and every §/Table/Figure/Chapter/RF-/CTG- cross-reference is still present. No line was added or removed. Table contents were left alone, except for one dash in Chapter 14 ("Vibration test, no damage").

## Scanner counts, before and after

`python3 design/docs/style/ai_tells_scan.py <file>`. Only categories with a hit are shown; all others (D, F, H, I, J, K) were 0 before and after.

| File | Log entries | Words (wc) | A | B | C | E | G | Scanner dash rate /1000 |
|------|------:|------------|---|---|---|---|---|------|
| 13_equipment_and_bom | 22 | 5038 → 5049 (+0.2 %) | – | – | 2 → 0 | – | – | 9.49 → 4.75 |
| 14_verification_validation | 12 | 4870 → 4870 (0.0 %) | – | – | 1 → 0 | – | 1 → 0 | 4.34 → 1.00 |
| 15_risk_interfaces_fmeca | 19 | 4266 → 4271 (+0.1 %) | – | – | 3 → 0 | – | – | 8.16 → 1.17 |
| 16_cost_and_reviews | 25 | 6277 → 6293 (+0.3 %) | – | 1 → 0 | 1 → 0 | – | – | 6.79 → 0.94 |
| 17_ground_segment | 23 | 5369 → 5379 (+0.2 %) | – | 1 → 0 | 3 → 0 | – | – | 10.19 → 2.05 |
| 18_operations_and_fdir | 45 | 5310 → 5319 (+0.2 %) | – | 1 → 0 | 3 → 0 | – | – | 15.35 → 2.92 |
| 19_operations_rehearsal | 42 | 12229 → 12237 (+0.1 %) | 1 → 0 | – | 5 → 0 | 1 → 0 | – | 10.11 → 2.62 |
| 21_position_reference | 153 | 8278 → 8306 (+0.3 %) | – | – | 12 → 0 | – | – | 19.99 → 0.27 |
| 22_derivations | 24 | 5091 → 5108 (+0.3 %) | – | – | 1 → 0 | – | – | 9.45 → 4.62 |
| 23_appendix_tool | 6 | 949 → 948 (−0.1 %) | – | – | – | – | – | 7.85 → 1.13 |
| 24_back_matter | 14 | 1479 → 1484 (+0.3 %) | – | – | – | – | – | 10.03 → 0.00 |

The scanner's dash rate also counts dashes in headings ("## 13.3.4 Worked example — …", "## V.1 — …"), in the house caption form ("**Figure N.M** —"), in "**Key equation —**" labels and in reference titles ("*Space engineering — …*"). The brief protects or excludes all of those, so the next table gives the prose rate.

## Em dashes per 1000 words of prose

Counted with a stricter filter (`/tmp/p1c/dash.py`). It leaves out headings, tables, image, source and equation lines, HTML comments, reference lists, the first dash of a "**Table/Figure N.M** —" caption and the dash of a "**Key equation(s) —**" label.

| File | Prose words | Dashes before → after | Rate before → after |
|------|------:|------:|------|
| 13 | 2509 → 2507 | 14 → 0 | 5.58 → 0.00 |
| 14 | 2882 → 2872 | 10 → 0 | 3.47 → 0.00 |
| 15 | 2357 → 2345 | 18 → 0 | 7.64 → 0.00 |
| 16 | 3775 → 3766 | 25 → 0 | 6.62 → 0.00 |
| 17 | 3325 → 3307 | 28 → 0 | 8.42 → 0.00 |
| 18 | 3368 → 3332 | 45 → 0 | 13.36 → 0.00 |
| 19 | 6745 → 6702 | 53 → 1 | 7.86 → 0.15 |
| 21 | 6394 → 6274 | 148 → 0 | 23.15 → 0.00 |
| 22 | 3813 → 3808 | 22 → 0 | 5.77 → 0.00 |
| 23 | 856 → 849 | 6 → 0 | 7.01 → 0.00 |
| 24 | 1482 → 1472 | 15 → 0 | 10.12 → 0.00 |

The one remaining dash in Ch 19 (§19.5.1) is inside a quotation of the Table 18.1 cell "—, magnetorquers only", where it stands for an empty value.

## What changed, by kind

- **Em dashes.** Replaced by commas, parentheses, colons, semicolons or two sentences. The bold list labels ("**Identify** — …", "**Margin of safety** — …") now take a colon or a full stop. This was most of Ch 21 (about 95 bullet labels) and the numbered lists in Ch 13 §13.4.4, Ch 15 §15.1.1, Ch 18 §18.1.1, §18.4.2 and §18.5.2.
- **Label-colon reveals.** The four italic "*Lesson: …*" lines (Ch 13 §13.2.3 and §13.4.5, Ch 15 §15.4.7, Ch 18 §18.5.4) are now plain sentences. The two **Think about it.** blocks in these files (Ch 13 §13.6, Ch 15 §15.5) are now ordinary paragraphs. I removed "The lesson is that…" (Ch 18 §18.1.2), "The independence is the point:" (Ch 16 §16.6) and "The branch that matters is…" (Ch 18 §18.3.3). These files had no **Key insight:** blocks.
- **Reversal frames and "X, not Y" tails.** Reworded to state the positive. I kept a contrast only where it marks a real distinction, said once and plainly: TRL as a maturity scale rather than a failure probability (§13.2.2), operability as a space-segment property (§19.1.1), a finding being about the design rather than the team (§19.2.4). The repeated disclaimer "representative examples, not endorsements" now reads "representative examples, and naming one does not endorse it" in Ch 13, 15, 16, 17, 18 and 24.
- **Summary closers and aphorisms.** I rewrote "which is why…", "That is why…", "A CER is only as good as…", "A procedure without expected results is a wish list", "A walk-through is only as good as the numbers on the table", "…has rehearsed the wrong thing", "Margin is not slack. Margin is uncertainty insurance", "the silent killer", "a starting allocation, not a law" and "Declining to use AI is fine; using it without saying so is not".
- **Repeated line.** Ch 18 §18.4.3 ("Recovery without a diagnosis is the most common way to enter safe mode twice") and Ch 19 §19.4.5 ("…the commonest way of entering it twice") said the same thing. Both are reworded and no longer repeat each other. Ch 21 AOCS had "Plan desaturation with the wheel" twice; the rule of thumb is reworded.
- **Announced counts without a list.** Removed in Ch 14 §14.5 ("Two features of this table…"), Ch 17 §17.2.1 ("Three instants matter…"), Ch 18 §18.5.2 ("Two rules of thumb…"), Ch 19 §19.2.2, §19.4.1, §19.5.1 and §19.7. I kept the counts that come straight before a numbered list ("The four steps are:", "Three questions size a CubeSat ground segment") and "the three properties of §18.2.2", which Problem 2 cites.

## Ch 24 (licence and AI acknowledgement)

The substance is unchanged. The changes are:
- dashes in the CC deed bullets became colons;
- the disclaimer was reworded;
- "The AI is a tool, not an author: it holds no authorship…" became "The AI is a tool. It holds no authorship…";
- the untraced-citation sentence was split in two;
- the Peters (2023) attribution dashes became parentheses;
- the closing line became "There is no expectation to use AI, but any use should be declared."

The author may want to look at these lines himself, since they are the AI-use statement.

## Points noticed, not changed (content, outside the brief)

- Ch 18 §18.6 says that of UniSat-1's four FDIR rules "the last two" (the 48-hour no-uplink timer and the EDAC scrub) are the R-03 mitigations. Ch 18 §18.3.4 says R-03 is mitigated by the watchdog and EDAC rows, and Ch 15 Table §15.5 lists the watchdog, latch-up limiting and EDAC. So §18.6 should probably say "the first and last". I left it as it was and logged the change with the original meaning.
