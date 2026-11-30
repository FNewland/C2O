# Book 2 figure map (agent FG)

Generated 28–29 Nov 2026 against the chapter files as they stood at the end of FG's run (agent E1 was editing them in parallel; line numbers drift, so match on the figure number and caption). 41 drawn figures + 1 screenshot composite (6.2) + 1 photo slot (Ch 4).

## How to insert

For each drawn figure, put the image line **immediately above** the `**Figure N.M** — …` caption line, with one blank line between them, exactly as Book 1 does:

```
![alt text](figures/out/fig_b2_NN_M_name.png)

**Figure N.M** — caption …
```

The `<!-- FIG: … -->` comment can be deleted once the image is in (or kept; the build ignores comments).

**Path convention.** `build_ops.py` renders with `base_url = design/docs/ops_book/` (`HTML(string=…, base_url=str(HERE) + "/")`), so `figures/out/<name>.png` resolves from there. Checked: a test render with that base URL loads the PNG and scales it to the text width. Book 1 uses `../assets/figures/…` only because its base is `docs/oer/`.

**French.** Every figure has a French twin `figures/out/<name>_fr.png`. `build_ops.py` has **no** equivalent of Book 1's `_prefer_fr_figures()` (build_oer.py, line ~530), so either (a) the French chapters in `fr/chapters/` use the `_fr.png` paths directly, or (b) the lead ports `_prefer_fr_figures()` into `build_ops.py` (about 20 lines; it swaps any `<img src=".../x.png">` for `x_fr.png` when the file exists). Option (b) lets the French chapters keep the same image lines as the English.

**Regenerating.** `cd design/docs/ops_book/figures && python3 make_all_b2.py` (EN + FR, 82 runs, about 2 min). Figure 8.2 runs the simulator's own planner, so `sim/` must be present. Each run writes `out/checks/<name>[_fr].json` (smallest printed text, overlaps, text out of boxes).

## Drawn figures

