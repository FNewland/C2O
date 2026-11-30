# Prose rewrite change log: ops_book/chapters/10_ground_stations.md

Agent P2b, 29 Nov 2026. Changes in document order. Each entry gives the full original and rewritten sentence(s).

### Learning objectives
- BEFORE: Vendor products and services named in this chapter are representative examples, not endorsements.
- AFTER: Vendor products and services are named in this chapter as representative examples; no endorsement is implied.

### 10.1.1 The EOSAT-1 network
- BEFORE: All five are real facilities, used here by their public locations; the antenna sizes and figures of merit are the simulator's configuration values for EOSAT-1, not the operators' published specifications.
- AFTER: All five are real facilities, used here by their public locations; the antenna sizes and figures of merit are the simulator's configuration values for EOSAT-1 and are not taken from the operators' published specifications.

### 10.2.2 Onboarding
- BEFORE: Spectrum licensing is the slow one, and it must start early in the project, not after launch.
- AFTER: Spectrum licensing is the slowest step, and it must start early in the project, long before launch.

### 10.3.2 Following the rate ladder
- BEFORE: Each step up the ladder costs link margin: about 12 dB from 1 to 16 kbit/s and about 10.5 dB from 16 to 128 kbit/s, because the energy per bit falls as the rate rises (9 dB of the second step is the rate; 1.5 dB is the high rung's weaker coding). That is why the high rung is reserved for the part of the pass above 10°, where the range is shorter and the margin larger.
- AFTER: Each step up the ladder costs link margin, because the energy per bit falls as the rate rises: about 12 dB from 1 to 16 kbit/s and about 10.5 dB from 16 to 128 kbit/s (9 dB of the second step is the rate; 1.5 dB is the high rung's weaker coding). The high rung is therefore reserved for the part of the pass above 10°, where the range is shorter and the margin larger.

### 10.3.3 The transmitter hold
- BEFORE: Two operational consequences follow. A pass that starts with no signal may only need a command to wake the transmitter; the card for no telemetry at pass start (CTG-019) is built around this, so that its early blind housekeeping request also keys the transmitter.
- AFTER: One operational consequence is that a pass that starts with no signal may only need a command to wake the transmitter; the card for no telemetry at pass start (CTG-019) is built around this, so that its early blind housekeeping request also keys the transmitter.

### 10.3.3 The transmitter hold
- BEFORE: And a long activity in a pass, such as a 330 s dump, must keep commanding at intervals shorter than 300 s.
- AFTER: Another is that a long activity in a pass, such as a 330 s dump, must keep commanding at intervals shorter than 300 s.

### 10.4.1 Overlapping passes and handover
- BEFORE: Overlap is useful. It lengthens the effective contact, and it lets a second station confirm that a problem seen at the first is not local. But it raises two questions the team must answer before the pass.
- AFTER: Overlap lengthens the effective contact and lets a second station check whether a problem seen at the first is local. It also raises two questions the team must answer before the pass.

### 10.4.2 Merging data from several stations
- BEFORE: Chapter 11 discusses how the archive handles this; the station point is that the station identity is kept with every packet.
- AFTER: Chapter 11 discusses how the archive handles this; on the station side, the station identity must be kept with every packet.

### 10.4.4 Volunteer networks: SatNOGS
- BEFORE: Its terms set its limits.
- AFTER: The network's terms set its limits.

### 10.4.4 Volunteer networks: SatNOGS
- BEFORE: The operational lesson applies to any mission: decide before launch whether volunteer reception is wanted, and license and document the beacon accordingly.
- AFTER: Any mission should decide before launch whether volunteer reception is wanted, and license and document the beacon accordingly.

### 10.5 Ground or spacecraft?
- BEFORE: When a pass goes silent, the first question is not "what is wrong with the spacecraft?" but "is anything wrong with the spacecraft at all?" Experience across agencies says that a silent spacecraft is more often a ground problem: wrong pointing, wrong frequency, wrong rate, a stale prediction, a failed amplifier at the station.
- AFTER: When a pass goes silent, the first question to ask is whether anything is wrong with the spacecraft at all.

### 10.5.1 The evidence
- BEFORE: No single symptom decides; the pattern does.
- AFTER: The decision rests on the pattern of symptoms rather than on any single one.

### 10.5.4 When the spacecraft stays silent
- BEFORE: Chapter 19 treats it. The ground-station point is that the campaign needs every receiver the team can reach, which is one more reason to arrange commercial and volunteer support before launch rather than during an emergency.
- AFTER: Chapter 19 treats it. For the ground stations, the campaign needs every receiver the team can reach, which is one more reason to arrange commercial and volunteer support before launch rather than during an emergency.

### 10.6 The radio link at operations level
- BEFORE: The operator does not design the link. The operator reads it, chooses among the configurations it allows, and recognises when it is failing.
- AFTER: The link is designed before launch; the operator reads it, chooses among the configurations it allows, and recognises when it is failing.

### 10.6 The radio link at operations level
- BEFORE: A margin that falls steadily through a pass that should be rising points to pointing, not to the spacecraft.
- AFTER: A margin that falls steadily through a pass where it should be rising points to a pointing error rather than to the spacecraft.

### 10.6 The radio link at operations level
- BEFORE: The rule behind both numbers is the same: a downlink that might fail half way is worth less than a downlink postponed to a better pass, because a half-dumped product must be resumed later and the pass time spent on it is lost.
- AFTER: Both numbers follow from the judgement that a downlink that might fail half way is worth less than a downlink postponed to a better pass, because a half-dumped product must be resumed later and the pass time spent on it is lost.
