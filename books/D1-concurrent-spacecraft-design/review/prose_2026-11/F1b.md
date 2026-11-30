# French prose pass F1b: Book 1, Chapters 9–12

Agent F1b, 29 Nov 2026, following `design/docs/style/PROSE_REWRITE_BRIEF.md` ("French pass"). Source logs: `09_power_and_thermal.md.log.md`, `10_aocs.md.log.md`, `11_communications.md.log.md`, `12_structures_propulsion_obdh.md.log.md` (summary `P1b.md`). Files edited: `design/docs/oer/fr/chapters/09_power_and_thermal.md`, `10_aocs.md`, `11_communications.md`, `12_structures_propulsion_obdh.md`. Nothing else was edited. No build was run and nothing was committed.

## Method

- Each logged change was found in the French text and rewritten in French to carry the new English meaning. Many logged dash fixes had already been resolved by the original translator (the French used a colon, a comma or parentheses where the English had a dash). Those needed no change.
- Worked-example step labels "**Étape N — X :**" became "**Étape N : x**". This is the form the French key-equation boxes already used ("**Étape 1 : demande de puissance moyenne sur l'orbite**"), and it matches STYLE_FR §8 (`**Step 1:**` → `**Étape 1 :**`).
- The French label equivalents of the removed English labels were dropped too. These were « Idée essentielle : » (= Key insight), « Idée essentielle pour la conception : », « Constat clé : », « Leçon clé : », « Philosophie de conception : », « Enseignement pour la conception : » and « La question fondamentale : ».
- Typography: `design/tools/i18n/typo.py` (`typo.fix`, identical to `sim/tools/i18n/typo.py`) was applied to each file, and the result is idempotent. STYLE_FR (`design/tools/i18n/STYLE_FR.md`) was followed for numbers, units and NBSP. A real NBSP was inserted where new text has a number and a unit.

## Changes per chapter

### Ch 9 Power and thermal (51 logged; 43 French edits + 12 step labels)
- Dash incises replaced in §9.1.1 (temperature coefficient, GEO/polar arcs), in the symbol list of §9.2 (η_cell STC, f_pack, now with a colon), in the load sentence of the Figure 9.2 discussion, and in the 27 cm × 27 cm and SuperDove comparisons. They were also replaced in §9.3.1 (fade rate), the SuperDove battery comparison (now opens with « Planet ne publie pas… »), thermal runaway, §9.4.7 MLI, §9.4.8 heaters, the §9.4.9 wick, all the §9.4.11 single-node example lines, §9.5 (UniSat-1 power, Monte-Carlo face average, 19 Wh, « Cela semble alarmant », linear estimate) and §9.6.2.
- Reversal frames removed: « le point ouvert est l'allocation, non le générateur » became « …et que le point ouvert est l'allocation de la liaison descendante ». « un premier tri, non comme une qualification » became « ne servent donc qu'à un premier tri ». « la durée de vie en cycles, et non l'énergie » now just says cycle life sizes the battery. « un outil de tri, pas un outil de conception » became « ne suffit qu'à un premier tri ». « et non par l'infrarouge… » became « plutôt que par… ». CAPSTONE « et non des données de mission » became « déduites de l'orbite plutôt que des données de mission ».
- Closers: « C'est la contrainte centrale… » is now merged into one sentence (« Sans convection, … et cette contrainte façonne l'ensemble de la conception thermique »). « c'est pourquoi la conception thermique en GEO… » and « C'est pourquoi la peinture blanche… » are now « si bien que… » and « …sert donc aux radiateurs ».
- Labels: « Philosophie de conception : » was removed. « Idée essentielle pour la conception : » became « **Choix du rapport :** ». The UniSat-1 « Idée essentielle : » block now reads « La batterie de 19 Wh contient environ 30 fois l'énergie qu'exige une éclipse… », with « marge confortable » in place of « excellente marge ».
- Other: the exclamation mark was removed (« …des composants. »). The LFP table cell is now « lorsque la durée de vie en cycles domine le choix ». The CAPSTONE "in kind rather than degree" sentence became « n'a guère de points communs avec celui de la LEO ».
- **English sync:** Problem 7 now reads 6,9 °C (it was 7,8 °C). The English was corrected after P1b (content issue 2 in P1b.md), and parity flagged the mismatch.

