# S2 Chapters 9–12 — source notes for the editor

No new reference was added in chapters 9–12; every [Key] cited is already in `SOURCES.md`.

One existing entry was re-read to extend what it supports (WebFetch of the open PDF on 2026-12-01,
https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=4976&context=smallsat ; DOI 10.26077/vbpn-pr29):

- **SSC21-P2-06** — add to *Supports*: melt temperatures 37 °C (eicosane) and 28 °C (octadecane); published latent
  heats quoted in the paper 246 and 244 kJ/kg; the paper's own fresh-sample measurements 288 and 329 kJ/kg, with
  changes of −3.8 % to +0.7 % (eicosane, to 21 167 cycles) and −2.9 % / −2.0 % (octadecane, to 13 246 cycles);
  aluminium enclosure with internal fin/foam/lattice enhancer (Ch 10).

Internal sources cited by path (no change to SOURCES.md needed beyond the existing "Internal sources" list):
`sim/configs/eosat1/fdir/fault_propagation.yaml`, `sim/packages/smo-simulator/src/smo_simulator/engine.py`
(load-shed duty-limit wiring), `sim/configs/eosat1/manual/03_tcs.md`, `sim/configs/eosat1/mcs/limits.yaml`,
`docs/plan_2026-11/obc_thermal/network_summary.json`.

Claims deliberately not made for lack of a verified source: device-specific emittance range of the SSC19-Carvey
radiator; louvre effective-emittance values from HB31-P12; bimetal thermostat tolerances (±1.5 K is labelled an
assumption in Ch 9); Goldsmid's TEC formula is presented as the standard result used in the simulator's derivation.
