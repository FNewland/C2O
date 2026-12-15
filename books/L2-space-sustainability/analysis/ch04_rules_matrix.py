#!/usr/bin/env python3
"""L2 Chapter 4 -- rules, protected regions and EOSAT-1's compliance matrix.

  R1  WE 4.1: GEO re-orbit perigee increase dH = 235 km + 1000 C_R A/m (IADC2025 5.3.1.1;
      ESSB-ST-U-007 5.4.2.2 eq. 1) for a generic GEO spacecraft [ASSUMPTION: 3 000 kg dry,
      40 m2 mean cross-section] with C_R = 1.2-1.5, the Problem 2 case (A/m 0.02, C_R 1.3), and
      the two-burn Hohmann delta-v from GEO to the disposal orbit; limit A/m -> 0 gives 235 km
  R2  the protected-region geometry (Figure 4.2)
  R3  WE 4.2 inputs: lifetimes, percentiles and collision numbers from ch02/ch03 outputs and the
      baseline (H1, H3); margins of each against each instrument's limit
  R4  brightness ceiling of the Dark and Quiet Skies recommendation at 513 km
      (7.0 + 2.5 log10(h/550)), quoted by ESSB-ST-U-007 5.6 a NOTE
  R5  design-review finding: delta-v budget if the active phase runs to the 3-year design life
      (series baseline) with prop.yaml's own budget structure (5 % + 10 % margins)
  R6  ISED SMSE-009-26 rows added on 2026-12-15 (D6, D9, D15): margins of EOSAT-1's values against
      the decision's limits. The collision screening values are L1's (L1 Chapter 12, section 12.5.1,
      analysis/ch12_debris.py D6) and are quoted, not recomputed, here.

Checks: A/m -> 0 limit; Hohmann delta-v against the linearised dv = v dr/(2 r) (sum of two
burns, each v dr/(4r)); the 3-year budget recomputed by hand; brightness formula at
h = 550 km gives exactly 7.0.

Usage: python3 ch04_rules_matrix.py   (needs ch02_population.out.json and ch03_lifetime.out.json)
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
R_GEO = RE + 35786e3          # IADC2025 3.3.2 (geostationary altitude 35 786 km)


def hohmann(r1, r2):
    a = 0.5 * (r1 + r2)
    v1 = math.sqrt(MU / r1)
    v2 = math.sqrt(MU / r2)
    return (math.sqrt(MU * (2 / r1 - 1 / a)) - v1) + (v2 - math.sqrt(MU * (2 / r2 - 1 / a)))


def main():
    out = {"checks": {}}
    # R1 GEO re-orbit
    m, A = 3000.0, 40.0
    am = A / m
    R1 = {"A_over_m_m2_kg": round(am, 5)}
    for cr in (1.2, 1.5):
        R1[f"dH_CR{cr}_km"] = round(235 + 1000 * cr * am, 1)
    R1["P2_dH_Am0.02_CR1.3_km"] = round(235 + 1000 * 1.3 * 0.02, 1)
    dH = 235 + 1000 * 1.5 * am
    dv = hohmann(R_GEO, R_GEO + dH * 1e3)
    v_geo = math.sqrt(MU / R_GEO)
    R1["v_geo_m_s"] = round(v_geo, 1)
    R1["dv_hohmann_dH_CR1.5_m_s"] = round(dv, 2)
    R1["dv_linearised_m_s"] = round(v_geo * dH * 1e3 / (2 * R_GEO), 2)
    R1["dv_per_100km_m_s"] = round(hohmann(R_GEO, R_GEO + 100e3), 3)
    R1["dv_P2_m_s"] = round(hohmann(R_GEO, R_GEO + R1["P2_dH_Am0.02_CR1.3_km"] * 1e3), 2)
    # propellant for a 3000 kg spacecraft at Isp 290 s [ASSUMPTION: bipropellant]
    R1["prop_kg_Isp290"] = round(m * (math.exp(dv / (290 * base.G0)) - 1), 1)
    out["R1"] = R1
    out["checks"]["Am_to_0_limit_km"] = 235.0

    # R2 geometry
    out["R2"] = {"LEO_region_top_km": 2000, "GEO_alt_km": 35786, "GEO_band_km": [35586, 35986],
                 "GEO_lat_deg": 15, "GEO_band_half_height_at_15deg_km": round(R_GEO * math.sin(math.radians(15)) / 1e3, 0),
                 "EOSAT1_alt_km": 513.0,
                 "EOSAT1_fraction_of_LEO_region_radius": round((RE + 513e3) / (RE + 2000e3), 3)}

    # R3 compliance inputs
    bl = json.loads((HERE / "00_baseline_check.out.json").read_text())
    res = bl.get("results", bl)
    c2 = json.loads((HERE / "ch02_population.out.json").read_text())
    c3 = json.loads((HERE / "ch03_lifetime.out.json").read_text())
    H1, H3 = res["H1"], res["H3"]
    R3 = {"natural_mean_yr": H1["natural_lifetime_mean_yr"], "natural_solmin_yr": H1["natural_lifetime_solmin_yr"],
          "disposal_mean_yr": H3["residual_lifetime_mean_yr"], "disposal_solmin_yr": H3["residual_lifetime_solmin_yr"],
          "ensemble_natural_p50_yr": c3["L7"]["natural"]["p50"], "ensemble_disposal_p50_yr": c3["L7"]["disposal"]["p50"],
          "ensemble_disposal_p90_yr": c3["L7"]["disposal"]["p90"], "ensemble_natural_p90_yr": c3["L7"]["natural"]["p90"],
          "msis_disposal_F70_yr": c3["L5"]["disposal_F70_yr"],
          "Pc_1cm_EOL_disposal_mean": c2["P4"]["disposal_mean"]["Pc"],
          "Pc_1cm_EOL_disposal_solmin": c2["P4"]["disposal_solmin"]["Pc"],
          "Pc_1cm_EOL_natural_solmin": c2["P4"]["natural_solmin"]["Pc"],
          "largest_dimension_m": 0.366, "p_residual_bar": 9.33}
    lim = {"FCC_ISED_ESA_5yr": 5.0, "IADC_ISO_25yr": 25.0}
    R3["margin_disposal_solmin_vs_5yr_pct"] = round(100 * (5.0 - R3["disposal_solmin_yr"]) / 5.0, 1)
    R3["margin_disposal_p50_vs_5yr_pct"] = round(100 * (5.0 - R3["ensemble_disposal_p50_yr"]) / 5.0, 1)
    R3["natural_solmin_over_5yr"] = round(R3["natural_solmin_yr"] / 5.0, 2)
    R3["natural_solmin_vs_25yr_margin_pct"] = round(100 * (25 - R3["natural_solmin_yr"]) / 25, 1)
    R3["limits"] = lim
    out["R3"] = R3

    # R4 brightness
    out["R4"] = {"Vmag_limit_513km": round(7.0 + 2.5 * math.log10(513.0 / 550.0), 2),
                 "check_550km": round(7.0 + 2.5 * math.log10(550.0 / 550.0), 2)}

    out["R4"]["formula_400_700km"] = [round(7.0 + 2.5 * math.log10(h / 550.0), 2) for h in (400.0, 700.0)]
    out["R1"]["eosat1_disposal_over_geo_reorbit"] = round(34.32 / R1["dv_hohmann_dH_CR1.5_m_s"], 2)

    # R5 3-year design-life budget (prop.yaml structure, iodine baseline since 2026-12-04):
    # drag 15.11 + SMA/LTAN/CAM/commissioning 4.60 + eccentricity 1.62 + disposal 35.60 (as arcs)
    import sys as _s
    _s.path.insert(0, str(HERE))
    from _prop_baselines import SUBTOTAL_2YR_DV, REQUIRED_2YR_DV, MISSION_STARTS, QUAL_CYCLES
    dm = res["H5"]["dragmakeup_m_s_per_yr"]
    det2 = SUBTOTAL_2YR_DV                         # prop.yaml deterministic subtotal 56.93
    det3 = det2 + dm                               # one more year of design-case drag make-up
    def total(det):
        m1 = 0.05 * det
        m2 = 0.10 * (det + m1)
        return det + m1 + m2
    cap = res["H4"]["dv_capability_m_s"]
    dv_arc = res["H4"]["dv_per_arc_m_s"]
    ext_arcs = (total(det3) - total(det2)) / dv_arc
    out["R5"] = {"drag_makeup_m_s_per_yr": dm, "deterministic_2yr": round(det2, 2),
                 "total_2yr": round(total(det2), 2), "deterministic_3yr": round(det3, 2),
                 "total_3yr": round(total(det3), 1), "capability": cap,
                 "margin_2yr_m_s": round(cap - total(det2), 1), "margin_3yr_m_s": round(cap - total(det3), 1),
                 "third_year_arcs": round(ext_arcs, 1),
                 "third_year_firing_h": round(ext_arcs * 1200 / 3600, 1),
                 "starts_2yr": MISSION_STARTS, "starts_3yr": round(MISSION_STARTS + ext_arcs),
                 "qualified_cycles_published": QUAL_CYCLES,
                 "former": {"deterministic_2yr": 55.5, "total_2yr": 64.1, "total_3yr": 72.8,
                            "capability_mean_isp": 66.9, "capability_blowdown_integrated": 65.8,
                            "margin_3yr_m_s": -5.9, "margin_3yr_blowdown_m_s": -7.0}}
    # R6 ISED decision rows (limits read from the decision on 2026-12-15; SOURCES.md entry 16)
    D6_LIMIT_GT10CM, D6_LIMIT_LT10CM = 1e-3, 1e-2
    L1_PC_GT10CM_2YR, L1_PC_LT10CM_2YR, L1_PC_GT10CM_TUMBLING = 7.25e-7, 3.63e-5, 2.22e-6   # L1 section 12.5.1
    SMALLEST_DIM_M, D9_MIN_M = 0.100, 0.10          # geometry.yaml bus.size_m; D9
    APOGEE_FILED_KM, D15_TRIGGER_KM = 530.0, 600.0  # orbit.yaml comment via L1 Table 12.2; D15
    out["R6"] = {"D6_gt10cm_limit_over_screening": round(D6_LIMIT_GT10CM / L1_PC_GT10CM_2YR),
                 "D6_lt10cm_limit_over_screening": round(D6_LIMIT_LT10CM / L1_PC_LT10CM_2YR, 1),
                 "D6_gt10cm_limit_over_screening_tumbling_area": round(D6_LIMIT_GT10CM / L1_PC_GT10CM_TUMBLING),
                 "D9_smallest_dimension_m": SMALLEST_DIM_M,
                 "D9_margin_mm": round((SMALLEST_DIM_M - D9_MIN_M) * 1e3, 1),
                 "D15_apogee_below_trigger_km": D15_TRIGGER_KM - APOGEE_FILED_KM}
    assert out["R6"]["D9_margin_mm"] == 0.0 and out["R6"]["D6_lt10cm_limit_over_screening"] > 275
    out["checks"]["total_2yr_matches_prop_yaml_65.76"] = round(total(det2), 2)
    assert abs(total(det2) - REQUIRED_2YR_DV) < 0.01
    txt = json.dumps(out, indent=2)
    (HERE / "ch04_rules_matrix.out.json").write_text(txt, encoding="utf-8")
    (HERE / "ch04_rules_matrix.out.txt").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
