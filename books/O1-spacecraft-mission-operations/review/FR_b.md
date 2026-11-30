# FR_b — French translation of Chapters 5–8 (*Exploitation des missions spatiales*)

Translator FRb, 29 Nov 2026. I followed `FR_BRIEF.md`. I edited only the four files below and this report. Scratch work was kept outside the repo (`/tmp`).

## 1. Files and word counts

| File | EN words (`wc -w`) | FR words (`wc -w`) |
|---|---|---|
| `fr/chapters/05_voice_loops.md` | 9 077 | 10 108 |
| `fr/chapters/06_mission_control_system.md` | 11 428 | 12 696 |
| `fr/chapters/07_procedures.md` | 7 960 | 8 824 |
| `fr/chapters/08_planning.md` | 6 375 | 7 149 |
| **Total** | **34 840** | **38 777** |

## 2. Checks run

**Structure parity.** A script compared each EN/FR pair (HTML comments excluded). Every count below matches in all four chapters:
- headings, with their levels (41 / 47 / 43 / 33);
- table captions, figure captions and image lines;
- table rows and list items;
- blockquote lines;
- inline-code spans, compared by content;
- HTML comments, compared by content (FIG notes left in English);
- card IDs, compared by content;
- § references, and Table/Figure numbers (as *tableau/figure*);
- link targets.

There are no `{{card}}` directives in these chapters. Image lines are unchanged. Display maths is unchanged, decimal points included.

**Partial build.** `python3 build_ops.py --lang fr --only 05,06,07,08 --out review/FR_b_test.pdf --report review/FR_b_card_report.txt`
- The build runs clean with no heading-count error.
- Output is 172 pages; no cards are rendered.
- The build reports "figures: 16 French, 6 English fallback". Every image line in my four chapters has a `_fr.png`, so the 6 fallbacks are not in these chapters.

**Rendered pages inspected:** p. 17 (Table 5.3), 27 (Table 5.5), 76 (Table 6.7), 109 (Table 7.3) and 149 (Table 8.4). Guillemets, narrow spaces, units and table layout render correctly.

**Typography.** I applied a script built on the house fixer `design/tools/i18n/typo.py` (same protected regions). Then a checker confirmed:
- no ASCII `"` as quotation marks, and no `...`;
- no missing U+202F before `; : ! ?` or inside « »;
- no number–unit pair without U+00A0;
- thousands grouped with U+202F (128 000, 20 000);
- decimal points only in identifiers, standard and version numbers, clause and revision numbers, and LaTeX.

In References, colons inside English titles were left as they are (rule 7).

**English scan.** The only English left is in the places below:
- HTML comments;
- reference titles;
- italic standard and product titles;
- call signs and voice phraseology (see §3.1);
- proper names.

## 3. Terminology and choices to confirm

### 3.1 Voice phraseology (please rule on this)

`STYLE_FR.md` §16 keeps spoken callouts in English. The brief also asks that no English sentences remain. I used a hybrid:
- **Kept in English:**
  - the call signs ("Flight", "Systems", "Power", "Thermal", "AOCS", "Orbit", "T-T-and-C", "Payload", "Prop", "Ground", "Mission", "All positions/All stations");
  - the standard words: copy, go / no-go, hold, standby / standby thirty, resume, mark, status?, loop discipline, AOS in…, LOS, anomaly, go for…, going for….
- **Translated:** the message content, with numbers spoken in French words.
- Example: « Flight, Power — anomaly, tension bus vingt-huit virgule trois volts, sous le jaune, en baisse. »

If the author wants callouts entirely verbatim (STYLE §16 example), Tables 5.3, 5.5, 5.6 and the quoted calls would revert to English.

### 3.2 Typography and terms that differ from other sources

- **Colon spacing.** The brief asks for U+202F before `:`. I followed it. `STYLE_FR.md` §3 and `typo.py` use U+00A0 before `:`. The other FR chapters may differ.
- **Rate tier → « palier »**, following `glossary.csv` ("rate ladder / rung → échelle des débits / palier"). The FR front matter (`fr/chapters/00_front_matter.md`) uses « échelon ». This needs harmonising.
- **ABORT box → « encadré d'interruption »**, and ABORT / HOLD box → « encadré d'interruption et d'attente ».
  - This follows Appendix D (abort = interruption) and the FR front matter.
  - The card renderer prints « Abandon — s'applique à chaque étape » (`build_ops.py` L["fr"]["abort"]). One of the two should change.
