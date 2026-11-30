# Prose rewrite log: 17_ground_segment.md (P1c, 2026-11-29)

Changes in document order. BEFORE is the original English; AFTER is the rewritten English. Each entry gives the whole sentence(s) affected; list items and short lines are given whole. Section labels of the form "A > B" give the H2 and H3 headings.

### Learning objectives
- BEFORE: Vendor products and software named in this chapter are representative examples, not endorsements; prices are indicative (2026).
- AFTER: Vendor products and software named in this chapter are representative examples, and naming one does not endorse it; prices are indicative (2026).

### 17.1 Ground segment architecture > 17.1.2 Ground-station components
- BEFORE: The ground-station types available to a CubeSat mission — volunteer networks, university dishes, commercial networks and (for deep space) the DSN — with their $G/T$ and indicative prices are tabulated in Chapter 11 §11.7.1 and are not repeated here.
- AFTER: The ground-station types available to a CubeSat mission (volunteer networks, university dishes, commercial networks and, for deep space, the DSN) are tabulated with their $G/T$ and indicative prices in Chapter 11 §11.7.1 and are not repeated here.

### 17.1 Ground segment architecture > 17.1.4 Flight dynamics system (FDS)
- BEFORE: For a CubeSat without propulsion the FDS collapses to orbit determination and prediction — typically from the published two-line elements, refined with on-board GPS if available — but conjunction assessment remains: a CubeSat that cannot manoeuvre still needs to know when it is at risk, if only to tell the other operator.
- AFTER: For a CubeSat without propulsion the FDS collapses to orbit determination and prediction, typically from the published two-line elements refined with on-board GPS if available. Conjunction assessment remains: a CubeSat that cannot manoeuvre still needs to know when it is at risk, if only to tell the other operator.

### 17.2 Ground-station contact analysis > 17.2.1 Contact geometry
- BEFORE: > **Worked example — maximum slant range.** For $h = 500$ km and $\varepsilon_{\min} = 5°$:
- AFTER: > **Worked example: maximum slant range.** For $h = 500$ km and $\varepsilon_{\min} = 5°$:

### 17.2 Ground-station contact analysis > 17.2.1 Contact geometry
- BEFORE: > At a 10° mask the same orbit gives 1 695 km — the value used in the EOSat-3U link budget of Chapter 11 §11.8.1.
- AFTER: > At a 10° mask the same orbit gives 1 695 km, the value used in the EOSat-3U link budget of Chapter 11 §11.8.1.

### 17.2 Ground-station contact analysis > 17.2.1 Contact geometry
- BEFORE: > **Worked example — maximum pass duration.** For the 500 km orbit ($T = 94.6$ min, Chapter 7 §7.7):
- AFTER: > **Worked example: maximum pass duration.** For the 500 km orbit ($T = 94.6$ min, Chapter 7 §7.7):

### 17.2 Ground-station contact analysis > 17.2.1 Contact geometry
- BEFORE: Three instants matter operationally: **AOS** (acquisition of signal, when the spacecraft rises above the mask), **TCA** (time of closest approach, maximum elevation and minimum slant range) and **LOS** (loss of signal).
- AFTER: The instants that matter operationally are **AOS** (acquisition of signal, when the spacecraft rises above the mask), **TCA** (time of closest approach, maximum elevation and minimum slant range) and **LOS** (loss of signal).

### 17.2 Ground-station contact analysis > 17.2.1 Contact geometry
- BEFORE: The corresponding ground track — which passes over which stations — is shown in Chapter 7 Figure 7.3.
- AFTER: The corresponding ground track (which passes go over which stations) is shown in Chapter 7 Figure 7.3.

### 17.2 Ground-station contact analysis > 17.2.4 Worked example: data-budget closure
- BEFORE: - **Shortfall: 176 MB/day — the budget does not close.**
- AFTER: - **Shortfall: 176 MB/day, so the budget does not close.**

### 17.2 Ground-station contact analysis > 17.2.4 Worked example: data-budget closure
- BEFORE: Use a volunteer UHF network for additional passes (housekeeping only — the rate is too low for imagery)
- AFTER: Use a volunteer UHF network for additional passes (housekeeping only, because the rate is too low for imagery)

