# Prose rewrite log: cards/*.yaml (EN fields, agent P2c, 29 Nov 2026)

Scope: the English text of every card in `cards/` (brief side: objective, entry state, trigger, background, abort and off-nominal; do side: steps; close: end state and quick-card rows; and `notes`). French fields are untouched; phase 2 makes the matching French changes. Changes are listed by card and field.

### CTG-028 · background (not printed in the quick format the book uses)
- BEFORE: On EOSAT-1 the propulsion system exists FOR collision avoidance: the recovery objective is not "fix the thruster", it is "know exactly how much CAM capability remains and keep it safe".
- AFTER: On EOSAT-1 the propulsion system exists FOR collision avoidance, so the recovery objective is to know exactly how much CAM capability remains and keep it safe, rather than to fix the thruster.

### CTG-012 · end_state[0]
- BEFORE: `eps.oc_trip_flags` = 0; line on, current nominal; unit nominal; bus > 28.4 V — or line left off and isolated
- AFTER: `eps.oc_trip_flags` = 0; line on, current nominal; unit nominal; bus > 28.4 V; or line left off and isolated

### EOL-003 · entry_state
- BEFORE: EOL-002 end state — spacecraft silent, loss of signal confirmed at two passes.
- AFTER: EOL-002 end state: spacecraft silent, loss of signal confirmed at two passes.

## Reviewed and left as they are

- **Card arrow dashes (about 75 in printed fields).** In abort lines, triggers and a few step titles the dash is card notation for "go to" or a label ("Bus < 27.7 V — CTG-005", "Shed 1 — payload", "12 h — polar-station campaign"). It is not a parenthetical dash in prose, and the French cards use the same notation, so I did not change it. If the author wants it gone, a single notation change (for example "→ CTG-005" and "Shed 1: payload") should be made across EN and FR together.
- **Operator contrasts kept** because they guard against a real mistake at the console: COM-005 step 5 caution "Verify the promoted mode, not the hold."; COM-006 abort "suspect attitude or station tracking, not geometry"; COM-010 abort "control fault, not good performance"; CTG-030 quick diagnose "Read the failure notice text, not the code.".
- **`notes` (about 110 dashes, 20 reversal and 4 stock-word hits).** `notes` are not printed. Most are verbatim "C1 cut" extracts of the simulator procedure text, kept for traceability to `sim/configs/eosat1/procedures/`, and the rest are card-agent annotations. Rewriting them would make the extracts disagree with their source, so I left them.

## Fit check

Card test (`build_ops.py --only 99 --extra review/prose_2026-11/P2c_scratch/50_card_test.md --out review/prose_2026-11/P2c_scratch/P2c_card_test.pdf --report review/prose_2026-11/P2c_scratch/P2c_card_report.txt`):

- EOL-003: starts p. 8 (verso), steps p. 9; no overflow.
- CTG-012: quick card, content 2.67 in of 3.62 in.
- CTG-028: quick card, content 2.67 in of 3.81 in.

The build always rewrites `ops_book/book.md`; I restored it from a copy taken before the run (same content and time stamp).
