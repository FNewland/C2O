# Chapter 9 — Time and clocks

Every packet EOSAT-1 sends carries a time stamp, every time-tagged command waits for a time, and every image is worth only as much as the knowledge of when it was taken. All three rest on one quartz crystal on the on-board computer (OBC) board and on the counter that turns its oscillations into seconds. This chapter treats that clock as a piece of hardware with a specification, an error budget and failure modes. It starts with the oscillator and the measures used to describe its stability, moves to the binary codes that carry time on board and on the space link, then to the ways a spacecraft clock is kept close to true time: correlation with the ground, discipline by a GPS receiver, and holdover when the receiver loses its fix. It ends by building a time-error budget for an EOSAT-1 imaging pass and by reading clock anomalies from telemetry.

The boundary with S7, *Flight Software*, runs through the time service. S6 owns the oscillator, the counters, the pulse-per-second (PPS) input, the latching of a time stamp and the code format; S7 owns the software that sets, reports and distributes time and that runs the on-board schedule. Operations procedures for time synchronisation belong to O1, *Spacecraft Mission Operations* (cards NOM-008 and LEOP-006).

## Learning objectives

By the end of this chapter, you will be able to:

1. Compare quartz oscillators (XO, TCXO, OCXO) and chip-scale atomic clocks on stability, power and radiation, and read an Allan deviation plot
2. Encode and decode CCSDS unsegmented time code (CUC), choose field widths for a mission and compute resolution and rollover
3. Build a time-error budget from oscillator drift, synchronisation method, correlation error and quantisation
4. Explain GPS time discipline, holdover and the hardware for pulse-per-second distribution
5. Explain why time tags fire early or late when the on-board clock drifts, and size the synchronisation interval

---

## 9.1 Oscillators

### 9.1.1 Frequency offset, drift, ageing and temperature

A clock is an oscillator and a counter. The oscillator produces a signal of nominal frequency $f_0$; the counter accumulates cycles, and the clock reading is the count divided by $f_0$. If the oscillator runs at $f_0(1+y)$, where $y$ is the fractional frequency offset, the clock gains $y$ seconds in every second. Over an interval $T$ from a moment when the clock was correct, the time error is

$$x(T) = x_0 + y_0 T + \frac{1}{2} D T^2 + \varepsilon(T)$$

where $x_0$ is the error left by the last setting, $y_0$ the fractional frequency offset at that moment, $D$ the linear frequency drift rate (ageing, per second), and $\varepsilon(T)$ the accumulated random part. Frequency offsets are quoted in parts per million (ppm, $10^{-6}$) or parts per billion (ppb, $10^{-9}$). A 1 ppm offset gains 86.4 ms per day.

The terms of this equation come from different physics. The constant offset $y_0$ is set at manufacture by how closely the crystal was cut and trimmed, and it changes with temperature: an uncompensated AT-cut crystal follows a cubic frequency–temperature curve, so a board that swings through tens of kelvin each orbit sees its frequency move with it. Ageing $D$ comes from slow mass transfer and stress relief in the crystal and its mount; it is largest in the first weeks after manufacture and falls off with time. The random part comes from thermal noise in the sustaining amplifier, from flicker processes in the resonator, and from environmental disturbances such as vibration and supply-voltage changes.

Quartz oscillators are classified by how they deal with temperature. An XO (crystal oscillator) does nothing about it. A TCXO (temperature-compensated crystal oscillator) measures its own temperature and pulls the frequency with a varactor to cancel the crystal's curve, which reduces the temperature term by one to two orders of magnitude for a few milliwatts. An OCXO (oven-controlled crystal oscillator) holds the crystal at a constant temperature above the highest ambient it will see, which reduces the temperature term further and gives the best short-term stability of the quartz family, at the cost of a heater that draws hundreds of milliwatts to watts and a warm-up time of minutes. A chip-scale atomic clock (CSAC) locks a quartz oscillator to an atomic transition in a small vapour cell, which removes most of the ageing and gives better long-term stability than any quartz part, again for more power and price than a TCXO.

For radiation, quartz is a concern in two ways. Ionising dose shifts the resonant frequency of the crystal itself, an effect that swept (purified) quartz reduces, and the oscillator's electronics (amplifier, compensation circuit, oven controller) are ordinary semiconductor parts with their own total-dose and single-event behaviour. A single-event transient in a TCXO's compensation circuit can produce a short frequency jump; in a clock that is integrated over hours such a jump appears as a small step in the offset. Chapter 7 sets out the radiation hardness assurance flow that the oscillator, like any other part on the OBC board, must pass.