### 17.2 Ground-station contact analysis > 17.2.4 Worked example: data-budget closure
- BEFORE: The EOSat-3U data budget of Chapter 11 §11.9 closes at 4 Mbit/s with 5 passes/day (765 MB/day capacity against 720 MB/day generated, a thin 6 % margin) — option 2 applied within S-band.
- AFTER: The EOSat-3U data budget of Chapter 11 §11.9 applies option 2 within S-band: it closes at 4 Mbit/s with 5 passes/day (765 MB/day capacity against 720 MB/day generated, a thin 6 % margin).

### 17.3 CCSDS protocol stack
- BEFORE: Using them is not mandatory for a CubeSat, but it is what makes a commercial or agency ground station able to talk to the spacecraft without custom software.
- AFTER: Their use is optional for a CubeSat, although it lets a commercial or agency ground station talk to the spacecraft without custom software.

### 17.3 CCSDS protocol stack > 17.3.2 Transfer frames and the space packet
- BEFORE: The virtual-channel ID is what lets housekeeping and payload data share one RF link while being routed to different consumers on the ground.
- AFTER: The virtual-channel ID lets housekeeping and payload data share one RF link while being routed to different consumers on the ground.

### 17.3 CCSDS protocol stack > 17.3.3 Forward error correction (FEC) options
- BEFORE: The uplink uses the telecommand codes of CCSDS 231.0-B-4 — the BCH code, or the short (128, 64) and (512, 256) LDPC codes — rather than the convolutional and Reed–Solomon codes of the downlink table.* The coding gain enters the link budget as a reduction in the required $E_b/N_0$ (Chapter 11 §11.6); the code rate reduces the useful information rate for a given channel rate, which is why the data-budget calculations of §17.2 use the *information* rate $R$.
- AFTER: The uplink uses the telecommand codes of CCSDS 231.0-B-4 (the BCH code, or the short (128, 64) and (512, 256) LDPC codes) rather than the convolutional and Reed–Solomon codes of the downlink table.* The coding gain enters the link budget as a reduction in the required $E_b/N_0$ (Chapter 11 §11.6); the code rate reduces the useful information rate for a given channel rate, so the data-budget calculations of §17.2 use the *information* rate $R$.

### 17.4 Operations timeline construction > 17.4.2 Operations timeline (Gantt style)
- BEFORE: The staffing profile beneath falls from 24/7 (three shifts) during LEOP to 16/7 (two shifts) during commissioning and to 8/5 — a single shift, or automated passes — from early operations onward.
- AFTER: The staffing profile beneath falls from 24/7 (three shifts) during LEOP to 16/7 (two shifts) during commissioning and to 8/5 (a single shift, or automated passes) from early operations onward.

### 17.4 Operations timeline construction > 17.4.3 LEOP timeline detail
- BEFORE: The post-separation inhibits — no deployments for 30 minutes and no RF transmission for 45 minutes — are CubeSat Design Specification and launch-provider requirements (Chapter 3 §3.5.2), not design choices; the first pass may therefore occur before the spacecraft is allowed to transmit, and the LEOP plan must say what the team does with a silent first pass. Card LEOP-01 of Chapter 19 (§19.4.2) plans exactly this, and the walk-through of Chapter 19 §19.5.2 checks what the design must do on its own until the first contact. The T+6 to T+12 h array deployment in the table is a typical value, not a verified one: that walk-through tests it against the EOSat-3U battery and finds that it does not hold, because with the wings stowed the battery is empty before T+12 h (finding RF-04).
- AFTER: The post-separation inhibits (no deployments for 30 minutes and no RF transmission for 45 minutes) are CubeSat Design Specification and launch-provider requirements (Chapter 3 §3.5.2), and the design team cannot change them; the first pass may therefore occur before the spacecraft is allowed to transmit, and the LEOP plan must say what the team does with a silent first pass. Card LEOP-01 of Chapter 19 (§19.4.2) plans for this, and the walk-through of Chapter 19 §19.5.2 checks what the design must do on its own until the first contact. The T+6 to T+12 h array deployment in the table is a typical value that has not been verified: that walk-through tests it against the EOSat-3U battery and finds that it does not hold, because with the wings stowed the battery is empty before T+12 h (finding RF-04).

