#!/usr/bin/env python3
"""D3 Chapter 16: space-weather operations numbers and an anomaly-attribution exercise.

Run:  python3 ch16_swx_attribution.py     (after ch07_see_rate.py, ch13_mtq_authority.py,
                                           ch14_storm_drag.py; writes ch16_swx_attribution.out.json)

1. Position-dependent SEU rate for the 256 MB OBC memory from Chapter 7
   (ch07_see_rate.out.json: one-day, one-minute series of the trapped-proton and GCR
   rates per bit per day, and the device bit count), against the simulator's uniform
   1.5e-4 /s (obdh_basic.py).
2. A synthetic one-week "capture" (Poisson events, fixed seed) with the Chapter 7 rate
   profile repeated daily, and a solar-particle day (day 4) on which the high-latitude
   (cutoff-shaped) part of the rate is scaled so that the day's total equals the
   Chapter 7 worst-week SEP rate [ASSUMPTION: one-day event with the worst-week rate].
   The same week is generated with the simulator's uniform rate.
3. Attribution test: share of upsets inside the SAA mask (trapped rate above 10 x its
   mean) and the polar mask (GCR rate above 2 x its mean) against the share of time,
   with a binomial z-score; and the day-4 rate ratio.
4. The simulator's memory-error FDIR chain (s12_definitions.yaml 0x031E > 5 -> S19 rule
   -> OBC_MEMORY_SCRUB, ~20 min, mem_errors -= 3 in obdh_basic.py) replayed as an event
   simulation for the simulator rate, the Chapter 7 quiet rate and the SEP rate.
Checks: event counts against the integral of the rate (Poisson mean); uniform-rate SAA
share equal to the time share (null case).
"""
from __future__ import annotations

import json
import math

import numpy as np

import ch13_orbitlib as L

OUT = L.HERE / "ch16_swx_attribution.out.json"
SIM_RATE = 1.5e-4          # /s, obdh_basic.py
SCRUB_S = 20 * 60.0        # obdh_basic.py: 5 %/min -> 20 min
SCRUB_CORRECTS = 3         # obdh_basic.py: mem_errors - 3
LIMIT = 5                  # s12_definitions.yaml 0x031E high limit


def fdir_replay(event_times, t_end):
    """Replay the S12/S19 memory-error chain; returns number of scrubs triggered."""
    mem, scrubs, busy_until = 0, 0, -1.0
    pending = False
    for t in event_times:
        if pending and t >= busy_until:
            mem = max(0, mem - SCRUB_CORRECTS); pending = False
        mem += 1
        if mem > LIMIT and not pending:
            scrubs += 1; pending = True; busy_until = t + SCRUB_S
    return scrubs