| Ch file | Fig | Caption (as in the chapter, first words) | Script | EN | FR |
|---|---|---|---|---|---|
| `01_design_to_operations.md` (caption line 62) | 1.1 | The operations lifecycle. Preparation starts in Phase D, long before launch; LEOP and comm… | `figures/fig_b2_01_1_ops_lifecycle.py` | `figures/out/fig_b2_01_1_ops_lifecycle.png` | `figures/out/fig_b2_01_1_ops_lifecycle_fr.png` |
| `02_flight_example.md` (caption line 59) | 2.1 | EOSAT-1 in its nominal attitude, with the body axes and the units an operator commands. Th… | `figures/fig_b2_02_1_eosat1_axes.py` | `figures/out/fig_b2_02_1_eosat1_axes.png` | `figures/out/fig_b2_02_1_eosat1_axes_fr.png` |
| `02_flight_example.md` (caption line 403) | 2.2 | The three levels of EOSAT-1 modes. The mission phase advances by itself to LEOP and by gro… | `figures/fig_b2_02_2_mode_levels.py` | `figures/out/fig_b2_02_2_mode_levels.png` | `figures/out/fig_b2_02_2_mode_levels_fr.png` |
| `02_flight_example.md` (caption line 448) | 2.3 | One day of EOSAT-1 contacts and eclipses. Passes over the five stations are spread around … | `figures/fig_b2_02_3_contact_day.py` | `figures/out/fig_b2_02_3_contact_day.png` | `figures/out/fig_b2_02_3_contact_day_fr.png` |
| `02_flight_example.md` (caption line 480) | 2.4 | The EOSAT-1 ground segment. Five S-band stations connect the spacecraft to the operations … | `figures/fig_b2_02_4_ground_segment.py` | `figures/out/fig_b2_02_4_ground_segment.png` | `figures/out/fig_b2_02_4_ground_segment_fr.png` |
| `03_packets_services.md` (caption line 25) | 3.1 | The space-link layers for EOSAT-1. Operators work mostly at the top two layers, packets an… | `figures/fig_b2_03_1_link_layers.py` | `figures/out/fig_b2_03_1_link_layers.png` | `figures/out/fig_b2_03_1_link_layers_fr.png` |
| `03_packets_services.md` (caption line 253) | 3.2 | The life of a telecommand on EOSAT-1, from the card step to the confirmation in housekeepi… | `figures/fig_b2_03_2_tc_life.py` | `figures/out/fig_b2_03_2_tc_life.png` | `figures/out/fig_b2_03_2_tc_life_fr.png` |
| `03_packets_services.md` (caption line 379) | 3.3 | The EOSAT-1 clock offset over time (schematic). A ground-set clock drifts at about one sec… | `figures/fig_b2_03_3_clock_offset.py` | `figures/out/fig_b2_03_3_clock_offset.png` | `figures/out/fig_b2_03_3_clock_offset_fr.png` |
| `04_operations_centre.md` (caption line 57) | 4.1 | Generic floor plan of a mission operations centre: the main control room with consoles fac… | `figures/fig_b2_04_1_moc_layout.py` | `figures/out/fig_b2_04_1_moc_layout.png` | `figures/out/fig_b2_04_1_moc_layout_fr.png` |
| `04_operations_centre.md` (caption line 188) | 4.2 | The seven EOSAT-1 consoles and the eleven roles: each console drawn as a box with its comm… | `figures/fig_b2_04_2_consoles_roles.py` | `figures/out/fig_b2_04_2_consoles_roles.png` | `figures/out/fig_b2_04_2_consoles_roles_fr.png` |
| `04_operations_centre.md` (caption line 258) | 4.3 | Lines of authority in the EOSAT-1 operations centre. The Flight Director holds shift autho… | `figures/fig_b2_04_3_authority.py` | `figures/out/fig_b2_04_3_authority.png` | `figures/out/fig_b2_04_3_authority_fr.png` |
| `05_voice_loops.md` (caption line 81) | 5.1 | EOSAT-1 voice-loop map: the nine loops as horizontal bars, the seven consoles and the grou… | `figures/fig_b2_05_1_voice_loops.py` | `figures/out/fig_b2_05_1_voice_loops.png` | `figures/out/fig_b2_05_1_voice_loops_fr.png` |
| `05_voice_loops.md` (caption line 214) | 5.2 | Sequence of a GO/NO-GO poll: the owner's request, the FD's call to the polled positions, t… | `figures/fig_b2_05_2_gonogo_poll.py` | `figures/out/fig_b2_05_2_gonogo_poll.png` | `figures/out/fig_b2_05_2_gonogo_poll_fr.png` |
| `05_voice_loops.md` (caption line 331) | 5.3 | Timeline of an anomaly call-out: telemetry crosses the yellow limit, the on-board monitor … | `figures/fig_b2_05_3_anomaly_callout.py` | `figures/out/fig_b2_05_3_anomaly_callout.png` | `figures/out/fig_b2_05_3_anomaly_callout_fr.png` |
| `05_voice_loops.md` (caption line 423) | 5.4 | Shift handover on a pass timeline: the outgoing team's last pass, the handover in the gap … | `figures/fig_b2_05_4_handover.py` | `figures/out/fig_b2_05_4_handover.png` | `figures/out/fig_b2_05_4_handover_fr.png` |
| `06_mission_control_system.md` (caption line 56) | 6.1 | The telemetry processing chain of a mission control system: from the station's frames thro… | `figures/fig_b2_06_1_tm_chain.py` | `figures/out/fig_b2_06_1_tm_chain.png` | `figures/out/fig_b2_06_1_tm_chain_fr.png` |
| `06_mission_control_system.md` (caption line 211) | 6.3 | The four-level display hierarchy: overview, subsystem, unit and detail, with the questions… | `figures/fig_b2_06_3_display_hierarchy.py` | `figures/out/fig_b2_06_3_display_hierarchy.png` | `figures/out/fig_b2_06_3_display_hierarchy_fr.png` |
| `06_mission_control_system.md` (caption line 318) | 6.4 | Freshness bands for a parameter carried in a 60-second report: fresh until 54 s after the … | `figures/fig_b2_06_4_freshness.py` | `figures/out/fig_b2_06_4_freshness.png` | `figures/out/fig_b2_06_4_freshness_fr.png` |
| `06_mission_control_system.md` (caption line 353) | 6.5 | The alarm life cycle as a state diagram: a condition raises an unacknowledged active alarm… | `figures/fig_b2_06_5_alarm_states.py` | `figures/out/fig_b2_06_5_alarm_states.png` | `figures/out/fig_b2_06_5_alarm_states_fr.png` |
| `06_mission_control_system.md` (caption line 427) | 6.6 | The stages of telecommand verification: ground-side (built, released, uplinked), on-board … | `figures/fig_b2_06_6_tc_verification.py` | `figures/out/fig_b2_06_6_tc_verification.png` | `figures/out/fig_b2_06_6_tc_verification_fr.png` |
| `06_mission_control_system.md` (caption line 460) | 6.7 | Two-step commanding of an EOSAT-1 burn: the ground arm-then-execute action at the console,… | `figures/fig_b2_06_7_burn_two_step.py` | `figures/out/fig_b2_06_7_burn_two_step.png` | `figures/out/fig_b2_06_7_burn_two_step_fr.png` |
| `07_procedures.md` (caption line 186) | 7.1 | States of a procedure runner. A loaded procedure becomes ready when its preconditions hold… | `figures/fig_b2_07_1_runner_states.py` | `figures/out/fig_b2_07_1_runner_states.png` | `figures/out/fig_b2_07_1_runner_states_fr.png` |
| `07_procedures.md` (caption line 292) | 7.2 | The procedure lifecycle. A need for a new or changed procedure passes through drafting, ch… | `figures/fig_b2_07_2_procedure_lifecycle.py` | `figures/out/fig_b2_07_2_procedure_lifecycle.png` | `figures/out/fig_b2_07_2_procedure_lifecycle_fr.png` |
| `08_planning.md` (caption line 70) | 8.1 | The planning cycle. Long-term planning sets campaigns, seasons and budgets; medium-term pl… | `figures/fig_b2_08_1_planning_cycle.py` | `figures/out/fig_b2_08_1_planning_cycle.png` | `figures/out/fig_b2_08_1_planning_cycle_fr.png` |
| `08_planning.md` (caption line 158) | 8.2 | Resource timeline for one EOSAT-1 routine day. Eclipse and contact arcs are shown at the t… | `figures/fig_b2_08_2_resource_day.py` | `figures/out/fig_b2_08_2_resource_day.png` | `figures/out/fig_b2_08_2_resource_day_fr.png` |
| `08_planning.md` (caption line 184) | 8.3 | Pass-plan timeline for a high EOSAT-1 pass over Svalbard. Start-up and housekeeping occupy… | `figures/fig_b2_08_3_pass_plan.py` | `figures/out/fig_b2_08_3_pass_plan.png` | `figures/out/fig_b2_08_3_pass_plan_fr.png` |
| `08_planning.md` (caption line 286) | 8.4 | A daily planning cycle. The morning reviews what the spacecraft did overnight and receives… | `figures/fig_b2_08_4_daily_cycle.py` | `figures/out/fig_b2_08_4_daily_cycle.png` | `figures/out/fig_b2_08_4_daily_cycle_fr.png` |
| `09_flight_dynamics.md` (caption line 119) | 9.1 | Pass and eclipse geometry for one EOSAT-1 revolution, seen from above the North Pole. The … | `figures/fig_b2_09_1_pass_eclipse_polar.py` | `figures/out/fig_b2_09_1_pass_eclipse_polar.png` | `figures/out/fig_b2_09_1_pass_eclipse_polar_fr.png` |
| `09_flight_dynamics.md` (caption line 208) | 9.2 | Conjunction response flow. A conjunction data message is triaged, tracked through its upda… | `figures/fig_b2_09_2_conjunction_flow.py` | `figures/out/fig_b2_09_2_conjunction_flow.png` | `figures/out/fig_b2_09_2_conjunction_flow_fr.png` |
| `10_ground_stations.md` (caption line 44) | 10.1 | The EOSAT-1 ground network. Visibility footprints at a 5° mask for the five stations, two … | `figures/fig_b2_10_1_station_network.py` | `figures/out/fig_b2_10_1_station_network.png` | `figures/out/fig_b2_10_1_station_network_fr.png` |
| `10_ground_stations.md` (caption line 202) | 10.2 | Ground-versus-spacecraft triage for a silent pass. The ground segment is checked first; a … | `figures/fig_b2_10_2_silent_pass_triage.py` | `figures/out/fig_b2_10_2_silent_pass_triage.png` | `figures/out/fig_b2_10_2_silent_pass_triage_fr.png` |
| `11_archives_trending.md` (caption line 110) | 11.1 | From archive to trend. Real-time and stored telemetry, the command history and event logs … | `figures/fig_b2_11_1_archive_to_trend.py` | `figures/out/fig_b2_11_1_archive_to_trend.png` | `figures/out/fig_b2_11_1_archive_to_trend_fr.png` |
| `11_archives_trending.md` (caption line 258) | 11.2 | The lifecycle of an anomaly ticket. A ticket is opened at detection, moves through make-sa… | `figures/fig_b2_11_2_anomaly_ticket.py` | `figures/out/fig_b2_11_2_anomaly_ticket.png` | `figures/out/fig_b2_11_2_anomaly_ticket_fr.png` |
| `12_phases_readiness.md` (caption line 238) | 12.1 | The LEOP and commissioning card chains for EOSAT-1, in flight order. Each arrow carries th… | `figures/fig_b2_12_1_card_chains.py` | `figures/out/fig_b2_12_1_card_chains.png` | `figures/out/fig_b2_12_1_card_chains_fr.png` |
| `17_handling_anomalies.md` (caption line 82) | 17.1 | The anomaly method. Detection and making safe happen in the pass; diagnosis and recovery u… | `figures/fig_b2_17_1_anomaly_method.py` | `figures/out/fig_b2_17_1_anomaly_method.png` | `figures/out/fig_b2_17_1_anomaly_method_fr.png` |
| `17_handling_anomalies.md` (caption line 254) | 17.2 | EOSAT-1's power escalation ladder. Each rung broadens the response; the S-band transmitter… | `figures/fig_b2_17_2_power_ladder.py` | `figures/out/fig_b2_17_2_power_ladder.png` | `figures/out/fig_b2_17_2_power_ladder_fr.png` |
| `17_handling_anomalies.md` (caption line 362) | 17.3 | An illustrative EOSAT-1 cascade: a power fault in a contact gap appears on the ground as a… | `figures/fig_b2_17_3_cascade.py` | `figures/out/fig_b2_17_3_cascade.png` | `figures/out/fig_b2_17_3_cascade_fr.png` |
| `18_contingency_cards.md` (caption line 96) | 18.1 | The contingency set as a graph. Each arrow is a reference from one card to another; the ar… | `figures/fig_b2_18_1_contingency_graph.py` | `figures/out/fig_b2_18_1_contingency_graph.png` | `figures/out/fig_b2_18_1_contingency_graph_fr.png` |
| `19_emergencies_eol.md` (caption line 152) | 19.1 | The end-of-life timeline for a Canadian-licensed LEO satellite, from the end-of-life revie… | `figures/fig_b2_19_1_eol_timeline.py` | `figures/out/fig_b2_19_1_eol_timeline.png` | `figures/out/fig_b2_19_1_eol_timeline_fr.png` |
| `19_emergencies_eol.md` (caption line 196) | 19.2 | EOSAT-1's disposal: the perigee after each burn, and the residual lifetime before and afte… | `figures/fig_b2_19_2_disposal.py` | `figures/out/fig_b2_19_2_disposal.png` | `figures/out/fig_b2_19_2_disposal_fr.png` |
| `19_emergencies_eol.md` (caption line 272) | 19.3 | The end-of-life card chain, with the bypass used when the spacecraft can no longer lower i… | `figures/fig_b2_19_3_eol_chain.py` | `figures/out/fig_b2_19_3_eol_chain.png` | `figures/out/fig_b2_19_3_eol_chain_fr.png` |

