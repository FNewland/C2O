# Equipment picker: a part tried against the design before it is chosen

December 2026. Code: `design/packages/spacecdf-server/src/spacecdf_server/services/equipment_fit.py`, route `GET /api/studies/{study}/equipment/{domain}/fit`, shown in the equipment catalogue of the workbench (`design/frontend/src/workbench/EquipmentBrowser.tsx`). Tests: `design/tests/test_api/test_equipment_fit_api.py`.

## What it does

Each catalogue part of the open domain gets a status against the parts the study already holds:

| Status | Meaning |
|---|---|
| Fits | No check got worse |
| Fits with a caution | A check that passed now warns |
| Cannot tell | A check could not be made because data are missing, or the part's mechanical data are class defaults |
| Conflict | A check that was not failing now fails |
| In the design | The part is already chosen |

Clicking the status lists the reasons. A part with a conflict can still be added ("+ Add anyway"); the conflict then shows in the stack builder and the compliance matrix until something else changes. Reading the status writes nothing.

## How the status is made

No new rule was written. The candidate is put into a copy of the study's elements and the copy goes through the checks the design already runs. The status is the difference from the design as it is now.

- **Stack builder** (`services/stack_builder.py`): CDS envelope, stack height, collisions stowed and deployed, keep-outs, protrusion from the rail plane, centre of gravity, star-tracker view of the Earth.
- **Header pins** (`services/stack_gencube.py`, through the GenCube core): the PC/104 pins of the candidate against the boards of the stack and the backbone profile. A board with no pin table reads "Header pins not checked", never a fit.
- **Data bus** (`spacecdf_common.models.cubesat_standards.check_interface_compatibility`): no protocol in common with the on-board computer is a caution, because the unit may be hosted by another unit or need an interface board.
- **Supply voltage** (same function): no voltage in common with the power system is a conflict. Batteries, solar arrays and passive parts are left out of this check: a battery's voltage is the power system's input, not one of its output rails.

## Add or replace

When exactly one part of the candidate's category is already chosen, the candidate is tried in its place (a second on-board computer is rarely meant). Otherwise it is tried as one more part. `?mode=add` or `?mode=replace` forces either.

## Limits

- The candidate is placed by the stack builder's rule, on the current layout (the open proposal, else the approved layout, else the rule placement). Another position can change the result.
- Most catalogue parts have no GenCube part record yet, so their header pins read "not checked" until a pin table is defined or uploaded.
- The checks are those above. Thermal, link and power budgets are not part of this status; they keep their own pages.
- Ground equipment has no status.
