#!/usr/bin/env python3
"""D4 Chapter 3: reliability block diagrams and redundancy, worked on EOSAT-1.

Importable module (the Chapter 3 and 4 figures and Chapter 4's script use it) and a report.
Standard library + numpy + scipy + PyYAML.

    python3 analysis/ch03_rbd_eosat1.py            # full report (Monte Carlo takes ~1 min)
    python3 analysis/ch03_rbd_eosat1.py --json     # same, machine readable

Inputs: EOSAT-1 configs (sim/configs/eosat1), C2O planning rates
(design/configs/reliability_rates.yaml), the block list of analysis/00_baseline_check.py
(reproduced here so the chapter's numbers do not depend on running the planning script), and
analysis/data/ch03_power_budget.json written by ch03_one_wing_power.py.

Sections of the report:
  3A  mission-success RBD (H1 reproduced), block contributions, Monte Carlo check, t = 0 limit
  3B  cold standby: OBC pair, limits d -> 0 and d = 1, quadrature check of the conditioning integral
  3C  k-of-n: D1 benchmark, EOSAT-1 wheels at 1, 3, 5 years
  3D  switching coverage on the OBC pair; break-even coverage against a half-rate single unit
  3E  common cause (beta factor) on the transponder pair and on the hot star-camera pair
  3F  one-shot events: success-run sample size for the patch release
  3G  architecture sensitivities (magnetometer out, GPS in, EPS single, magnetometer duplicated,
      wings 2-of-2), and the one-wing power case
  3H  UHF beacon lifeline function
  3I  Monte Carlo convergence (10^4, 10^5, 10^6 histories)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy import integrate, optimize

VOL = Path(__file__).resolve().parents[1]
ROOT = VOL.parents[1]
CFG = ROOT / "sim" / "configs" / "eosat1"
RATES = ROOT / "design" / "configs" / "reliability_rates.yaml"
HPY = 365.25 * 24.0
SEED = 20261201


def _load(p: Path) -> dict:
    with p.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


eps = _load(CFG / "subsystems" / "eps.yaml")
aocs = _load(CFG / "subsystems" / "aocs.yaml")
ttc = _load(CFG / "subsystems" / "ttc.yaml")
rates = _load(RATES)
FIT = {k: float(v["fit"]) for k, v in rates["types"].items()}
ONE_SHOT = {k: float(v.get("one_shot", 1.0)) for k, v in rates["types"].items()}
DORMANT = float(rates["dormant_ratio"])
DEFAULT_FIT = float(rates["default_fit"])
T = float(eps["array_losses"]["design_life_years"]) * HPY        # 26 298 h
N_WHEELS = int(aocs["reaction_wheels"]["count"])                  # 4
CMD_LOSS_S = float(ttc["cmd_loss_switch_timeout_s"])              # 86 400 s


def lam(fit: float) -> float:
    return fit * 1e-9


def r_exp(fit: float, t: float = T) -> float:
    return math.exp(-lam(fit) * t)


def r_cold(fit: float, t: float = T, d: float = DORMANT, c: float = 1.0) -> float:
    """Cold-standby pair, identical units, dormant ratio d, switching coverage c.
    R = e^{-lt} [1 + c (1 - e^{-d l t}) / d];  d -> 0 gives e^{-lt}(1 + c l t)."""
    l = lam(fit)
    if d == 0.0:
        return math.exp(-l * t) * (1.0 + c * l * t)
    return math.exp(-l * t) * (1.0 + c * (1.0 - math.exp(-d * l * t)) / d)


def r_cold_quad(fit: float, t: float = T, d: float = DORMANT) -> float:
    """Same quantity by numerical quadrature of the conditioning integral
    R = R1(t) + int_0^t f1(u) Rd(u) R2(t-u) du."""
    l = lam(fit)
    f = lambda u: l * math.exp(-l * u) * math.exp(-d * l * u) * math.exp(-l * (t - u))
    val, _ = integrate.quad(f, 0.0, t, epsabs=1e-14, epsrel=1e-12)
    return math.exp(-l * t) + val


def r_k_of_n(r: float, k: int, n: int) -> float:
    return sum(math.comb(n, i) * r**i * (1 - r) ** (n - i) for i in range(k, n + 1))


# name, type, arrangement, params  (identical to analysis/00_baseline_check.py BLOCKS)
BLOCKS = [
    ("structure", "structure", "single", {}),
    ("harness", "harness", "single", {}),
    ("EPS control/MPPT", None, "single", {"fit": FIT["eps"] / 2}),
    ("PDM A/B", None, "cold", {"fit": FIT["eps"] / 2}),
    ("battery", "battery", "single", {}),
    ("solar wings (1 of 2)", "solar_array", "k_of_n", {"k": 1, "n": 2}),
    ("body panels", "solar_array", "single", {"one_shot": 1.0}),
    ("OBC A/B", "obc", "cold", {}),
    ("S-band transponder P/R", "transceiver", "cold", {}),
    ("S-band patch release", "antenna", "single", {}),
    ("reaction wheels (3 of 4)", "reaction_wheel", "k_of_n", {"k": 3, "n": N_WHEELS}),
    ("star cameras (1 of 2)", "star_tracker", "k_of_n", {"k": 1, "n": 2}),
    ("magnetometer", None, "single", {"fit": DEFAULT_FIT}),
    ("magnetorquers (3)", "magnetorquer", "series", {"n": 3}),
    ("gyro unit", None, "single", {"fit": DEFAULT_FIT}),
    ("CSS assembly", "sun_sensor", "single", {}),
    ("thermal hardware", "thermal", "single", {}),
    ("payload imager", "payload", "single", {}),
]


def params(typ, p):
    fit = p.get("fit", FIT.get(typ, DEFAULT_FIT) if typ else DEFAULT_FIT)
    shot = p.get("one_shot", ONE_SHOT.get(typ, 1.0) if typ else 1.0)
    return fit, shot


def block_r(arr, typ, p, t=T, redundant=True, c=1.0, beta=0.0):
    fit, shot = params(typ, p)
    if arr == "single":
        return shot * r_exp(fit, t)
    if arr == "series":
        return (shot * r_exp(fit, t)) ** p["n"]
    if arr == "cold":
        if not redundant:
            return r_exp(fit, t)
        return r_exp(beta * fit, t) * r_cold((1 - beta) * fit, t, c=c)
    if arr == "k_of_n":
        r1 = shot * r_exp(fit, t)
        if not redundant:
            return r1 ** p["k"]
        return r_k_of_n(r1, p["k"], p["n"])
    raise ValueError(arr)


def system_r(t=T, redundant=True, blocks=None):
    blocks = BLOCKS if blocks is None else blocks
    rows = [(n, block_r(a, ty, p, t, redundant)) for n, ty, a, p in blocks]
    return math.prod(r for _, r in rows), rows


def mc_system(t=T, n=400_000, seed=SEED, blocks=None):
    blocks = BLOCKS if blocks is None else blocks
    rng = np.random.default_rng(seed)
    ok = np.ones(n, dtype=bool)
    for name, typ, arr, p in blocks:
        fit, shot = params(typ, p)
        l = lam(fit)
        if arr == "single":
            alive = (rng.random(n) < shot) & (rng.exponential(1 / l, n) > t)
        elif arr == "series":
            alive = np.ones(n, bool)
            for _ in range(p["n"]):
                alive &= (rng.random(n) < shot) & (rng.exponential(1 / l, n) > t)
        elif arr == "cold":
            t1 = rng.exponential(1 / l, n)
            td = rng.exponential(1 / (DORMANT * l), n)
            t2 = rng.exponential(1 / l, n)
            alive = (t1 > t) | ((td > t1) & (t1 + t2 > t))
        elif arr == "k_of_n":
            cnt = np.zeros(n, int)
            for _ in range(p["n"]):
                cnt += (rng.random(n) < shot) & (rng.exponential(1 / l, n) > t)
            alive = cnt >= p["k"]
        ok &= alive
    r = float(ok.mean())
    return r, math.sqrt(r * (1 - r) / n)


def replace(blocks, name, new):
    return [new if b[0] == name else b for b in blocks]


def report() -> dict:
    res: dict = {"inputs": {"T_h": T, "dormant": DORMANT, "wheels": N_WHEELS, "cmd_loss_s": CMD_LOSS_S}}
    # ---------------------------------------------------------------- 3A
    R3, rows = system_r()
    R1, _ = system_r(t=HPY)
    Rss, _ = system_r(redundant=False)
    Rss1, _ = system_r(t=HPY, redundant=False)
    R0, _ = system_r(t=0.0)
    contrib = sorted(((n, 1 - r) for n, r in rows), key=lambda x: -x[1])
    rare = sum(u for _, u in contrib)
    perfect = sorted(((n, R3 / r - R3) for n, r in rows), key=lambda x: -x[1])
    mc, se = mc_system()
    res["3A"] = {"R3": R3, "R1": R1, "R3_single_string": Rss, "R1_single_string": Rss1, "R_t0": R0,
                 "blocks": rows, "contrib": contrib, "sum_unrel": rare, "one_minus_R3": 1 - R3,
                 "gain_if_perfect": perfect[:5], "MC": mc, "MC_se": se, "MC_sigma": (mc - R3) / se,
                 "lambda_T_obc": lam(FIT["obc"]) * T}
    # ---------------------------------------------------------------- 3B
    f = FIT["obc"]
    rs = r_exp(f)
    res["3B"] = {"R_single": rs, "R_cold": r_cold(f), "R_quad": r_cold_quad(f),
                 "R_d0": r_cold(f, d=0.0), "R_d1": r_cold(f, d=1.0), "R_hot": 1 - (1 - rs) ** 2,
                 "U_single": 1 - rs, "U_cold": 1 - r_cold(f), "U_ratio": (1 - rs) / (1 - r_cold(f))}
    # 10-year curves for the figure are made in the figure script
    # ---------------------------------------------------------------- 3C
    w = {}
    for yrs in (1, 3, 5):
        r1 = r_exp(FIT["reaction_wheel"], yrs * HPY)
        w[yrs] = {"R_wheel": r1, "R_3of4": r_k_of_n(r1, 3, 4), "R_3_series": r1**3}
    res["3C"] = {"D1_series": 0.98**3, "D1_3of4": r_k_of_n(0.98, 3, 4), "wheels": w}
    # ---------------------------------------------------------------- 3D
    c95 = r_cold(f, c=0.95)
    half = r_exp(f / 2)
    c_star = optimize.brentq(lambda c: r_cold(f, c=c) - half, 0.0, 1.0)
    c_single = optimize.brentq(lambda c: r_cold(f, c=c) - rs, -1, 1.0)   # = 0 by construction
    res["3D"] = {"R_c095": c95, "U_c095": 1 - c95, "R_half_rate_single": half, "c_breakeven_half": c_star,
                 "c_breakeven_single": c_single,
                 "U_ratio_c095": (1 - rs) / (1 - c95)}
    # ---------------------------------------------------------------- 3E
    ft = FIT["transceiver"]
    out = {}
    for b in (0.0, 0.01, 0.05, 0.10):
        rp = r_exp(b * ft) * r_cold((1 - b) * ft)
        out[b] = {"R_pair": rp, "U_pair": 1 - rp, "benefit": (1 - r_exp(ft)) / (1 - rp)}
    fst = FIT["star_tracker"]
    hot = {}
    for b in (0.0, 0.05, 0.10):
        ri = r_exp((1 - b) * fst)
        rp = r_exp(b * fst) * (1 - (1 - ri) ** 2)
        hot[b] = {"R_pair": rp, "U_pair": 1 - rp}
    # system effect of beta = 0.05 on the transponder pair
    blk_b = [(n, ty, a, dict(p)) for n, ty, a, p in BLOCKS]
    Rb = math.prod(block_r(a, ty, p, beta=(0.05 if n.startswith("S-band transponder") else 0.0))
                   for n, ty, a, p in blk_b)
    res["3E"] = {"transponder": out, "U_single_transceiver": 1 - r_exp(ft), "star_hot": hot,
                 "R3_with_beta005_transponder": Rb}
    # ---------------------------------------------------------------- 3F
    n90 = math.log(0.10) / math.log(0.98)
    res["3F"] = {"n_success_run_R098_C090": n90, "n_ceil": math.ceil(n90),
                 "C_from_10_deployments": 1 - 0.98**10, "R_lower_10_C090": 0.10 ** (1 / 10)}
    # ---------------------------------------------------------------- 3G
    sens = {}
    sens["mag_out"] = system_r(blocks=[b for b in BLOCKS if b[0] != "magnetometer"])[0]
    sens["gps_in"] = system_r(blocks=BLOCKS + [("GPS receiver", "gnss", "single", {})])[0]
    sens["eps_single_1500"] = system_r(blocks=[b for b in BLOCKS if b[0] != "PDM A/B"] and
                                       replace([b for b in BLOCKS if b[0] != "PDM A/B"], "EPS control/MPPT",
                                               ("EPS (one block)", None, "single", {"fit": FIT["eps"]})))[0]
    mag2 = replace(BLOCKS, "magnetometer", ("magnetometer A/B (cold)", None, "cold", {"fit": DEFAULT_FIT}))
    Rm2, rows_m2 = system_r(blocks=mag2)
    sens["mag_duplicated"] = Rm2
    sens["mag_duplicated_top5"] = sorted(((n, 1 - r) for n, r in rows_m2), key=lambda x: -x[1])[:5]
    wings22 = replace(BLOCKS, "solar wings (1 of 2)", ("solar wings (2 of 2)", "solar_array", "k_of_n", {"k": 2, "n": 2}))
    sens["wings_2of2"] = system_r(blocks=wings22)[0]
    sens["wings_2of2_R1"] = system_r(t=HPY, blocks=wings22)[0]
    def r22(shot):
        bl = replace(BLOCKS, "solar wings (1 of 2)",
                     ("solar wings (2 of 2)", "solar_array", "k_of_n", {"k": 2, "n": 2, "one_shot": shot}))
        return system_r(blocks=bl)[0]
    sens["wings_2of2_shot_for_080"] = optimize.brentq(lambda s_: r22(s_) - 0.80, 0.9, 1.0)
    sens["wings_2of2_shot0995"] = r22(0.995)
    # review 2026-12-03: consequence of D4-DR-06 (Chapter 6) for the mission-success RBD -- OBC and PDM
    # switchovers at zero coverage, i.e. each pair counts as its primary alone
    zc = replace(replace(BLOCKS, "OBC A/B", ("OBC A/B (c = 0)", "obc", "single", {})),
                 "PDM A/B", ("PDM A/B (c = 0)", None, "single", {"fit": FIT["eps"] / 2}))
    sens["obc_pdm_c0"] = system_r(blocks=zc)[0]
    sens["obc_pdm_c0_R1"] = system_r(t=HPY, blocks=zc)[0]
    res["3G"] = sens
    pb = VOL / "analysis" / "data" / "ch03_power_budget.json"
    if pb.exists():
        d = json.loads(pb.read_text(encoding="utf-8"))
        pick = lambda key, case, prof: next(r for r in d[key] if r["case"].startswith(case) and r["profile"] == prof)
        res["3G"]["power"] = {k: {p: pick(k, "worst-beta", p) for p in
                                  ("nominal", "nominal_imaging", "manoeuvre", "imaging_continuous", "worst")}
                              for k in ("both_wings", "one_wing")}
        res["3G"]["one_wing_share_worst_beta"] = (pick("one_wing", "worst-beta", "nominal")["gen_avg_w"] /
                                                  pick("both_wings", "worst-beta", "nominal")["gen_avg_w"])
    # ---------------------------------------------------------------- 3H  UHF beacon lifeline
    # [ASSUMPTION] beacon path: structure, harness, EPS control, PDM pair, battery, body panels,
    # OBC pair (the beacon carries HK SID 11 generated by the OBC, ttc.yaml header),
    # UHF transmitter (transceiver rate), UHF antenna (antenna rate and one-shot 0.98)
    life = [b for b in BLOCKS if b[0] in ("structure", "harness", "EPS control/MPPT", "PDM A/B", "battery",
                                          "body panels", "OBC A/B")]
    life += [("UHF beacon transmitter", "transceiver", "single", {}), ("UHF antenna deployment", "antenna", "single", {})]
    res["3H"] = {"R3_beacon": system_r(blocks=life)[0], "R1_beacon": system_r(t=HPY, blocks=life)[0]}
    # ---------------------------------------------------------------- 3I
    conv = {}
    for n in (10_000, 100_000, 1_000_000):
        conv[n] = mc_system(n=n, seed=SEED + n)
    res["3I"] = conv
    # ---------------------------------------------------------------- 3J derived quantities quoted in the text
    w3 = res["3C"]["wheels"][3]
    f = FIT["obc"]
    red_sum = sum(1 - r for n, r in res["3A"]["blocks"] if any(n.startswith(x) for x in
                  ("PDM", "solar wings", "OBC", "S-band transponder", "reaction wheels", "star cameras")))
    pw = res["3G"].get("power", {})
    res["3J"] = {"wheel_unrel_series": 1 - w3["R_3_series"], "wheel_unrel_3of4": 1 - w3["R_3of4"],
                 "wheel_factor": (1 - w3["R_3_series"]) / (1 - w3["R_3of4"]),
                 "obc_c090": r_cold(f, c=0.90), "obc_c099": r_cold(f, c=0.99),
                 "obc_c095_unrel_factor": (1 - r_cold(f, c=0.95)) / (1 - r_cold(f)),
                 "obc_benefit_beta002": (1 - r_exp(f)) / (1 - r_exp(0.02 * f) * r_cold(0.98 * f)),
                 "obc_benefit_beta003": (1 - r_exp(f)) / (1 - r_exp(0.03 * f) * r_cold(0.97 * f)),
                 "U_d0": 1 - r_cold(f, d=0.0), "U_d1": 1 - r_cold(f, d=1.0),
                 "mc_hist_1pct": 1 / (0.01**2 * (1 - r_cold(f))),
                 "n_success_run_R0995": math.log(0.10) / math.log(0.995),
                 "redundant_blocks_unrel_sum": red_sum,
                 "one_wing_vs_estimate": (pw["one_wing"]["nominal"]["gen_avg_w"] / 27.3 - 1) if pw else None}
    return res


def main():
    res = report()
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1, default=str))
        return
    a = res["3A"]
    print(f"T = {T:.0f} h; dormant ratio {DORMANT}; command-loss timer {CMD_LOSS_S:.0f} s")
    print("\n3A mission-success RBD")
    for n, r in a["blocks"]:
        print(f"   {n:28s} R = {r:.5f}  1-R = {1-r:.5f}")
    print(f"   R(3 y) = {a['R3']:.6f}; R(1 y) = {a['R1']:.6f}")
    print(f"   single string: R(3 y) = {a['R3_single_string']:.6f}; R(1 y) = {a['R1_single_string']:.6f}")
    print(f"   t = 0 limit {a['R_t0']:.6f}")
    print(f"   sum of block unreliabilities {a['sum_unrel']:.4f} vs 1 - R {a['one_minus_R3']:.4f}")
    print(f"   MC {a['MC']:.4f} +/- {a['MC_se']:.4f} ({a['MC_sigma']:+.1f} sigma)")
    print("   gain in R(3 y) if block perfect:", ", ".join(f"{n} +{g:.4f}" for n, g in a["gain_if_perfect"]))
    b = res["3B"]
    print("\n3B cold standby OBC")
    print(f"   single {b['R_single']:.5f}; cold {b['R_cold']:.6f}; quad {b['R_quad']:.6f}; d=0 {b['R_d0']:.6f};"
          f" d=1 {b['R_d1']:.6f}; hot {b['R_hot']:.6f}; U ratio {b['U_ratio']:.1f}")
    c = res["3C"]
    print(f"\n3C D1 benchmark: series {c['D1_series']:.4f}, 3-of-4 {c['D1_3of4']:.4f}")
    for y, v in c["wheels"].items():
        print(f"   {y} y: wheel {v['R_wheel']:.4f}, 3-of-4 {v['R_3of4']:.4f}, 3 in series {v['R_3_series']:.4f}")
    d = res["3D"]
    print(f"\n3D coverage: c=0.95 pair {d['R_c095']:.5f} (U {d['U_c095']:.5f}, U ratio {d['U_ratio_c095']:.1f});"
          f" half-rate single {d['R_half_rate_single']:.5f}; break-even c = {d['c_breakeven_half']:.3f}")
    e = res["3E"]
    print(f"\n3E transponder single U = {e['U_single_transceiver']:.5f}")
    for k, v in e["transponder"].items():
        print(f"   beta {k:.2f}: pair R {v['R_pair']:.5f}  U {v['U_pair']:.5f}  benefit x{v['benefit']:.1f}")
    for k, v in e["star_hot"].items():
        print(f"   star hot beta {k:.2f}: R {v['R_pair']:.5f} U {v['U_pair']:.5f}")
    print(f"   system R(3 y) with beta 0.05 on transponders {e['R3_with_beta005_transponder']:.4f}")
    f3 = res["3F"]
    print(f"\n3F success run n = {f3['n_success_run_R098_C090']:.2f} -> {f3['n_ceil']}; 10 deployments: C = "
          f"{f3['C_from_10_deployments']:.3f}; R_lower(90 %) = {f3['R_lower_10_C090']:.3f}")
    g = res["3G"]
    print(f"\n3G mag out {g['mag_out']:.4f}; GPS in {g['gps_in']:.4f}; EPS single {g['eps_single_1500']:.4f};"
          f" mag duplicated {g['mag_duplicated']:.4f}; wings 2-of-2 {g['wings_2of2']:.4f} (1 y {g['wings_2of2_R1']:.4f})")
    print(f"   wings 2-of-2: one-shot needed for R(3 y) = 0.80: {g['wings_2of2_shot_for_080']:.4f};"
          f" with one-shot 0.995: {g['wings_2of2_shot0995']:.4f}")
    print(f"   OBC and PDM switchover coverage 0 (D4-DR-06): R(3 y) {g['obc_pdm_c0']:.4f}; R(1 y) {g['obc_pdm_c0_R1']:.4f}")
    print("   top 5 with mag duplicated:", ", ".join(f"{n} {u:.4f}" for n, u in g["mag_duplicated_top5"]))
    if "power" in g:
        for k, v in g["power"].items():
            print("  ", k, {p: (round(x["gen_avg_w"], 2), round(x["load_avg_w"], 2), round(x["margin_ratio"], 3))
                           for p, x in v.items()})
        print(f"   one-wing share of worst-beta generation {g['one_wing_share_worst_beta']:.3f}")
    h = res["3H"]
    print(f"\n3H UHF beacon lifeline R(3 y) {h['R3_beacon']:.4f}; R(1 y) {h['R1_beacon']:.4f}")
    j = res["3J"]
    print(f"\n3J wheels unrel {j['wheel_unrel_series']:.4f} -> {j['wheel_unrel_3of4']:.4f} (x{j['wheel_factor']:.1f});"
          f" OBC c=0.90 {j['obc_c090']:.5f}, c=0.99 {j['obc_c099']:.5f}; c=0.95 unrel factor {j['obc_c095_unrel_factor']:.2f};"
          f" OBC benefit beta 0.02 x{j['obc_benefit_beta002']:.1f}, 0.03 x{j['obc_benefit_beta003']:.1f};"
          f" U(d=0) {j['U_d0']:.5f} U(d=1) {j['U_d1']:.5f}; MC histories for 1 % {j['mc_hist_1pct']:.2e};"
          f" n(0.995) {j['n_success_run_R0995']:.1f}; redundant blocks sum {j['redundant_blocks_unrel_sum']:.4f};"
          f" one wing vs 27.3 W estimate {100*j['one_wing_vs_estimate']:+.1f} %")
    print("\n3I MC convergence:", ", ".join(f"n={n}: {r:.4f}+/-{s:.4f}" for n, (r, s) in res["3I"].items()))


if __name__ == "__main__":
    main()