## Image lines to insert (English chapters)

**Figure 1.1** (`01_design_to_operations.md`, above caption line 62):

    ![Timeline of the operations lifecycle from pre-launch preparation through LEOP, commissioning, routine operations and disposal, with reviews and card families.](figures/out/fig_b2_01_1_ops_lifecycle.png)

**Figure 2.1** (`02_flight_example.md`, above caption line 59):

    ![Isometric drawing of EOSAT-1 with body axes and the units an operator commands.](figures/out/fig_b2_02_1_eosat1_axes.png)

**Figure 2.2** (`02_flight_example.md`, above caption line 403):

    ![Three-level state diagram of EOSAT-1 mission phases, spacecraft mode word and AOCS modes.](figures/out/fig_b2_02_2_mode_levels.png)

**Figure 2.3** (`02_flight_example.md`, above caption line 448):

    ![Twenty-four-hour timeline of EOSAT-1 passes over five stations and eclipses, with the elevation profile of the highest pass.](figures/out/fig_b2_02_3_contact_day.png)

**Figure 2.4** (`02_flight_example.md`, above caption line 480):

    ![Block diagram of the EOSAT-1 ground segment: spacecraft, five stations, network and operations centre.](figures/out/fig_b2_02_4_ground_segment.png)

**Figure 3.1** (`03_packets_services.md`, above caption line 25):

    ![Five-layer space-link stack for EOSAT-1, from PUS services down to RF and modulation.](figures/out/fig_b2_03_1_link_layers.png)

