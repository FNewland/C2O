# Author decisions — 27 Nov 2026, second round (binding)

Read BRIEF.md and DECISIONS.md first; all their rules still apply (minimal Edit-tool replacements, EN + FR mirrored in European French, re-read a file immediately before each edit because other agents work in the same tree, never run build_oer.py, report in review_2026-11/<ID>.md). The working tree is /home/claude/fnewland/c2o (branch oer-book-design, last commit 841b413).

## Ruling 22 — EOSat-3U closer to closing, remainder kept as a teaching point (agent G)
After the datasheet re-baseline (E.md) EOSat-3U is red on mass (2.6 % margin), power (imaging 16.6 W vs 8 W allocation; downlink 20.5 W vs 10 W) and hardware cost (494 vs 505 kCAD). The author wants the design **brought much closer to closing** by real design choices (lighter/lower-power real products with datasheets, duty cycling, operational changes, a COTS imager instead of the custom telescope, a more efficient transmitter or lower data rate, etc.), **but deliberately leaving one or two items not yet closed** (red or amber) as the book's worked "CDF iteration" teaching point — explained in the text as what the next design iteration must resolve, with the options the team would trade.

## Ruling 23 — no reliance on paywalled textbooks (agents P1–P3)
The plagiarism scan could not compare against paywalled books. The author wants every passage **suspected of being derived from a paywalled textbook reworded in original words**, and the **supporting citation moved to a public-domain or open source where one exists**. Paywalled books may remain only as "further reading", never as the sole support for a fact, figure, table or equation.

Paywalled sources to look for (non-exhaustive): Wertz & Larson *SMAD* (3rd ed.) and Wertz/Everett/Puschell *The New SMAD*; Larson & Wertz; Gilmore *Spacecraft Thermal Control Handbook*; Sutton & Biblarz *Rocket Propulsion Elements*; Goebel & Katz (note: the JPL Goebel & Katz book is freely available from JPL — check); Wertz *Spacecraft Attitude Determination and Control*; Markley & Crassidis; Sidi; Vallado; Curtis; Bate/Mueller/White; Fortescue/Swinerd/Stark; Pisacane; Patel *Spacecraft Power Systems*; Pratt & Allnutt; Maral & Bousquet; Roddy; Sklar; Haykin; Balanis; Squibb/Boden/Larson; Kossiakoff; INCOSE Handbook; ISO/IEC/IEEE 15288 text; ECSS handbooks are free to download but all-rights-reserved (facts may be cited, wording must be our own).

Public-domain / open alternatives to prefer (verify each item actually supports the claim, with section/page):
- NASA: *Systems Engineering Handbook* SP-2016-6105 Rev 2; *State-of-the-Art of Small Spacecraft Technology* (current edition, chapter by subsystem); NASA Technical Reports Server (ntrs.nasa.gov) reports and TMs; NASA SP-8000 series design criteria monographs; *Basics of Space Flight* (JPL); GSFC-STD-7000 (GEVS), GSFC-STD-1000; NASA-STD-7001/7002/7003; NASA Cost Estimating Handbook; RP-1121 (thermal coatings); NASA SP-125 etc.
- Open textbooks / open access: Goebel & Katz (JPL Descanso series, free); JPL DESCANSO monographs (deep-space comms, free); open-access journal papers (CC BY); Cal Poly CDS; ITU-R recommendations (free download — facts only); CCSDS green/blue books (free download — facts only); ESA open documents; Wikipedia/Wikibooks (CC BY-SA — facts only, do not copy text).
- Derivations (Part V) built from first principles need no textbook support; cite a public-domain or open derivation where a citation is useful.

## Ownership (avoid collisions)
| Agent | Owns |
|---|---|
| G — EOSat-3U closure | the EOSat-3U equipment selection and all numbers that follow from it, in ch 08, 09, 10, 11, 12, 13, 16, 18, 21, 22 and any other chapter quoting them (numbers only), plus figures power_modes, mass_budget, bom_tree, battery_dod, solar_array, data_volume, cost_scurve, link_budget |
| P1 — paywall reword | prose + citations of ch 00–07 |
| P2 — paywall reword | prose + citations of ch 08–13 (coordinate with G: do not change EOSat-3U numbers; G does not change prose beyond numbers and the teaching-point paragraph) |
| P3 — paywall reword | prose + citations of ch 14–24 (incl. Part V derivations) |
