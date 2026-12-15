# Appendix E — Glossary

Terms are defined as this book uses them. Where ECSS and NASA use different words for the same thing, both are given. Acronyms are expanded at their first use in each chapter and listed here.

**Acquisition.** The process by which a receiver finds and locks to a carrier whose frequency is uncertain by the Doppler shift and the oscillator errors. The acquisition range is the frequency span over which it succeeds; EOSAT-1's receiver is specified for ±60 kHz (E5).

**AGC (automatic gain control).** A loop that holds a receiver's signal level constant; its control voltage is a measure of input level. The EOSAT-1 ground AGC reading is defined as RSSI + 60 dB (`rfsim.yaml`).

**Allocation.** The entry in the ITU Table of Frequency Allocations (RR Article 5) that designates a band for one or more radio services. An assignment is an authorisation for a particular station to use a particular frequency.

**AM/AM, AM/PM.** The amplitude and phase transfer characteristics of a non-linear amplifier as functions of input amplitude.

**Amateur-satellite service.** A radiocommunication service for self-training, intercommunication and technical investigation by amateurs, without pecuniary interest (RR Nos. 1.56–1.57). Whether EOSAT-1's beacon may use it is extension E12.

**Antenna temperature.** The noise temperature presented at an antenna's terminals by the scene it sees, weighted by its pattern.

**AOS, LOS.** Acquisition and loss of signal: the start and end of a usable pass.

**ASM (attached sync marker).** The 32-bit pattern that marks the start of each CCSDS transfer frame.

**Axial ratio.** The ratio of the major to the minor axis of the polarisation ellipse; 0 dB is perfect circular polarisation.

**Balun.** A device that connects a balanced load (a dipole) to an unbalanced line (coaxial cable).

**BCH code.** A cyclic block code; CCSDS telecommand uses a modified BCH(63,56) code.

**Beacon.** On EOSAT-1, always the separate UHF transmitter that carries SID 11 at 437.5 MHz. The lowest S-band rung, once called BEACON, is the SAFE rung.

**BER, FER.** Bit error rate and frame error rate.

**Blocking.** Desensitisation of a receiver by a strong signal outside its channel, which compresses its front end.

**Boresight.** The direction of maximum gain of an antenna.

**BPSK, QPSK, OQPSK.** Binary, quaternary and offset-quaternary phase-shift keying.

**Burn wire.** A resistive wire or heater that melts or cuts a restraint to release a deployable.

**C/N₀.** Carrier-to-noise density ratio, in dB-Hz.

**CE, CS, RE, RS.** Conducted emission, conducted susceptibility, radiated emission and radiated susceptibility, the four EMC test families (MIL-STD-461G labels).

**CLTU (communications link transmission unit).** The coded telecommand data unit sent on the uplink (CCSDS 231).

**Coding gain.** The reduction in required $E_b/N_0$ that a code provides at a stated error rate. EOSAT-1 credits 7.5 dB for convolutional plus Reed–Solomon coding and 6.0 dB for Reed–Solomon alone.

**Coherent transponder.** A transponder whose downlink frequency is derived from the received uplink frequency by a fixed ratio (221/240 at S-band), enabling two-way Doppler and ranging. EOSAT-1 is non-coherent, with a ranging channel that gives two-way range and no two-way Doppler (E6).

**Compact range.** An antenna range in which a reflector converts a spherical wave into a plane wave over a quiet zone.

**Compatibility test.** A pre-launch test of the spacecraft's radio with the ground station's own modem, covering every mode the mission will use.

**Cosec law.** The approximation that atmospheric loss scales with the cosecant of elevation, used by EOSAT-1 below 30°.

**Coverage.** The fraction of directions or attitudes over which an antenna, or a set of antennas on a body, provides at least a stated gain.

**Cross-strapping.** Connecting redundant units so that either can work with either of the units it interfaces to.

**dBi, dBic.** Gain relative to an isotropic radiator, linearly or circularly polarised.

**Derating.** Operating a component below its rated limit to improve reliability (ECSS-Q-ST-30-11).

**Desensitisation (desense).** The loss of receiver sensitivity caused by interference, $10\log_{10}(1 + I/N)$ for noise-like interference.

**Diplexer.** A three-port filter network that lets a transmitter and a receiver at different frequencies share one antenna.

**Directivity.** The ratio of the radiation intensity in a direction to its average over all directions; gain is directivity times radiation efficiency.

**Doppler shift.** The change in received frequency caused by the range rate; up to ±51.5 kHz on EOSAT-1's downlink at 5°.

**Downlink, uplink.** Space-to-Earth and Earth-to-space links.

**$E_b/N_0$.** Energy per bit divided by noise power spectral density.

**EIRP (equivalent isotropically radiated power).** Transmitter power less feed loss plus antenna gain, in dBW. EOSAT-1's is 6.0 dBW at NOMINAL power with the 3.0 dBi budget gain.

**EM, PFM, QM, FM.** Engineering model, protoflight model, qualification model, flight model. EOSAT-1 has a PFM and avionics EMs, and no QM.

**EMC (electromagnetic compatibility).** The ability of equipment to operate in its electromagnetic environment without causing or suffering intolerable interference.

**EMISM (electromagnetic interference safety margin).** The ECSS term for the margin between a victim's susceptibility threshold and the interference it actually experiences.

**Emission designator.** The code of RR Appendix 1 that states necessary bandwidth and class of emission, for example 99K5 for a 99.5 kHz bandwidth followed by modulation characters.

**EVM (error vector magnitude).** The RMS difference between measured and ideal constellation points, as a fraction of the ideal amplitude.

**Far field.** The region far from an antenna where the field falls as $1/r$ and the pattern no longer depends on distance. This book's test rule is $r \ge \max(2D^2/\lambda, 10\lambda, 10D)$.