### Ch 10 AOCS (34 logged; 22 French edits)
- Already handled in the French translation: the gyroscopic term, the closed-loop sentence, the star-tracker accuracy line, IGRF, ρ, the residual-dipole line, the 16,4°/s line, the parallel-torque item 3, t_dump, « Acceptable : », the requirement line, the desaturation/ConOps sentence, the passive-magnetic intro and « Dominant : calage ».
- Edited: the vendor note (« ne font l'objet d'aucune recommandation »), the lost-in-space incise, the star-tracker/gyro Kalman sentence, gravity gradient (« la stabilisation par gradient de gravité repose sur ce couple ») and « T_gg ≈ 0, si bien que… ». The « Constat clé » and « La propreté magnétique compte » sentences became one sentence (« …si bien que la **propreté magnétique** paie directement : … »).
- Also edited: the reaction-wheel saturation closer (« un SCAO à roues de réaction a besoin de magnétocoupleurs pour les décharger »), the wheel-sizing sentence, « Cela a une conséquence capitale » (now « Il s'ensuit qu'… »), « Les magnétocoupleurs excellent pour » (now « sont employés pour »), the CMG aphorism (replaced by when each is chosen), the alignment « Idée essentielle » (« ne ferait passer… que de 83 à 82,3 »), « La compréhension de ce cycle est indispensable », the Figure 10.4 caption body, « Principe de fonctionnement (physique) », the no-pointing-budget paragraph, « c'est LE couple de commande » (now « le couple de commande lui-même ») and « ce n'est pas une limite, c'est un atout » (now the rotation spreads the field measurements).
- **English sync:** the §10.4 margin line now follows the corrected English (1σ RSS × 3 = 0,069° against the 3σ requirement, margin 0,031°, 31 %). The English was changed after P1b (P1b content issue 1).

