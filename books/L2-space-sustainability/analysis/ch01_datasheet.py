#!/usr/bin/env python3
"""L2 Chapter 1 -- EOSAT-1 sustainability data sheet (WE 1.1, Table 1.2).

Reads every value from the EOSAT-1 configuration (sim/configs/eosat1/) and from the baseline
results of 00_baseline_check.py (H1-H6, S1), and prints the rows of Table 1.2 with the file
and key each value comes from. Derived quantities computed here:

  D1  orbital period and circular speed at 513 km (WGS-84 radius, mu from prop.yaml)
  D2  wet mass, propellant fraction, wet-mass ballistic coefficient
  D3  largest bus dimension (trackability) and deployed span (bus + 2 wings x 2 panels)
  D4  stored energies at end of life as orders of magnitude: battery, pressurant
      (isothermal p V ln(p/p0) to vacuum bound p V ... see Chapter 7), wheels 1/2 I w^2
  D5  emissions: S-band downlink and UHF beacon frequencies (sky-and-spectrum dimension)

Checks: wet mass = dry + propellant; B from mass/(C_D A) = 77.9 (H1 check); period from
Kepler's third law against the TLE mean motion 15.24 rev/day (SGP4 mean elements differ from
the geodetic altitude, see the series baseline note); wheel energy by hand.

Usage: python3 ch01_datasheet.py   (writes ch01_datasheet.out.json/.out.txt)
"""
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l2base", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
MU, RE = base.MU, base.RE


