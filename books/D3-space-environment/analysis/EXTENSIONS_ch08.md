# D3 Chapter 8 — EOSAT-1 extension updates

## X-10 Solar-cell coverglass thickness — RESOLVED: 100 µm AR-coated

- Source: AZUR SPACE 3G30-Advanced data sheet DB 00010893-02 (2026): the 3G30A CIC carries a 100 µm AR-coated
  coverglass; absorptivity ≤ 0.91 matches `tcs.yaml`.
- Consistency: Ch. 8 EOL remaining factor 0.996 at 3 years (linear NIEL; 0.964 with proton weight 10) against
  `eps.yaml` 0.9175: the configured rate is conservative for radiation (finding D3-DR-24); no value change proposed.

## Assumptions introduced (not extensions)

- Wing rear shielding 0.625 g/cm² Al-eq (wing 1.07 kg / 0.143 m² minus 0.123 g/cm² of CIC), sensitivity 0.15 g/cm².
- Coverglass transported as NIST "Glass, Pyrex" (2.23 g/cm³).
