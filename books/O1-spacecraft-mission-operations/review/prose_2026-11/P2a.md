# Prose rewrite P2a: Book 2 English, Chapters 0–5 (29 Nov 2026)

Files: `chapters/00_front_matter.md` to `chapters/05_voice_loops.md`. Each chapter was read in full and rewritten in context, following `design/docs/style/PROSE_REWRITE_BRIEF.md`. No headings, table contents, captions, equations, card directives, comments, sources, references or identifiers were changed. Change logs: `<chapter>.log.md` in this folder (122 logged edits in total). No build was run, and nothing was committed.

## Scanner counts (`python3 design/docs/style/ai_tells_scan.py <file>`)

| Chapter | Prose words before → after | Length change | A | B | C | D | E | F | G | H | I | J | K | Total before → after |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 00 Front matter | 1328 → 1327 | −0.1 % | 0→0 | 0→0 | 1→0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 → 0 |
| 01 Design to operations | 3935 → 3943 | +0.2 % | 1→0 | 1→0 | 1→0 | 0 | 0 | 0 | 1→0 | 0 | 0 | 0 | 0 | 4 → 0 |
| 02 Flight example | 6582 → 6560 | −0.3 % | 0 | 1→0 | 4→0 | 0 | 0 | 0 | 0 | 1→1 | 0 | 0 | 0 | 6 → 1 |
| 03 Packets and services | 7313 → 7296 | −0.2 % | 0 | 2→0 | 6→2 | 0 | 2→2 | 0 | 1→0 | 0 | 0 | 0 | 0 | 11 → 4 |
| 04 Operations centre | 8150 → 8127 | −0.3 % | 0 | 3→0 | 4→0 | 0 | 2→1 | 1→0 | 0 | 1→1 | 0 | 0 | 0 | 11 → 2 |
| 05 Voice loops | 6546 → 6502 | −0.7 % | 1→0 | 1→0 | 8→0 | 0 | 0 | 0 | 0 | 0 | 0 | 1→0 | 0 | 11 → 0 |
| **Total** | 33 854 → 33 755 | −0.3 % | | | | | | | | | | | | **44 → 7** |

Remaining hits are deliberate:
- **Ch 2 H** (§2.6.1): "the Sun is always on the −Y side and the +Y face never sees it" is a literal geometric fact.
- **Ch 3 C ×2** (§3.2.2, §3.3): "corrected to UTC, not at the time it arrived" and "lost on the link, not on board". Both are real distinctions the reader needs (generation time against arrival time; link loss against on-board loss), each stated once.
- **Ch 3 E ×2** (§3.4.7 "Three properties of the schedule shape its use", §3.7.6 "Four questions decide where an activity belongs"): each is followed at once by a bulleted or numbered list, and Problem 8 cites "the four questions of §3.7.6".
- **Ch 4 E** (§4.2.1 "Two rules about the room itself apply everywhere"): followed at once by a two-item list.
- **Ch 4 H** (§4.3.2 "FDYN, never FD, because 'FD' always means Flight Director"): a naming rule, stated literally.

## Em dashes per 1,000 prose words

The scanner's figure counts every dash outside tables, including heading, caption and YAML dashes, which the brief exempts. The second column counts dashes in running prose only.

| Chapter | Scanner before → after | Running prose before → after (count) | Dashes left, by kind |
|---|---|---|---|
| 00 | 5.27 → 5.28 | 0 → 0 (0 → 0) | 2 in YAML title/version, 5 in the bold Part labels ("**Part I — Foundations**") |
| 01 | 2.03 → 2.03 | 0 → 0 (0 → 0) | 1 chapter heading, 7 captions |
| 02 | 2.73 → 2.74 | 0 → 0 (0 → 0) | 1 heading, 17 captions |
| 03 | 1.64 → 1.64 | 0 → 0 (0 → 0) | 1 heading, 9 captions, 2 inside quoted card steps in Problem 3 |
| 04 | 6.99 → 1.48 | 5.5 → 0 (45 → 0, plus 2 in the background box) | 1 heading, 11 captions |
| 05 | 7.49 → 4.46 | 3.1 → 0 (20 → 0) | 1 heading, 13 captions, 15 inside quoted voice calls |

The running prose of all six chapters now has no em dashes. Some dashes were left in place on purpose; see the notes below.

## Notes for the caller and the French pass

1. **Voice-call notation (Ch 5).** Quoted calls use "Addressee, Sender — message" ("Flight, Power — eclipse entry in four minutes …"). I treated this as transcription notation, because the same form fills Tables 5.3, 5.5 and 5.6, and left it unchanged. If the author wants these dashes gone too, use a colon throughout ("Flight, Power: eclipse entry …"), in the tables and the Summary row as well, so the convention stays consistent. That change would bring the scanner rate for Ch 5 to about 2.2, all of it headings and captions.
2. **Part labels (front matter).** "**Part I — Foundations (Chapters 1–3)**" and the others are part titles, so I left them unchanged. They should match however the part title pages are styled.
3. **The poll aphorism.** The Ch 5 sentence "The poll is therefore not a ceremony but a checkpoint with defined exits." is now "Every no-go in the poll therefore leads to a named card." The Ch 16 occurrence belongs to P2c.
4. **Kept contrasts.** A few contrasts that teach a real distinction remain, each said once and plainly. Examples: "A hold is not an abort" (§5.5.3), "the computer mode … is not a boot indicator" (§2.7.1), "COP-1 confirms that a frame reached the spacecraft's receiver; it does not say whether the command inside was accepted" (§3.3), "Recordings complement the log but do not replace it" (§5.9.3).
5. **Position run-ins (Ch 4 §4.3.3).** "**Flight Director — protects the decision process.**" and the six similar run-ins are now sentences ("**The Flight Director** protects the decision process."). The French chapter should change its run-ins in the same way.
6. **Stock word.** "robust" (Ch 5 §5.1, non-technical sense) became "dependable".
