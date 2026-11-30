# Card schema `ops-card/1`

One YAML file per card, `cards/<ID>.yaml`, rendered by `build_ops.py` (directive `{{card ID}}`) into the layout of `prototype/card_proto.html`. The fields implement plan §8.3; the block order below is the print order (brief → do → close).

The cards are first produced by `scripts/convert_procedures.py` from the simulator procedures (`generated: true`). A card agent then edits the card into book form and sets `generated: false`, which stops the converter from overwriting it.

## Conventions

- **Bilingual text** is a mapping `{en: …, fr: …}`. `fr: null` means "not yet translated"; the French build then prints the English and lists the card in its warnings. Identifiers (card IDs, parameter names, command mnemonics, mode names) stay English in both languages.
- **Inline markup** in any text field: `` `eps.bus_voltage` `` (identifier: Montserrat), `**bold**`, `*italic*`, and a card ID such as `CTG-005` becomes a boxed go-to chip automatically.
- **Positions** are the seven console keys of `sim/configs/eosat1/mcs/positions.yaml`: `flight_director`, `eps_tcs`, `aocs`, `ttc`, `payload_ops`, `fdir_systems`, `propulsion`. The build prints call-signs (EN/FR) from its `POSITIONS` table, which matches Chapter 4 Table 4.2a (ruling 17).
- **PUS notation** is `TC[s,st]` / `TM[s,st]`. No hex parameter IDs, function IDs or SIDs anywhere in a card (BRIEF.md). Housekeeping reports are named "EPS HK", "TT&C HK" and so on.
- The **numbers** come from the baseline in `NUMBER_LOG.md`. A card that shows teaching values not taken from the configuration sets `illustrative_limits: true`, and the build prints "Illustrative limits" in its footer.

## Fields