- **IF NOT → « SINON »**, HOLD row → « ligne ATTENTE », RETURN → « RETOUR → fiche interrompue ». These are the card renderer's words.
- **Routine operations → « opérations de routine »** (Appendix D). The cards' phase label is « Exploitation courante ».
- **Spacecraft → « satellite »** for EOSAT-1 and in operational prose (`glossary.csv` note), and « engin spatial » for the generic notion. The FR Ch 0–2 use « engin spatial » more widely.
- **Other volumes.** *Concurrent Spacecraft Design* becomes *Conception concourante d'engins spatiaux* in prose. In the reference lists the entry is kept in its original form (rule 7).
  - *Signals from Space* is glossed at first use (Ch 6) as « Les signaux venus de l'espace ». This gloss is my own; there is no settled French gloss.

### 3.3 Other recurring choices

| EN | FR |
|---|---|
| poll / GO/NO-GO poll | tour de table (GO/NO-GO) |
| read-back | collationnement (collationner) |
| hold / standby (call types) | attente (hold) / standby |
| call-out | annonce (d'anomalie) |
| push-to-talk; hot mic | alternat; micro ouvert (« hot mic ») |
| cross-talk | chevauchement des communications |
| quiet period; sterile cockpit | période de silence; poste de pilotage stérile |
| discipline / coordination / training loop | boucle de discipline / de coordination / de formation |
| backroom; role players; simulation officer; trainees | arrière-salle; figurants; officier de simulation; stagiaires |
| FD (prose) | DV / directeur de vol; FD loop = boucle DV |
| console names | Direction de vol, FDIR / Systèmes, Puissance et thermique, Dynamique du vol (SCAO), TT&C, Opérations charge utile, Propulsion |
| AOCS (prose) | SCAO (call sign "AOCS" and identifiers unchanged) |
| Mission Manager; flight operations director | responsable de mission; directeur des opérations de vol |
| display; pictorial/mimic; synoptic; wall | vue; imagée / schématique (schéma de flux de puissance); synoptique; écran mural |
| fresh / degraded / stale / not enabled; unchecked | frais / dégradé / périmé / non activé; non vérifié |
| soft / hard limit | limite d'alerte / d'alarme |
| alarm flood; shelve | avalanche d'alarmes; mettre en attente |
| watchdog (procedure body) | surveillance (« chien de garde » kept for the hardware timer) |
| initiate / initiate and confirm | lancer / lancer et confirmer |
| desk check; SVT; rehearsal | relecture; essai de validation système (SVT); répétition |
| redline | modification manuscrite (*redline*) |
| brief / do side; spread; quick card | résumé / côté action; double page; fiche rapide |
| time-tagged command; on-board schedule | télécommande datée; plan bord |
| lead time; restoration | délai d'anticipation; remise en état |
| dump | vidage |
| framework (software) | cadriciel |
| card titles in prose | French titles from `cards/*.yaml` (e.g. NOM-012 Passation de consignes, CTG-001 Délestage sur sous-tension) |
| MB / MiB | Mo / Mio |

### 3.4 Formatting conventions

- Problem sub-items "(a)" are written "a)".
- In the Ch 6 Summary, max(10 s, 0.9 T) is written « max(10 s ; 0,9 T) », with a semicolon so the decimal comma reads unambiguously.

## 4. English-source problems (translated as they stand, not fixed)

1. **Ch 6 table order.** Table 6.11 (§6.8.6) comes before Table 6.10 (§6.9).
2. **Ch 6 Figure 6.2.** It has a caption and a FIG note but no image line, in the English as well, so it does not render.
3. **Ch 7 Problem 3(d).** "end-of-life passivation (NOM-014)" is wrong: NOM-014 is *End-of-Life Disposal Burns*, and passivation is EOL-001. Translated with NOM-014 as written.
4. **Ch 8 Summary, "Daily cycle" row.** "FD products" means flight dynamics products. This breaks the book's rule that FD always means Flight Director (Ch 4 Table 4.2a, App D). A literal « produits DV » would mean Flight Director, so I rendered the meaning (« produits de dynamique du vol »). The English should read "flight dynamics products".
5. **Ch 8 §8.4.3, step 2.** "Centred three minutes before the midpoint" contradicts §8.4.2 and its own times. The dump runs 14:03:45–14:09:45, centred on the 14:06:45 midpoint and starting three minutes before it. Translated literally.
6. **Ch 5 and Ch 7 FAA references.** Ch 5 ref. 4 and Ch 7 ref. 6 cite the same AC 120-71B with different URLs and publisher strings ("US Department of Transportation" vs "FAA"). Minor; kept.
