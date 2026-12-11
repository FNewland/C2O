# The seven positions, the two teams and the observer role

From week 7 the class works as two operations teams, **Garnet** and **Grey**. Each team staffs the seven positions of the EOSAT-1 control room.

| Position | Watches | Typical calls |
|---|---|---|
| Flight Director | The pass plan, the clock, the whole team | Go/no-go polls; decisions when positions disagree |
| Power and Thermal | Bus voltage, battery, array currents, temperatures, heaters | "Bus voltage, with its value and trend" |
| Flight Dynamics (AOCS) | Rates, attitude mode, sensors, wheels, orbit | "Body rates, with values, and the attitude mode" |
| TT&C | Ground station, lock, link margin, data rate | "Acquisition of signal, carrier lock, telemetry flowing" |
| Payload Operations | Instrument power, cooler, focal-plane temperature, images | "Payload off, as expected for this card" |
| FDIR / Systems | Events, on-board computer, time, command verification | "Command accepted, execution complete" |
| Propulsion | Thruster line, tank, firing conditions | "Propulsion line off, as expected" |

## Sharing a position

A position may have two or three operators. Agree before each pass who commands, who reads telemetry aloud, and who keeps the log. Swap between passes.

## Observers

Each position also has observers, normally from the other team. An observer sees what the operator sees and cannot command. The observer's job is to attach timed comments to what happens. A useful comment gives the time, what happened, what the operator did, and the effect. Comments go to an observation log, which the observer exports and submits.

Observers do not speak on the loop and do not prompt the operators.

## On the voice loop

- Say who you are calling, then who you are: "Flight, TT&C."
- Give values with units.
- Answer a poll with "go" or "no-go", and with the reason if it is "no-go".
