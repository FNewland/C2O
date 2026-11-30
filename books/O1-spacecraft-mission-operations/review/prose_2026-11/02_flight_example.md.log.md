# Prose rewrite log: 02_flight_example.md (agent P2a, 29 Nov 2026)

### Chapter 2 opening paragraph
- BEFORE: Before a controller can fly a spacecraft, they must know it the way a pilot knows an aircraft: not every bolt, but every system they can see, every switch they can throw and every way the machine can turn against them.
- AFTER: Before a controller can fly a spacecraft, they must know it the way a pilot knows an aircraft: every system they can see, every switch they can throw and every way the machine can turn against them, though not every bolt.

### 2.1.2 Redundancy
- BEFORE: Losing the magnetometer blinds the detumble law and magnetic momentum dumping, with no switch to fall back on; the response is to continue in a degraded attitude mode, not to recover.
- AFTER: Losing the magnetometer blinds the detumble law and magnetic momentum dumping, with no switch to fall back on; the only response is to continue in a degraded attitude mode.

### 2.3.1 What it is
- BEFORE: At the worst season and end of life the arrays generate 45.1 W averaged over an orbit and the nominal configuration draws 22.9 W: a comfortable margin for duty-cycled imaging, but not for continuous imaging, which draws 46.1 W and runs the battery down within a day.
- AFTER: At the worst season and end of life the arrays generate 45.1 W averaged over an orbit and the nominal configuration draws 22.9 W, which leaves a comfortable margin for duty-cycled imaging. Continuous imaging draws 46.1 W and runs the battery down within a day.

### 2.3.2 What you monitor
- BEFORE: The bus-voltage limits are not arbitrary. They coincide with the protection levels the spacecraft itself acts on, so that the alarm the operator sees and the action the spacecraft takes happen together.
- AFTER: The bus-voltage limits were set to coincide with the protection levels the spacecraft itself acts on, so that the alarm the operator sees and the action the spacecraft takes happen together.

### 2.3.2 What you monitor
- BEFORE: Note that the transmitter is shed before the wheels: a spacecraft deep in an under-voltage stops talking before it stops pointing.
- AFTER: The transmitter is shed before the wheels, so a spacecraft deep in an under-voltage loses its S-band downlink while it is still pointing.

### 2.4.3 What you monitor
- BEFORE: the payload needs much better than that, which is why imaging has its own tighter precondition (§2.8).
- AFTER: the payload needs much better than that, so imaging has its own tighter precondition (§2.8).

### 2.7.3 The UHF beacon
- BEFORE: The beacon is a second radio, not a mode of the first: 437.5 MHz in the amateur-satellite band,
- AFTER: The beacon is a separate, second radio: 437.5 MHz in the amateur-satellite band,

### 2.9.2 The spacecraft mode
- BEFORE: The spacecraft mode is derived, not commanded. It is the result of the mission phase, the fault-management latches and the payload state, so it can only be changed by changing one of those.
- AFTER: No command sets the spacecraft mode. It is derived from the mission phase, the fault-management latches and the payload state, so it can only be changed by changing one of those.

### 2.10.2 Eclipses
- BEFORE: The consequences are constant, not seasonal:
- AFTER: The consequences are the same in every season:

### 2.10.3 Passes
- BEFORE: The gaps matter as much as the passes.
- AFTER: The gaps between passes matter as well.

### 2.12 The telemetry rate ladder
- BEFORE: EOSAT-1 does not have a downlink rate; it has three.
- AFTER: EOSAT-1 has three downlink rates.

### 2.12.2 Why LOW is the routine rate
- BEFORE: SAFE is a lifeline for the boot loader, not an operations rate. LOW carries the real-time housekeeping at under a tenth of its capacity and can play back most of an orbit's stored housekeeping in a good pass; nothing is degraded about routine operations at LOW.
- AFTER: SAFE is kept as a lifeline for the boot loader. LOW carries the real-time housekeeping at under a tenth of its capacity and can play back most of an orbit's stored housekeeping in a good pass, so routine operations at LOW lose nothing.

### 2.12.4 Commanded and active
- BEFORE: A display that shows only the commanded rung turns a diagnosable condition into a mystery: the operator commanded HIGH,
- AFTER: A display that shows only the commanded rung hides the cause of the problem: the operator commanded HIGH,

### 2.12.5 Link margin and power at operations level
- BEFORE: the transmitter line draws 5 W at LOW and 11 W at HIGH, which is why the spacecraft returns to LOW after a dump.
- AFTER: the transmitter line draws 5 W at LOW and 11 W at HIGH, so the spacecraft returns to LOW after a dump.

