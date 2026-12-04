# Chapter 2 drafting log

**2026-12-01, pass 1 (drafting agent S2a).** Wrote `chapters/02_orbital_thermal_environment.md` (≈7 900 words);
scripts `ch02_orbit_flux.py` (also the flux module imported by ch03/ch04), `ch02_solar_spectrum.py`,
`ch02_eclipse_models.py`, `ch02_environment_cases.py`; six figures `fig_S2_02_1…6`; `NUMBERS_ch02.md`,
`SOURCES_ch02.md` (adds IAU-2015-B3), `EXTENSIONS_ch02.md` (X4 values).

Reconciliations closed
- Eclipse residual in NUMBERS H1: the SGP4 + finite-disc route gives a light-weighted dark fraction 0.3552–0.3688
  (33.56–34.85 min); O1 NUMBER_LOG 0.351–0.372 comes from `power_budget.py` 30 s sampling (resolution 0.0053), which
  explains the −0.0042 / +0.0032 residuals. The SGP4 orbit's mean height above the 6371 km sphere is 502.2 km
  (configured 513 km is geodetic); D3 owns the explanation.
- TM-2001-211221 high-inclination table transcribed and checked against the page image; X4 now has numbers.

Plan deviations
- Figure 2.2 uses a 5772 K blackbody scaled to 1361 W/m², because NREL E-490 data could not be downloaded (host
  unreachable). Replace with E-490 data when available; the band fractions in the text are from the blackbody.
- PLAN problem 6 (pull a month of CERES OLR) replaced by computable problems (penumbra, SZA correction, band fractions,
  coupling effect); CERES kept in §2.2.4 as a suggested exercise. Ten problems in total.
- KOPP-2011 (unverified) replaced by IAU-2015-B3 for S0 = 1361 W/m².
- Additional scripts beyond the plan: `ch02_orbit_flux.py`, `ch02_solar_spectrum.py`.

Design-review finding (provisional number)
- **S2-DR-03** Simulator hot/cold environment sets (1414/0.35/261, 1322/0.25/218) come from a closed handbook, use
  S0 = 1367 W/m² (1361 elsewhere; perihelion/aphelion should be 1407.6/1316.7), and are single orbit-average values.
  TM 90-min sets change body T by 1.4 K hot / 0.8 K cold; panel and radiator extremes change much more (896 s cold OLR
  148 vs 218 W/m²). Options: keep in sim, use TM sets for design (book's choice); replace in sim; add short-averaging
  pulses. Author's open question 1.

Note: `simulation.yaml` comment says "~1322 W/m2 July, ~1414 January" for 1/r² scaling of 1361; the correct values are
1316.7 and 1407.6 (the simulator's code scales correctly; only the comment is wrong). Not edited (outside the volume).