**Figure 3.2** (`03_packets_services.md`, above caption line 253):

    ![Sequence diagram of one telecommand from card step to housekeeping confirmation.](figures/out/fig_b2_03_2_tc_life.png)

**Figure 3.3** (`03_packets_services.md`, above caption line 379):

    ![Schematic plot of on-board clock offset from UTC over three days: drift, correction, GPS, holdover and reboot.](figures/out/fig_b2_03_3_clock_offset.png)

**Figure 4.1** (`04_operations_centre.md`, above caption line 57):

    ![Generic floor plan of a mission operations centre with the main control room, support rooms and backup centre.](figures/out/fig_b2_04_1_moc_layout.png)

**Figure 4.2** (`04_operations_centre.md`, above caption line 188):

    ![The seven EOSAT-1 consoles with the roles seated at each and the support duties outside the commanding boundary.](figures/out/fig_b2_04_2_consoles_roles.png)

**Figure 4.3** (`04_operations_centre.md`, above caption line 258):

    ![Lines of authority from the Mission Manager and Flight Director to the six commanding consoles, with engineering support and on-board FDIR.](figures/out/fig_b2_04_3_authority.png)

**Figure 5.1** (`05_voice_loops.md`, above caption line 81):

    ![Matrix of the nine EOSAT-1 voice loops against the positions, showing talk and monitor rights and the state when the panel opens.](figures/out/fig_b2_05_1_voice_loops.png)

