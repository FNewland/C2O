# P2 Chapter 10 — changes log

## 2026-12-01 — first draft (agent for chapters 9–12)

- Wrote `chapters/10_gnss_radio_occultation.md` (about 6000 words): sections 10.1–10.9, WE10.1 occultation
  count by SGP4 simulation (473 settings/day; 336 aft ±45°; 672 fore+aft) with a three-way check against the
  analytic count N n sinρ sin45° (exact agreement, 457/457, when GPS is frozen at infinity; Table 10.1),
  WE10.2 limb C/N0 (53.7 dB-Hz with a 10 dBic array above the atmosphere, 44.5 dB-Hz at the surface after
  defocusing; 28.7 dB-Hz at 10 km with the existing zenith patch); Abel forward/inverse round trip (0.013 %);
  defocusing, Fresnel resolution (1.34 km), clock requirement (5.6e-14) vs the 12 ppm TCXO; RO receiver gap
  table vs the EOSAT-1 GPS receiver; 8 problems.
- Scripts `ch10_occultation_count.py`, `ch10_abel_limb.py` (+ JSON); `NUMBERS_ch10.md`.
- Figures 10.1 RO geometry (schematic), 10.2 one day of tangent points, 10.3 bending profile and Abel round trip.
- Plan deviations: SGP4 via the `sgp4` package (same model and TLE as `smo_common.orbit.propagator`, not
  imported, as in Chapter 2); GPS is a nominal 31-satellite Keplerian constellation [ASSUMPTION]. The plan's
  check "analytic rate estimate" became the three-way decomposition in Table 10.1. Added accommodation and
  data-volume analysis (Section 10.8) and a verification table.
- Source issues (see SOURCES_ch10.md): ANTHES2008 statements not checked against full text (page failed to
  load); KURSINSKI1997 used as further reading only; no commercial CubeSat RO paper verified.
- Observations for a future RO variant (not baseline findings): a 10 dBic L1 limb array (0.048 m²) would
  take 58 % of the −X face, which carries 0.060 m² of body cells and the UHF dipole root; the zenith GPS
  patch cannot serve RO. RO data at 16.1 MB/day is 35 % of the LOW daily capacity.
- No new extensions; no design-review finding against the baseline. House-style pass done.
