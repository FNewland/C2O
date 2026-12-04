# D3 Chapter 6 — EOSAT-1 extension updates (for the editor's merge into EOSAT1_EXTENSIONS.md)

## X-1 Minimum Al-equivalent shielding around the avionics — status change: NOT MET as configured (finding D3-DR-21)

- Ch. 6 sector analysis (`analysis/ch06_sector.py`): panel areal densities from `tcs.yaml` node masses give
  0.508 g/cm² (1.88 mm Al-eq) on ±X, 0.519 on ±Y, 0.531 on +Z, 0.664 g/cm² (2.46 mm) on −Z. Minimum along any ray from
  the OBC centroid: 1.88 mm. 24.7 % of directions see < 2.5 mm and carry 75.6 % of the dose.
- Proposed restatement (option C of D3-DR-21): "minimum 1.9 mm Al-eq line-of-sight to the OBC through the ±X panels;
  sector analysis is the TID basis". Alternatives: OBC enclosure +0.62 mm Al (0.066 kg) or all faces to 2.5 mm
  (0.43 kg). Chapters 9 and 15 should use 1.9 mm for ±X until the editor rules.
- New assumption introduced with it (not a config value): the internal-unit layout of Ch. 6 Table 6.3.

## X-4 Component TID qualification level ≥ 20 krad(Si) at RDM 2 — status: CONFIRMED (TBC removed)

- OBC sector dose 2.91 krad(Si) over the 3-year design life (2.07 over the 2-year active phase); 20 krad gives
  RDM 6.9. Note for the editor: ECSS-Q-ST-60-15C Rev.1 sets TID MRDM 1.2 on a statistical (90/90) TIDS; X-4's
  RDM 2 is the CubeSat substitute for non-statistical data and should say so.