**EOSAT-1's oscillator.** The configuration describes a "plausible TCXO" with a frequency offset of 12 ppm nominal and a per-unit spread of 4 ppm (one sigma), drawn once per simulator run (`subsystems/obdh.yaml`; manual 12 §5). S6 restates this as the hardware specification of the OBC oscillator [EXTENSION E7], with ageing and temperature terms folded into the single offset figure for this edition. That value has consequences for what follows. First, 12 ppm is large for a modern TCXO's temperature stability; it reads best as a calibration offset that was never trimmed out, which is common when an OBC vendor leaves frequency correction to the time service. A constant offset is predictable, and Section 9.3.1 shows how the ground estimates and removes it. Second, the configuration also defines a failure case, an oscillator forced to 500 ppm by the `clock_drift` injection, which the operator must recognise.

Table 9.1 gives the drift rates the configuration implies. The simulator's own update rule, `obc_time_s += dt_sim * (1 + clock_drift_ppm * 1e-6)` (manual 12 §5), stepped for 86 400 one-second ticks, gives the same 1.0368 s per day as the closed form, which is the independent check recorded in `analysis/NUMBERS_ch09.md`.

**Table 9.1** — EOSAT-1 on-board clock drift for the configured oscillator cases (`analysis/ch09_clock_budget.py`).

| Case | Fractional offset | Drift | Time to reach the 1 s clock-event threshold |
|---|---|---|---|
| Nominal | 12 ppm | 1.04 s/day | 23.1 h |
| Unit at −2σ | 4 ppm | 0.35 s/day | 69.4 h |
| Unit at +2σ | 20 ppm | 1.73 s/day | 13.9 h |
| Injected oscillator failure | 500 ppm | 43.2 s/day | 33.3 min |

*[Source: `sim/configs/eosat1/subsystems/obdh.yaml`; manual 12 §5.]*

The failed case drifts 41.7 times faster than the nominal one. That ratio is what makes it detectable: an operator who sees an offset grow by a second in half an hour knows the oscillator has changed, whereas a second per day is the healthy behaviour.

Manual 04 §8.1 states that drift is expected to be less than 1 ms per day. That is 0.012 ppm, a figure for an OCXO or a GPS-disciplined clock, and it disagrees with the configuration and with manual 12 by a factor of about 1 000. S6 records this as inconsistency I1 (EOSAT1_EXTENSIONS.md) and, following the series baseline, uses 12 ppm throughout [EOSAT1_SERIES_BASELINE].

### 9.1.2 Stability measures and Allan deviation

The standard deviation of a set of frequency measurements does not converge for the noise types found in oscillators: for flicker and random-walk frequency noise it keeps growing as the record gets longer. The measure used instead is the Allan variance, defined from successive averages of the fractional frequency over an interval $\tau$. If $\bar{y}_k$ is the average fractional frequency over the $k$-th interval of length $\tau$, the Allan variance is half the mean square of the first differences,

$$\sigma_y^2(\tau) = \frac{1}{2} \left\langle \left( \bar{y}_{k+1} - \bar{y}_k \right)^2 \right\rangle$$

and its square root $\sigma_y(\tau)$ is the Allan deviation (ADEV). Written in terms of the time-error samples $x_i$ taken every $\tau_0$, with $\tau = m\tau_0$, the overlapping estimator uses every possible starting point:

$$\sigma_y^2(\tau) = \frac{1}{2\tau^2 (N-2m)} \sum_{i=1}^{N-2m} \left( x_{i+2m} - 2x_{i+m} + x_i \right)^2$$

The second difference of time error in this expression removes any constant offset and any constant frequency; what remains is the instability. Each power-law noise type gives a straight line on a log–log plot of $\sigma_y$ against $\tau$: white frequency noise falls as $\tau^{-1/2}$, flicker frequency noise is flat, random-walk frequency noise rises as $\tau^{+1/2}$, and a linear frequency drift $D$ rises as $\tau^{+1}$ with $\sigma_y = D\tau/\sqrt{2}$. The slope of the measured curve therefore tells the engineer which process dominates at each averaging time, and the minimum of the curve marks the averaging time at which the oscillator is most stable.

Figure 9.1 shows the Allan deviation of synthetic noise for three oscillator classes, computed with the overlapping estimator above. The noise levels were chosen to show the shapes and are illustrative assumptions; a design uses the curve the manufacturer publishes for the selected part, measured at the temperature and supply conditions of the board. The script checks itself two ways: white frequency noise of $10^{-9}$ gives $\sigma_y(1\,\mathrm{s}) = 9.96 \times 10^{-10}$ and a fitted slope of −0.500, and a pure linear drift gives a ratio of 1.000 against $D\tau/\sqrt{2}$.

![Figure 9.1](figures/out/fig_S6_09_1_adev.png)

**Figure 9.1** — Allan deviation of synthetic oscillator noise for three illustrative classes: a TCXO, an OCXO and a chip-scale atomic clock. White frequency noise sets the falling slope at short averaging times; random-walk noise and frequency drift set the rising part. Noise levels are assumed for illustration (`analysis/ch09_cuc.py`, `figures/scripts/fig_S6_09_1_adev.py`).

