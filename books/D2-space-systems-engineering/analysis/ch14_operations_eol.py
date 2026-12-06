#!/usr/bin/env python3
"""D2 Chapter 14: transition to operations, in-orbit SE and end of life -- the chapter's numbers.

14A  Hand-over timeline: durations between ORR, FRR, LRR, T0, CRR, ELR and MCR (X-07 dates),
     and the ISED notice dates that follow from the ELR (6 months before decommissioning;
     final report within 60 days after).
14B  Delta-V reserve over the mission: capability (mean-Isp rocket equation and the
     blowdown-integrated 65.8 m/s that prop.yaml quotes), consumption by the deterministic
     lines of prop.yaml spread over the 2-year active phase, the 38 m/s reserve rule, the
     margin left at the ELR, and the drag multiplier at which the reserve rule is broken.
     Disposal dV re-derived by vis-viva; perigee after each of the six 5.72 m/s burns
     re-derived by vis-viva (checked against the NOM-014 burn plan in O1 Table 19.3).
14C  Propellant left after disposal by the rocket equation (mean Isp), compared with the
     prop.yaml blowdown figure.

Usage:  python3 ch14_operations_eol.py [--json out.json]
"""
import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
import datetime as dt
import json
import math
import pathlib

import numpy as np
import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
G0 = 9.80665
MU = 398600.4418
RE = 6378.137


def load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


ext = load(HERE / "d2_extensions.yaml")
prop = load(CFG / "subsystems" / "prop.yaml")
orbit = load(CFG / "orbit.yaml")
MS = {k: dt.date.fromisoformat(str(v)) for k, v in ext["milestones"].items()}


def months(a, b):
    return (b - a).days / 30.4375


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    day = min(d.day, [31, 29 if (d.year + y) % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mo])
    return dt.date(d.year + y, mo + 1, day)


def handover():
    t0_cfg = str(orbit.get("t0_epoch", ""))[:10]
    assert t0_cfg == MS["T0"].isoformat(), (t0_cfg, MS["T0"])
    seq = ["AR", "ORR", "FRR", "LRR", "T0", "CRR", "ELR", "MCR"]
    rows = []
    for a, b in zip(seq[:-1], seq[1:]):
        rows.append({"from": a, "to": b, "days": (MS[b] - MS[a]).days, "months": months(MS[a], MS[b])})
    # ISED notice: at least 6 months before decommissioning. D2 places decommissioning
    # (last emission) after the disposal campaign and passivation, 5 weeks after the ELR
    # [ASSUMPTION: 459 iodine arcs, one per orbit, in 30.1 days, plus passivation and checks;
    # 4 weeks with the former module's six burns].
    decom = MS["ELR"] + dt.timedelta(days=35)
    notice_latest = add_months(decom, -6)
    final_report_due = decom + dt.timedelta(days=60)
    return {"rows": rows, "decommissioning": decom.isoformat(), "ised_notice_latest": notice_latest.isoformat(),
            "final_report_due": final_report_due.isoformat(),
            "mcr_after_report_days": (MS["MCR"] - final_report_due).days,
            "notice_before_ELR_days": (MS["ELR"] - notice_latest).days,
            "T0_to_CRR_days": (MS["CRR"] - MS["T0"]).days,
            "T0_to_ELR_years": (MS["ELR"] - MS["T0"]).days / 365.25,
            "ORR_to_T0_days": (MS["T0"] - MS["ORR"]).days}


def visviva_disposal(h1, hp):
    r1, rp = RE + h1, RE + hp
    v_circ = math.sqrt(MU / r1)
    v_apo = math.sqrt(MU * (2 / r1 - 2 / (r1 + rp)))
    return 1000 * (v_circ - v_apo)


def perigee_after(h1, dv_total_ms):
    """Perigee altitude after a retrograde impulse dv at a point on a circular orbit h1."""
    r1 = RE + h1
    v = math.sqrt(MU / r1) - dv_total_ms / 1000
    a = 1 / (2 / r1 - v * v / MU)
    rp = 2 * a - r1
    return rp - RE


