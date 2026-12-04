#!/usr/bin/env python3
"""S6 Ch 7 -- unit conversions, TID budget and radiation design margins for the OBC, physics SEU
rate of the GR712RC on-chip SRAM, simulator vs physics SDRAM rate, SEL probability.

Environment inputs are D3's (The Space Environment and Its Effects) computed products, read from
its analysis folder: dose-depth (ch06_dose_depth.out.json, AP-8 MIN / AE-8 MAX / ECSS ESP 95 %,
3-yr design life), sector dose at the OBC (ch06_sector.out.json), the orbit-averaged LET spectrum at
the OBC behind the sector shielding (ch07_see_rate.out.json: BON2020 LIS upper bound and force-field
400 MV), the generic-SDRAM rates, and the along-track trapped-proton series (data/ch06_spectra.json).
Device input: GR712RC on-chip SRAM sigma_sat = 1.6e-8 cm^2/bit over 432 128 bits (Sturesson 2011);
Weibull onset/width/shape not published there [ASSUMPTION: L0 = 1 MeV cm2/mg, W = 15, s = 1.5,
with sensitivity on L0 and an upper bound from a step cross section].
Rate method: thin sensitive volume, isotropic omnidirectional flux, effective LET L/mu
(ECSS-E-HB-10-12 thin-RPP limit), as D3; D3's own SDRAM rate is reproduced as a check.
"""
from __future__ import annotations
import json, math
import numpy as np
from ch05_08_common import Log, D3, DAY, DESIGN_LIFE_YR

L = Log("ch07_radiation")

# ---------------------------------------------------------------- units
L.rec("1 Gy in rad", 100.0)
rho_si, e_pair, q = 2.329e3, 3.6e-6, 1.602176634e-19   # mg/cm3, MeV per pair, C
pc_per_um = 1.0 * rho_si * 1e-4 / e_pair * q * 1e12          # LET 1 MeV cm2/mg -> pC/um
L.rec("charge per um for LET 1 MeV cm2/mg in Si", pc_per_um, "pC/um", "D3 Ch 4: 96.48 MeV cm2/mg per pC/um")
L.rec("LET per pC/um", 1 / pc_per_um, "MeV cm2/mg")

# ---------------------------------------------------------------- TID
dd = json.loads((D3 / "ch06_dose_depth.out.json").read_text())
mm = dd["mm"]
tot3, tot2 = dd["3yr_0.95"]["total"], dd["2yr_0.95"]["total"]
sec = json.loads((D3 / "ch06_sector.out.json").read_text())
sector3 = sec["3yr_0.95"]["sector_dose_rad"]
L.rec("D3 sector dose at OBC, 3 yr 95%", sector3 / 1e3, "krad(Si)")
cases = {}
for t in (1.0, 2.5, 4.0):
    i = mm.index(t)
    cases[t] = tot3[i]
    L.rec(f"solid-sphere dose {t} mm Al, 3 yr 95%", tot3[i] / 1e3, "krad(Si)")
    L.rec(f"solid-sphere dose {t} mm Al, 2 yr 95%", tot2[i] / 1e3, "krad(Si)")
    L.rec(f"part rating for RDM 2 at {t} mm", 2 * tot3[i] / 1e3, "krad(Si)")
    L.rec(f"GR712RC RDM at {t} mm", 300e3 / tot3[i])
    for r in (10, 20, 50):
        L.rec(f"RDM of {r} krad part at {t} mm", r * 1e3 / tot3[i])
L.rec("GR712RC RDM, sector dose", 300e3 / sector3)
L.rec("part rating for RDM 2, sector dose", 2 * sector3 / 1e3, "krad(Si)")
L.rec("RDM of 20 krad part, sector dose", 20e3 / sector3)
L.rec("E4 interim requirement vs RDM2 at 2.5 mm", 12.0 / (2 * cases[2.5] / 1e3))
# independent check: D1 rule 1-3 krad/yr behind 2-3 mm Al
L.rec("D1 rule range over 3 yr", "3-9", "krad(Si)", f"D3 2.5 mm value {cases[2.5]/1e3:.2f} inside")
L.rec("dose share electrons at 2.5 mm", dd["3yr_0.95"]["e"][mm.index(2.5)] / cases[2.5] * 100, "%")
L.rec("dose share solar protons at 2.5 mm", dd["3yr_0.95"]["s"][mm.index(2.5)] / cases[2.5] * 100, "%")
L.rec("dose ratio 1 mm / 4 mm", cases[1.0] / cases[4.0])

# ---------------------------------------------------------------- SEU rate
see = json.loads((D3 / "ch07_see_rate.out.json").read_text())
spec = see["gcr_LIS_integral_LET_spectrum"]
Lc = np.array(spec["L"])
def hist(F):
    F = np.array(F); H = F - np.append(F[1:], 0.0); return H     # per-bin omni flux, cm^-2 s^-1
H_LIS, H_FF = hist(spec["F_gt_L"]), hist(spec["F_gt_L_FF400"])

def weib(Lx, sat, L0, W, s):
    Lx = np.asarray(Lx, float)
    return np.where(Lx > L0, sat * (1 - np.exp(-(np.clip(Lx - L0, 0, None) / W) ** s)), 0.0)
