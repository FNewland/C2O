# Figure 6.2: MCS screenshots

Figure 6.2 (`out/fig_b2_06_2_mcs_displays.png`, `_fr.png`) is a composite of four screens of the
open EOSAT-1 MCS (light theme, EN and FR UIs), captured 30 Nov 2026 from `sim/` at this commit.

1. `fly_to_nominal.py` flies LEOP and commissioning headless (the acceptance fly-through in
   `sim/tests/test_acceptance/`) and saves the commissioned state as breakpoint `book_nominal`.
2. Copy that JSON to `sim/workspace/breakpoints/`, run `./start.sh`, load the breakpoint from the
   instructor API (`load_breakpoint`), enable pass override, re-send HK_ENABLE for SIDs 2-9 and 12,
   and run about 3 h 20 min of sim time (x30) so the archive holds two eclipse cycles.
3. `capture_mcs_panels.py` (Playwright with Chrome) captures the overview, power flow, parameter
   table and 6 h `eps.bat_soc` trend, EN then FR, at 2x.
4. `compose_fig_06_2.py` crops the four captures and lays them out 2 x 2 with labels (a)-(d).
