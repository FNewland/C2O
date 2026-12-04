# EXTENSIONS_ch10 — values Chapter 10 adds to EOSAT-1

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X10-01 | FE idealisation of the S1-X5-01 windowed walls | Shell 3.0 mm thick, E = 9.56 GPa (membrane stiffness 40 % of a solid 1.0 mm 7075 wall, as S1-X5-01; bending of a wall with machined lands) | A literal 1.0 mm / 40 % shell gives spurious wall modes from 56 Hz carrying no mass (`ch10_wall_variant.py`); the 3.0 mm bending equivalence is an assumption to be replaced by a model of the drawn wall pattern | Proposed, [ASSUMPTION] |
| S1-X10-02 | Mid and +Z decks | 3.0 mm 6061 plates, 0.3335 kg each including brackets (the 0.80 kg E-08 deck share less the 0.133 kg −Z deck of S1-X6-01) | Needed to place the deck mass; plain plates give the AOCS unit 185–192 Hz (S1-DR-32); option (a) of S1-DR-32 would replace them by ribbed plates | Proposed; see S1-DR-32 |
| S1-X10-03 | Mass budget note | The deck masses at their stations move the wet CG to (0.0, −5.1, +3.4) mm from H1b's (0.0, −5.1, +0.4) mm | Budget lumps the structure node at the centre; FE reactions agree with the split budget to 0.04 mm | For Ch. 12 / editor |