**Figure 5.2** (`05_voice_loops.md`, above caption line 214):

    ![Swimlane sequence of a GO/NO-GO poll with the branch for a no-go or hold.](figures/out/fig_b2_05_2_gonogo_poll.png)

**Figure 5.3** (`05_voice_loops.md`, above caption line 331):

    ![Timeline of an anomaly call-out: bus voltage crossing the yellow limit, the alarm, the voice exchange and the time to LOS.](figures/out/fig_b2_05_3_anomaly_callout.png)

**Figure 5.4** (`05_voice_loops.md`, above caption line 423):

    ![Three-hour pass timeline with outgoing and incoming shifts, the handover in a gap and the overlap period.](figures/out/fig_b2_05_4_handover.png)

**Figure 6.1** (`06_mission_control_system.md`, above caption line 56):

    ![Telemetry processing chain from station to displays, with the symptom of each failed stage and the archive.](figures/out/fig_b2_06_1_tm_chain.png)

**Figure 6.3** (`06_mission_control_system.md`, above caption line 211):

    ![Four-level display hierarchy as a pyramid: overview, subsystem, unit and detail.](figures/out/fig_b2_06_3_display_hierarchy.png)

**Figure 6.4** (`06_mission_control_system.md`, above caption line 318):

    ![Freshness bands for a 60-second report: fresh to 54 s, degraded to 90 s, stale beyond, with display treatments.](figures/out/fig_b2_06_4_freshness.png)

**Figure 6.5** (`06_mission_control_system.md`, above caption line 353):

    ![State diagram of the alarm life cycle with four states and the event-alarm path.](figures/out/fig_b2_06_5_alarm_states.png)

**Figure 6.6** (`06_mission_control_system.md`, above caption line 427):

    ![Ladder of telecommand verification stages from built to effect verified in telemetry, with failure reports.](figures/out/fig_b2_06_6_tc_verification.png)

**Figure 6.7** (`06_mission_control_system.md`, above caption line 460):

    ![Sequence diagram of two-step commanding of an EOSAT-1 burn: GO, load, arm and execute.](figures/out/fig_b2_06_7_burn_two_step.png)