def dv_reserve():
    """14B on the iodine baseline (prop.yaml since ECR-006). Three reserves are carried from
    mid-mission (prop.yaml / design note 4): 40 m/s, 170 h of firing and 500 starts."""
    md, mp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
    m0 = md + mp
    isp, F = prop["isp_s"], prop["thrust_n"]
    io = ext["iodine"]
    cap = isp * G0 * math.log(m0 / md)
    cap_res = isp * G0 * math.log(m0 / (md + prop["residual_propellant_kg"]))
    lines = ext["dv_lines"]
    drag = lines["orbit_maintenance"]["drag_makeup_2yr"]
    ecc = lines["orbit_maintenance"]["eccentricity_control"]
    sma = lines["calculated"]["sma_ltan_biasing"]
    cam = lines["calculated"]["cam_6_events"]
    cal = lines["calculated"]["commissioning_cal"]
    disp = lines["calculated"]["disposal_513_to_390"]
    active = drag + ecc + sma + cam + cal
    res_dv, res_h, res_st = io["reserve"]["dv_m_s"], io["reserve"]["firing_h"], io["reserve"]["starts"]
    dv_arc = F / m0 * io["arc_s"]
    h_per = m0 / F / 3600                          # firing hours per m/s
    st = {"drag": drag / dv_arc, "ecc": ecc / dv_arc, "sma": sma / dv_arc, "cam": io["cam_events"],
          "cal": cal / dv_arc, "disp": disp / dv_arc}
    st_active = st["drag"] + st["ecc"] + st["sma"] + st["cam"] + st["cal"]
    starts_avail = (sum(lines["calculated"].values()) + sum(lines["orbit_maintenance"].values())) \
        * 1.05 * 1.10 / dv_arc                      # 848: what the 1272-cycle life test qualifies at 1.5x
    # consumption profile over the 2-year active phase (months 0..24), D2 assumption:
    # commissioning calibration in month 1, SMA/LTAN biasing in months 1-2, drag make-up and
    # eccentricity control linear, CAM events spread evenly (6 over 24 months).
    t = np.linspace(0, 24, 241)
    used = np.zeros_like(t)
    used += cal * np.clip(t / 1.0, 0, 1)
    used += sma * np.clip((t - 1.0) / 1.0, 0, 1)
    used += (drag + ecc) * t / 24
    used += cam * np.floor(t / 4.0 + 1e-9).clip(0, 6) / 6
    st_used = used / dv_arc                         # CAM counted at 1.3 arcs per event in the profile
    at_elr = cap - active
    after_disp = at_elr - disp
    h_elr = io["rated_firing_h"] - active * h_per
    st_elr = starts_avail - st_active
    # drag multiplier at which each reserve is just met at the ELR
    k_dv = 1 + (at_elr - res_dv) / drag
    k_h = 1 + (h_elr - res_h) / (drag * h_per)
    k_st = 1 + (st_elr - res_st) / st["drag"]
    at_elr_15 = cap - (active + 0.5 * drag)
    st_elr_15 = st_elr - 0.5 * st["drag"]
    i12 = int(np.argmin(abs(t - 12)))
    # disposal campaign: 459 arcs, one per orbit (15.24 rev/day); perigee after each sixth (5 days),
    # i.e. after 5.72 m/s of impulsive-equivalent dV, by vis-viva
    dv_vv = visviva_disposal(513.0, 390.0)
    days = st["disp"] / 15.24
    burns = [perigee_after(513.0, dv_vv / 6 * k) for k in range(1, 7)]
    sens = (513 - 390) / dv_vv
    r1 = RE + 513.0
    v1 = math.sqrt(MU / r1) * 1000
    dhp_per_ms_lin = 4 * r1 / v1          # km per m/s
    return {"cap": cap, "cap_above_residual": cap_res, "active_lines": active, "drag": drag,
            "disposal": disp, "reserve_rule": res_dv, "reserve_h": res_h, "reserve_starts": res_st,
            "remaining_at_ELR": at_elr, "after_disposal": after_disp,
            "reserve_margin_at_ELR": at_elr - res_dv, "k_break": k_dv, "k_break_hours": k_h, "k_break_starts": k_st,
            "hours_at_ELR": h_elr, "starts_available": starts_avail, "starts_active": st_active,
            "starts_at_ELR": st_elr, "starts_margin_at_ELR": st_elr - res_st, "starts_disposal": st["disp"],
            "starts_at_ELR_drag1p5": st_elr_15, "campaign_days": days,
            "remaining_at_ELR_drag1p5": at_elr_15, "remaining_month12": float(cap - used[i12]),
            "starts_left_month12": float(starts_avail - st_used[i12]),
            "dv_visviva": dv_vv, "perigees_km": burns, "sensitivity_km_per_ms": sens,
            "linear_sensitivity_km_per_ms": dhp_per_ms_lin,
            "reserve_over_disposal_pct": 100 * (res_dv / disp - 1),
            "reserve_starts_over_disposal_pct": 100 * (res_st / st["disp"] - 1),
            "profile": {"t": t.tolist(), "starts_left": (starts_avail - st_used).tolist(),
                        "starts_left_1p5": (starts_avail - st_used - 0.5 * drag * t / 24 / dv_arc).tolist()}}


