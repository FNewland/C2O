#!/usr/bin/env python3
"""S3 ch. 13 -- uncertainty budget of the plane-of-array constant K, the cost of the
constant 65 degC array temperature (WE13.3), and the chapter's problems.

K = S x eta_cell x f_inh x f_T x eta_MPPT x eta_harn x f_age (eps.yaml loss stack).
Relative 1-sigma uncertainties are [ASSUMPTION] engineering values, stated in the text,
combined by root-sum-square (independent factors, first-order).  Second route: Monte
Carlo with the same distributions (normal), 200 000 draws, seed 20261201.

WE13.3 uses the wing temperature history of the simulator's own thermal network on the
worst-generation day (out/ch08_det_vs_mppt.json, trace 'Tw', 'lit'; provisional S2 value,
EXT-S3-07) with the config power coefficient -0.0020 /K.

Outputs: out/ch13_k_budget.json, out/ch13_k_budget.log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import ch02_geometry as g

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
out = {}
lines = []


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<44s} {v:.5g} {unit} {note}"
    print(s)
    lines.append(s)


al = g.al
S0 = g.S0
eta = g.eps["cell_efficiency"]
f_inh = al["inherent_degradation"]
c_T = al["temp_coeff_per_c"]
f_T = g.TEMP_F
eta_m = g.MPPT
eta_h = al["harness_efficiency"]
f_age = g.AGE_EOL
K_BOL, K_EOL = g.K_BOL, g.K_EOL
rec("K_BOL", K_BOL, "W/m2"); rec("K_EOL", K_EOL, "W/m2")

# ---------------------------------------------------------------- uncertainty budget
budget = [  # name, relative 1-sigma, basis
    ("TSI", 0.5 / 1361, "Kopp & Lean 2011: 1360.8 +/- 0.5 W/m2"),
    ("cell efficiency (lot mean vs datasheet)", 0.010, "ASSUMPTION"),
    ("inherent/assembly factor 0.85", 0.020, "ASSUMPTION; ch05 implies 0.946 for the 36-cell wing"),
    ("array temperature 65 +/- 10 K", abs(c_T) * 10 / f_T, "ASSUMPTION sigma 10 K"),
    ("MPPT x tracking 0.97", 0.010, "ch09: 0.981 analysed"),
    ("harness 0.95", 0.015, "ch10: 0.983 bottom-up"),
    ("3-year age factor 0.9175", 0.030, "ASSUMPTION; ch04: radiation-only 0.987"),
]
for name, sig, basis in budget:
    rec(f"sigma_{name.split()[0]}_{name.split()[1] if len(name.split())>1 else ''}".rstrip("_"), 100 * sig, "%", basis)
rss_bol = math.sqrt(sum(s * s for n, s, b in budget[:-1]))
rss_eol = math.sqrt(sum(s * s for n, s, b in budget))
rec("rss_BOL_pct", 100 * rss_bol, "%"); rec("rss_EOL_pct", 100 * rss_eol, "%")
rec("K_EOL_sigma", K_EOL * rss_eol, "W/m2")
rec("gen_EOL_worst_sigma", 45.67 * rss_eol, "W", "on 45.67 W (H3.2)")
rng = np.random.default_rng(20261201)
draws = np.ones(200000)
for name, sig, basis in budget:
    draws *= 1 + sig * rng.standard_normal(draws.size)
rec("margin_over_gen_sigma", (45.67 - 22.9) / (45.67 * rss_eol), "", "EOL worst-beta margin in units of sigma")
rec("mc_EOL_rel_sigma_pct", 100 * draws.std(), "%", "Monte Carlo second route")
rec("mc_EOL_p05", 100 * (np.percentile(draws, 5) - 1), "%")
rec("model_vs_model_pct", 1.39, "%", "WE13.1 closed form - simulator at day 345 (ch13_validation)")
rec("ratio_K_sigma_to_model_diff", 100 * rss_eol / 1.39, "")
# best-estimate K: replace conservative factors by the book's analysed values
T_net = 31.6   # simulator thermal network sunlit wing mean, N8.1 (provisional, S2)
f_T_net = 1 + c_T * (T_net - al["temp_ref_c"])
K_best = S0 * eta * f_inh * f_T_net * 0.981 * 0.983 * f_age
rec("f_T_network_mean", f_T_net, "", "31.6 degC")
rec("K_EOL_best_estimate", K_best, "W/m2", "T 31.6 C, conversion 0.981, harness 0.983, age as config")
rec("K_best_over_design", K_best / K_EOL, "")

# ---------------------------------------------------------------- WE13.3 temperature coupling
tr = json.loads((OUT / "ch08_det_vs_mppt.json").read_text())["trace"]
Tw = np.array(tr["Tw"]); lit = np.array(tr["lit"], dtype=float)
fac = 1 + c_T * (Tw - al["temp_ref_c"])
ratio = np.sum(lit * fac) / (np.sum(lit) * f_T)
rec("wing_T_lit_mean", np.sum(lit * Tw) / np.sum(lit), "degC", "illumination-weighted")
rec("wing_T_lit_min", Tw[lit > 0.5].min(), "degC")
rec("wing_T_lit_max", Tw[lit > 0.5].max(), "degC")
rec("wing_temp_ratio", ratio, "", "network-temperature wing energy / constant-65 C energy")
wings_eol = g.gen_closed(-30.66, 0.35756, K_EOL)["wings"]
rec("wings_EOL_worst_W", wings_eol, "W")
rec("wings_EOL_network_W", wings_eol * ratio, "W")
rec("wing_gain_W", wings_eol * (ratio - 1), "W")
rec("gen_EOL_network_W", 45.67 + wings_eol * (ratio - 1), "W", "body faces kept at 65 C")
# first 10 min after eclipse exit
i_exit = [i for i in range(1, len(lit)) if lit[i - 1] < 0.5 <= lit[i]]
i0 = i_exit[0]
first = slice(i0, i0 + 60)
rec("wing_temp_ratio_first10min", np.mean(fac[first]) / f_T, "", "eclipse exit, 60 x 10 s")
rec("wing_T_at_exit", Tw[i0], "degC")

# ---------------------------------------------------------------- problems
# 13.1 penumbra in the closed form: shadow = umbra + half penumbra (linear ramp)
u, tot, rho, alpha = g.conical_shadow(-30.66)
f_cyl = g.eclipse_fraction_cyl(math.radians(-30.66))
f_lin = 0.5 * (u + tot)
dP = g.gen_closed(-30.66, f_lin, K_EOL)["total"] - g.gen_closed(-30.66, f_cyl, K_EOL)["total"]
rec("p13_1_f_umbra", u); rec("p13_1_f_total", tot); rec("p13_1_f_cyl", f_cyl); rec("p13_1_f_eff", f_lin)
rec("p13_1_dP_W", dP, "W", "closed form with linear penumbra - cylindrical")
# 13.2 temperature sigma 5 K
budget5 = [(n, (abs(c_T) * 5 / f_T if n.startswith("array") else s), b) for n, s, b in budget]
rec("p13_2_rss_EOL_5K_pct", 100 * math.sqrt(sum(s * s for n, s, b in budget5)), "%")
# 13.3 noise on margin per orbit: load sigma 1 W per 10 s tick; panel noise 0.5 % per face
n_t = int(round(5669.29 / 10))
n_lit = int(round(n_t * (1 - 0.3576)))
sig_load = 1.0 / math.sqrt(n_t)
sig_gen = 0.005 * (71.09) / math.sqrt(n_lit) / math.sqrt(3)  # ~3 lit faces/wings sharing the noise
rec("p13_3_sigma_load_orbit_W", sig_load, "W")
rec("p13_3_sigma_gen_orbit_W", sig_gen, "W", "approximate")
rec("p13_3_sigma_margin_Wh", math.hypot(sig_load, sig_gen) * 5669.29 / 3600, "Wh")
# 13.4 regression test values
rec("p13_4_K_BOL", K_BOL, "W/m2"); rec("p13_4_K_EOL", K_EOL, "W/m2")
rec("p13_4_tol_one_digit", abs(c_T) * 0.5 / f_T * K_BOL, "W/m2", "change of K for a 0.5 K edit of 65 C")
# 13.5 partial shading: K model vs string model (ch05 N5.18, N5.20)
rec("p13_5_K_model_loss_pct", 100 * 0.5 / 18, "%", "area-proportional, one cell at 50 %")
rec("p13_5_ratio_bypass", 7.2 / (100 * 0.5 / 18), "", "N5.18 7.2 %")
rec("p13_5_ratio_nobypass", 30.2 / (100 * 0.5 / 18), "", "N5.20 30.2 %")
# 13.6 residual after a drive that keeps rotating through eclipse
val = json.loads((OUT / "ch13_validation.json").read_text())["rows"]
resid = [100 * (r["closed_an"] - r["sim"] - (r["rep_track"] - r["rep_actual"])) / r["sim"] for r in val]
rec("p13_6_resid_min_pct", min(resid), "%"); rec("p13_6_resid_max_pct", max(resid), "%")

(OUT / "ch13_k_budget.json").write_text(json.dumps(out, indent=1))
(OUT / "ch13_k_budget.log").write_text("\n".join(lines) + "\n")