def main():
    orbit, prop, geom = base.load("orbit.yaml"), base.load("subsystems/prop.yaml"), base.load("geometry.yaml")
    aocs, eps, ttc = base.load("subsystems/aocs.yaml"), base.load("subsystems/eps.yaml"), base.load("subsystems/ttc.yaml")
    bl = json.loads((HERE / "00_baseline_check.out.json").read_text())
    res = bl.get("results", bl)

    h = float(orbit["altitude_km"]) * 1e3
    a = RE + h
    T = 2 * math.pi * math.sqrt(a ** 3 / MU)
    v = math.sqrt(MU / a)
    n_tle = float(orbit["tle_line2"].split()[7])
    T_tle = 86400.0 / n_tle
    m_dry, m_p = float(prop["sc_dry_mass_kg"]), float(prop["propellant_mass_kg"])
    bus = geom["bus"]["size_m"]
    wing = geom["wings"][0]
    span = bus[1] + 2 * wing["panels"] * wing["panel_size_m"][0]
    I_w = float(aocs["reaction_wheels"]["rotor_inertia_kgm2"])
    w_nom = float(aocs["reaction_wheels"]["nominal_speed_rpm"]) * 2 * math.pi / 60
    w_max = float(aocs["reaction_wheels"]["max_speed_rpm"]) * 2 * math.pi / 60
    n_w = int(aocs.get("num_wheels", 4))
    E_wheels_nom = n_w * 0.5 * I_w * w_nom ** 2
    E_wheels_max = n_w * 0.5 * I_w * w_max ** 2
    E_bat = float(eps["battery"]["capacity_wh"]) * 3600.0
    # Iodine baseline: no pressurant. The reservoir holds iodine vapour at its saturation
    # pressure, ln(P/kPa) = A - B/T (prop.yaml vapour fit). Former blowdown tank values are
    # held constants (_prop_baselines.FORMER_MONOPROP) for the comparison row.
    import sys
    sys.path.insert(0, str(HERE))
    from _prop_baselines import FORMER_MONOPROP as FM
    def p_vap_kpa(t_c):
        return math.exp(float(prop["vapour_a"]) - float(prop["vapour_b_k"]) / (t_c + 273.15))
    p_eol = FM["tank_pressure_eol_bar"] * 1e5
    V_tank = FM["tank_volume_cm3"] * 1e-6
    p0 = 1e5
    E_gas_iso_to_1bar = p_eol * V_tank * math.log(p_eol / p0)   # isothermal expansion to 1 bar
    E_gas_pV = p_eol * V_tank                                     # pV scale

    out = {
        "orbit": {"altitude_km": h / 1e3, "inclination_deg": orbit["inclination_deg"],
                  "period_min_kepler": round(T / 60, 2), "period_min_tle": round(T_tle / 60, 2),
                  "v_circ_m_s": round(v, 0), "ltan_note": "LTAN ~10:00 (orbit.yaml header)",
                  "tle_epoch": orbit["t0_epoch"]},
        "mass": {"dry_kg": m_dry, "propellant_kg": m_p, "wet_kg": round(m_dry + m_p, 3),
                 "prop_fraction_pct": round(100 * m_p / (m_dry + m_p), 2)},
        "geometry": {"bus_m": bus, "largest_dimension_m": max(bus),
                     "deployed_span_m": round(span, 3), "wing_panel_m": wing["panel_size_m"]},
        "drag": {"B_kg_m2": 77.9, "C_D": aocs["disturbances"]["cd"], "A_behind_B_m2": 0.07,
                 "aocs_drag_area_m2": aocs["disturbances"]["drag_area_m2"],
                 "B_check": round(m_dry / (aocs["disturbances"]["cd"] * 0.07), 1),
                 "B_wet": round((m_dry + m_p) / (aocs["disturbances"]["cd"] * 0.07), 1),
                 "ram_face_bus_m2": round(bus[1] * bus[2], 4)},
        "propulsion": {"propellant": prop["propellant"], "isp_s": prop["isp_s"],
                       "thrust_n": prop["thrust_n"], "firing_power_w": prop["firing_power_w"],
                       "residual_kg": prop["residual_propellant_kg"],
                       "iodine_vapour_kpa_25C": round(p_vap_kpa(25.0), 3),
                       "iodine_vapour_kpa_110C": round(p_vap_kpa(110.0), 1),
                       "former": {"propellant": FM["propellant"], "isp_bol_s": FM["isp_bol_s"],
                                  "isp_eol_s": FM["isp_eol_s"], "tank_cm3": FM["tank_volume_cm3"],
                                  "p_bol_bar": FM["tank_pressure_bol_bar"],
                                  "p_eol_bar": FM["tank_pressure_eol_bar"]}},
        "lifetimes_and_disposal": {k: res[k] for k in ("H1", "H2", "H3", "H4") if k in res},
        "stored_energy_eol": {"battery_J": E_bat, "battery_Wh": eps["battery"]["capacity_wh"],
                              "pressurant_J": 0,
                              "former_pressurant_isothermal_to_1bar_J": round(E_gas_iso_to_1bar, 0),
                              "former_pressurant_pV_J": round(E_gas_pV, 0),
                              "wheels_nominal_bias_J": round(E_wheels_nom, 3),
                              "wheels_max_speed_J": round(E_wheels_max, 2)},
        "emissions": {"sband_dl_mhz": ttc["dl_freq_mhz"], "sband_ul_mhz": ttc["ul_freq_mhz"],
                      "uhf_beacon_mhz": ttc["beacon"]["dl_freq_mhz"],
                      "uhf_beacon_rf_w": ttc["beacon"]["rf_power_w"]},
        "checks": {"wheel_energy_hand_J": round(4 * 0.5 * 5.2e-5 * (1200 * 2 * math.pi / 60) ** 2, 3),
                   "period_diff_min": round((T - T_tle) / 60, 2),
                   "battery_over_former_pressurant": round(E_bat / E_gas_iso_to_1bar, 0)},
    }
    # Problem 1.2: externality of one added object in the 500-525 km band (ch02 values)
    c2 = json.loads((HERE / "ch02_population.out.json").read_text())
    N = c2["P1"]["band_500_525"]["N"]
    V = c2["P1"]["band_500_525"]["volume_km3"]
    v = c2["P2"]["vrel_band_500_525_m_s"] / 1e3
    sig = 4e-6
    yr = 365.25 * 86400
    lam = (N - 1) / V * sig * v * yr
    dC = N * sig * v / V * yr
    out["problem_1_2"] = {"N": N, "V_km3": V, "vrel_km_s": v, "lambda_one_obj_per_yr": float(f"{lam:.3e}"),
                          "added_total_rate_per_yr": float(f"{dC:.3e}")}
    txt = json.dumps(out, indent=2)
    (HERE / "ch01_datasheet.out.json").write_text(txt, encoding="utf-8")
    (HERE / "ch01_datasheet.out.txt").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