### Ch 11 Communications (33 logged; 25 French edits)
- Already handled in the French translation: « boucle », c'est-à-dire, the 17,2 cm monopole, the 40 × 40 mm patch, FSPL by band, rain fade f², the 8,5 dB coding gain, the Chapter 17 parenthesis, « Inférieure à l'exigence de 3 dB : », the eight-passes sentence and the coding-gain colon in Figure 11.4.
- Edited: the vendor note; « La question fondamentale : » (now « Le bilan vérifie que… »); the FSPL interpretation (« ne fait intervenir aucune absorption, et aucune énergie n'est perdue ; … »); λ² « si bien qu'… »; the Figure 11.2 caption-body dash; and the Ka-band sentence (« C'est pourquoi » and « devient indispensable » both gone).
- Also edited: the elevation closer (« si bien que »); the PSK lead-in dash and the four modulation list items (« **BPSK (PSK binaire).** Deux états… »); the QPSK I/Q dash pair, now in parentheses; the Figure 11.4 caption-body dash pair, also in parentheses; R_channel; « C'est le meilleur compromis » (now « Cette combinaison apporte… »); « robustes » (now « fiables »); « Enseignement pour la conception : »; « c'est le canal, et non la puissance, qui limite » (now « c'est la largeur de bande du canal qui fixe la limite »); +8,3 dB and +13,8 dB; the circular-polarisation « C'est pourquoi »; « Leçon clé du bilan… »; and the backlog sentence.

### Ch 12 Structures, propulsion, OBDH (45 logged; 24 French edits + 4 step labels)
- Already handled in the French translation: black anodise, the AOCS board, the Isp and g₀ list items, MarCO, the hypothetical-question colon, FDIR, SEU/SEL/SEB, *dimensions*, the three checklist parentheses, the contested-selection parenthesis, « Marge par rapport à la limite », the 3,5-day buffer and « soit un ordre de grandeur ».
- Edited: the vendor note; MoS « — **Conforme** » ×2; the rails « Idée essentielle » (now « …avec des marges d'environ 250 », with « véritables » dropped); stiffness (« plutôt que par la résistance des rails »); fatigue (« le mode de défaillance que l'on rencontre en pratique »); and the local-modes sentence.
- Also edited: the high-Isp « C'est pourquoi »; the cold-gas propellant dash pair, now in parentheses; the triplet « Rien ne brûle… » (now « ni combustion, ni chauffage, ni réaction chimique, si bien que… »); the FEEP neutraliser and Hall-field dash pairs; the propulsion-comparison steps 1–2; TMR; « c'est au moment où… que les bilans changent » (now « dès que »); « **Exemple illustratif : …** »; the trade-study sentence; the A3200 dash pair; the uniform-margin dash pair; the OBC full-load dash; « Imposer ces décisions est précisément l'objet… »; the UniSat-1 « Idée essentielle »; and « Cela montre que… » (now « …peut donc être réalisée »).
- **English sync:** the pointing row of the closure table now reads « 0,069° (3 × 0,023° RSS, 1σ) | 31 % », matching the corrected English.

## Extra French fixes (no log entry)

- Ch 10: « mesurent la vitesse angulaire et non l'attitude absolue » became « plutôt que l'attitude absolue », as in the English ("rather than").
- Ch 11, summary table: « un levier essentiel » became « un levier majeur » (English: "a key lever").
- Parity fixes inside LaTeX (STYLE_FR rule 8: never localise math): `$\eta_a = 0,55$` became `0.55` (Ch 11 §11.3) and `$K_Q = 1{,}25$` became `1.25` (Ch 12 §12.1.6). Both had failed `mdparity` before this pass.
- typo.py also corrected a few pre-existing spacing faults: the wrong space kind before « : » or « ; » after « Source » and « Convention du manuel », guillemets with NBSP instead of NNBSP in Ch 11 and Ch 12 reference titles, and « **Insuffisant :** »/« **Limite :** » in the Ch 12 table.

Kept on purpose, because the English keeps the same contrast or form: « et non la moyenne » (Ch 9 Key equations), « et non son attitude » (GPS), « et non de l'angle β de l'orbite », « exemples représentatifs, et non des recommandations » in the §10.3.2 slew check (the English keeps "not endorsements" there), « et non des spécifications » in source lines, table cells with dashes, box titles (« Exemple résolu — … », « Équations clés — … »), caption leads, headings, and literal uses of « robuste », « indispensable » and « fondamental » that mirror the English.

## Em-dash rate (prose words; scanner's line filter, with blockquoted tables also excluded)

| Chapter | FR words | Running-prose dashes, before → after | Box-title dashes (kept) | Rate incl. box titles, before → after (per 1000 words) | Headings + caption leads (out of scope) |
|---|---|---|---|---|---|
| 09 | 10 148 | 26 → 0 | 10 (was 24 incl. step labels) | 4.90 → 0.99 | 4 + 6 |
| 10 | 8 485 | 1 → 0 | 11 | 1.54 → 1.30 | 7 + 4 |
| 11 | 8 021 | 8 → 0 | 8 | 1.99 → 1.00 | 6 + 7 |
| 12 | 9 702 | 8 → 0 | 7 (was 14) | 2.26 → 0.72 | 9 + 3 |

Counting every dash on the scanned lines (headings and caption leads included), the per-chapter rates went from 6.17 / 2.96 / 3.86 / 4.01 to 1.97 / 2.59 / 2.62 / 1.96 per 1000 words. The French box-title, heading and caption-lead dash counts are the same as the English counts. Lengths changed by less than 0.6 % per chapter.

## Checks

- `cd sim && python3 -m tools.i18n.mdparity <en> <fr>`: **PARITY OK** for all four pairs. Before the pass, 09, 11 and 12 failed: 09 and 12 on the new English numbers (30, 250), and 11 and 12 on the localised math above.
- `typo.fix` is idempotent on all four files.
- Line counts are unchanged (766 / 744 / 708 / 793), so heading order and structure are untouched.

## Note for the tool owner

`typo.py` puts an NBSP before « : » inside English titles of cited works (*Space Mission Engineering: The New SMAD*, *Antenna Theory: Analysis and Design*, *Fundamentals of Electric Propulsion: Ion and Hall Thrusters*, etc.). STYLE_FR §8 says titles keep the original language, so I reverted those 15 instances by hand. Running `typo.py` on these files again will reintroduce them. The tool could protect `*…*` spans in reference lists, or skip numbered reference entries.
