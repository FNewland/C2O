#!/usr/bin/env python3
"""Chapter 11 (Cost, Schedule and Earned Value): every number the chapter computes.

  11A  WBS roll-up of the X-06 lines; the EOSAT-1 Phase B-D activity network (EXTENSIONS_ch11
       E11-1) solved by a critical-path (CPM) forward/backward pass; schedule margin to the
       required delivery date. The solver is checked on a hand-solved six-activity network.
  11B  D1 mass CERs line by line at EOSAT-1 masses vs the bottom-up lines (H4).
  11C  Cost Monte Carlo: H4 rerun (independent elements) plus a Gaussian-copula run with a
       common pairwise correlation, to show what independence hides.
  11D  EVM at month 15 (H5) recomputed; earned-schedule forecast as a second method, using a
       planned-value curve fitted to the X-11 point (PV = 55 % of BAC at month 15 of 31).

Usage: python3 ch11_cpm.py [--json ch11_results.json]
Functions cpm() and eosat_network() are imported by ch12_readiness.py and the figure scripts.
"""
import argparse
import datetime as dt
import json
import math
import pathlib
import subprocess
import sys

import numpy as np
import yaml
from scipy import optimize, special, stats

HERE = pathlib.Path(__file__).resolve().parent
ext = yaml.safe_load(open(HERE / "d2_extensions.yaml", encoding="utf-8"))
KO = dt.date.fromisoformat(str(ext["milestones"]["KO_phaseB"]))


def cpm(acts):
    """acts: dict id -> (duration, [predecessors]). Returns dict id -> ES, EF, LS, LF, TF."""
    order, seen = [], set()

    def visit(a):
        if a in seen:
            return
        for p in acts[a][1]:
            visit(p)
        seen.add(a)
        order.append(a)
    for a in acts:
        visit(a)
    r = {a: {} for a in acts}
    for a in order:
        d, pr = acts[a]
        es = max((r[p]["EF"] for p in pr), default=0.0)
        r[a].update(ES=es, EF=es + d)
    end = max(r[a]["EF"] for a in acts)
    succ = {a: [b for b in acts if a in acts[b][1]] for a in acts}
    for a in reversed(order):
        lf = min((r[s]["LS"] for s in succ[a]), default=end)
        r[a].update(LF=lf, LS=lf - acts[a][0])
        r[a]["TF"] = r[a]["LS"] - r[a]["ES"]
    return r, end


def eosat_network(imager_em_before_pdr=False):
    """EOSAT-1 Phase B-D network in weeks from Phase B kick-off [ASSUMPTION E11-1].
    Review milestones are zero-duration activities; review meetings themselves are not modelled."""
    a = {
        "A": (10, []),            # system definition, requirement baseline -> SRR
        "SRR": (0, ["A"]),
        "B": (17, ["SRR"]),       # bus preliminary design -> PDR
        "C": (26, ["SRR"]),       # imager EM design and build
        "D": (8, ["C"]),          # imager EM thermal-vacuum and imaging test
        "PDR": (0, ["B"] + (["D"] if imager_em_before_pdr else [])),
        "E": (52, ["PDR"]),       # propulsion module procurement (long lead)
        "F": (35, ["PDR"]),       # bus detailed design
        "G": (18, ["D", "PDR"]),  # imager detailed design from EM results
        "H": (24, ["PDR"]),       # avionics EM and FlatSat
        "CDR": (0, ["F", "G", "H"]),
        "I": (30, ["CDR"]),       # bus PFM units procurement and build
        "J": (34, ["CDR"]),       # imager PFM build and unit test
        "L": (6, ["I", "J", "E"]),  # PFM integration
        "M": (4, ["L"]),          # protoflight environmental test campaign
        "QR": (0, ["M"]),
        "O": (16, ["QR"]),        # final functional tests, FCA/PCA, acceptance data package
        "AR": (0, ["O"]),
        "P": (20, ["CDR"]),       # operations products (cards, database) [runs in parallel]
        "S": (14, ["P", "QR"]),   # operational validation, simulation campaign
        "ORR": (0, ["S", "AR"]),
    }
    return a