def propellant_left():
    md, mp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
    isp = prop["isp_s"]
    lines = ext["dv_lines"]
    total = sum(lines["calculated"].values()) + sum(lines["orbit_maintenance"].values())
    m_end = (md + mp) / math.exp(total / (isp * G0))
    left = m_end - md
    dv_arc = prop["thrust_n"] / (md + mp) * ext["iodine"]["arc_s"]
    arcs = total / dv_arc
    left_sim = mp - arcs * 0.213e-3 - prop["residual_propellant_kg"]   # 213 mg per arc, all causes (simulator)
    # residual lifetime margin against the 5-year rule (prop.yaml values)
    life_min, life_mean, life_msis = 4.2, 1.5, 7.2
    return {"deterministic_total": total, "prop_left_kg_rocket_eq": left, "arcs": arcs,
            "prop_left_kg_sim_losses": left_sim, "life_margin_pct": 100 * (5 - life_min) / 5,
            "life_msis_over_rule_years": life_msis - 5.0}


def problems():
    # P14.3 (iodine): at month 18, 200 starts used and 35 more expected before the ELR [problem data]
    d = dv_reserve()
    p3_left = d["starts_available"] - 200 - 35
    p3_spend = p3_left - d["reserve_starts"]
    p4_years = d["starts_margin_at_ELR"] / (d["starts_available"] and (ext["dv_lines"]["orbit_maintenance"]["drag_makeup_2yr"]
                                            / 2 / (prop["thrust_n"] / (prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"])
                                                   * ext["iodine"]["arc_s"])))
    p8_dv = visviva_disposal(513.0, 405.0)
    p8_hp = perigee_after(513.0, d["dv_visviva"] / 6)
    area_ratio = 0.0827 / 0.07
    return {"P14.3": {"starts_left_at_ELR": p3_left, "spendable": p3_spend}, "P14.4": {"years": p4_years},
            "P14.8": {"dv_405": p8_dv, "dv_405_arcs": p8_dv / 0.964, "hp_one_sixth": p8_hp}, "area_ratio": area_ratio}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(HERE / "ch14_results.json"))
    a = ap.parse_args()
    h = handover(); d = dv_reserve(); p = propellant_left()
    for r in h["rows"]:
        print(f"14A {r['from']:>4} -> {r['to']:<4} {r['days']:4d} d  {r['months']:.1f} mo")
    print("    T0->CRR", h["T0_to_CRR_days"], "d; T0->ELR", round(h["T0_to_ELR_years"], 2), "yr; ORR->T0", h["ORR_to_T0_days"], "d")
    print("    decommissioning", h["decommissioning"], "ISED notice by", h["ised_notice_latest"],
          "(", h["notice_before_ELR_days"], "d before ELR ) final report by", h["final_report_due"],
          "MCR after report", h["mcr_after_report_days"], "d")
    print(f"14B cap {d['cap']:.1f} (above residual {d['cap_above_residual']:.1f}); active lines {d['active_lines']:.2f}; "
          f"remaining at ELR {d['remaining_at_ELR']:.1f}; margin over {d['reserve_rule']} m/s {d['reserve_margin_at_ELR']:.1f};"
          f" after disposal {d['after_disposal']:.1f}; k_dv {d['k_break']:.1f}")
    print(f"    hours at ELR {d['hours_at_ELR']:.0f} of rating (reserve {d['reserve_h']}); k_h {d['k_break_hours']:.1f}")
    print(f"    starts available {d['starts_available']:.0f}; active {d['starts_active']:.0f}; at ELR {d['starts_at_ELR']:.0f};"
          f" margin over {d['reserve_starts']} {d['starts_margin_at_ELR']:.0f}; disposal {d['starts_disposal']:.0f} arcs over"
          f" {d['campaign_days']:.1f} d; k_starts {d['k_break_starts']:.2f}; at 1.5x drag {d['starts_at_ELR_drag1p5']:.0f}")
    print(f"    month 12: dV {d['remaining_month12']:.1f}, starts left {d['starts_left_month12']:.0f};"
          f" reserve over disposal dV {d['reserve_over_disposal_pct']:.1f} %, starts {d['reserve_starts_over_disposal_pct']:.1f} %")
    print(f"    vis-viva disposal {d['dv_visviva']:.2f} m/s; perigee after each sixth " + ", ".join(f"{x:.1f}" for x in d["perigees_km"]))
    print(f"    sensitivity {d['sensitivity_km_per_ms']:.2f} km per m/s (linear small-dv {d['linear_sensitivity_km_per_ms']:.2f})")
    print(f"14C deterministic total {p['deterministic_total']:.2f} m/s in {p['arcs']:.0f} arcs; iodine left: rocket eq. "
          f"{p['prop_left_kg_rocket_eq']*1000:.0f} g, with simulator losses and residual {p['prop_left_kg_sim_losses']*1000:.0f} g;"
          f" lifetime margin {p['life_margin_pct']:.0f} %; MSIS case over rule by {p['life_msis_over_rule_years']:.1f} yr")
    pr = problems()
    print("Problems", pr)
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump({"date": dt.date.today().isoformat(), "handover": h, "dv": d, "prop": p, "problems": pr}, f, indent=1)


if __name__ == "__main__":
    main()
