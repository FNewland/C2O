# L1 — Changes, Chapter 10 drafting pass (2026-12-01 to 2026-12-03)

Written: `chapters/10_liability_insurance.md` (≈5 700 words); `analysis/ch10_insurance_mpl.py` (+ json; serves PLAN's `04_insurance_mpl.py`); `analysis/NUMBERS_ch10.md`; `analysis/SOURCES_ch10.md` (US-14CFR440 verified, replacing US-FAA-440 (T); CA-COSMOS954 verified from the Canada Treaty Information site); figures `fig_L1_10_1_liability_chain`, `fig_L1_10_2_expected_loss`.

Method choices:
- Casualty expectation from SpaceCDF `reentry_casualty()` on Chapter 12's assumed component list (read from `ch12_debris.json` D8) so the volume quotes one screening value: 3.239 × 10⁻⁵ (1 in 30 873). E-6 (L2) still owns the real value.
- Value per casualty V = €10 m is an explicit, unsourced illustrative assumption. A Canadian Treasury Board VSL could not be verified (guide PDF not retrievable); every result scales linearly with V.
- MPL-style bound borrows the FAA §440.3 one-in-ten-million threshold for a satellite re-entry; stated as a yardstick, not a regulatory requirement.

Plan deviations: the second case ("a re-entry fragment case (T)") is omitted (no verified source). Cosmos 954 described only from the 1981 Protocol text (C$3 000 000 settlement); Canada's original claim amount not stated (not verified).

Design-review finding (provisional number):
- **L1-DR-10** — The EOSAT-1 baseline contains no casualty expectation, required by RSSSA Schedule 1 item 12 and ISED's debris decision; the screening value rests on an assumed component list (lens assembly and titanium thruster body masses/materials not defined by any config). Options: wait for L2 (E-6); run DAS before the RSSSA application (2025-12-23); specify demisable items. Recommendation: DAS run for the project, L2 owns the book's number. Register item C-15.

Statement to check with counsel/editor: "no general Canadian instrument requiring insurance or indemnity from a satellite operator in orbit was found" rests only on the instruments as summarised in SOURCES.md; the chapter labels it as such.