The Allan deviation is the right tool for short-term questions, such as the jitter of a sampling clock or the coherence of a radio's local oscillator. For a spacecraft time service the engineer usually cares about the time error accumulated over hours to days between synchronisations, and over those intervals the deterministic terms of the time-error equation dominate. With EOSAT-1's 12 ppm offset and an assumed TCXO ageing of $10^{-9}$ per day, the offset term contributes 1.04 s after one day and 31.1 s after 30 days, while the ageing term contributes 43 µs and 38.9 ms. The offset term is larger by four orders of magnitude after a day and by nearly three after a month. A drift estimate that tracks the offset removes almost all of the error, and Section 9.3.1 concentrates on that estimate.

---

## 9.2 On-board time codes

### 9.2.1 CUC and CDS (CCSDS 301.0-B-4)

The CCSDS *Time Code Formats* recommendation defines the binary codes used on board and across the space link [CCSDS-301.0-B-4]. Two of them matter for an OBC.

The CCSDS unsegmented time code (CUC) is a plain binary count of seconds and binary fractions of a second from an epoch. Its time field (T-field) has 1 to 4 octets of coarse time (whole seconds) and 0 to 3 octets of fine time (fractions, each octet adding eight binary places). A one-octet preamble field (P-field) can precede it to say which variant is in use. In the P-field, bit 0 is an extension flag, bits 1–3 identify the code (001 for the CCSDS 1958 January 1 epoch on the TAI scale, 010 for an epoch defined by the agency), bits 4–5 give the number of coarse octets minus one, and bits 6–7 give the number of fine octets [CCSDS-301.0-B-4]. A mission that always uses the same variant can leave the P-field implicit and fix it in its interface documents. CUC is cheap for hardware: a free-running binary counter clocked from the oscillator, with the fine octets as its low bits, is already a CUC T-field.

The CCSDS day segmented time code (CDS) counts days and milliseconds of day instead, with an optional sub-millisecond field [CCSDS-301.0-B-4]. It maps more directly onto calendar dates and is convenient on the ground, but its milliseconds-of-day field must be reset at each day boundary and must cope with leap seconds, which adds logic to a hardware counter. Most small-spacecraft OBCs therefore keep CUC on board and leave calendar conversion to the ground.

The resolution of a CUC with $n_f$ fine octets is $2^{-8 n_f}$ s, and the span of $n_c$ coarse octets is $2^{8 n_c}$ s before the counter rolls over. Table 9.2 lists common choices.

**Table 9.2** — CUC field widths, resolution, span and P-field value for an agency-defined epoch (`analysis/ch09_cuc.py`). Rollover dates are from the EOSAT-1 epoch 2000-01-01T12:00:00.

| Coarse + fine octets | Resolution | Span of coarse field | Rollover from EOSAT-1 epoch | P-field (agency epoch) |
|---|---|---|---|---|
| 4 + 2 (EOSAT-1) | 15.26 µs | 136.1 years | 2136-02-07 | 0x2E |
| 4 + 3 | 59.6 ns | 136.1 years | 2136-02-07 | 0x2F |
| 4 + 1 | 3.906 ms | 136.1 years | 2136-02-07 | 0x2D |
| 3 + 1 | 3.906 ms | 194.2 days | 2000-07-13 | 0x29 |
| 2 + 2 | 15.26 µs | 18.2 hours | 2000-01-02 | 0x26 |

*[Source: field rules from CCSDS 301.0-B-4; values computed.]*

The 3 + 1 row shows why the coarse field is sized against the epoch and the mission life together. A three-octet coarse count from a 2000 epoch rolled over in July 2000; the same three octets counted from the mission's launch would last 194 days, which is too short for EOSAT-1's three-year design life but enough for a short technology demonstration. Choosing the epoch is therefore part of choosing the field width.

### 9.2.2 Epochs, TAI, UTC and leap seconds

International Atomic Time (TAI) is a uniform count of SI seconds. Coordinated Universal Time (UTC) ticks at the same rate but has leap seconds inserted to keep it within 0.9 s of the Earth's rotation, so UTC is not a uniform count over long intervals. Terrestrial Time (TT), the scale on which the astronomical epoch J2000.0 is defined, runs exactly 32.184 s ahead of TAI. J2000.0 is 2000-01-01 12:00:00 TT, which is 11:58:55.816 UTC, because TAI−UTC was 32 s at that date.

The BIPM table of leap seconds lists insertions at the start of 2006, 2009, mid-2012, mid-2015 and the start of 2017, with TAI−UTC equal to 37 s after 1 January 2017 [BIPM-LEAPTAB]. Five leap seconds therefore fall between the EOSAT-1 epoch and the mission's T-0 of 2026-08-20T12:00:00Z (`orbit.yaml`).

