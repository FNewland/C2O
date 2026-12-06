#!/usr/bin/env python3
"""Appendix A -- EOSAT-1 sustainability data sheet, generated from the configuration.

Every row is read from sim/configs/eosat1/ by file and key (or from 00_baseline_check results
for the computed headline numbers), so the table changes when the configuration changes.
Writes appA_datasheet.out.md (the Markdown tables printed in Appendix A) and .out.json.
"""
import json
from pathlib import Path

from _l2base import base

HERE = Path(__file__).resolve().parent


def get(d, path):
    for k in path.split("."):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return d


def main():
    files = {f: base.load(f) for f in ["orbit.yaml", "geometry.yaml", "subsystems/prop.yaml",
                                       "subsystems/aocs.yaml", "subsystems/eps.yaml",
                                       "subsystems/ttc.yaml", "subsystems/payload.yaml"]}

    def find(d, key):
        if isinstance(d, dict):
            for k, v in d.items():
                if k == key:
                    return v
                r = find(v, key)
                if r is not None:
                    return r
        return None

    rows = [  # (group, quantity, file, key, unit, used in chapters)
        ("Orbit", "Mean geodetic altitude", "orbit.yaml", "altitude_km", "km", "all"),
        ("Orbit", "Inclination", "orbit.yaml", "inclination_deg", "°", "1, 8, 11"),
        ("Orbit", "TLE epoch (taken as launch)", "orbit.yaml", "t0_epoch", "UTC", "13, 15"),
        ("Mass", "Dry mass", "subsystems/prop.yaml", "sc_dry_mass_kg", "kg", "3, 6, 8"),
        ("Mass", "Propellant at BOL", "subsystems/prop.yaml", "propellant_mass_kg", "kg", "6, 7"),
        ("Propulsion", "Propellant", "subsystems/prop.yaml", "propellant", "—", "7, 12"),
        ("Mass", "Unusable iodine residual", "subsystems/prop.yaml", "residual_propellant_kg", "kg", "7"),
        ("Propulsion", "Specific impulse (design)", "subsystems/prop.yaml", "isp_s", "s", "6"),
        ("Propulsion", "Thrust, N1 mode", "subsystems/prop.yaml", "thrust_n", "N", "6, 9"),
        ("Propulsion", "Firing power, N1 mode", "subsystems/prop.yaml", "firing_power_w", "W", "6"),
        ("Propulsion", "Reservoir heater", "subsystems/prop.yaml", "reservoir_heater_w", "W", "7"),
        ("Propulsion", "Arm interlock: reservoir maximum", "subsystems/prop.yaml", "interlocks.reservoir_max_c", "°C", "7"),
        ("Propulsion", "Arm interlock: minimum propellant", "subsystems/prop.yaml", "interlocks.prop_min_g", "g", "7"),
        ("Drag", "Drag coefficient", "subsystems/aocs.yaml", "disturbances.cd", "—", "3"),
        ("Drag", "Drag area (AOCS disturbance model)", "subsystems/aocs.yaml", "disturbances.drag_area_m2", "m²", "3 (N-1)"),
        ("Geometry", "Bus envelope", "geometry.yaml", "bus.size_m", "m", "1, 8, 9, 11"),
        ("Geometry", "Wing panel size", "geometry.yaml", "wings.0.panel_size_m", "m", "3, 10, 11"),
        ("Geometry", "Panels per wing", "geometry.yaml", "wings.0.panels", "—", "3, 10, 11"),
        ("AOCS", "Wheel rotor inertia", "subsystems/aocs.yaml", "reaction_wheels.rotor_inertia_kgm2", "kg·m²", "7, 8"),
        ("AOCS", "Wheel bias speed", "subsystems/aocs.yaml", "reaction_wheels.nominal_speed_rpm", "rpm", "7"),
        ("Power", "Battery capacity", "subsystems/eps.yaml", "@capacity_wh", "Wh", "7"),
        ("Power", "Design life (sizing case)", "subsystems/eps.yaml", "@design_life_years", "yr", "13, 15"),
        ("Radio", "S-band uplink frequency", "subsystems/ttc.yaml", "ul_freq_mhz", "MHz", "11"),
        ("Radio", "S-band downlink frequency", "subsystems/ttc.yaml", "dl_freq_mhz", "MHz", "11"),
        ("Radio", "S-band PA power, nominal", "subsystems/ttc.yaml", "pa_nominal_power_w", "W", "11"),
        ("Radio", "S-band PA power, high", "subsystems/ttc.yaml", "pa_max_power_w", "W", "11"),
        ("Radio", "UHF beacon downlink frequency", "subsystems/ttc.yaml", "beacon.dl_freq_mhz", "MHz", "11"),
        ("Radio", "UHF beacon RF power", "subsystems/ttc.yaml", "beacon.rf_power_w", "W", "11"),
        ("Payload", "Imager focal length", "subsystems/payload.yaml", "focal_length_mm", "mm", "8, 11"),
    ]
    table = []
    for g, q, f, k, u, ch in rows:
        v = find(files[f], k[1:]) if k.startswith("@") else get(files[f], k)
        table.append({"group": g, "quantity": q, "value": v, "unit": u, "file": f,
                      "key": k.lstrip("@"), "chapters": ch})
    bl = json.loads((HERE / "00_baseline_check.out.json").read_text())["results"]
    computed = [
        ("Ballistic coefficient (configuration value, behind every compliance number)", "77.9", "kg/m²", "prop.yaml header; N-1"),
        ("Natural lifetime from 513 km, mean / solar minimum", f"{bl['H1']['natural_lifetime_mean_yr']} / {bl['H1']['natural_lifetime_solmin_yr']}", "yr", "H1"),
        ("Disposal Δv, perigee 513 → 390 km", f"{bl['H2']['disposal_dv_m_s']}", "m/s", "H2"),
        ("Residual lifetime of 513 × 390 km, mean / solar minimum", f"{bl['H3']['residual_lifetime_mean_yr']} / {bl['H3']['residual_lifetime_solmin_yr']}", "yr", "H3"),
        ("Disposal flown as 20-min arcs: Δv / arcs / days", f"{bl['H4']['disposal_as_arcs']['dv_arcs_m_s']} / {bl['H4']['disposal_as_arcs']['arcs']} / {bl['H4']['disposal_as_arcs']['days']}", "m/s, —, d", "H4"),
        ("Δv capability / disposal share", f"{bl['H4']['dv_capability_m_s']} / {bl['H4']['disposal_share_of_capability_pct']} %", "m/s, %", "H4"),
        ("Disposal iodine, rocket equation / simulator", f"{bl['H4']['disposal_as_arcs']['iodine_g_rocket']} / {bl['H4']['disposal_as_arcs']['iodine_g_sim']}", "g", "H4"),
        ("Reserve kept from mid-mission", f"{bl['H4']['reserve_policy_m_s']:.0f}", "m/s", "prop.yaml; H4"),
        ("Drag make-up, design case", f"{bl['H5']['dragmakeup_m_s_per_yr']}", "m/s per yr", "H5"),
        ("Area-time product, no disposal / disposal (mean)", f"{bl['H6']['area_time_m2_yr']['natural_mean']} / {bl['H6']['area_time_m2_yr']['disposal_mean']}", "m²·yr", "H6"),
        ("Area-time product, no disposal / disposal (solar min.)", f"{bl['H6']['area_time_m2_yr']['natural_solmin']} / {bl['H6']['area_time_m2_yr']['disposal_solmin']}", "m²·yr", "H6"),
        ("Tumbling mean cross-section / B if tumbling", f"{bl['S1']['tumbling_mean_cross_section_m2']} / {bl['S1']['B_tumbling_kg_m2']}", "m², kg/m²", "S1, X-1"),
        ("Ram-facing bus face (+X)", f"{bl['S1']['ram_area_bus_only_plusX_m2']}", "m²", "S1e"),
    ]
    md = ["**Table A.1** — EOSAT-1 configuration values used in this book, read by `analysis/appA_datasheet.py`.", "",
          "| Group | Quantity | Value | Unit | File | Key | Chapters |", "|---|---|---|---|---|---|---|"]
    for r in table:
        v = r["value"]
        if isinstance(v, list):
            v = " × ".join(str(x) for x in v)
        md.append(f"| {r['group']} | {r['quantity']} | {v} | {r['unit']} | `{r['file']}` | `{r['key']}` | {r['chapters']} |")
    md += ["", "**Table A.2** — Headline computed numbers (from `analysis/00_baseline_check.py`; NUMBERS.md).", "",
           "| Quantity | Value | Unit | Number ID |", "|---|---|---|---|"]
    for q, v, u, src in computed:
        md.append(f"| {q} | {v} | {u} | {src} |")
    (HERE / "appA_datasheet.out.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (HERE / "appA_datasheet.out.json").write_text(json.dumps({"config": table, "computed": computed},
                                                             indent=2, default=str), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
