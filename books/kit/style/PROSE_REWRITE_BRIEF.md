# Prose rewrite brief: removing AI-sounding text (both books, EN then FR)

The author asked, 29 Nov 2026, for a rewrite pass on Book 1 (*Concurrent Spacecraft Design*, `design/docs/oer/`) and Book 2 (*Spacecraft Mission Operations*, `design/docs/ops_book/`). The aim is natural, plain technical prose by an experienced engineer and teacher. Content, facts, numbers, structure and length stay as they are; only the sentence-level habits change.

## The rules (author's standing rules, from the series style guide)

1. **No reversal frames.** Avoid "X is not A — it is B", "not A but B" and "A, not B" used for emphasis. State what the thing is. Keep a contrast only where readers would really otherwise make that mistake (a known misconception, or a pair of terms that get confused), and then say it once, plainly ("The CDS requires X; the launch provider may add Y").
   - Before: "Operability is not a property of the operations team; it is a property of the spacecraft and is fixed largely at design time."
   - After: "Operability is a property of the spacecraft, and most of it is fixed at design time."
2. **No label-colon reveals** ("The lesson: …", "Key insight: …", "The point: …"), and no "Think about it." asides. Book 1's five **Key insight:** and five **Think about it.** blocks become ordinary sentences in the paragraph, or are removed if they only repeat it. "**Key equation**" headings for equation boxes are fine; keep them.
3. **No announced counts** ("Three rules keep a team current:", "Four principles shape it."). Keep one only where a numbered or bulleted list follows at once and the count helps the reader. Otherwise just give the items.
4. **No summary closers** at the ends of paragraphs ("That is why…", "This is why…", "That is what makes…"). Join the consequence to the reasoning ("…, so the wheels saturate after about one orbit without desaturation") or let it stand as a plain statement.
5. **No aphorisms or slogan sentences.** Examples: "The poll is not a ceremony; it is a checkpoint", "a rule, not a courtesy", "this is not a courtesy; it is configuration control". Never repeat a line in two places (that poll sentence is in Book 2 Ch 5 and Ch 16).
6. **Em dashes sparingly.** Target at most about **1 per 1,000 words of prose** in each chapter, and never two dash pairs in one sentence. Replace them with commas, parentheses, a colon, or two sentences. Captions keep their "**Table N.M** — caption" form; that dash is the house caption style and is not counted.
7. **No stock words:** crucial, vital, pivotal, robust (keep it only in its technical sense: robust control, robust estimator), seamless, leverage (keep "partnership leverage ratio", which is a defined term), landscape, realm, foster, underscore, holistic, nuanced, myriad, paramount, genuinely, truly, quietly, silently (unless literal).
8. **No cadence devices.** No strings of short punchy fragments and no triplets used for rhythm. Lists of real items are fine.
9. **Concrete over evaluative.** Prefer the number, the source and the mechanism to an adjective.

## Constraints

- **Do not touch:**
  - headings (text, level or order: the French build maps headings by position);
  - table and figure numbers, captions' numbers, tables' contents (except dash or stock-word fixes inside table text);
  - equations, card directives (`{{card …}}`), image lines, HTML comments, reference entries, source lines, card IDs, identifiers and numbers.
- **Problems and exercises:** questions stay questions. Fix their prose habits only.
- **Meaning and length:** keep every fact and claim. Do not add content. Length should stay within ±3 % per chapter.
- **Cross-references:** keep every cross-reference (§, Table, Figure, Chapter) intact.
- **Voice:** British/Canadian spelling; present tense; the book's existing voice minus the tics. Do not make it bland or chatty. Keep sentences that are good as they are; a contrast that teaches a real distinction may stay.
- **Measure** with `python3 books/kit/style/ai_tells_scan.py <your files>` (with `AITELL=--list` to list hits), before and after. Report the before and after counts per chapter.

## Change log (required, for the French pass)

For every English file you change, write `<book>/review/prose_2026-11/<chapter-file>.log.md`, where `<book>` is `design/docs/oer` or `design/docs/ops_book`. List each change in order as:

```
### <section number or heading>
- BEFORE: <the original sentence(s)>
- AFTER: <the rewritten sentence(s)>
```

A French agent will use this log to make the matching change in the French chapter, so give full sentences, not fragments.

## French pass (phase 2)

French agents take each log and edit the matching sentences in `fr/chapters/<same file>`. They rewrite the French to match the new English meaning in natural European French, without translating the log mechanically. They also remove French tics that have no log entry:
- « il ne s'agit pas de … mais de … »;
- « non pas … mais … »;
- « X, et non Y » used for emphasis;
- « La leçon : »;
- « C'est pourquoi » as a closer;
- tirets cadratins (—) used as parentheses, with the same target as the English;
- « crucial », « essentiel » used as filler.

Afterwards:
- Book 2: run `scripts/fr_typo.py`, then `--check`.
- Both books: confirm heading parity by building (`build_oer.py --lang fr`, `build_ops.py --lang fr`) or with `sim/tools/i18n/mdparity.py`.
