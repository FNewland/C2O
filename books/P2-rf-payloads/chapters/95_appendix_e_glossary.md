# Appendix E — Glossary and Acronyms

Table E.1 gives the terms as this book uses them. Where ECSS and NASA use different words for the same idea, both are given. A French edition of this glossary will follow the author's review, as for the other volumes of the series.

**Table E.1** — Glossary and acronyms.

| Term | Meaning |
|---|---|
| ADC | Analogue-to-digital converter. |
| ADS-B | Automatic Dependent Surveillance–Broadcast: aircraft broadcasting their own position and identity, on 1090 MHz in the 1090ES form (Chapter 7). |
| AIS | Automatic Identification System: ships broadcasting identity, position and voyage data on VHF maritime channels (Chapter 6). |
| Ambiguity (SAR) | A ghost of a bright target folded into the image from a neighbouring Doppler or range interval; avoided by the PRF limits and the minimum antenna area. |
| Antenna temperature | The noise temperature at the antenna terminal due to what the antenna sees: about 290 K for a VHF antenna viewing the Earth. |
| AOA | Angle of arrival. |
| Azimuth (SAR) | The along-track direction. |
| BAQ | Block-adaptive quantisation: lossy compression of raw SAR samples relative to a block's local scale. |
| BER, PER | Bit-error rate; packet-error rate. |
| Brightness temperature | The physical temperature of a black body that would emit the observed microwave power (Chapter 9). |
| BT | Bandwidth-time product of the Gaussian filter in GMSK; 0.4 for AIS in this book. |
| C/N, C/N₀ | Carrier-to-noise ratio in a bandwidth; carrier-to-noise-density ratio in dB-Hz. |
| Capture ratio | The power ratio by which a wanted burst must exceed an interfering one to be decoded; 10 dB in ITU-R M.2084. |
| CAPTURE, CALIBRATE, RECEIVE, STANDBY | Modes of the EOSAT-1/AIS payload (E7). |
| CDS | CubeSat Design Specification. |
| CIC | Cascaded integrator–comb filter, used for decimation (Chapter 5). |
| Collision (AIS) | Overlap of two bursts at the satellite receiver, from ships in different SOTDMA cells using the same slot. |
| COTS | Commercial off-the-shelf parts. |
| CPR | Compact position reporting, the position encoding of 1090ES. |
| CRC | Cyclic redundancy check; CRC-16 in AIS, CRC-24 in Mode S. |
| CRLB | Cramér–Rao lower bound on the variance of an unbiased estimator (Chapter 8). |
| DDC | Digital down-converter. |
| DDM | Delay-Doppler map, the GNSS-R observable (Chapter 11). |
| DF17 | Downlink format 17 of Mode S, the extended squitter. |
| Design-review finding | A problem in the EOSAT-1 baseline or the volume's extensions exposed by analysis, with options and a recommendation; numbered P2-DR-nn (Appendix F). |
| Differential detector | A demodulator that decides each bit from the phase change between consecutive bits, tolerant of carrier phase and small frequency errors. |
| Doppler rate | The rate of change of Doppler shift; largest at closest approach. |
| E1–E7 | The EOSAT-1/AIS extensions of this volume (Chapter 1, Table 1.3). |
| EESS | Earth exploration-satellite service (ITU), active or passive. |
| EIRP | Equivalent isotropically radiated power. |
| EMC | Electromagnetic compatibility. |
| ENOB | Effective number of bits of an ADC. |
| ENR | Excess noise ratio of a noise source, relative to 290 K. |
| EOSAT-1 | The series' 6U Earth-observation CubeSat at 513 km, flown on the open simulator. |
| EOSAT-1/AIS | This volume's design-study variant: EOSAT-1 hosting an AIS receiver. |
| FDIR | Failure detection, isolation and recovery. |
| FDOA, TDOA | Frequency and time difference of arrival between two receivers (Chapter 8). |
| Footprint | The area of the Earth's surface in view of the satellite above a given elevation. |
| FPGA | Field-programmable gate array. |
| Friis formula | The cascade formula for noise temperature; also the free-space transmission formula. |
| Front end | Everything between the antenna and the converter: filters, LNA, mixers. |
| Garbling | Overlap of Mode S frames at the receiver (Chapter 7). |
| GEVS | NASA Goddard General Environmental Verification Standard. |
| GMSK | Gaussian minimum-shift keying. |
| GNSS-R, GNSS-RO | GNSS reflectometry; GNSS radio occultation. |
| HIGH, LOW, SAFE | Rungs of EOSAT-1's S-band downlink: 128, 16 and 1 kbit/s. |
| HK | Housekeeping telemetry. |
| IIP3, OIP3 | Input- and output-referred third-order intercept points. |
| IM3 | Third-order intermodulation product. |
| Incidence angle | Angle between the radar line of sight and the local vertical at the ground. |
| IQ | In-phase and quadrature components of a complex baseband signal. |
| Isoflux | A pattern whose gain rises towards the edge of coverage to equalise received power (Chapter 3). |
| LNA | Low-noise amplifier. |
| Load shed | Automatic switching off of power lines when the bus voltage falls; `rf_payload` is first in the EOSAT-1/AIS order. |
| Message 27 | The AIS long-range position report designed for satellite reception. |
| MMSI | Maritime Mobile Service Identity. |
| Multipactor | Resonant secondary-electron discharge in vacuum between surfaces carrying RF (Chapter 13). |
| NESZ | Noise-equivalent sigma zero of a SAR. |
| NEΔT | Noise-equivalent temperature difference of a radiometer. |
| Noise figure | $10\log_{10}F$, with noise factor $F = 1 + T_e/290$ K. |
| NRZI | Non-return-to-zero inverted coding: a 0 changes the level, a 1 keeps it (AIS, HDLC). |
| P1dB | 1 dB compression point. |
| PPM | Pulse-position modulation (1090ES). |
| PRF | Pulse repetition frequency. |
| Protoflight | A model philosophy in which the flight unit is tested at levels between qualification and acceptance (ECSS); NASA uses the same term. |
| PUS | ECSS Packet Utilisation Standard. |
| RCS | Radar cross-section. |
| Receiver of opportunity | A payload that receives signals transmitted by others for their own purposes. |
| Return loss | The ratio of incident to reflected power at a port, in dB. |
| RFI | Radio-frequency interference. |
| RSSSA | Canada's Remote Sensing Space Systems Act. |
| SAR | Synthetic aperture radar. |
| SDR | Software-defined radio. |
| SEU, SEL | Single-event upset; single-event latch-up. |
| SFDR | Spurious-free dynamic range. |
| SID | Structure identifier of a housekeeping packet. |
| Slant range | Distance from the satellite to a point on the ground. |
| SOTDMA | Self-organised time-division multiple access, the AIS slot-reservation scheme. |
| Stripmap | SAR mode with a fixed beam sweeping along the track. |
| System noise temperature | Antenna temperature plus the receiver's noise temperature referred to the antenna terminal. |
| T/R module | Transmit/receive module of a phased array. |
| TADI, T/A/R/I | Verification methods: NASA test, analysis, demonstration, inspection; ECSS test, analysis, review of design, inspection. |
| Take (SAR) | One continuous imaging window. |
| TCXO | Temperature-compensated crystal oscillator. |
| TLE | Two-line element set; EOSAT-1's is in `orbit.yaml`. |
| TT&C | Telemetry, tracking and command. |
| TVAC | Thermal-vacuum test. |
| Verification control document | The record that tracks each requirement to the evidence that closes it (ECSS). |
| Y-factor | Ratio of output noise powers with a noise source on and off (Chapter 14). |