**Figure 7.1** (`07_procedures.md`, above caption line 186):

    ![State diagram of a procedure runner.](figures/out/fig_b2_07_1_runner_states.png)

**Figure 7.2** (`07_procedures.md`, above caption line 292):

    ![Procedure lifecycle loop with the shortened path for an urgent in-flight change.](figures/out/fig_b2_07_2_procedure_lifecycle.png)

**Figure 8.1** (`08_planning.md`, above caption line 70):

    ![Planning cycle across long-, medium- and short-term horizons with feedback from execution.](figures/out/fig_b2_08_1_planning_cycle.png)

**Figure 8.2** (`08_planning.md`, above caption line 158):

    ![Twenty-four-hour resource timeline from the EOSAT-1 planner: eclipses, contacts, activities, state of charge and stored images.](figures/out/fig_b2_08_2_resource_day.png)

**Figure 8.3** (`08_planning.md`, above caption line 184):

    ![Pass-plan timeline for a Svalbard pass: elevation profile and activity bars from AOS to LOS.](figures/out/fig_b2_08_3_pass_plan.png)

**Figure 8.4** (`08_planning.md`, above caption line 286):

    ![Gantt chart of a daily planning cycle from the morning review to the daily report.](figures/out/fig_b2_08_4_daily_cycle.png)

**Figure 9.1** (`09_flight_dynamics.md`, above caption line 119):

    ![North and south polar views of one EOSAT-1 revolution with station visibility circles, eclipse arc and a Svalbard pass profile.](figures/out/fig_b2_09_1_pass_eclipse_polar.png)

**Figure 9.2** (`09_flight_dynamics.md`, above caption line 208):

    ![Flow chart of conjunction response from CDM to new ephemeris.](figures/out/fig_b2_09_2_conjunction_flow.png)

**Figure 10.1** (`10_ground_stations.md`, above caption line 44):

    ![North and south polar maps of the five EOSAT-1 stations with visibility footprints, passes per day and one day of ground track.](figures/out/fig_b2_10_1_station_network.png)

**Figure 10.2** (`10_ground_stations.md`, above caption line 202):

    ![Decision tree for ground-versus-spacecraft triage of a silent pass.](figures/out/fig_b2_10_2_silent_pass_triage.png)

**Figure 11.1** (`11_archives_trending.md`, above caption line 110):

    ![Archive-to-trend pipeline from telemetry, commands and events to trends and reports.](figures/out/fig_b2_11_1_archive_to_trend.png)

**Figure 11.2** (`11_archives_trending.md`, above caption line 258):

    ![State diagram of an anomaly ticket from detection to closure.](figures/out/fig_b2_11_2_anomaly_ticket.png)

**Figure 12.1** (`12_phases_readiness.md`, above caption line 238):

    ![LEOP and commissioning card chains in flight order with the hand-over state of each card and the phase polls.](figures/out/fig_b2_12_1_card_chains.png)

**Figure 17.1** (`17_handling_anomalies.md`, above caption line 82):

    ![The five-step anomaly method with feedback paths and time scales.](figures/out/fig_b2_17_1_anomaly_method.png)

**Figure 17.2** (`17_handling_anomalies.md`, above caption line 254):

    ![EOSAT-1 power escalation ladder on a state-of-charge and voltage scale with eleven rungs.](figures/out/fig_b2_17_2_power_ladder.png)

**Figure 17.3** (`17_handling_anomalies.md`, above caption line 362):

    ![Three-track timeline of an illustrative power cascade that appears on the ground as a silent pass.](figures/out/fig_b2_17_3_cascade.png)

**Figure 18.1** (`18_contingency_cards.md`, above caption line 96):

    ![Directed graph of the EOSAT-1 contingency cards by group, with edges to the emergency cards.](figures/out/fig_b2_18_1_contingency_graph.png)

**Figure 19.1** (`19_emergencies_eol.md`, above caption line 152):

    ![End-of-life timeline for a Canadian-licensed LEO satellite from the end-of-life review to re-entry.](figures/out/fig_b2_19_1_eol_timeline.png)

