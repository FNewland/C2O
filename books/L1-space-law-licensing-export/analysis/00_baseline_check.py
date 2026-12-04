#!/usr/bin/env python3
"""L1 baseline check: the headline numbers volume L1 rests on, computed from the
EOSAT-1 configuration in sim/configs/eosat1/ and checked by an independent route.

Run from anywhere:  python3 books/L1-space-law-licensing-export/analysis/00_baseline_check.py
Writes analysis/00_baseline_check.json next to this file and prints a report.

Headline numbers
  H1  Imager ground sample distance and swath at 513 km (RSSSA Schedule 1 item 13(f)(ii);
      US export classification of the imager: USML XV(a)(7) / ECCN 9A515.a.1 aperture tests)
  H2  Occupied bandwidth of each EOSAT-1 downlink and the ITU emission designators an
      ISED application would carry (RR Appendix 1; ITU-R SM.1138)
  H3  Power flux-density at the Earth's surface from the S-band downlink against
      RR Article 21, Table 21-4 (2 200-2 300 MHz, 4 kHz reference bandwidth)
  H4  Post-mission orbital lifetime and the disposal manoeuvre against the five-year
      rule (ISED SMSE-009-26 D10; FCC 22-74) and the 25-year IADC guideline
  H5  The regulatory calendar counted back from the EOSAT-1 T-0, and whether the
      updated ISED debris conditions (D19) bind a satellite launched at T-0

Standard library + numpy + PyYAML only.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]                      # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"

MU = 398600.4418          # km^3/s^2 (prop.yaml comment uses this value)
RE = 6378.137             # km, WGS-84 equatorial radius (reproduces v = 7605 m/s in prop.yaml)
YEAR_S = 365.25 * 86400.0


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


def db(x: float) -> float:
    return 10.0 * math.log10(x)


results: dict = {"generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "config_dir": str(CFG.relative_to(REPO))}

mission = load("mission.yaml")
orbit = load("orbit.yaml")
ttc = load("subsystems/ttc.yaml")
payload = load("subsystems/payload.yaml")
prop = load("subsystems/prop.yaml")
prop_text = (CFG / "subsystems" / "prop.yaml").read_text(encoding="utf-8")

h_km = float(orbit["altitude_km"])
assert abs(h_km - float(mission["orbit"]["altitude_km"])) < 1e-9, "orbit.yaml and mission.yaml disagree"

# ---------------------------------------------------------------------------
# H1  GSD and swath
# ---------------------------------------------------------------------------
p_um = float(payload["pixel_pitch_um"])
f_mm = float(payload["focal_length_mm"])
npx = int(payload["pixels_across_track"])
gsd_m = h_km * 1e3 * (p_um * 1e-6) / (f_mm * 1e-3)                  # nadir GSD, similar triangles
half_fov = math.atan((npx * p_um * 1e-3 / 2.0) / f_mm)              # rad
swath_flat_km = 2.0 * h_km * math.tan(half_fov)                     # flat-Earth (the config's method)
# Independent route 1: IFOV x range  (identical in the small-angle limit)
ifov_urad = p_um / f_mm * 1e3
gsd_check_m = ifov_urad * 1e-6 * h_km * 1e3
# Independent route 2: spherical Earth, edge-of-swath ground arc
# Earth-central angle lam for a nadir angle eta: sin(eta+lam)... use law of sines
rho_ang = math.asin(RE / (RE + h_km))                               # angular radius of Earth
eps = math.acos(math.sin(half_fov) / math.sin(rho_ang))             # elevation at the swath edge
lam = math.pi / 2 - half_fov - eps                                   # Earth-central angle
swath_sph_km = 2.0 * RE * lam
results["H1"] = {
    "inputs": {"altitude_km": h_km, "pixel_pitch_um": p_um, "focal_length_mm": f_mm,
               "pixels_across_track": npx},
    "gsd_nadir_m": round(gsd_m, 2), "gsd_check_ifov_m": round(gsd_check_m, 2),
    "ifov_urad": round(ifov_urad, 2), "full_fov_deg": round(2 * math.degrees(half_fov), 3),
    "swath_flat_km": round(swath_flat_km, 1), "swath_spherical_km": round(swath_sph_km, 1),
    "edge_elevation_deg": round(math.degrees(eps), 1),
}

# ---------------------------------------------------------------------------
# H2  Occupied bandwidth and emission designators
# ---------------------------------------------------------------------------
ALPHA = 0.35                 # SRRC roll-off (ttc.yaml comment)
FRAME = 1115.0 / 1107.0      # TM frame overhead quoted in ttc.yaml comment
RS = 255.0 / 223.0
BITS_PER_SYM = {"BPSK": 1, "QPSK": 2, "8PSK": 3, "OQPSK": 2}


def symbol_rate(bps: float, coding: str, mod: str) -> float:
    r = bps * FRAME
    if "RS" in coding:
        r *= RS
    if coding.startswith("CONV"):
        r *= 2.0              # K=7 r=1/2 convolutional code
    return r / BITS_PER_SYM[mod]


def srrc_99pct_bw(rs: float, alpha: float = ALPHA, n: int = 200001) -> float:
    """Independent check: 99 % power bandwidth of an SRRC-shaped PSK signal,
    from numerical integration of its raised-cosine power spectrum."""
    f = np.linspace(0.0, (1 + alpha) * rs / 2.0, n)
    f1 = (1 - alpha) * rs / 2.0
    s = np.where(f <= f1, 1.0, 0.5 * (1 + np.cos(math.pi / (alpha * rs) * (f - f1))))
    c = np.cumsum(s)
    c /= c[-1]
    # two-sided spectrum symmetric: 99 % two-sided = 99 % of one side
    return 2.0 * float(np.interp(0.99, c, f))


def designator(bw_hz: float, mod: str) -> str:
    """ITU RR Appendix 1 emission designator: necessary bandwidth as three numerals and a
    unit letter in the decimal-point position (round half up, as the Appendix 1 examples:
    180.5 kHz -> 181K), followed by class G (phase modulation), 1 (single channel, digital,
    no subcarrier), D (data, telemetry, telecommand)."""
    from decimal import Decimal, ROUND_HALF_UP
    for unit, scale in (("H", 1.0), ("K", 1e3), ("M", 1e6), ("G", 1e9)):
        v = Decimal(repr(bw_hz / scale))
        if v < 1000:
            break
    exp = v.adjusted()                       # 0 for 1-9, 1 for 10-99, 2 for 100-999
    q = Decimal(1).scaleb(exp - 2)           # keep three significant figures
    v = v.quantize(q, rounding=ROUND_HALF_UP)
    if v >= 1000:                            # rounding carried into the next unit
        return designator(float(v) * scale, mod)
    digits = f"{v:f}".replace(".", "").lstrip("0").ljust(3, "0")[:3]
    pos = exp + 1                            # digits before the decimal point
    code = digits[:pos] + unit + digits[pos:] if pos < 3 else digits + unit
    return f"{code}G1D"


# Validation against the RR Appendix 1 footnote examples (bandwidth part only)
for _hz, _code in ((2400, "2K40"), (6000, "6K00"), (12500, "12K5"), (180400, "180K"),
                   (180500, "181K"), (1.25e6, "1M25"), (400, "400H"), (25.3, "25H3")):
    assert designator(_hz, "BPSK")[:4] == _code, (_hz, designator(_hz, "BPSK"))


links = []
for tier in ttc["tm_rate_tiers"]:
    rs = symbol_rate(tier["bps"], tier["coding"], tier["modulation"])
    links.append({"link": f"S-band {tier['name']}", "f_MHz": ttc["dl_freq_mhz"], "bps": tier["bps"],
                  "mod": tier["modulation"], "coding": tier["coding"], "Rs_sps": rs})
bcn = ttc["beacon"]
rs_b = symbol_rate(bcn["bps"], "CONV_RS", "BPSK")   # coding_gain 7.5 dB = conv+RS, as SAFE rung
links.append({"link": "UHF beacon", "f_MHz": bcn["dl_freq_mhz"], "bps": bcn["bps"], "mod": "BPSK",
              "coding": "CONV_RS [ASSUMPTION: as SAFE rung, coding_gain_db 7.5]", "Rs_sps": rs_b})
for L in links:
    L["occupied_bw_Hz"] = (1 + ALPHA) * L["Rs_sps"]
    L["bw99_check_Hz"] = srrc_99pct_bw(L["Rs_sps"])
    L["designator"] = designator(L["occupied_bw_Hz"], L["mod"])
    L["Rs_sps"] = round(L["Rs_sps"], 1)
    L["occupied_bw_Hz"] = round(L["occupied_bw_Hz"], 0)
    L["bw99_check_Hz"] = round(L["bw99_check_Hz"], 0)
results["H2"] = {"alpha": ALPHA, "frame_overhead": round(FRAME, 5), "links": links,
                 "config_comment_kHz": [3.1, 50, 100]}

# ---------------------------------------------------------------------------
# H3  PFD at the Earth's surface vs RR Table 21-4 (2 200-2 300 MHz)
# ---------------------------------------------------------------------------
G_SC = float(ttc["sc_gain_dbi"])                 # attitude-independent gain used by the link budget


def table21_4_limit(delta_deg: float) -> float:
    """RR (2024) Table 21-4, 2 200-2 300 MHz EESS/SR/SO space-to-Earth, dB(W/m^2) in 4 kHz."""
    if delta_deg <= 5.0:
        return -154.0
    if delta_deg <= 25.0:
        return -154.0 + 0.5 * (delta_deg - 5.0)
    return -144.0


def slant_range_km(el_deg: float, h: float = h_km) -> float:
    e = math.radians(el_deg)
    return -RE * math.sin(e) + math.sqrt((RE * math.sin(e)) ** 2 + h * (h + 2 * RE))


def pfd_4khz(eirp_dbw: float, occ_bw_hz: float, d_km: float) -> float:
    """PFD in the worst 4 kHz: flat spectral density over the occupied bandwidth
    (raised-cosine peak density = mean density over (1-alpha) Rs ... conservative: use peak)."""
    spread = db(4 * math.pi * (d_km * 1e3) ** 2)
    pfd_total = eirp_dbw - spread
    # peak PSD of an RC spectrum = P / Rs (flat top); occupied bw = (1+alpha) Rs
    rs = occ_bw_hz / (1 + ALPHA)
    frac_in_4k = min(1.0, 4000.0 / rs)
    return pfd_total + db(frac_in_4k)


pa_levels = {"LOW": ttc["pa_low_power_w"], "NOMINAL": ttc["pa_nominal_power_w"], "HIGH": ttc["pa_max_power_w"]}
pfd_rows = []
worst_excess = -1e9
for L in [x for x in links if x["link"].startswith("S-band")]:
    for lvl, pw in pa_levels.items():
        eirp = db(pw) + G_SC
        row = {"link": L["link"], "pa": lvl, "eirp_dbw": round(eirp, 2), "points": []}
        for el in (5.0, 10.0, 25.0, 45.0, 90.0):
            d = slant_range_km(el)
            p = pfd_4khz(eirp, L["occupied_bw_Hz"], d)
            lim = table21_4_limit(el)
            row["points"].append({"el_deg": el, "range_km": round(d, 1), "pfd": round(p, 1),
                                  "limit": round(lim, 1), "excess_dB": round(p - lim, 1)})
            worst_excess = max(worst_excess, p - lim)
        pfd_rows.append(row)
# PA back-off needed at NOMINAL for each rung (worst elevation)
backoff = {}
for row in pfd_rows:
    if row["pa"] == "NOMINAL":
        backoff[row["link"]] = max(pt["excess_dB"] for pt in row["points"])
# Independent check: nadir, SAFE rung (all power inside 4 kHz), NOMINAL: hand formula
d0 = h_km * 1e3
hand = (db(2.0) + 3.0) - db(4 * math.pi * d0 ** 2)
# Power cap per rung that meets Table 21-4 at every elevation, and the link margin left,
# using O1's NUMBER_LOG margins (computed there with sim/tools/link_budget_ladder.py at NOMINAL).
nl = (REPO / "books" / "O1-spacecraft-mission-operations" / "NUMBER_LOG.md").read_text(encoding="utf-8")
m_low = float(re.search(r"Downlink margin at 30 deg, LOW rung, five stations \| ([0-9.]+) to", nl).group(1))
m_high = float(re.search(r"Downlink margin at 30 deg, HIGH rung, five stations \| ([0-9.]+) to", nl).group(1))
m_worst = float(re.search(r"Downlink margin, worst case \(5 deg\) \| ([0-9.]+) \|", nl).group(1))
pa_cap_w = {k: round(2.0 * 10 ** (-v / 10.0), 4) for k, v in backoff.items()}
margin_after = {"LOW_30deg_min_dB": round(m_low - backoff["S-band LOW"], 1),
                "HIGH_30deg_min_dB": round(m_high - backoff["S-band HIGH"], 1),
                "HIGH_5deg_worst_dB": round(m_worst - backoff["S-band HIGH"], 1)}
results["H3"] = {"sc_gain_dbi": G_SC, "rows": pfd_rows, "worst_excess_dB": round(worst_excess, 1),
                 "nominal_backoff_needed_dB": backoff,
                 "pa_cap_for_compliance_W": pa_cap_w,
                 "O1_margins_at_NOMINAL_dB": {"LOW_30deg_min": m_low, "HIGH_30deg_min": m_high, "worst_5deg": m_worst},
                 "margin_after_backoff_dB": margin_after,
                 "check_nadir_safe_nominal_hand_dBWm2": round(hand, 2),
                 "check_spreading_loss_nadir_dB": round(db(4 * math.pi * d0 ** 2), 2),
                 "check_slant_5deg_km": round(slant_range_km(5.0), 1)}

# ---------------------------------------------------------------------------
# H4  Orbital lifetime and disposal
# ---------------------------------------------------------------------------
# CIRA-72 exponential atmosphere as used by the EOSAT-1 config (prop.yaml comment:
# Vallado, Fundamentals of Astrodynamics, Table 8-4). Base altitude km, rho0 kg/m^3, H km.
CIRA = [(100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473),
        (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523),
        (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546),
        (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515),
        (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
        (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05),
        (1000, 3.019e-15, 268.00)]
CIRA_H = np.array([c[0] for c in CIRA], float)
CIRA_R0 = np.array([c[1] for c in CIRA], float)
CIRA_HS = np.array([c[2] for c in CIRA], float)


def rho(h: float, scale: float = 1.0) -> float:
    i = int(np.searchsorted(CIRA_H, h, side="right") - 1)
    i = max(0, min(i, len(CIRA) - 1))
    h0, r0, H = CIRA[i]
    return scale * r0 * math.exp(-(h - h0) / H)


m = re.search(r"B\s*=\s*m/\(C_D\*A\)\s*=\s*([0-9.]+)\s*kg/m2", prop_text)
B = float(m.group(1))                    # kg/m^2, from the prop.yaml decay-method comment
SOLMIN = 0.35                            # prop.yaml: solar minimum = 0.35 x CIRA-72 mean


def lifetime_years(ha_km: float, hp_km: float, scale: float, h_stop: float = 120.0) -> float:
    """Orbit-averaged Gauss equations for a, e under tangential drag (non-rotating
    atmosphere), integrated with an adaptive Runge-Kutta solver (scipy RK45, rtol 1e-8)
    until perigee reaches h_stop.  Review 2026-12-03: the earlier fixed-fraction explicit
    Euler step (0.2 % of a per step) evaluated the density at the top of each step and
    overstated every lifetime by about 1.3 % (5.01 instead of 4.95 yr); the 1/k scaling
    check (t_solmin / t_mean = 1/0.35 exactly for a scaled atmosphere) exposes it."""
    from scipy.integrate import solve_ivp
    nu = np.linspace(0.0, 2 * math.pi, 721)[:-1]
    cosnu = np.cos(nu)
    Bkm = B * 1e6                         # kg/km^2  so that rho[kg/km^3] / B -> 1/km

    def rates(_t, y):
        a, e = y[0], max(0.0, y[1])
        p = a * (1 - e * e)
        r = p / (1 + e * cosnu)
        v = np.sqrt(MU * (2.0 / r - 1.0 / a))
        hh = r - RE
        i = np.clip(np.searchsorted(CIRA_H, hh, side="right") - 1, 0, len(CIRA) - 1)
        dens = scale * CIRA_R0[i] * np.exp(-(hh - CIRA_H[i]) / CIRA_HS[i]) * 1e9   # kg/km^3
        aD = 0.5 * dens * v * v / Bkm                              # km/s^2
        w = (1 - e * e) ** 1.5 / (1 + e * cosnu) ** 2              # dM/dnu weighting
        w = w / w.sum()
        dadt = float(np.sum(w * (-2.0 * a * a * v / MU * aD)))
        dedt = float(np.sum(w * (-2.0 * (e + cosnu) / v * aD))) if e > 1e-6 else 0.0
        return [dadt, dedt]

    def reentry(_t, y):
        return y[0] * (1 - max(0.0, y[1])) - RE - h_stop
    reentry.terminal = True
    a0 = RE + (ha_km + hp_km) / 2.0
    e0 = (ha_km - hp_km) / (2.0 * a0)
    sol = solve_ivp(rates, (0.0, 5000 * YEAR_S), [a0, e0], method="RK45", events=reentry,
                    rtol=1e-8, atol=[1e-6, 1e-10], max_step=5 * 86400.0)
    return float(sol.t_events[0][0]) / YEAR_S


r1 = RE + h_km
rp = RE + 390.0
v1 = math.sqrt(MU / r1)
va = math.sqrt(MU * (2.0 / r1 - 2.0 / (r1 + rp)))
dv = (v1 - va) * 1e3                                              # m/s
dv_check = v1 * 1e3 * (r1 - rp) / (4.0 * r1)                       # small-change approximation
life = {
    "natural_mean_yr": lifetime_years(h_km, h_km, 1.0),
    "natural_solmin_yr": lifetime_years(h_km, h_km, SOLMIN),
    "disposal_mean_yr": lifetime_years(h_km, 390.0, 1.0),
    "disposal_solmin_yr": lifetime_years(h_km, 390.0, SOLMIN),
}
# Independent check: closed-form circular decay with a single scale height
# t = (H/ (rho0 * sqrt(mu a) / B)) * (1 - exp(-dh/H))  evaluated in the 500 km layer
h0, r0, H = CIRA[13]
rho513 = rho(h_km)
dadt_513 = rho513 * 1e9 * math.sqrt(MU * r1) / (B * 1e6)          # km/s
results["H4"] = {
    "inputs": {"B_kg_m2": B, "solar_min_scale": SOLMIN, "h_km": h_km, "perigee_disposal_km": 390.0,
               "dv_capability_mps_config": 66.9, "dv_reserve_policy_mps": 38.0},
    "dv_disposal_mps": round(dv, 2), "dv_check_linear_mps": round(dv_check, 2),
    **{k: round(v, 2) for k, v in life.items()},
    "config_values": {"natural_mean": 5.0, "natural_solmin": 14.2, "disposal_mean": 1.5,
                      "disposal_solmin": 4.2, "dv": 34.3},
    "check_rho_513": rho513, "check_initial_decay_km_per_day": round(dadt_513 * 86400, 4),
    "meets_5yr_after_disposal_solmin": life["disposal_solmin_yr"] <= 5.0,
    "meets_25yr_natural_solmin": life["natural_solmin_yr"] <= 25.0,
}

# ---------------------------------------------------------------------------
# H5  Regulatory calendar from T-0
# ---------------------------------------------------------------------------
t0 = dt.datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00")).date()


def add_years(d: dt.date, y: int) -> dt.date:
    try:
        return d.replace(year=d.year + y)
    except ValueError:
        return d.replace(year=d.year + y, day=28)


cal = {
    "T0_launch_and_BIU": t0.isoformat(),
    "RR9.1_API_earliest": add_years(t0, -7).isoformat(),
    "RR9.1_API_preferably_by": add_years(t0, -2).isoformat(),
    "RR11.25_notification_earliest": add_years(t0, -3).isoformat(),
    "ISED_op_licence_by_T0_minus_60d": (t0 - dt.timedelta(days=60)).isoformat(),
    "ISED_application_by_(126d service standard)": (t0 - dt.timedelta(days=60 + 126)).isoformat(),
    "ISED_application_no_later_than_6mo_after_ITU_filing_so_filing_after": (t0 - dt.timedelta(days=60 + 126 + 183)).isoformat(),
    "RSSSA_complete_application_by_(180d)": (t0 - dt.timedelta(days=60 + 180)).isoformat(),
}
# ISED SMSE-009-26 D19: updated conditions bind satellites launched >= publication + 2 years.
pub_dates = {"page_header_April_2026": dt.date(2026, 4, 1), "page_metadata_2026-06-23": dt.date(2026, 6, 23)}
d19 = {k: add_years(v, 2).isoformat() for k, v in pub_dates.items()}
results["H5"] = {"calendar": cal, "D19_binding_from": d19,
                 "EOSAT1_T0_bound_by_D19": all(t0 >= add_years(v, 2) for v in pub_dates.values()),
                 "check_days_T0_minus_API_pref": (t0 - add_years(t0, -2)).days}

# ---------------------------------------------------------------------------
out = HERE / "00_baseline_check.json"
out.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")


def show(title, obj):
    print(f"\n== {title} ==")
    print(json.dumps(obj, indent=1, default=str))


for k in ("H1", "H2", "H3", "H4", "H5"):
    if k == "H3":
        brief = {kk: vv for kk, vv in results[k].items() if kk != "rows"}
        brief["rows_NOMINAL"] = [r for r in results[k]["rows"] if r["pa"] == "NOMINAL"]
        show(k, brief)
    else:
        show(k, results[k])
print(f"\nwritten {out.relative_to(REPO)}")