def week_to_date(w):
    return KO + dt.timedelta(days=round(w * 7))


def main():
    out = {"date": dt.date.today().isoformat()}
    tmp = HERE / "_ch11_baseline.json"
    subprocess.run([sys.executable, str(HERE / "00_baseline_check.py"), "--json", str(tmp)],
                   check=True, stdout=subprocess.DEVNULL)
    Bl = json.load(open(tmp, encoding="utf-8"))
    tmp.unlink()

    def sec(t):
        print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)

    # ------------------------------------------------------------ check network
    sec("CPM solver check (hand-solved network)")
    hand = {"A": (3, []), "B": (4, ["A"]), "C": (2, ["A"]), "D": (5, ["B"]), "E": (3, ["C"]),
            "F": (2, ["D", "E"])}
    r, end = cpm(hand)
    crit = [k for k in hand if abs(r[k]["TF"]) < 1e-9]
    print(f"  end {end} (hand: 14); critical {crit} (hand: A B D F); TF C {r['C']['TF']}, E {r['E']['TF']} (hand: 4, 4)")
    assert end == 14 and crit == ["A", "B", "D", "F"] and r["C"]["TF"] == 4 and r["E"]["TF"] == 4
    out["check"] = dict(end=end, critical=crit)

    # ------------------------------------------------------------ 11A WBS
    sec("11A  WBS roll-up of X-06 (kCAD 2025)")
    bu = {k: v[0] for k, v in ext["bottom_up"].items()}
    wbs = {"1 Project management, SE, PA": ["pm_se_ma"],
           "2.1 Platform": ["structure", "eps", "obdh", "aocs", "ttc", "thermal", "harness", "propulsion"],
           "2.2 Payload (imager)": ["payload"],
           "2.3 Flight software": ["software"],
           "2.4 Assembly, integration and test": ["ait"],
           "3 Launch services": ["launch"],
           "4 Ground segment": ["ground"],
           "5 Operations (2 yr + disposal)": ["operations"]}
    roll = {k: sum(bu[x] for x in v) for k, v in wbs.items()}
    tot = sum(roll.values())
    for k, v in roll.items():
        print(f"  {k:<36} {v:5.0f}  {v/tot*100:4.1f} %")
    print(f"  total {tot:.0f} (H4: {Bl['H4']['total']:.0f})")
    assert abs(tot - Bl["H4"]["total"]) < 1e-6
    space = sum(roll[k] for k in roll if k.startswith("2"))
    out["11A_wbs"] = dict(roll=roll, total=tot, space_segment=space)
    print(f"  space segment (2.x) {space:.0f}")

    # ------------------------------------------------------------ 11A CPM
    sec("11A  EOSAT-1 network (weeks from Phase B kick-off)")
    net = eosat_network()
    r, end = cpm(net)
    for k in net:
        x = r[k]
        print(f"  {k:<4} d={net[k][0]:>3} ES {x['ES']:6.1f} EF {x['EF']:6.1f} TF {x['TF']:5.1f}"
              f"  {week_to_date(x['EF']) if net[k][0]==0 else ''}")
    crit = [k for k in net if abs(r[k]["TF"]) < 1e-9 and net[k][0] > 0]
    ms = {k: dt.date.fromisoformat(str(v)) for k, v in ext["milestones"].items()}
    chk = {m: ((ms[m] - KO).days / 7, r[m]["EF"]) for m in ("SRR", "PDR", "CDR", "QR", "AR")}
    for m, (w_ms, w_net) in chk.items():
        print(f"  {m}: X-07 week {w_ms:.1f}, network EF {w_net:.1f}")
    deliver_req = (dt.date(2026, 7, 6) - KO).days / 7       # [ASSUMPTION E11-2] delivery to launch provider
    t0_w = (ms["T0"] - KO).days / 7
    margin_wk = deliver_req - r["AR"]["EF"]
    print(f"  critical activities: {crit}")
    print(f"  AR EF week {r['AR']['EF']:.1f}; required delivery week {deliver_req:.1f} ({dt.date(2026,7,6)});"
          f" schedule margin {margin_wk:.1f} weeks = {margin_wk/r['AR']['EF']*100:.1f} % of KO->AR; T0 week {t0_w:.1f}")
    out["11A_cpm"] = dict(acts={k: dict(dur=net[k][0], **r[k]) for k in net}, critical=crit,
                          milestones_check=chk, deliver_req_wk=deliver_req, t0_wk=t0_w,
                          margin_wk=margin_wk, margin_pct=margin_wk / r["AR"]["EF"] * 100,
                          tf={k: r[k]["TF"] for k in net})

    # ------------------------------------------------------------ 11B CER
    sec("11B  D1 mass CERs at EOSAT-1 masses vs bottom-up")
    nodes = Bl["H1"]["nodes"]
    rows = {}
    bu_map = {"structure": "structure", "eps": "eps", "ttc": "ttc", "obdh": "obdh", "aocs": "aocs",
              "prop": "propulsion", "payload": "payload"}
    for k, (a_, b_) in ext["d1_cer"].items():
        m = sum(nodes[n] for n in ext["cer_mass_groups"][k])
        c = a_ * m ** b_
        rows[k] = dict(mass=m, cer=c, bu=bu[bu_map[k]], ratio=c / bu[bu_map[k]])
        print(f"  {k:<9} m {m:5.2f} kg  CER {c:7.0f}  bottom-up {bu[bu_map[k]]:4.0f}  ratio {c/bu[bu_map[k]]:5.1f}")
    cs, bs = sum(v["cer"] for v in rows.values()), sum(v["bu"] for v in rows.values())
    print(f"  total CER {cs:.0f} vs {bs:.0f} -> {cs/bs:.1f} (H4 {Bl['H4']['cer_ratio']:.1f})")
    out["11B"] = dict(rows=rows, cer=cs, bu=bs, ratio=cs / bs)

    # ------------------------------------------------------------ 11C MC with correlation
    sec("11C  Monte Carlo: independent (H4) vs correlated (Gaussian copula)")
    H4 = Bl["H4"]
    print(f"  H4 independent: P50 {H4['p50']:.0f}, P70 {H4['p70']:.0f}, P80 {H4['p80']:.0f}; point at P{H4['point_percentile']:.0f}")
    items = list(ext["bottom_up"].items())
    N = ext["mc_draws"]

    def run(rho, seed):
        rng = np.random.default_rng(seed)
        k = len(items)
        C = np.full((k, k), rho)
        np.fill_diagonal(C, 1.0)
        Z = rng.standard_normal((N, k)) @ np.linalg.cholesky(C).T
        U = stats.norm.cdf(Z)
        tot = np.zeros(N)
        for j, (name, (est, dist, s, _)) in enumerate(items):
            u, z = U[:, j], Z[:, j]
            if dist == "normal":
                x = est + s * est * z
            elif dist == "lognormal":
                q = math.log((1 + math.sqrt(1 + 4 * s * s)) / 2)
                x = est * np.exp(math.sqrt(q) * z)
            elif dist == "triangular":
                h = s * math.sqrt(6) * est
                lo = est - h
                x = np.where(u < 0.5, lo + np.sqrt(u * 2 * h * h), est + h - np.sqrt((1 - u) * 2 * h * h))
            else:  # uniform
                h = s * math.sqrt(3) * est
                x = est - h + 2 * h * u
            tot += x
        return np.percentile(tot, [50, 70, 80]), tot
    res = {}
    for rho in (0.0, 0.3):
        p, tot_ = run(rho, ext["mc_seed"])
        res[rho] = dict(p50=p[0], p70=p[1], p80=p[2], sd=float(tot_.std()),
                        pct_of_indep_p70=float((tot_ <= Bl["H4"]["p70"]).mean() * 100))
        print(f"  rho {rho:.1f}: P50 {p[0]:.0f}, P70 {p[1]:.0f}, P80 {p[2]:.0f}, sd {tot_.std():.0f},"
              f" P80-P50 {p[2]-p[0]:.0f}, P80/P50 {p[2]/p[0]:.3f}")
    # analytic check of the sd growth for rho: var = sum s_i^2 + rho * sum_{i!=j} s_i s_j
    sds = []
    for name, (est, dist, s, _) in items:
        if dist == "lognormal":
            q = math.log((1 + math.sqrt(1 + 4 * s * s)) / 2)
            sds.append(est * math.sqrt((math.exp(q) - 1) * math.exp(q)))
        else:
            sds.append(s * est)
    sds = np.array(sds)
    var0 = (sds ** 2).sum()
    var3 = var0 + 0.3 * (sds.sum() ** 2 - var0)
    print(f"  check sd (moments): rho 0 {math.sqrt(var0):.0f}, rho 0.3 {math.sqrt(var3):.0f}"
          f" (copula on normal scores approximates rho for the skewed lines)")
    out["11C"] = dict(independent=res[0.0], rho03=res[0.3], sd_mom0=math.sqrt(var0), sd_mom3=math.sqrt(var3))

    # ------------------------------------------------------------ 11D EVM
    sec("11D  EVM at month 15 and earned schedule")
    e = ext["evm"]
    bac = sum(bu[k] for k in e["bac_lines"])
    T, t = e["duration_months"], e["status_month"]
    pv, ev, ac = bac * e["pv_frac"], bac * e["ev_frac"], bac * e["ac_frac"]
    cv, sv = ev - ac, ev - pv
    cpi, spi = ev / ac, ev / pv
    eac = dict(cpi=bac / cpi, budget=ac + (bac - ev), composite=ac + (bac - ev) / (cpi * spi))
    tcpi = (bac - ev) / (bac - ac)
    vac = bac - eac["cpi"]
    print(f"  BAC {bac:.0f}; PV {pv:.0f} EV {ev:.0f} AC {ac:.0f}; CV {cv:+.0f} SV {sv:+.0f}; CPI {cpi:.3f} SPI {spi:.3f}")
    print(f"  EAC {eac['cpi']:.0f} / {eac['budget']:.0f} / {eac['composite']:.0f}; VAC {vac:+.0f}; TCPI {tcpi:.3f}")
    # PV curve: regularised incomplete beta I_x(a, b) with a = 2, b solved so that I(15/31) = 0.55
    a_ = 2.0
    b_ = optimize.brentq(lambda b: special.betainc(a_, b, t / T) - e["pv_frac"], 0.5, 10)

    def PV(m):
        return bac * special.betainc(a_, b_, np.clip(np.asarray(m) / T, 0, 1))
    t_es = optimize.brentq(lambda m: PV(m) - ev, 0, t)
    spi_t = t_es / t
    ieac_t = T / spi_t
    print(f"  PV curve beta(2, {b_:.3f}); earned schedule ES = {t_es:.2f} months at AT = {t};"
          f" SPI(t) {spi_t:.3f}; forecast {ieac_t:.1f} months (SPI($) method {T/spi:.1f})")
    # slip vs schedule margin
    slip_cost = T / spi - T
    slip_es = ieac_t - T
    margin_m = out["11A_cpm"]["margin_wk"] * 7 / 30.44
    print(f"  forecast slip {slip_cost:.1f} (SPI$) / {slip_es:.1f} (ES) months vs schedule margin {margin_m:.1f} months")
    # recovery: CPI needed and monthly burn for the remaining work
    rem_months = T - t
    print(f"  to finish on BAC in {rem_months} months: TCPI {tcpi:.3f}; remaining budget {bac-ac:.0f} for work {bac-ev:.0f}")
    out["11D"] = dict(bac=bac, pv=pv, ev=ev, ac=ac, cv=cv, sv=sv, cpi=cpi, spi=spi, eac=eac, vac=vac,
                      tcpi=tcpi, beta_b=b_, t_es=t_es, spi_t=spi_t, forecast_es=ieac_t,
                      forecast_spi=T / spi, slip_spi=slip_cost, slip_es=slip_es, margin_months=margin_m)

    # ------------------------------------------------------------ extra numbers and problems
    sec("Extra numbers and problem answers")
    pa = {}
    pa["space_share"] = space / tot * 100
    pa["launch_ground_ops"] = roll["3 Launch services"] + roll["4 Ground segment"] + roll["5 Operations (2 yr + disposal)"]
    pa["prop_at_cdr_finish"] = r["CDR"]["EF"] + net["E"][0]
    pa["prop_at_cdr_push"] = pa["prop_at_cdr_finish"] - r["L"]["ES"]
    pa["r04_draw_weeks"] = 0.35 * 3 * 30.44 / 7
    pa["margin_cost"] = out["11A_cpm"]["margin_wk"] * 7 / 30.44 * bac / T
    pa["late_weeks_es"] = (slip_es - margin_m) * 30.44 / 7
    p2 = {"A": (4, []), "B": (6, ["A"]), "C": (3, ["A"]), "D": (8, ["B"]), "E": (5, ["B", "C"]), "F": (2, ["C"]),
          "G": (7, ["D"]), "H": (4, ["E", "F"]), "I": (3, ["G", "H"]), "J": (6, ["E"]), "K": (2, ["I", "J"]), "L": (1, ["K"])}
    r2, e2 = cpm(p2)
    pa["P2"] = dict(end=e2, crit=[k for k in p2 if abs(r2[k]["TF"]) < 1e-9], J=r2["J"])
    import itertools
    outc = {}
    for o1, o2 in itertools.product((0, 1), (0, 1)):
        outc[3 * o1 + 2 * o2] = outc.get(3 * o1 + 2 * o2, 0) + (0.35 if o1 else 0.65) * (0.20 if o2 else 0.80)
    pa["P3_expected"] = 0.35 * 3 + 0.20 * 2
    pa["P3_dist"] = dict(sorted(outc.items()))
    xs = [1980, 2030, 2060, 2090, 2110, 2140, 2170, 2210, 2260, 2340]
    pa["P4"] = (float(np.percentile(xs, 50)), float(np.percentile(xs, 70)))
    pa["P5"] = [math.sqrt(100**2 + 60**2 + 2 * rr * 100 * 60) for rr in (0, 0.3, 1)]
    pv6, ev6, ac6, b6 = 380, 342, 400, 900
    pa["P6"] = dict(cv=ev6 - ac6, sv=ev6 - pv6, cpi=ev6 / ac6, spi=ev6 / pv6, eac=b6 / (ev6 / ac6),
                    vac=b6 - b6 / (ev6 / ac6), tcpi=(b6 - ev6) / (b6 - ac6), ratio=((b6 - ev6) / (b6 - ac6)) / (ev6 / ac6))
    pa["P8"] = ((eac["cpi"] - bac) / eac["cpi"] * 100, (eac["cpi"] - bac) / bac * 100)
    pa["tcpi_over_cpi"] = tcpi / cpi
    for k, v in pa.items():
        print(f"  {k}: {v}")
    out["extra"] = pa

    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    aa = ap.parse_args()
    if aa.json:
        json.dump(out, open(HERE / aa.json, "w", encoding="utf-8"), indent=1, default=float)
    print("\ndone")


if __name__ == "__main__":
    main()