**FDIR.** Failure detection, isolation and recovery.

**Feed chain.** The cables, connectors, switches, filters and hybrids between the transceiver and the antenna.

**FSPL (free-space path loss).** $(4\pi d/\lambda)^2$; 165.79 dB for EOSAT-1's downlink at 5°.

**G/T.** Receiving figure of merit: antenna gain divided by system noise temperature, in dB/K.

**GFSK, GMSK.** Gaussian-filtered frequency-shift keying and minimum-shift keying, constant-envelope modulations.

**Ground plane.** A conducting surface under an antenna that acts as its image plane; for EOSAT-1's patches, the ±Z face panel.

**Harmonic.** An output at an integer multiple of a fundamental frequency.

**HPA, SSPA.** High-power amplifier (ground) and solid-state power amplifier (spacecraft).

**I/N.** Interference-to-noise ratio.

**IARU.** International Amateur Radio Union, which coordinates amateur-satellite frequencies.

**Implementation loss.** The budget line that collects losses of the real modem and feed against the ideal (2.0 dB on EOSAT-1, broken down in E4).

**Intermodulation.** Outputs at $m f_1 + n f_2$ produced when two or more signals pass through a non-linearity.

**ISED.** Innovation, Science and Economic Development Canada, the Canadian spectrum regulator.

**LDPC.** Low-density parity-check code.

**LISN.** Line impedance stabilisation network, used in conducted-emission tests.

**LNA.** Low-noise amplifier.

**Margin.** The amount by which the predicted performance exceeds the required performance, in dB.

**Mismatch loss.** Power lost by reflection at an impedance mismatch, $-10\log_{10}(1 - |\Gamma|^2)$.

**Multipactor.** A resonant secondary-electron discharge in vacuum between RF surfaces, a risk for high-power RF hardware.

**Near-field scanning.** Pattern measurement by sampling amplitude and phase close to the antenna and transforming to the far field.

**Necessary bandwidth.** The bandwidth just sufficient to transmit the information at the required rate and quality (RR Article 1); on EOSAT-1 taken as the occupied bandwidth of each rung.

**Noise figure.** The degradation of signal-to-noise ratio through a device, $10\log_{10}F$, with $F = 1 + T_e/T_0$.

**Non-coherent transceiver.** A transceiver whose downlink frequency is generated from its own reference, independent of the uplink.

**Occupied bandwidth.** The bandwidth containing 99 % of the emitted power; for SRRC shaping, $(1 + \alpha)R_s$.

**PA (power amplifier).** The final amplifier of the transmitter.

**Patch antenna.** A microstrip radiator: a metal patch on a dielectric substrate over a ground plane.

**PFD (power flux-density).** Power per unit area at a point, in dB(W/m²), limited at the Earth's surface by RR Article 21.

**Polarisation loss.** Loss from a mismatch between the polarisations of transmitting and receiving antennas.

**Preselector.** The first filter of a receiver, which passes its whole operating band.

**Protoflight.** A test approach in which the flight unit is tested at qualification levels for acceptance durations.

**Pseudo-randomiser.** A sequence added to the transmitted bits to ensure transitions for symbol synchronisation (mandatory in CCSDS 131.0-B-6).

**Quiet zone.** The region of an antenna range in which the incident field is uniform enough for measurement.

**Radiation resistance.** The part of an antenna's input resistance that accounts for radiated power; 73.1 Ω for a thin half-wave dipole.

**Rate ladder.** EOSAT-1's set of three downlink rates: SAFE 1 kbit/s, LOW 16 kbit/s, HIGH 128 kbit/s.

**Reed–Solomon code.** A non-binary block code; CCSDS uses RS(255,223).

**Return loss.** $-20\log_{10}|\Gamma|$, the ratio of incident to reflected power at a port.

**RHCP, LHCP.** Right-hand and left-hand circular polarisation.

**RSSI (received signal strength indicator).** A reported received level. In the EOSAT-1 telemetry it is EIRP − FSPL + 30 dBm, the level an isotropic antenna would receive at the station (Chapter 15).

**Rung.** One rate of the rate ladder, with its own modulation, coding and gates.

**Self-compatibility.** EMC between the units of one spacecraft.

**Sensitivity.** The lowest input level at which a receiver meets its error-rate requirement; −124.9 dBm at 4 kbit/s for EOSAT-1's design (E5), against a requirement of −120 dBm (Chapter 1, RF-08).

**SID.** Structure identifier of a housekeeping packet; SID 11 is EOSAT-1's beacon packet.

**SigMF.** Signal Metadata Format, an open format for recorded IQ samples.

**Slant range.** The distance from a ground station to the spacecraft.

**Spurious emission.** Emission outside the necessary bandwidth whose level can be reduced without affecting the information, including harmonics and intermodulation products.

**SRRC (square-root raised cosine).** The pulse-shaping filter used for EOSAT-1's PSK rungs, roll-off α = 0.35.

**Symbol rate.** The rate of channel symbols after coding; on EOSAT-1 2304, 36 856 and 73 713 sym/s for SAFE, LOW and HIGH.

**System noise temperature.** The total noise temperature of a receiving system referred to a stated point; 649 K at the EOSAT-1 receiver input (E5).

**Tape spring.** A curved metal strip that stores strain energy when flattened and rolled, used for deployable antennas.

**TCXO.** Temperature-compensated crystal oscillator.

**TT&C.** Telemetry, tracking and command.

**TVAC.** Thermal vacuum test.

**Turnaround ratio.** The ratio of downlink to uplink frequency in a coherent transponder; 240/221 at S-band.

**VSWR.** Voltage standing-wave ratio, $(1 + |\Gamma|)/(1 - |\Gamma|)$.