def main():
    c7 = json.loads((L.HERE / "ch07_see_rate.out.json").read_text())
    bits = float(c7["device_assumption"]["bits"])
    tr = np.array(c7["series_rate"]["trapped"])   # /bit/day, 1-min samples over 1 day
    gc = np.array(c7["series_rate"]["gcr"])
    n = len(tr)
    dt = 86400.0 / n
    lam_q = (tr + gc) * bits / 86400.0            # /s
    out = {"bits": bits, "n_per_day": n,
           "quiet_upsets_per_day_profile": float(lam_q.sum() * dt),
           "ch07_quiet_upsets_per_day_LIS": c7["quiet_upsets_per_day_256MB_LIS"],
           "sim_upsets_per_day": SIM_RATE * 86400.0,
           "sep_upsets_per_day_ch07": c7["sep_ww_upsets_per_day_256MB"]}
    saa = tr > 10 * tr.mean()
    polar = gc > 2 * gc.mean()
    out["frac_time_saa"] = float(saa.mean())
    out["frac_time_polar"] = float(polar.mean())
    out["frac_rate_saa"] = float((lam_q * saa).sum() / lam_q.sum())
    out["frac_rate_polar"] = float((lam_q * polar).sum() / lam_q.sum())

    # SEP day: scale the GCR-shaped part so the day total equals the Ch.7 worst-week rate
    target = c7["sep_ww_upsets_per_day_256MB"]
    gc_day = gc * bits / 86400.0
    k = (target - tr.sum() * bits / 86400.0 * dt) / (gc_day.sum() * dt)
    lam_sep = tr * bits / 86400.0 + k * gc_day
    out["sep_scale_on_gcr_part"] = float(k)

    rng = np.random.default_rng(16)
    days = 7
    lam_week = np.concatenate([lam_q] * 3 + [lam_sep] + [lam_q] * 3)
    counts = rng.poisson(lam_week * dt)
    counts_sim = rng.poisson(np.full_like(lam_week, SIM_RATE) * dt)
    out["week_events_physical"] = int(counts.sum())
    out["week_expected_physical"] = float((lam_week * dt).sum())
    out["week_events_sim"] = int(counts_sim.sum())
    out["week_expected_sim"] = SIM_RATE * 86400 * days
    daily = counts.reshape(days, n).sum(axis=1)
    out["daily_counts_physical"] = daily.tolist()
    out["daily_counts_sim"] = counts_sim.reshape(days, n).sum(axis=1).tolist()
    quiet_days = [0, 1, 2, 4, 5, 6]
    out["day4_over_quiet_mean"] = float(daily[3] / np.mean(daily[quiet_days]))

    def attribution(cnt, mask_day):
        c = cnt.reshape(days, n)[quiet_days]
        m = np.tile(mask_day, (len(quiet_days), 1))
        k_in = int(c[m].sum()); N = int(c.sum()); p = float(mask_day.mean())
        z = (k_in - N * p) / math.sqrt(N * p * (1 - p)) if N > 0 else 0.0
        return {"N": N, "in_mask": k_in, "share": k_in / max(N, 1), "time_share": p, "z": z}
    out["attr_saa_physical"] = attribution(counts, saa)
    out["attr_saa_sim"] = attribution(counts_sim, saa)
    out["attr_polar_physical"] = attribution(counts, polar)
    out["attr_polar_sim"] = attribution(counts_sim, polar)
    # day-4 polar share
    c4 = counts.reshape(days, n)[3]
    out["day4_polar_share"] = float(c4[polar].sum() / max(c4.sum(), 1))

    # FDIR replay: 30 days for each rate model
    def events_from(lam_profile, ndays, seed):
        r = np.random.default_rng(seed)
        lam = np.concatenate([lam_profile] * ndays)
        cnt = r.poisson(lam * dt)
        t = []
        for i, c in enumerate(cnt):
            if c:
                t.extend(sorted(i * dt + r.random(c) * dt))
        return t
    for lab, prof in (("sim", np.full(n, SIM_RATE)), ("quiet", lam_q), ("sep", lam_sep)):
        nd = 30 if lab != "sep" else 3
        ev = events_from(prof, nd, 99)
        out[f"fdir_scrubs_per_day_{lab}"] = fdir_replay(ev, nd * 86400.0) / nd
        out[f"fdir_events_per_day_{lab}"] = len(ev) / nd
    # storm-frequency and drag inputs carried from Ch.13/14 for the response table
    m13 = json.loads((L.HERE / "ch13_mtq_authority.out.json").read_text())
    s14 = json.loads((L.HERE / "ch14_storm_drag.out.json").read_text())
    out["analogue_storm_days"] = m13["storms_analogue_2016-02_2018-02"]
    out["storm_along_track_24h_km"] = s14["along_track_24h_B77.9_km"]
    out["series_day"] = {"trapped_per_min": (tr * bits / 1440).tolist(),
                         "gcr_per_min": (gc * bits / 1440).tolist(),
                         "counts_day1": counts[:n].tolist(), "counts_day4": counts[3 * n:4 * n].tolist(),
                         "counts_sim_day1": counts_sim[:n].tolist(),
                         "saa": saa.astype(int).tolist(), "polar": polar.astype(int).tolist()}
    L.write_json(out, OUT)
    for kk, v in out.items():
        if kk != "series_day":
            print(f"{kk}: {v}")


if __name__ == "__main__":
    main()
