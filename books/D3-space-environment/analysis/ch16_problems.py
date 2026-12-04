#!/usr/bin/env python3
"""D3 Chapter 16 problem answers and text-support values (writes ch16_problems.out.json)."""
import json, math
import ch13_orbitlib as L

a = json.loads((L.HERE / "ch16_swx_attribution.out.json").read_text())
c7 = json.loads((L.HERE / "ch07_edac_scrub.out.json").read_text())
out = {}
# P16.4: 5 of 12 upsets inside the SAA mask; binomial tail with p = SAA time share
p = a["frac_time_saa"]; n, k = 12, 5
tail = sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))
out["P16_4_p_saa"] = p; out["P16_4_tail_prob"] = tail
# expected under the Ch.7 position-dependent model
out["P16_4_expected_in_saa_physical"] = n * a["frac_rate_saa"]
# P16.7: scrub duty during the SEP day from the FDIR replay
out["P16_7_scrubs_per_day_sep"] = a["fdir_scrubs_per_day_sep"]
out["P16_7_scrub_hours_per_day_sep"] = a["fdir_scrubs_per_day_sep"] * 20 / 60
out["P16_7_duty_pct"] = 100 * a["fdir_scrubs_per_day_sep"] * 20 / 1440
out["T16_quiet_scrub_duty_pct"] = 100 * a["fdir_scrubs_per_day_quiet"] * 20 / 1440
out["T16_sim_scrub_duty_pct"] = 100 * a["fdir_scrubs_per_day_sim"] * 20 / 1440
# P16.8: storm days
s = a["analogue_storm_days"]
out["P16_8_G3plus_days"] = s["days_kp_ge7"]; out["P16_8_G1plus_days"] = s["days_kp_ge5"]
out["P16_8_G1_interval_days"] = s["days"] / s["days_kp_ge5"]
# worst-week daily-scrub residual (Ch.7)
out["T16_ww_daily_scrub_week"] = c7["worst_week_daily_scrub_expected_in_week"]
out["T16_ww_noscrub_week"] = c7["worst_week_no_scrub_expected_in_week"]
L.write_json(out, L.HERE / "ch16_problems.out.json")
for kk, v in out.items():
    print(kk, v)