A CUC count is only uniform if it counts on a uniform scale. Counting from a TAI epoch, as the CCSDS level 1 code does, gives that property, and conversion to UTC is a ground task using the published leap-second table. Counting UTC calendar seconds, which is what a program does when it subtracts two UTC dates with a library that ignores leap seconds, gives a count that is short by one second for every leap second inserted since the epoch. Between the EOSAT-1 epoch and T-0, calendar subtraction gives 840 499 200 s; the number of SI seconds that actually elapsed is 840 499 205 s.

### 9.2.3 EOSAT-1's 4 + 2-octet CUC from J2000

EOSAT-1 carries on-board time as a 4-octet coarse count of seconds and a 2-octet fine count in units of $2^{-16}$ s, from the epoch 2000-01-01T12:00:00, declared once in `mission.yaml time_epoch` and pushed into the packet layer at start-up (manual 12 §2–3). The six octets sit in the PUS telemetry secondary header at octets 3 to 8 of that header, after the PUS version, service and subtype octets; the P-field is not transmitted. If it were, the value for 4 + 2 octets with an agency-defined epoch would be 0x2E (0x1E with the 1958 epoch). Figure 9.2 shows the layout.

![Figure 9.2](figures/out/fig_S6_09_2_cuc_layout.png)

**Figure 9.2** — The CUC P-field (implicit on EOSAT-1) and the 4 + 2-octet T-field carried in the PUS telemetry secondary header. Field rules from CCSDS 301.0-B-4; EOSAT-1 layout from manual 12 §3 (`figures/scripts/fig_S6_09_2_cuc_layout.py`).

The resolution is $1/65\,536$ s = 15.26 µs and the coarse field rolls over on 7 February 2136 (S6 NUMBERS H2a, H2b), so neither resolution nor span constrains the mission.

**Worked example 9.1. CUC field design and a round trip.** *Inputs.* Epoch 2000-01-01T12:00:00 (`mission.yaml`); format 4 + 2 octets (manual 12 §3); the instant 0.25 s after T-0 (`orbit.yaml t0_epoch` = 2026-08-20T12:00:00Z). *Method.* Coarse = whole seconds from epoch by calendar subtraction, as the EOSAT-1 packet layer does with its naive UTC epoch; fine = fractional part × 65 536; pack both big-endian. *Result.* Coarse = 840 499 200 = 0x32190000, fine = 16 384 = 0x4000; the T-field on the wire is 32 19 00 00 40 00. *Checks.* Decoding the six octets returns the input instant with zero error; packing with Python's `struct` format `>IH` gives the same octets; 0.25 s × 65 536 = 16 384 exactly, so no rounding is involved. *Sanity check.* 840 499 200 s is 26.6 Julian years, consistent with 2026.6 − 2000.0.

> **S6-DR-16. The epoch called J2000 is UTC noon, and the count ignores leap seconds.** The configuration and manual 12 call 2000-01-01T12:00:00 UTC "J2000". J2000.0 is defined on TT, and in UTC it fell 64.184 s earlier. The packet layer subtracts naive UTC datetimes, so the coarse count also omits the five leap seconds inserted since 2000. Neither effect harms operations today, because ground and spacecraft use the same convention and the MCS correlates against the spacecraft's own count. They do matter when on-board time is compared with an external time scale: a flight-dynamics product in TT or GPS time, or another mission's data. Options: (a) keep the convention and rename it "mission epoch 2000-01-01T12:00:00 UTC, calendar seconds" in manual 12 and the ICDs, which costs nothing; (b) count TAI seconds from the same instant and apply leap seconds on the ground, which matches CCSDS level 1 practice but changes the simulator's packet layer; (c) adopt the CCSDS 1958 TAI epoch, which needs five coarse octets or a coarse rollover before the mission ends, so it is not attractive for a 4-octet field. S6 recommends (a) for this edition; the finding is entered in Appendix E.

---

## 9.3 Synchronisation

A free-running clock drifts without limit, so every mission needs a way to compare on-board time with a reference and correct it. Small spacecraft use correlation with the ground, discipline by an on-board GPS receiver, and distribution from one master clock to the other units.

### 9.3.1 Ground time correlation

The ground station receives a packet whose secondary header carries the on-board time at which a defined event happened, usually the start of the transfer frame or the packet's generation. The station time-stamps the reception against its own UTC reference. Subtracting the one-way light time and the known delays of the on-board and ground equipment gives the true time at which the on-board stamp was taken. The pair (on-board time, true time) is a correlation point.

The one-way light time depends on the slant range. For EOSAT-1 at 513 km, the slant range at a 5° elevation mask is

$$\rho = \sqrt{(R_E + h)^2 - R_E^2 \cos^2 \varepsilon} - R_E \sin \varepsilon$$

