#!/usr/bin/env python3
"""Chapter 13 -- EOSAT-1's end-of-life obligations timeline (WE 13.1) and the data for
Figure 13.2 (disposal lifetime limits by instrument and date).

Inputs: orbit.yaml t0_epoch (taken as the launch date [ASSUMPTION]); active phase 2 yr
(prop.yaml); design life 3 yr (eps.yaml; series baseline); residual and natural lifetimes from
00_baseline_check (H1, H3); ISED SMSE-009-26 D10/D11/D19 and the N2 conditions of licence as
summarised in O1 Table 19.2; FCC 22-74 applicability date; Registration Convention Art. IV(3).
Durations of the disposal campaign and the passivation passes are assumptions stated below.
Writes ch13_obligations.json beside this file.
"""
import json
from datetime import date, timedelta
from pathlib import Path

import yaml
from _l2base import base

HERE = Path(__file__).resolve().parent
YEAR_D = 365.25


def add_years(d, y):
    return d + timedelta(days=round(y * YEAR_D))


def main():
    orbit = base.load("orbit.yaml")
    eps = base.load("subsystems/eps.yaml")
    t0 = date.fromisoformat(orbit["t0_epoch"][:10])            # 2026-08-20
    # design_life_years sits in an eps.yaml sub-block; find it robustly
    def find(d, key):
        if isinstance(d, dict):
            for k, v in d.items():
                if k == key:
                    return v
                r = find(v, key)
                if r is not None:
                    return r
        return None
    design_life = float(find(eps, "design_life_years"))
    active = 2.0                                                  # prop.yaml dV budget

    # Lifetimes recomputed with the baseline integrator (H1, H3)
    h0, B = 513e3, 77.9
    L_nat = (base.lifetime_circular(h0, B, 1.0), base.lifetime_circular(h0, B, base.SOLMIN))
    L_res = (base.lifetime_eccentric(h0, 390e3, B, 1.0),
             base.lifetime_eccentric(h0, 390e3, B, base.SOLMIN))

    eool = add_years(t0, active)                                  # end of operational life
    campaign_days = 31      # [ASSUMPTION: NOM-014 ~460 arcs over 30.1 days + a GPS orbit check]
    passivation_days = 2    # [ASSUMPTION: EOL-001 and EOL-002 in one or two days of passes]
    decom = eool + timedelta(days=campaign_days + passivation_days)
    # SMSE-009-26 D19: two years after publication. L1 section 12.2.4 carries two candidate dates,
    # 1 April 2028 (header date) and 23 June 2028 (page-modified date); both are kept here.
    ised_d19_applies_from = date(2028, 4, 1)
    ised_d19_applies_from_late = date(2028, 6, 23)
    fcc_applies_from = date(2024, 9, 29)       # FCC 22-74: launched after 29 Sep 2024

    timeline = {
        "launch_assumed_t0": t0,
        "ised_six_month_notice_due": eool - timedelta(days=round(0.5 * YEAR_D)),
        "end_of_operational_life": eool,
        "disposal_campaign_ends": eool + timedelta(days=campaign_days),
        "decommissioning_last_emission": decom,
        "ised_final_report_due_60d": decom + timedelta(days=60),
        "reentry_predicted_mean": add_years(eool, L_res[0]),
        "reentry_predicted_solmin": add_years(eool, L_res[1]),
        "five_year_deadline": add_years(eool, 5.0),
        "reentry_no_disposal_mean": add_years(eool, L_nat[0]),
        "reentry_no_disposal_solmin": add_years(eool, L_nat[1]),
        "eool_if_design_life_3yr": add_years(t0, design_life),
    }
    months_before_d19 = (ised_d19_applies_from.year - t0.year) * 12 + \
        (ised_d19_applies_from.month - t0.month)
    margin_solmin_days = (timeline["five_year_deadline"] - timeline["reentry_predicted_solmin"]).days
    out = {
        "inputs": {"t0_epoch": str(t0), "active_phase_yr": active,
                   "design_life_yr": design_life, "campaign_days_assumed": campaign_days,
                   "passivation_days_assumed": passivation_days},
        "lifetimes_yr": {"natural_mean": round(L_nat[0], 2), "natural_solmin": round(L_nat[1], 2),
                         "residual_mean": round(L_res[0], 2), "residual_solmin": round(L_res[1], 2)},
        "timeline": {k: str(v) for k, v in timeline.items()},
        "ised_d19_applies_to_launches_from": str(ised_d19_applies_from),
        "eosat1_launch_months_before_d19": months_before_d19,
        "ised_d19_applies_to_launches_from_late": str(ised_d19_applies_from_late),
        "eosat1_launch_months_before_d19_late": (ised_d19_applies_from_late.year - t0.year) * 12 +
        (ised_d19_applies_from_late.month - t0.month),
        "fcc_5yr_applies_to_launches_after": str(fcc_applies_from),
        "eosat1_after_fcc_date": t0 > fcc_applies_from,
        "margin_to_5yr_deadline_solmin_days": margin_solmin_days,
        "margin_to_5yr_deadline_solmin_yr": round(margin_solmin_days / YEAR_D, 2),
        # independent check: deadline minus re-entry equals 5 - L_res (years)
        "check_margin_yr_from_lifetimes": round(5.0 - L_res[1], 2),
        # Figure 13.2 data: (instrument, year in force/applicable, LEO post-mission limit yr)
        "fig13_2_limits": [
            ["FCC 22-74 (adopted)", 2022.75, 5, "adopted 29 Sep 2022"],
            ["FCC 22-74 (applies)", 2024.74, 5, "launches after 29 Sep 2024"],
            ["ESSB-ST-U-007 (ESA)", 2023.83, 5, "30 Oct 2023"],
            ["ECSS-U-AS-10C Rev.2 (ISO 24113:2023)", 2024.11, 25, "9 Feb 2024"],
            ["IADC-02-01 Rev. 4", 2025.04, 25, "16 Jan 2025"],
            ["ISED SMSE-009-26 (decided)", 2026.29, 5, "April 2026"],
            ["ISED SMSE-009-26 (applies, D19)", 2028.25, 5, "launches from 1 April or 23 June 2028 (L1 12.2.4)"],
        ],
        # second candidate date of D19, drawn as the end of a bar from the first: 23 June 2028
        "fig13_2_d19_late_year": round(2028 + (date(2028, 6, 23) - date(2028, 1, 1)).days / 366.0, 2),
    }
    # ---- Zero Debris Charter 99 % target vs the Chapter 6 series model (X-6, WE 6.5)
    import math
    from scipy.optimize import brentq as _bq
    units = {"propulsion": 0.960, "aocs_inertial_hold": 0.980, "eps": 0.990,
             "obc_cold_redundant": 0.995, "ttc_commanding": 0.995, "no_disabling_impact": 0.998}
    P_x6 = math.prod(units.values())
    q = {k: 1 - v for k, v in units.items()}
    k_scale = _bq(lambda k: math.prod(1 - k * qi for qi in q.values()) - 0.99, 1e-4, 1.0)
    p_backup_needed = 1 - (1 - 0.99) / (1 - P_x6)      # parallel passive backup
    out["zero_debris"] = {
        "P_disposal_series_model": round(P_x6, 3),
        "unreliability_reduction_factor_all_units": round(1 / k_scale, 1),
        "units_needed_for_0p99": {k: round(1 - k_scale * qi, 4) for k, qi in q.items()},
        "check_product_needed": round(math.prod(1 - k_scale * qi for qi in q.values()), 4),
        "backup_reliability_needed_for_0p99": round(p_backup_needed, 3),
        "check_backup": round(1 - (1 - P_x6) * (1 - p_backup_needed), 4),
    }
    # ---- Chapter 3 schedule-conditional ensemble (finding on the solar-minimum margin)
    c3 = HERE / "ch03_lifetime.out.json"
    if c3.exists():
        d3 = json.loads(c3.read_text()); d3 = d3.get("results", d3)
        p50, p90 = d3["L7"]["disposal"]["p50"], d3["L7"]["disposal"]["p90"]
        out["ch03_ensemble_dates"] = {"p50_yr": p50, "p90_yr": p90,
                                      "reentry_p50": str(add_years(eool, p50)),
                                      "reentry_p90": str(add_years(eool, p90)),
                                      "p90_beyond_deadline_days": (add_years(eool, p90) - timeline["five_year_deadline"]).days}
    # ---- Problem answers
    eool3 = add_years(t0, design_life)
    out["problems"] = {
        "p1_design_life_3yr_eool": str(eool3),
        "p1_notice_due": str(eool3 - timedelta(days=round(0.5 * YEAR_D))),
        "p1_five_year_deadline": str(add_years(eool3, 5.0)),
        "p1_reentry_solmin_if_same_disposal": str(add_years(eool3, L_res[1])),
        "p5_natural_reentry_solmin_after_eool": str(timeline["reentry_no_disposal_solmin"]),
        "p5_years_beyond_deadline_solmin": round(L_nat[1] - 5.0, 2),
        "p5_years_beyond_deadline_mean": round(L_nat[0] - 5.0, 2),
        "p6_period_operational_min_from_tle_n": round(1440.0 / 15.24, 2),
        "p6_period_disposal_orbit_min": round(2 * math.pi * math.sqrt(
            ((base.RE + 451.5e3) ** 3) / base.MU) / 60.0, 2),
        "p6_check_period_circular_513_min": round(2 * math.pi * math.sqrt(
            ((base.RE + 513e3) ** 3) / base.MU) / 60.0, 2),
        "long_tail_decom_to_solmin_reentry_yr": round(
            (timeline["reentry_predicted_solmin"] - decom).days / YEAR_D, 2),
    }
    # ---- Controlled re-entry order of magnitude (finding L2-DR-13): from the 513 x 390 km
    # disposal orbit, lower perigee to 50 km with a burn at apogee (vis-viva)
    ra = base.RE + 513e3
    def v_apo(rp):
        return math.sqrt(base.MU * (2 / ra - 2 / (ra + rp)))
    dv_target = v_apo(base.RE + 390e3) - v_apo(base.RE + 50e3)
    # linear check: dv ~ v/4 * drp/r (small-change form, underestimates for large drp)
    dv_lin = math.sqrt(base.MU / ra) * (340e3) / (4 * ra)
    # ---- natural-decay altitude that meets 5 yr at solar minimum and at mean activity (B 77.9)
    from scipy.optimize import brentq
    h5_min = brentq(lambda h: base.lifetime_circular(h, 77.9, base.SOLMIN) - 5.0, 300e3, 513e3)
    h5_mean = brentq(lambda h: base.lifetime_circular(h, 77.9, 1.0) - 5.0, 300e3, 600e3)
    prop_cfg = base.load("subsystems/prop.yaml")
    out["controlled_reentry"] = {
        "dv_390_to_50km_perigee_m_s": round(dv_target, 1),
        "check_linearised_m_s": round(dv_lin, 1),
        "ratio_to_capability_354p3": round(dv_target / 354.3, 2),
        "former_ratio_to_capability_66p9": round(dv_target / 66.9, 2),
        "iodine_arcs_impulsive_equiv": round(dv_target / (0.0776 * 0.964), 0),
        "note": "a targeted re-entry needs one short high-thrust burn; 0.80 mN cannot place the impact",
    }
    out["natural_5yr_altitude_km"] = {"solar_min": round(h5_min / 1e3, 1),
                                      "mean": round(h5_mean / 1e3, 1)}
    out["prop_dry_share"] = {"prop_unit_dry_kg_est": 0.82, "share_of_12kg_pct": round(100 * 0.82 / 12.0, 1),
                             "former_prop_module_dry_kg": 1.15,
                             "former_share_of_12kg_pct": round(100 * 1.15 / 12.0, 1)}
    (HERE / "ch13_obligations.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
