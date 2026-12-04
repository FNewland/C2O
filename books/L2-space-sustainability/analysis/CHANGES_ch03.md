# CHANGES — Chapter 3 (drafting pass 2026-12-01 to 2026-12-03)

- Wrote `chapters/03_orbital_lifetime.md` (≈5 700 words): drag and B; circular decay by energy method and
  closed form; orbit-averaged Gauss equations; CIRA/NRLMSIS/JB2008; solar indices and cycle; percentiles and
  what ESA/ISED/FCC ask; WE 3.1–3.4; cooling thermosphere; verification checklist; 8 problems with answers.
- Scripts `ch03_lifetime.py` (≈5 min) and `ch03_text_values.py`; figures 3.1–3.3. Uses pymsis 0.13 (NRLMSIS 2.1)
  and SpaceCDF `physics/disposal.py` (MIT) for the NOAA prediction, cycle-26 scenarios and density table.
- **NRLMSIS figures of prop.yaml not reproduced** (NUMBERS.md N-3): global-mean NRLMSIS 2.1 (Ap 12) gives 5.45 yr
  (F 140), 29.24 yr (F 70 held) and 6.59 yr (disposal orbit, F 70 held) against prop.yaml's 4.7/33/7.2
  (+16.0/−11.4/−8.5 %). The text quotes L2's values and flags the configuration's. Chapter 5's script gets
  5.45/29.23/6.58 with the same model (rounding). The author should record how prop.yaml's figures were made.
- The CIRA × 0.35 "solar minimum" is equivalent to a constant F10.7 of 94.7 sfu (mean table ≡ 146.1 sfu).
- Plan deviation: WE 3.4 is a schedule-conditional ensemble (EOM 2028-08 to 2029-08, NOAA prediction + 3
  cycle-26 amplitudes, 5 B multipliers, 195 members); ESA's full-cycle method is left to Chapter 5 (which finds
  disposal p50 1.63 yr, natural p50 4.83 yr) and referred to in the text.

## Design-review finding L2-DR-02 (provisional number; editor to renumber)

EOSAT-1's disposal orbit decays through the cycle-25 minimum (~2031). From its own end of mission the residual
lifetime is p50 4.60 yr, p90 5.41 yr, 74.4 % of members ≤ 5 yr; nominal B, EOM 2028-08: 5.19 / 4.93 / 4.71 yr for
weak / nominal / strong cycle 26. The 16.6 % margin of NUMBERS.md H3b (× 0.35 case) is therefore optimistic;
compliant under ESA's full-cycle median, not demonstrable for an ISED licence that names no percentile without
stating the method. Options (§3.5.1): adopt ESA's median method with p90 reported; lower perigee (Δv does not
close, Ch 6); shift the end of mission; backup drag device; accept and record.