which with $R_E$ = 6 371 km and $h$ = 513 km (`orbit.yaml`) gives 2 111 km, a light time of 7.04 ms. At zenith the light time is 1.71 ms. The law of cosines at the corresponding Earth-central angle gives the same range, which is the independent check. Ignoring light time thus leaves an error of a few milliseconds that changes through the pass; correcting it needs the orbit, which flight dynamics provides.

A single correlation point gives the offset at one instant. Two points separated by an interval $\Delta t$ give the frequency offset, $\hat{y} = (x_2 - x_1)/\Delta t$, with an uncertainty set by the error of each point. If each point carries an error of $\sigma_c$, independent between points, the frequency estimate carries $\sqrt{2}\,\sigma_c/\Delta t$. With a 10 ms correlation error (an assumption for EOSAT-1's ground segment, stated in `analysis/NUMBERS_ch09.md`) and points one day apart, the estimate of the 12 ppm offset is good to 0.16 ppm. A ground system that fits a line through a series of correlation points can then predict the on-board clock between passes far better than the raw 12 ppm suggests.

There are two ways to use the correlation. The ground can set the on-board clock, which on EOSAT-1 is the S9,128 SET_TIME command (manual 12 §6), sent with the light-time and processing delays corrected; the clock then drifts again from the new value at the same rate. Or the ground can leave the clock alone and convert on-board time stamps to true time with the fitted correlation; this keeps the on-board count continuous, which helps any on-board process that measures intervals, and moves the correction to where computation is free. EOSAT-1's MCS does the second for every packet it receives and for every time tag it uploads (manual 12 §10), and the operators also re-set the clock once a shift (NOM-008).

### 9.3.2 GPS discipline, PPS and holdover

A spacecraft GPS receiver solves for its own clock error along with position, so it knows GPS time to a small fraction of a microsecond once it has a fix. Receivers make this time available in two parts: a pulse-per-second (PPS) output whose rising edge marks the start of each GPS second, and a message on a serial bus, sent shortly after or before the pulse, that says which second the pulse marked. The OBC latches its own counter on the PPS edge in hardware, reads the message in software, and computes the offset between the two. That offset can be applied in one of two ways. A *step* sets the counter to the correct value. A *discipline loop* steers the oscillator's frequency (or the counter's increment) so that the offset is driven to zero and kept there, which also measures the oscillator's frequency offset continuously.

The hardware for this is simple but has traps. The PPS line is a timing signal and must be routed and terminated as one; its edge rate and the input threshold of the OBC determine how much jitter it adds. The latch must be in hardware, a capture register in the processor's timer unit or in an FPGA, because an interrupt service routine adds latency that varies with whatever else the processor is doing. The receiver's message must be matched to the right pulse; an off-by-one-second error between pulse and message is the commonest GPS timing bug, and it produces a clean, constant, one-second offset that looks entirely plausible. A good design checks the receiver's own flag that its time is valid and compares successive offsets for consistency before trusting either.

EOSAT-1 abstracts this hardware. The command `OBC_GPS_TIME_SYNC` (S8 function 80) requires a three-dimensional fix, `aocs.gps_fix` ≥ 2; on success the clock is set to true time, `time_ref` becomes GPS, and while the fix holds the clock is held to true time every tick and accumulates no drift (manual 12 §6). Losing the fix moves `time_ref` to HOLDOVER and raises event `OBC_TIME_REF_LOST`, and drift resumes from wherever the clock was. Regaining the fix re-disciplines automatically and raises `OBC_TIME_SYNC` with the jump that was needed. S6 assumes a PPS error of 1 µs for the budget in Section 9.4, an assumption to be replaced by the receiver's specification when one is selected.

Holdover is the interval during which the clock must meet its accuracy without the reference. At a frequency offset $y$, a holdover limit $x_{max}$ is reached after $x_{max}/y$. For EOSAT-1, a 100 ms requirement is held for 2.31 h at the nominal 12 ppm and for 1.39 h at the +2σ offset of 20 ppm. A discipline loop that had learned the frequency offset before the fix was lost could apply it in holdover and do much better; the simulator does not model that, so the figures above are the uncompensated case.

The 5 s rule in manual 12 §7 adds an operational limit. A GPS sync whose jump exceeds 5 s forces the attitude and orbit control system (AOCS) to SAFE_BOOT, because the attitude solution was computed against a clock that has just moved. At 12 ppm a free-running clock reaches a 5 s error after 4.82 days, at 20 ppm after 2.89 days, and with the failed 500 ppm oscillator after 2.78 h. A long holdover with a degraded oscillator therefore costs an AOCS mode transition when the fix returns. After every bootloader reset the clock restarts at the epoch (manual 12 §8), so the first sync after a reboot jumps by the full 26.6 years since 2000 and always triggers SAFE_BOOT; manual 12 tells the operator to expect this.