**Figure 19.2** (`19_emergencies_eol.md`, above caption line 196):

    ![Perigee after each disposal burn, and residual lifetime before and after disposal against the five- and 25-year limits.](figures/out/fig_b2_19_2_disposal.png)

**Figure 19.3** (`19_emergencies_eol.md`, above caption line 272):

    ![End-of-life card chain NOM-014, EOL-001, EOL-002, EOL-003, with the natural-decay bypass.](figures/out/fig_b2_19_3_eol_chain.png)


## Author to supply (not drawn; no screenshots or photos fabricated)

### Figure 6.2 — screenshot composite (`06_mission_control_system.md`, caption line 196)

Caption as in the chapter: "Four display types from the open EOSAT-1 MCS: (a) the spacecraft overview, with subsystems drawn grey when nominal and coloured only where attention is needed; (b) the power-flow mimic, showing arrays, battery, bus and loads with energy flow; (c) a parameter table with value, unit, limit state and age; (d) a time-series plot of state of charge through two eclipse cycles."

Author to supply four screenshots of the open SMO MCS (modern UI), English and French UI, captured at 1440 × 900 or larger and cropped to content. Shot list:

| Panel | Display | What must be visible | What must not be visible |
|---|---|---|---|
| (a) | Spacecraft overview (synoptic) | All subsystems grey (nominal) except one deliberately coloured item, so the "colour only where attention is needed" point shows; spacecraft header with mode word and phase | API paths, hex parameter IDs, function IDs, instructor menus or instructor-only elements, browser chrome |
| (b) | EPS power-flow mimic | Arrays, battery, bus and loads with flow arrows, in sunlight (arrays delivering) | same |
| (c) | A parameter table | Value, unit, limit state and age columns; one value dimmed with its age (degraded or stale, e.g. a TCS parameter more than 54 s old) and one "no data" / not-enabled cell | same; no raw hex IDs in any column |
| (d) | TRENDS plot of `eps.bat_soc` | About 3 h, so two eclipse cycles show as the charge/discharge sawtooth; axis labels readable | same |

Suggested names, so the build line is ready: `figures/out/fig_b2_06_2_mcs_composite.png` and `…_fr.png` (one composite per language, panels labelled (a)–(d), 300 dpi, 4.42 in wide). Once supplied, insert:

    ![Four displays from the open EOSAT-1 MCS: overview, power-flow mimic, parameter table and state-of-charge trend.](figures/out/fig_b2_06_2_mcs_composite.png)

Screenshots of the author's own software are permitted (BRIEF ruling 6). Check the smallest UI text in the composite at 4.42 in: at 1440 px wide scaled to 4.42 in, a 12 px UI font prints at about 2.6 pt, so either crop each panel tightly (two panels per row, about 700 px of UI each) or zoom the browser to 150–200 % before capturing. Body text of the UI cannot meet the 6.5 pt rule at full-screen width; the panels should be crops, not full screens.

### Photo slot — uOttawa-IBM Cyber Range (`04_operations_centre.md`, line 61)

Comment in the chapter: `<!-- PHOTO: cyber range — a wide view of the uOttawa-IBM Cyber Range room showing rows of consoles facing a shared wall display, ideally with the wall showing a ground track or overview picture; no identifiable faces needed. -->`

Author to supply his own photos (BRIEF ruling 6: "I took them"). Shot list, in order of preference:

1. **Wide view from the back of the room**, at standing eye height, showing the rows of consoles facing the shared wall display; the wall showing a ground track or the spacecraft overview (both are in the open MCS). Landscape, at least 3000 px wide, so it can be cropped to 4.42 in at 300 dpi (1326 px) with room to spare.
2. **Same view, people present but not identifiable** (backs of heads only), to show the room in use.
3. **Close-up of one console** with the voice-loop keyset or panel and the MCS display, for possible use in Chapter 5.

No identifiable faces; no screens showing personal data, logins, or instructor-only views; no institutional logos larger than incidental (BRIEF: no institutional branding in figures). Suggested file: `figures/photos/cyber_range_wide.jpg`; caption to be written by E1 (there is no `**Figure**` line for the photo yet), e.g. "**Figure 4.x** — The uOttawa-IBM Cyber Range set up as an operations room (photo: F. Newland, CC BY 4.0)". The figure numbering after 4.1 shifts if it becomes a numbered figure.

