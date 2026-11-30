# CTG-022: CAN Bus Failure Isolation (RETIRED)

**Category:** Contingency
**Status:** RETIRED 2026-11-28 (author ruling 11, Book 2 baseline) --- superseded by CTG-017
**Position Lead:** FDIR / Systems

## Retirement notice
This card is retired and must not be flown. It was a near-duplicate of CTG-017
(Bus Failure Switchover), and the two cards had drifted apart. CTG-017 is the
canonical procedure for a CAN bus failure: diagnosis from `obdh.can_bus_status`,
`OBC_SELECT_BUS` to the healthy bus, and the subsystem check afterwards.

Use **CTG-017** (`contingency/bus_failure_switchover.md`) instead. Every
procedure and role card that pointed at CTG-022 now points at CTG-017.

This file is kept so that the identifier still resolves in the procedure index
and in older course material. It commands nothing; the index declares it
`advisory: true`, so the MCS does not offer it for execution. The former text
remains in the repository history.