Figure 9.3 steps the simulator's clock rule through a three-day scenario: a ground set with a 10 ms residual at time zero, free running until a GPS sync at 30 h, a fix held until 42 h, holdover until a ground re-set at 66 h. The offset reaches 1.31 s just before the GPS sync, which is above the 1 s threshold at which the sync raises an S5 event, and 1.04 s at the end of the 24 h holdover.

![Figure 9.3](figures/out/fig_S6_09_3_offset_timeline.png)

**Figure 9.3** — EOSAT-1 on-board clock offset over a three-day scenario with ground setting, GPS discipline, holdover and a second ground setting, stepped with the simulator's drift rule at 12 ppm (`analysis/ch09_clock_budget.py`, `figures/scripts/fig_S6_09_3_offset_timeline.py`).

### 9.3.3 Time distribution on CAN and SpaceWire

A spacecraft with several processors needs them to agree on time. The usual architecture has one master clock, in the OBC, and distributes time to other units over the data bus.

On a CAN network, ECSS-E-ST-50-15C defines a time-distribution protocol as part of its CANopen-based higher layer, in which the master broadcasts a time message and the receiving nodes adjust their local clocks [ECSS-E-ST-50-15C]. The achievable accuracy is set by how precisely each node can time-stamp the arrival of the synchronising frame. A node that stamps the frame in its CAN controller hardware, at the start-of-frame bit, can agree with the master to within a few bit times; a node that stamps in software adds its interrupt latency. Chapter 6 treats the CAN frame and its timing.

SpaceWire carries time codes as special control characters that the link layer sends with priority over data characters, so they pass through routers with small, nearly constant delay. Each time code carries a 6-bit time value and two control flags; a node receiving one increments or sets its local time counter and can raise a tick interrupt [ECSS-E-ST-50-12C-R1]. Time codes are normally used to distribute a tick, such as the start of each second, with the full time value distributed separately in a packet.

EOSAT-1 has a dual CAN bus and no SpaceWire (E6). Its payload interface FPGA (Chapter 10, E8) needs time to stamp image lines. The cleanest way to provide it is a hardware PPS from the OBC (or from the GPS receiver directly) plus the full CUC value sent over the bus once a second, with the FPGA running its own counter from the shared PPS edge.

---

## 9.4 The time-error budget

A time-error budget lists every source of difference between the time stamp a unit applies and the true time of the event it stamps, then combines them. The terms for an OBC-based time service are:

- **Reference error**, the error of the time the clock was last set to: the ground correlation error, or the GPS receiver's PPS error.
- **Drift since the reference**, $y \cdot t_{since}$ for a free-running clock, zero while GPS-disciplined.
- **Quantisation**, half the least significant bit of the time code, 7.63 µs for EOSAT-1's 15.26 µs fine field.
- **Stamping latency**, the uncertainty in when the time was latched relative to the event: zero for a hardware capture on the event signal, up to milliseconds for a stamp taken in software.

Terms are combined either linearly (worst case) or as a root sum of squares (RSS) when they are independent and random. Drift is deterministic for a given unit, so linear addition is the safer choice when drift is not removed. The result is converted to a position error by multiplying by the speed of whatever the time stamp is used to locate.

**Worked example 9.2. Drift and synchronisation interval.** *Inputs.* Frequency offset 12 ppm nominal, 4 ppm one-sigma spread, 500 ppm failure case, clock-event threshold 1 s (`obdh.yaml`); ground limits on `time_since_sync_s` of 12 h yellow and 24 h red (manual 12 §4). *Method.* Drift per day = $y \times 86\,400$ s; time to a threshold = threshold / $y$. *Results.* Table 9.1: 1.04 s per day nominal, 0.35 to 1.73 s per day across ±2σ units, 43.2 s per day failed; the 1 s threshold is reached after 23.1 h nominal, 13.9 h at +2σ and 33.3 min failed. At the yellow limit the nominal clock is 0.52 s out, and at the red limit 1.04 s. *Check.* Stepping the simulator's own rule for one day gives 1.0368 s, identical to the closed form; manual 12 §5 quotes "roughly 1 second per day" and a three-day example of 3 s (computed: 3.11 s). *Interpretation.* The red limit coincides with the nominal clock crossing the 1 s event threshold, so a nominal unit synchronised once a day never raises a clock event. A +2σ unit crosses the threshold after 13.9 h, so the yellow limit at 12 h is the one that protects it, and a sync once a shift (every 8 h) keeps every unit within ±2σ below 0.58 s.