## Notes for the lead and E1 (captions and FIG notes vs what was drawn)

1. **Fig 5.1 caption** says "a filled marker where the position may talk, an open marker where it monitors by default". The configuration has two separate facts per cell (highest right; state when the panel opens), so the figure uses: filled = may talk; open = may monitor only; a square around the marker = the key is on when the panel opens (solid = talking, dashed = monitoring). Suggested caption wording: "…a filled marker where the position may talk, an open marker where it may only monitor, and a square where the key is on when the panel opens (solid: talk; dashed: monitor), and a hatched bar for the training-only loop…". The ground-station column shows the station's voice on the TT&C loop only, as Table 5.1 says; `voice_loops.yaml` also gives the SIM role player talk rights on every discipline loop, a training arrangement not drawn.
2. **Fig 9.1 caption** says "seen from above the North Pole". One revolution crosses both polar regions and two stations are Antarctic, so the figure shows a north-pole view and a south-pole view side by side. Suggested: "…seen from above the North Pole (left) and the South Pole (right)." Everything else in the caption holds (51 passes a day; eclipse arc on the night side, here from about 53° N to 71° S; Svalbard inset with 5° and 10° lines).
3. **Fig 18.1 FIG note** asks for the chains CTG-019 → CTG-003 → EMG-004 and CTG-010 → CTG-021 → CTG-011. Neither CTG-019 → CTG-003 nor CTG-021 → CTG-011 is an edge in Table 18.1. The figure is parsed from Table 18.1 at run time and emphasises three chains that do exist: CTG-020 → CTG-003 → EMG-004, CTG-010 → CTG-021 → EMG-003, CTG-002 → CTG-007 → EMG-005. If the prose names the FIG-note chains anywhere, it should use these.
4. **Fig 12.1 / phase 5.** The figure follows the cards (`next_card`) and Ch 12 Table 12.3: the phase-5 poll is at the end of LEOP-003, the last LEOP card. Ch 2 Table 2.8 says phase 5 is entered by "Ground declaration (end of LEOP-007)". One of the two chapter statements needs aligning (FG did not edit chapters).
5. **Fig 17.3 FIG note** says "CTG-024 / CTG-001 path"; §17.8.1 says the power console prepares CTG-001 and recovery uses CTG-009. The figure follows the prose (CTG-019, then CTG-001, CTG-009).
6. **Fig 2.3** shows the longest gap of the plotted day, 78.5 min, and labels the 48-h value, 79 min, as Ch 2's summary table and NUMBER_LOG quote (same gap definition as `scripts/number_log.py`). The prose "about 80 minutes" holds.
7. **Fig 8.2** is a real run of the simulator's planner (template `nominal_ops_day` at the epoch). Two features the caption should not contradict: the planner's SoC model reaches its 100 % ceiling late in the day (planner warning `SOC_CEILING_REACHED`, 5 of 51 pass intervals; labelled "planning model (conservative)"), and only two images are captured, so the store is empty after the second image dump; the later six dumps carry stored housekeeping. Suggested caption end: "…each dump at a high pass removes one while images remain."
8. **Fig 3.1** lists the services of Table 3.1 as it stood (1, 2, 3, 5, 6, 8, 9, 11, 12, 13, 15, 17, 18, 19, 20); the FIG note's list omitted 2 and 13. After the ECSS renumbering (ruling 1), update the string in `fig_b2_03_1_link_layers.py` and `i18n_fr_b2.py` if Table 3.1 changes.
9. **Fig 2.2** uses the configuration's 15° Sun-error threshold for COARSE_SUN → NOMINAL (`aocs.yaml`, as the chapter says); the simulator's `manual/02_aocs.md` §3.1 still says 10°. Simulator-side fix (ruling 3 backport list).
10. **Fig 2.1**: the magnetometer boom's face is not in the configuration, so it is drawn schematically and labelled "(schematic)"; the GPS antenna's position on +Z is indicative; coarse Sun sensor heads are drawn on the two visible faces, with the label "one on each face".
11. **Fig 4.2 caption** lists the flight dynamics specialist among duties "drawn outside the commanding boundary". Following Table 4.3 (support duty seated at Flight Dynamics (AOCS), plus an orbit-products workstation), the figure shows the specialist as a dashed (combined) role at that console and the workstation outside the boundary.
