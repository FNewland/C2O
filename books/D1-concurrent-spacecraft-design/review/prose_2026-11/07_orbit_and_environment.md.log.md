# Prose rewrite log: 07_orbit_and_environment.md

Agent P1a, 29 Nov 2026. 19 changes, in document order. Apply the matching change to `fr/chapters/07_orbit_and_environment.md`. Each entry quotes the whole sentence (or list item / table row) that changed.

### 7.1.2 Eclipse fraction and the β-angle
- BEFORE: > **Corollary — worst case, β = 0** (Sun in the orbit plane).
- AFTER: > **Corollary: worst case, β = 0** (Sun in the orbit plane).

### 7.2 Worked examples: orbital computations
- BEFORE: > **Check — 450 km Sun-synchronous orbit** (the altitude used for the Part V §V.2 verification):
- AFTER: > **Check: 450 km Sun-synchronous orbit** (the altitude used for the Part V §V.2 verification):

### 7.3.3 Orbital lifetime from first principles
- BEFORE: For a precise figure use a density model (NRLMSISE-00 or JB2008) and numerical propagation — but the estimate above is accurate to within a factor of two, which is enough to decide whether a deorbit subsystem is required.
- AFTER: For a precise figure use a density model (NRLMSISE-00 or JB2008) and numerical propagation; the estimate above is accurate to within a factor of two, which is enough to decide whether a deorbit subsystem is required.

### 7.4 Ground coverage and revisit
- BEFORE: > (for a Sun-synchronous orbit the nodal precession adds about 0.07° per orbit in the opposite sense — negligible here).
- AFTER: > (for a Sun-synchronous orbit the nodal precession adds about 0.07° per orbit in the opposite sense, which is negligible here).

### 7.4 Ground coverage and revisit
- BEFORE: **Example — SuperDove constellation:** Planet operates a constellation of more than a hundred Dove and SuperDove satellites (over 360 Doves had been launched by 2021).
- AFTER: **Example (SuperDove constellation):** Planet operates a constellation of more than a hundred Dove and SuperDove satellites (over 360 Doves had been launched by 2021).

### 7.4 Ground coverage and revisit
- BEFORE: Each successive ascending-node crossing is displaced westward by $\Delta_{\text{lon}}$, the track reaches latitude $\pm(180° - i) \approx \pm 82°$, and a mid-latitude site such as Ottawa is overflown on only a fraction of the daily passes — which is why the swath, not the orbit alone, sets the revisit.
- AFTER: Each successive ascending-node crossing is displaced westward by $\Delta_{\text{lon}}$, the track reaches latitude $\pm(180° - i) \approx \pm 82°$, and a mid-latitude site such as Ottawa is overflown on only a fraction of the daily passes, so the revisit is set by the swath as well as by the orbit.

### 7.4.1 Ground-station contact geometry
- BEFORE: > **Example — 500 km, $\varepsilon_{\min} = 10°$:** $\dfrac{R_E}{R_E+h}\cos 10° = 0.9273 \times 0.9848 = 0.9132$;
- AFTER: > **Example (500 km, $\varepsilon_{\min} = 10°$):** $\dfrac{R_E}{R_E+h}\cos 10° = 0.9273 \times 0.9848 = 0.9132$;

### 7.5 Hohmann transfer and deorbit
- BEFORE: > $\Delta V_{\text{deorbit}} \approx$ **112 m/s** (only the first burn is needed — once perigee is inside the dense atmosphere, drag completes the job)
- AFTER: > $\Delta V_{\text{deorbit}} \approx$ **112 m/s** (only the first burn is needed: once perigee is inside the dense atmosphere, drag completes the job)