**Worked example 9.3. Time-tag error budget for an imaging pass.** *Inputs.* Sub-satellite speed from $v = \sqrt{\mu/r}\,R_E/r$ with $\mu$ = 398 600.4 km³/s², $R_E$ = 6 371 km and $h$ = 513 km (`orbit.yaml`): orbital speed 7.61 km/s, ground-track speed 7.04 km/s, Earth rotation neglected. Ground sample distance (GSD) = $h \times$ pixel pitch / focal length = 513 km × 5.5 µm / 84.5 mm = 33.4 m (`payload.yaml`). Clock terms: 12 ppm drift; ground correlation error 10 ms and GPS PPS error 1 µs (assumptions); quantisation 7.63 µs; software stamping latency 1 ms (assumption, for an image line time stamped by the payload controller on an interrupt). *Method.* Linear sum of the four terms for five clock states; along-track error = time error × 7.04 km/s; express it in GSD. *Result.* Table 9.3.

**Table 9.3** — Time-tag error budget for an EOSAT-1 image, linear sum of terms (`analysis/ch09_clock_budget.py`).

| Clock state at image time | Reference | Drift | Total time error | Along-track error | In GSD |
|---|---|---|---|---|---|
| GPS-disciplined | 1 µs | 0 | 1.01 ms | 7.1 m | 0.21 |
| GPS holdover, 10 min | 1 µs | 7.2 ms | 8.21 ms | 57.8 m | 1.73 |
| Ground set 8 h earlier | 10 ms | 345.6 ms | 356.6 ms | 2 511 m | 75 |
| Ground set 24 h earlier | 10 ms | 1 037 ms | 1 048 ms | 7 379 m | 221 |
| Ground set, drift removed on the ground by correlation | 17.1 ms residual | 0 | 18.1 ms | 127 m | 3.8 |

*[Source: inputs from `orbit.yaml`, `payload.yaml`, `obdh.yaml`; assumptions as stated.]*

*Checks.* One GSD of along-track error corresponds to a clock error of 33.4 m / 7.04 km/s = 4.74 ms. At 12 ppm a free-running clock accumulates that error in 395 s, which agrees with the 10-minute holdover row exceeding one GSD. The dimensional check is direct: seconds of time error times metres per second of ground speed gives metres. The residual in the last row is the 10 ms correlation error plus the frequency-estimate error of 0.164 ppm (two 10 ms points 24 h apart, combined as $\sqrt{2} \times 10$ ms) applied over 12 h, the worst case midway between two daily correlation points.

*Interpretation.* With GPS discipline, the time stamp places an image line to a fifth of a pixel, and the 1 ms software stamping latency is the largest term; latching the line-start signal in the payload FPGA's hardware against a PPS-aligned counter would remove it. Without GPS, the on-board clock alone puts the image kilometres out, and even the best ground correction leaves about four pixels. Time-tagged commands behave the same way. An imaging activity planned on ground time and uploaded with a correlation that is a day old fires early by the 1.04 s the clock has gained (manual 12 §10), and the 60 km commanded strip (`payload.yaml`) starts 7.3 km early.

> **S6-DR-17. No time requirement supports image geolocation.** EOSAT-1 defines no geolocation accuracy and no time-tag accuracy for payload data. Table 9.3 shows that the configuration meets one GSD of timing error only while `time_ref` = GPS, and only for the first 395 s of any holdover. Options: (a) state an image time-tag requirement, for example 4.7 ms (one GSD), and make `time_ref` = GPS a precondition of imaging in the planner, with a holdover limit of about five minutes; (b) accept ground post-correction and a geolocation error of about 130 m, which is adequate for ocean-colour mapping at kilometre scales; (c) fit a better oscillator, which reduces holdover drift but does not fix the reference error of a ground-only service. S6 recommends (a) for the image time stamps and notes that P1, *Optical Payloads*, owns the geolocation requirement. The finding is entered in Appendix E.

---

## 9.5 Clock anomalies seen from the ground

The spacecraft cannot measure its own clock error; only the ground can, by correlation (manual 12 §9). The operator's view of the clock is therefore four quantities in HK SID 4 at an 8 s interval: the coarse and fine CUC (`obc_time`, 0x0309, and `obc_time_fine`, 0x0A12), the reference state `time_ref` (0x0A13) and `time_since_sync_s` (0x0A14). Read together with the uptime and reboot count, they distinguish the following situations.

**The clock reads a date in 2000.** `time_ref` = NONE, a small uptime and a reboot count that has just incremented. The bootloader has reset the clock to the epoch (manual 12 §8). The epoch itself is correct. The clock must be re-set once the application image is running, because SET_TIME is rejected in the bootloader.

**The offset grows steadily at about a second a day.** `time_ref` = GROUND or HOLDOVER and `time_since_sync_s` growing. This is the healthy oscillator. The operator compares the offset with `time_since_sync_s` to confirm the rate: 3 s after three days is a 12 ppm clock, and the same 3 s ten minutes after a sync is not (manual 12 §5).