### 17.5 Sizing the ground segment
- BEFORE: **Does the data budget close with one station?** (§17.2.4; Chapter 11 §11.9.) If not, the choice is between a second station, a higher rate and less data — and the second station is usually bought, not built: a commercial network sells passes by the minute (Chapter 11 §11.7.1), which converts a capital cost into an operating cost that scales with the mission.
- AFTER: **Does the data budget close with one station?** (§17.2.4; Chapter 11 §11.9.) If not, the choice is between a second station, a higher rate and less data. The second station is usually bought rather than built: a commercial network sells passes by the minute (Chapter 11 §11.7.1), which converts a capital cost into an operating cost that scales with the mission.

### 17.5 Sizing the ground segment
- BEFORE: A representative ground-segment budget for a 3U mission — one dedicated S-band station (≈ USD 50–200k to build, about 70–280 kCAD, Chapter 11 §11.7.1), a volunteer UHF network for housekeeping, open-source MCS software and 0.5 FTE of operations — is the "Ground 13 kCAD + Operations 63 kCAD" pair in the bottom-up column of Chapter 16 §16.1.6, which assumes the station already exists.
- AFTER: A representative ground-segment budget for a 3U mission covers one dedicated S-band station (≈ USD 50–200k to build, about 70–280 kCAD, Chapter 11 §11.7.1), a volunteer UHF network for housekeeping, open-source MCS software and 0.5 FTE of operations. It appears as the "Ground 13 kCAD + Operations 63 kCAD" pair in the bottom-up column of Chapter 16 §16.1.6, which assumes the station already exists.

### 17.6 Returning to UniSat-1: a minimum ground segment
- BEFORE: Chapter 11 §11.8.2 showed what that buys: at 400 km with a 10° mask the usable contact is about 5 min per pass (6.2 min maximum, Chapter 7 §7.4.1), giving 153 kB per pass and **0.61 MB/day against 1.13 MB/day generated** — the data budget does not close with one station.
- AFTER: Chapter 11 §11.8.2 showed what that buys: at 400 km with a 10° mask the usable contact is about 5 min per pass (6.2 min maximum, Chapter 7 §7.4.1), giving 153 kB per pass and **0.61 MB/day against 1.13 MB/day generated**, so the data budget does not close with one station.

### 17.6 Returning to UniSat-1: a minimum ground segment
- BEFORE: The realistic fix is on the generation side — an on-board averaging mode, or a lower magnetometer sampling rate outside the regions of scientific interest — which is a requirements change (Chapter 5 §5.6.2), not a ground-segment one. This is risk R-02 in the UniSat-1 register of Chapter 15 §15.5, and its mitigation is exactly that pair: register with the volunteer network, and halve the data rate on board.
- AFTER: The realistic fix is on the generation side: an on-board averaging mode, or a lower magnetometer sampling rate outside the regions of scientific interest. That is a requirements change (Chapter 5 §5.6.2) rather than a ground-segment one. This is risk R-02 in the UniSat-1 register of Chapter 15 §15.5, and its mitigation is that pair: register with the volunteer network, and halve the data rate on board.

### Problems
- BEFORE: Design a station network — locations, antenna sizes, data rates — using the station types of Chapter 11 §11.7.1 and the pass counts of §17.2.3, for (a) minimum capital cost and (b) minimum operating cost over three years.
- AFTER: Design a station network (locations, antenna sizes, data rates) using the station types of Chapter 11 §11.7.1 and the pass counts of §17.2.3, for (a) minimum capital cost and (b) minimum operating cost over three years.

### Problems
- BEFORE: **Minimum ground segment.** Specify the minimum ground segment that could support the UniSat-1 mission of §17.6 — hardware, software, staffing and network membership — and estimate its cost.
- AFTER: **Minimum ground segment.** Specify the minimum ground segment that could support the UniSat-1 mission of §17.6 (hardware, software, staffing and network membership) and estimate its cost.
