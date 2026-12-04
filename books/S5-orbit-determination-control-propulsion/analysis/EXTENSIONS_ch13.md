# EOSAT-1 values proposed in Chapters 13–16 (for the editor)

| Proposed ID | Quantity | Value | Reasoning | Status |
|---|---|---|---|---|
| X8 | Propellant management device of the EOSAT-1 tank | Elastomeric diaphragm, positive expulsion, no gas-side vent | `prop.yaml` defines tank volume, ullage and pressures but not how gas-free liquid reaches the outlet; a diaphragm is the common choice for small blowdown tanks and is compatible with the configured isothermal model. It decides whether the pressurant can be vented through the thruster at end of life (Ch 15, S5-DR-13) and the slosh behaviour (Ch 13). | `[EXTENSION]`; to be agreed with S1 (tank) and L2 (passivation) |
| X6 (update) | Pressure verification levels | Factors read from ECSS-E-ST-32-02C Rev.2 Table 4-1: tank (PV) proof 1.25 × MDP, burst 1.5 × MDP; lines < 38 mm 1.5 / 4.0; other components 1.5 / 2.5. MDP: not 22.0 bar as first proposed, but MEOP at the maximum predicted tank temperature (24.76 bar for a 50 °C case with 22.0 bar set at 20 °C), pending S2's hot case (S5-DR-11). Inhibit mapping: not latch A, latch B, FCV (parallel branches count as one), but EPS `prop` line switch, latch pair closed at launch, FCV (S5-DR-14). Leak acceptance: helium 1.3 × 10⁻⁶ scc/s for a 1 % pressurant allocation over 3 years [ASSUMPTION allocation]. | Replaces the "values to be read" placeholder of X6; supersedes the inhibit mapping |
| X-ch13-1 | Tank loading temperature for the 22.0 bar BOL pressure | 20 °C | Needed to relate pressure to temperature (MEOP, Ch 13 WE 13.4); not in the configuration | `[ASSUMPTION]`, loading procedure to set |
| X-ch13-2 | LMP-103S volumetric thermal expansion | 5 × 10⁻⁴ K⁻¹ | Between water and methanol; adds 0.5 bar at 50 °C | `[ASSUMPTION]`, supplier data to replace |

No configuration value changes. Chapter 14's NANO R3 what-if and Chapter 15's sail (X7) do not change EOSAT-1.
