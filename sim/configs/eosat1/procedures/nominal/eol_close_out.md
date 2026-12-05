# EOL-003: Disposal Reporting and Close-Out
**Subsystem:** Flight Director
**Phase:** END OF LIFE
**Revision:** 0.1 --- 2026-11-28 (from Book 2 card EOL-003 (author ruling 13, 2026-11-28); PUS numbers per ECSS-E-ST-70-41C)
**Approved:** Flight Operations Director

## Purpose
Report the disposal to every authority that licensed or registered EOSAT-1, close the archive and follow the orbit to re-entry.

## Entry State
EOL-002 end state — spacecraft silent, loss of signal confirmed at two passes.

## Prerequisites
- [ ] EOL-002 complete; time of last emission logged
- [ ] NOM-014 disposal data to hand: orbit, delta-V used, arcs flown, beam-on hours and iodine left on board
- [ ] EOL-001 and EOL-002 records to hand: final state of charge, wheels, lines, event-actions

## Procedure Steps

### Step 1 --- Record the end of operations
**Position:** Flight Director
**Action:** Log the decommissioning date and the time of the last emission; start the 60-day clock.
**Verify:** Log entry signed; deadline for Step 4 set

### Step 2 --- Final orbit and lifetime
**Position:** AOCS (FDYN)
**Action:** Flight dynamics fits the last orbit (GPS before silence) and predicts the residual lifetime at mean solar activity and at solar minimum, stating the method.
**Verify:** Residual lifetime < 5 years at solar minimum, or the shortfall stated

### Step 3 --- Notify the space situational awareness provider
**Position:** Flight Director
**Action:** Operations ended; no manoeuvre capability; last orbit; contact point for the remaining years.
**Verify:** Acknowledgement received

### Step 4 --- Final debris-mitigation report to ISED
**Position:** Flight Director
**Action:** Disposal manoeuvres, propellant residue, passivation state (battery, wheels, iodine reservoir unpowered), end of emissions, predicted re-entry, any residual risk.
**Verify:** Submitted within 60 calendar days of decommissioning; reference logged

### Step 5 --- Remote-sensing licence and registry
**Position:** Flight Director
**Action:** Confirm the remote-sensing authority holds the notice of discontinued operation; send the registry office the status change for the national register.
**Verify:** Both confirmations logged

### Step 6 --- Close the archive
**Position:** FDIR / Systems
**Action:** Telemetry archive, operations log, cards with redlines, anomaly records and the disposal report to the mission archive.
**Verify:** Archive closed and checksummed; owner named

### Step 7 --- Track to re-entry
**Position:** Flight Director
**Action:** Name an owner. Review the decay prediction at least yearly. After re-entry, notify ISED of the removal and give the registry office the date for the UN register.
**Verify:** Removal notice sent; card closed

## Abort, Hold and Branches
- **IF:** Any station reports a carrier from EOSAT-1 — log it, inform the FD, include it in the final report; do not command.

## Post-Conditions
- [ ] Final report filed with ISED; SSA provider, licensing and registry authorities informed
- [ ] Archive closed; tracking owner named until re-entry

**NEXT:** none — last card of the EOSAT-1 set