### 7.6.1 Total ionising dose (TID) by orbit
- BEFORE: Three lessons follow. First, shielding matters most in the first few millimetres: from 1 mm to 5 mm the LEO dose falls by a factor of about 16 because electrons and low-energy protons are stopped, and beyond about 5 mm the gain is small. Second, the model and confidence level change the answer by a factor of about two, so a dose figure without its assumptions is meaningless. Third, for the book's examples (EOSat-3U at 500 km SSO, UniSat-1 at 400 km and 51.6°) the published LEO values imply a dose of the order of 1–3 krad per year behind 2–3 mm of aluminium; a mission-specific SPENVIS or IRENE run with the real shielding is still required by PDR.
- AFTER: Shielding matters most in the first few millimetres: from 1 mm to 5 mm the LEO dose falls by a factor of about 16 because electrons and low-energy protons are stopped, and beyond about 5 mm the gain is small. The model and confidence level change the answer by a factor of about two, so a dose figure is of little use without its assumptions. For the book's examples (EOSat-3U at 500 km SSO, UniSat-1 at 400 km and 51.6°) the published LEO values imply a dose of the order of 1–3 krad per year behind 2–3 mm of aluminium; a mission-specific SPENVIS or IRENE run with the real shielding is still required by PDR.

### 7.6.2 South Atlantic Anomaly (SAA)
- BEFORE: - single-event upsets (SEU) — bit flips in memory and registers that can make a unit misbehave until it is reset;
- AFTER: - single-event upsets (SEU): bit flips in memory and registers that can make a unit misbehave until it is reset;

### 7.6.2 South Atlantic Anomaly (SAA)
- BEFORE: - single-event latch-up (SEL) in CMOS parts — a high-current state that persists, and can destroy the device, until its power is cycled;
- AFTER: - single-event latch-up (SEL) in CMOS parts: a high-current state that persists, and can destroy the device, until its power is cycled;

### 7.6.2 South Atlantic Anomaly (SAA)
- BEFORE: The usual defences are memory with error detection and correction (EDAC), watchdog timers that restart a hung processor, current-limited power switches that clear a latch-up, and — as many operators do — switching non-essential equipment off or flagging detector data during SAA passes.
- AFTER: The usual defences are memory with error detection and correction (EDAC), watchdog timers that restart a hung processor, current-limited power switches that clear a latch-up and, as many operators do, switching non-essential equipment off or flagging detector data during SAA passes.

### 7.7 Worked example: UniSat-1 orbit selection
- BEFORE: Returning to UniSat-1, the 1U demonstrator of Chapter 1 §1.7: it selects the ISS orbit (400 km, 51.6°) not by optimisation but by **access**. Deployment from the ISS via a commercial deployer is the cheapest and most accessible launch opportunity for a university 1U CubeSat.
- AFTER: Returning to UniSat-1, the 1U demonstrator of Chapter 1 §1.7: its orbit is the ISS orbit (400 km, 51.6°), chosen for **access** rather than by optimisation. Deployment from the ISS via a commercial deployer is the cheapest and most accessible launch opportunity for a university 1U CubeSat.

### 7.7 Worked example: UniSat-1 orbit selection
- BEFORE: $m = 1.3$ kg, $A = 0.01$ m², $B = 1.3/(2.2 \times 0.01) = 59$ kg/m² — almost the same ballistic coefficient as the 3U case, so the same answer:
- AFTER: $m = 1.3$ kg, $A = 0.01$ m², $B = 1.3/(2.2 \times 0.01) = 59$ kg/m², almost the same ballistic coefficient as the 3U case, so the answer is the same:

### 7.7 Worked example: UniSat-1 orbit selection
- BEFORE: - Sun-synchronous lighting (not needed — magnetometer is not an optical instrument)
- AFTER: - Sun-synchronous lighting (not needed, because the magnetometer is not an optical instrument)

### 7.7 Worked example: UniSat-1 orbit selection
- BEFORE: - Polar coverage (acceptable — 51.6° covers the majority of magnetic-field variation)
- AFTER: - Polar coverage (acceptable, since 51.6° covers the majority of magnetic-field variation)

### 7.7 Worked example: UniSat-1 orbit selection
- BEFORE: - Long lifetime (acceptable — the 6-month design life is within the natural lifetime at mean solar activity, but see below)
- AFTER: - Long lifetime (acceptable: the 6-month design life is within the natural lifetime at mean solar activity, but see below)

### 7.7 Worked example: UniSat-1 orbit selection
- BEFORE: This eliminates an entire subsystem — a major simplification for a 1U mission.
- AFTER: Removing an entire subsystem is a major simplification for a 1U mission.

### Summary
- BEFORE: | Cascade | Orbit choice affects every subsystem — highest-leverage design decision |
- AFTER: | Cascade | Orbit choice affects every subsystem; it is the design decision with the widest consequences |