def rate(H, sig, nmu=400):
    mu = (np.arange(nmu) + 0.5) / nmu
    return float(sum(h * np.mean(sig(l / mu) * mu) for h, l in zip(H, Lc)))  # per bit per s

# check: reproduce D3's SDRAM GCR rate with D3's device parameters
hi = see["device_assumption"]["HI"]
r_chk = rate(H_LIS, lambda x: weib(x, hi["sigma_sat"], hi["L0"], hi["W"], hi["s"])) * DAY
L.rec("check: D3 SDRAM GCR LIS rate reproduced", r_chk, "/bit/day", f"D3 value {see['gcr_LIS_rate_bit_day']:.4e}")

SAT, NB = 1.6e-8, 432128
W, S = 15.0, 1.5
res = {}
for L0 in (0.5, 1.0, 3.0):
    for lab, H in (("LIS", H_LIS), ("FF400", H_FF)):
        r = rate(H, lambda x: weib(x, SAT, L0, W, S)) * DAY
        res[(L0, lab)] = r
        L.rec(f"GR712RC SRAM GCR rate L0={L0} {lab}", r, "/bit/day")
        L.rec(f"GR712RC SRAM upsets/day L0={L0} {lab}", r * NB, "/day")
# step-function upper bound (sigma_sat above L0, effective LET), closed form in mu
L0 = 1.0
step = float(np.sum(H_LIS * SAT * 0.5 * np.minimum(1.0, (Lc / L0) ** 2) * (Lc > 0))) * DAY
# effective-LET step: integral_0^1 [L/mu > L0] mu dmu = 0.5*(1 - 0) if L>=L0 else 0.5*(L/L0)^2
L.rec("upper bound step sigma L0=1 LIS", step, "/bit/day", "must exceed Weibull value")
L.rec("Weibull/step ratio L0=1 LIS", res[(1.0, "LIS")] / step)
# limiting case: normal incidence only, sigma_sat * flux(>L0) * 1/2 (hemisphere projected) ~ order check
L.rec("omni flux LET>1 at OBC LIS", see["gcr_LIS_flux_LET_gt_1"], "cm^-2 s^-1")
L.rec("omni flux LET>10 at OBC LIS", see["gcr_LIS_flux_LET_gt_10"], "cm^-2 s^-1")
L.rec("GR712RC device upsets per year L0=1 LIS", res[(1.0, "LIS")] * NB * 365.25, "/yr")
# critical charge
for d_um in (0.35, 1.35):
    L.rec(f"Qcrit from L0=1 over {d_um} um", 1.0 * pc_per_um * d_um * 1e3, "fC")

# ---------------------------------------------------------------- SDRAM: simulator vs physics
BITS_DATA = 256 * 2**20 * 8
f = 39 / 32
for k in ("quiet_upsets_per_day_256MB_LIS", "quiet_upsets_per_day_256MB_FF400", "sep_ww_upsets_per_day_256MB"):
    L.rec(f"D3 {k} (data bits)", see[k], "/day")
    L.rec(f"{k} incl. check bits x39/32", see[k] * f, "/day")
L.rec("simulator upsets/day", 1.5e-4 * DAY, "/day")
L.rec("simulator / physics LIS (codeword bits)", 1.5e-4 * DAY / (see["quiet_upsets_per_day_256MB_LIS"] * f))
L.rec("simulator / physics FF400 (codeword bits)", 1.5e-4 * DAY / (see["quiet_upsets_per_day_256MB_FF400"] * f))
L.rec("worst week / quiet LIS", see["sep_ww_factor_over_quiet"])
L.rec("trapped share of quiet LIS rate", see["trapped_share_LIS"] * 100, "%")
L.rec("trapped peak over mean along track", see["trapped_peak_over_mean"])
L.rec("GCR polar over orbit mean", see["gcr_polar_over_mean"])

# SAA from the along-track series (1 day, 60 s)
sp = json.loads((D3 / "data" / "ch06_spectra.json").read_text())
EP = sp["EP"]; i10 = EP.index(10.0)
p10 = np.array(sp["series"]["p"])[i10]
lat, lon = np.array(sp["series"]["lat"]), np.array(sp["series"]["lon"])
lon = (lon + 180) % 360 - 180
box = (lat > -55) & (lat < 10) & (lon > -110) & (lon < 30)
L.rec("1-day series: share of >10 MeV flux in SAA box", p10[box].sum() / p10.sum() * 100, "%", "D3 7-day value 99.8 %")
L.rec("1-day series: time with >10 MeV flux > 1 /cm2/s", np.mean(p10 > 1) * 100, "%", "D3 7-day value 6.8 %")
L.rec("1-day series: SAA passes (contiguous >1)", int(np.sum(np.diff((p10 > 1).astype(int)) == 1)), "passes/day")

# SEL: D3 generic COTS SDRAM SEL rate, 3-year probability
sel = see["sel_rate_per_day_LIS"]
for yrs in (ACT := 2.0, DESIGN_LIFE_YR):
    m = sel * yrs * 365.25
    L.rec(f"COTS SDRAM SEL P(>=1) over {yrs:g} yr (2 devices, D3 assumption)", (1 - math.exp(-m)) * 100, "%")
L.rec("GR712RC SEL test LET (no SEL)", 118, "MeV cm2/mg", "Sturesson 2011, 125 C")
L.save()
