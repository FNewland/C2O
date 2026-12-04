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
    # (last emission) after the disposal burns and passivation, 4 weeks after the ELR
    # [ASSUMPTION: six burns, one per day of good passes, plus passivation in < 4 weeks].
    decom = MS["ELR"] + dt.timedelta(days=28)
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
    md, mp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
    isp = ext["isp_mean_s"]
    cap = isp * G0 * math.log((md + mp) / md)
    cap_blowdown = 65.8                          # prop.yaml: integrated Isp(P) curve
    lines = ext["dv_lines"]
    drag = lines["orbit_maintenance"]["drag_makeup_2yr"]
    ecc = lines["orbit_maintenance"]["eccentricity_control"]
    sma = lines["calculated"]["sma_ltan_biasing"]
    cam = lines["calculated"]["cam_6_events"]
    cal = lines["calculated"]["commissioning_cal"]
    disp = lines["calculated"]["disposal_513_to_390"]
    active = drag + ecc + sma + cam + cal
    reserve_rule = 38.0
    # consumption profile over the 2-year active phase (months 0..24), D2 assumption:
    # commissioning calibration in month 1, SMA/LTAN biasing in months 1-2, drag make-up and
    # eccentricity control linear, CAM events spread evenly (6 over 24 months).
    t = np.linspace(0, 24, 241)
    used = np.zeros_like(t)
    used += cal * np.clip(t / 1.0, 0, 1)
    used += sma * np.clip((t - 1.0) / 1.0, 0, 1)
    used += (drag + ecc) * t / 24
    used += cam * np.floor(t / 4.0 + 1e-9).clip(0, 6) / 6
    remaining = cap - used
    remaining_bd = cap_blowdown - used
    at_elr = cap - active
    at_elr_bd = cap_blowdown - active
    after_disp = at_elr - disp
    # drag multiplier k at which remaining at ELR equals the reserve rule
    k_break = 1 + (at_elr - reserve_rule) / drag
    k_break_bd = 1 + (at_elr_bd - reserve_rule) / drag
    at_elr_15 = cap - (active + 0.5 * drag)
    # mid-mission (month 12)
    i12 = int(np.argmin(abs(t - 12)))
    # vis-viva re-derivation of disposal and the burn plan
    dv_vv = visviva_disposal(513.0, 390.0)
    burns = [perigee_after(513.0, 5.72 * k) for k in range(1, 7)]
    sens = (513 - 390) / dv_vv
    # independent check: small-dv approximation dh_p ~ 4 r dv / v (per unit) for circular start
    r1 = RE + 513.0
    v1 = math.sqrt(MU / r1) * 1000
    dhp_per_ms_lin = 4 * r1 / v1          # km per m/s
    return {"cap_mean": cap, "cap_blowdown": cap_blowdown, "active_lines": active, "drag": drag,
            "disposal": disp, "reserve_rule": reserve_rule, "remaining_at_ELR": at_elr,
            "remaining_at_ELR_blowdown": at_elr_bd, "after_disposal": after_disp,
            "after_disposal_blowdown": at_elr_bd - disp,
            "reserve_margin_at_ELR": at_elr - reserve_rule, "k_break": k_break, "k_break_blowdown": k_break_bd,
            "remaining_at_ELR_drag1p5": at_elr_15, "remaining_month12": float(remaining[i12]),
            "dv_visviva": dv_vv, "perigees_km": burns, "sensitivity_km_per_ms": sens,
            "linear_sensitivity_km_per_ms": dhp_per_ms_lin,
            "reserve_over_disposal_pct": 100 * (reserve_rule / disp - 1),
            "profile": {"t": t.tolist(), "remaining": remaining.tolist(), "remaining_bd": remaining_bd.tolist()}}


def propellant_left():
    md, mp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
    isp = ext["isp_mean_s"]
    lines = ext["dv_lines"]
    total = sum(lines["calculated"].values()) + sum(lines["orbit_maintenance"].values())
    m_end = (md + mp) / math.exp(total / (isp * G0))
    left = m_end - md
    # residual lifetime margin against the 5-year rule (prop.yaml values)
    life_min, life_mean, life_msis = 4.2, 1.5, 7.2
    return {"deterministic_total": total, "prop_left_kg_mean_isp": left,
            "prop_left_yaml_blowdown_kg": 0.044, "life_margin_pct": 100 * (5 - life_min) / 5,
            "life_msis_over_rule_years": life_msis - 5.0}


def problems():
    p3_rem = 66.9 - 23.0 - 6.0
    p3_spend = 6.0 - (38.0 - p3_rem)
    d = dv_reserve()
    p4_years = d["reserve_margin_at_ELR"] / (ext["dv_lines"]["orbit_maintenance"]["drag_makeup_2yr"] / 2)
    p8_dv = visviva_disposal(513.0, 405.0)
    p8_hp = perigee_after(513.0, 5.72)
    area_ratio = 0.0827 / 0.07
    return {"P14.3": {"remaining_at_ELR": p3_rem, "spendable": p3_spend}, "P14.4": {"years": p4_years},
            "P14.8": {"dv_405": p8_dv, "hp_one_burn": p8_hp}, "area_ratio": area_ratio}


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
    print(f"14B cap mean {d['cap_mean']:.1f}, blowdown {d['cap_blowdown']}; active lines {d['active_lines']:.1f}; "
          f"remaining at ELR {d['remaining_at_ELR']:.1f} (bd {d['remaining_at_ELR_blowdown']:.1f}); "
          f"reserve margin {d['reserve_margin_at_ELR']:.1f}; after disposal {d['after_disposal']:.1f} (bd {d['after_disposal_blowdown']:.1f})")
    print(f"    month 12 remaining {d['remaining_month12']:.1f}; drag x1.5 at ELR {d['remaining_at_ELR_drag1p5']:.1f}; "
          f"k_break {d['k_break']:.2f} (bd {d['k_break_blowdown']:.2f}); reserve over disposal {d['reserve_over_disposal_pct']:.1f} %")
    print(f"    vis-viva disposal {d['dv_visviva']:.2f} m/s; perigees " + ", ".join(f"{x:.0f}" for x in d["perigees_km"]))
    print(f"    sensitivity {d['sensitivity_km_per_ms']:.2f} km per m/s (linear small-dv {d['linear_sensitivity_km_per_ms']:.2f})")
    print(f"14C deterministic total {p['deterministic_total']:.1f} m/s; propellant left (mean Isp) {p['prop_left_kg_mean_isp']*1000:.0f} g "
          f"vs prop.yaml blowdown {p['prop_left_yaml_blowdown_kg']*1000:.0f} g; lifetime margin {p['life_margin_pct']:.0f} %; "
          f"MSIS case over rule by {p['life_msis_over_rule_years']:.1f} yr")
    pr = problems()
    print("Problems", pr)
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump({"date": dt.date.today().isoformat(), "handover": h, "dv": d, "prop": p, "problems": pr}, f, indent=1)


if __name__ == "__main__":
    main()