| Field | Type | Required | Print location | Notes |
|---|---|---|---|---|
| `schema` | `ops-card/1` | yes | — | |
| `id` | string | yes | band, footer, running head | `LEOP-001` … `COM-013`, `NOM-001` … `NOM-014`, `CTG-001` … `CTG-030`, `EMG-001` … `EMG-006`, `EOL-001` … (the simulator's three-digit IDs, ruling 2) |
| `family` | `LEOP` \| `COM` \| `NOM` \| `CTG` \| `EMG` \| `EOL` | yes | band style, icon, tag | colour, icon and band style per plan §8.4 |
| `severity` | `yellow` \| `orange` \| `red` \| null | CTG/EMG | tag ("Contingency · Orange") | written in words, never colour alone |
| `format` | `spread` \| `page` \| `quick` | yes | layout | the default when the directive does not say; the converter fills it with its recommendation |
| `status` | `active` \| `retired` | yes | tag | retired cards print as a quick pointer card: the objective (why it was retired) and "Use <next_card.id>". App A lists them greyed, format "pointer", with "— use <ID>" after the title. Retired so far: CTG-018 → CTG-021, CTG-022 → CTG-017, CTG-026 → CTG-007 (ruling 11) |
| `spacecraft`, `series_volume` | string, int | yes | band, footer | `EOSAT-1`, `2` (series-wide reuse, plan §8.1 rule 7) |
| `title` | text | yes | band (11 pt), continuation band, running head | |
| `phase` | text | yes | meta row "Phase" (spread/page), "When" for LEOP | |
| `lead` | position | yes | meta row "Lead"; sign-off | |
| `support` | list of positions | no | meta row "Support" | |
| `go_authority` | position \| `fd_direct` | yes | meta row "GO" or "Control: FD direct" (EMG) | |
| `duration` | text \| null | no | meta row "Duration" | |
| `revision` | `{id, date, note: text}` | yes | band (id and date); note → App A | |
| `objective` | text | yes | brief, italic, one sentence | |
| `trigger` | list of text \| null | CTG/EMG | boxed in the family colour, "Trigger — any one of" | |
| `entry_state` | text \| null | no | brief, under the objective | the state the previous card leaves |
| `preconditions` | list of text | yes | GO check-box list, two columns | a box you cannot tick is a NO-GO |
| `telemetry` | list of `{parameter, label: text, expected: text\|null, watch_for: text\|null, red_line: string\|null, derived: bool}` | yes | "Required telemetry" table | `parameter` is the TM name; `label` is printed with it. `red_line` is from `mcs/limits.yaml` unless written by hand. `derived: true` = the converter built the row from the Verify lines |
| `background` | text \| null | no | brief, ≤ 80 words | longer text belongs in the chapter |
| `abort` | list of `{kind: ABORT\|HOLD\|IF, text, goto: [ID]}` | yes for CTG/EMG | hatched abort box, "applies at every step" | |
| `off_nominal` | list of text | no | brief, under the abort box, small type | items with no card to go to |
| `steps` | list of rows (below) | yes | do side | |
| `end_state` | list of text | yes | close block, left | |
| `next_card` | `{id, title: text, note: text}` | yes | close block, right, big arrow | mandatory (plan §8.1 rule 5); contingency cards name their recovery card. `id: RETURN` means "go back to the card this one interrupted" and prints **RETURN → interrupted card** (FR **RETOUR → fiche interrompue**); `title` is then ignored and `note` prints under it (for example "after a NOM-009 health check"). App A prints RETURN / RETOUR. `id: null` with a `note` is allowed only for the last card of a set (EOL-003) |
| `signoff` | `{lead: position, third: pass\|anomaly}` | yes | four sign-off rules | Lead · Flight Director · Pass/station or Anomaly no. · times UTC |
| `quick` | `{trigger, make_safe, diagnose, recover, end_state: text, generated: bool}` | quick cards | the five-row quick-card table | the converter builds it from the step titles (`generated: true`) |
| `notes` | list of text | no | not printed | material removed from the card for the chapter author or card agent |
| `position_roles` | map | no | not printed | from `procedure_index.yaml` |
| `source` | `{en, fr, baseline, index_name}` | yes | footer (simulator file), App A | |
| `illustrative_limits` | bool | yes | footer note when true | |
| `generated` | bool | yes | — | `true` = converter output, may be overwritten |
| `review` | `{recommended_format, why, stats, flags, incoming_refs}` | converter | not printed | the card agent's to-do list |

### Step rows

Each item of `steps` is one of:

| Row | Fields | Prints as |
|---|---|---|
| step | `n` (string: `1`, `2a`, `R1`), `title: text`, `who: position`, `action: [text]`, `tc: [TC]`, `expected: [text]`, `if_not: text`, `go: text`, `caution: [text]`, `notes: [text]`, `label` | one table row: # · Who · Action / telecommand · Expected verification · check box |
| `{row: hold, text}` | | full-width tinted row with a black **HOLD** pill |
| `{row: branch, if: text, then: target, else: target, timeout}` | target = `{step: "3"}` \| `{card: CTG-005}` \| `{end: true}` | indented full-width **IF** row |
| `{row: section, text}` | | full-width sub-heading row (for example "Recovery path — re-powering shed loads") |
| `{row: note, text}` | | full-width plain row in small type |

A **TC** is `{pus: "TC[8,1]", name: AOCS_SET_MODE, args: "mode=4", text: text, criticality: caution|critical}`. The chip prints the PUS pair boxed, then the mnemonic with its arguments, then the function in words. A step's `go` criterion prints as the last line of the verification cell; `if_not` prints as the italic **IF NOT** line; `caution` prints in the action cell under a **CAUTION** label; `notes` are not printed.

## Formats (plan §8.2)

- **spread** (default): brief side on a verso, do side on the facing recto. The build forces the spread to open on a verso (it inserts a blank page if needed) and reports any card whose brief does not fit its page or whose steps run past the recto.
  - **Fit rules (author ruling 27; the text is never cut).** After a first layout the build applies, card by card and in any language: (1) a brief that runs past the verso loses its console-notes lines; (2) a brief that still runs past the verso is set in the tight style; (3) steps that run past the recto are set in the tight style. It then lays the book out again (at most three layouts). The card report tags each card the rules touched (`[console notes dropped]`, `[tight brief]`, `[tight steps]`). A card still reported as overflowing after that needs editing.
- **page**: the whole card on one page; the build reports it if it does not fit (then promote it to a spread).
- **quick**: half a page, 3.72 in high, two to a page with a dashed cut line, never split. It prints `quick` (trigger, make safe, diagnose or hand over, recover, end state) and the sign-off.

## Directive

In a chapter, a line on its own:

```
{{card LEOP-001}}            format from the card's `format`
{{card CTG-012 quick}}       force a format: spread | page | quick
```

Consecutive quick directives share pages, two to a page.