**The offset grows about forty times faster.** A degraded oscillator. Two correlation points tell the operator the rate; Problem 9.7 works one. The response is an anomaly report and a shorter synchronisation interval or a switch to the redundant OBC (O1, Chapter 18).

**`time_ref` has flipped to HOLDOVER.** Event 0x030E and `aocs.gps_fix` below 2: the GPS receiver has lost its fix. Drift resumes, and the operator plans for the 5 s jump limit if the outage may be long.

**Time-tagged activities fired early or late.** A clock error at execution, compared with the correlation used at upload. The remedy is a sync before the plan matters; the planner deliberately does not pre-compensate (manual 12 §10).

Two cross-checks catch faults in the time service itself. The TM(9,2) time report and the coarse CUC in SID 4 carry the same clock by different routes, and a disagreement larger than the SID 4 interval means two software paths disagree about the clock. And the received packet's header time compared with the ground reception time, after light-time correction, gives the offset independently of anything the spacecraft reports about itself.

---

## Summary

The on-board clock is a quartz oscillator and a counter, and its error after a setting is an offset left by the setting, a term growing with the frequency offset, a term growing with the square of time from ageing, and a random part described by the Allan deviation. For EOSAT-1's 12 ppm TCXO the frequency-offset term dominates: 1.04 s per day nominally, 43.2 s per day when the oscillator fails. Time is carried as a 4 + 2-octet CUC from a 2000 epoch, with 15.26 µs resolution and a rollover in 2136; the epoch is UTC noon counted in calendar seconds, which differs from J2000.0 and from a TAI count (finding S6-DR-16). Ground correlation, corrected for a light time of 1.7 to 7.0 ms, sets or models the clock; GPS discipline holds it to true time while the fix lasts; holdover lets it drift again. A synchronisation interval of a shift keeps every unit within ±2σ below 0.58 s. An imaging time-tag budget shows that only GPS-disciplined time places an image line within one ground sample, and that no EOSAT-1 requirement asks for it yet (finding S6-DR-17).

---

## Problems

**9.1** A technology-demonstration CubeSat uses a 3 + 1-octet CUC; a deep-space probe uses 4 + 3 octets. For each, give the resolution and the span of the coarse field.
*Answer:* 3 + 1: 3.906 ms and 194.2 days; 4 + 3: 59.6 ns and 136.1 years.

**9.2** EOSAT-1 misses its ground passes for three days with no GPS fix. What is the clock offset at the end of the outage for the nominal unit and for a unit at +2σ? Does either reach the 5 s SAFE_BOOT limit?
*Answer:* 3.11 s (12 ppm) and 5.18 s (20 ppm); the +2σ unit exceeds 5 s, so its first GPS sync triggers AOCS SAFE_BOOT.

**9.3** The on-board clock is 1 s fast when an image is taken. How far along track is the image placed if the time stamp is trusted, and how far is the spacecraft itself from its reported position?
*Answer:* 7.04 km on the ground (sub-satellite speed); 7.61 km in orbit (orbital speed).

**9.4** A future EOSAT-1 payload needs time stamps within 100 ms of true time. How long may the clock stay in holdover after losing GPS, for the nominal unit and for a +2σ unit, with no on-board frequency compensation?
*Answer:* 2.31 h and 1.39 h.

**9.5** A hex dump of a TM secondary header shows the T-field 3A 1B 2C 4D 80 00. Decode it against the EOSAT-1 epoch, using calendar seconds as the packet layer does.
*Answer:* Coarse 974 859 341 s, fine 0.5 s; 2030-11-22T14:15:41.5 UTC (calendar).

**9.6** If EOSAT-1 counted TAI seconds from 2000-01-01T12:00:00 UTC instead of calendar seconds, what coarse value would the instant T-0 (2026-08-20T12:00:00Z) carry, and why does it differ from the configured count?
*Answer:* 840 499 205 s against 840 499 200 s; five leap seconds were inserted between the two dates.

**9.7** Two correlation points, taken 2.0 h apart, give on-board clock offsets of +0.20 s and +2.45 s. Each point has a 10 ms error. What is the frequency offset and its uncertainty, and what do you conclude?
*Answer:* 312.5 ppm ± 1.96 ppm; far outside the 4 to 20 ppm ±2σ range, so the oscillator is degraded (the 500 ppm failure case is the configured example).

**9.8** The console shows on-board time on 1 January 2000 shortly after a pass in which a reboot was commanded. Explain what has happened, what the operator does next, and how large the jump of the first GPS sync will be if the reboot occurred at T-0.
*Answer:* The bootloader reset the clock to the epoch (`time_ref` = NONE). Boot the application image, then synchronise (LEOP-006 or NOM-008). The first GPS sync jumps about 26.6 years, far above 5 s, so AOCS goes to SAFE_BOOT, as manual 12 §7 expects.
