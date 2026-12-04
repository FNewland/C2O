#!/usr/bin/env python3
"""S7 Ch. 10 -- EDAC double-upset probability between scrubs, scrub bandwidth,
and the S6 patch of the AOCS gain region (WE10.2, WE10.3).

Inputs:
  RAM 256 MiB EDAC (manual/04_obdh.md §2.1); SEC-DED over 64 data bits, stored as a
  (72,64) codeword [ASSUMPTION: the usual Hamming SEC-DED layout; the manual says
  only "EDAC protected"].
  Upset rate for analysis 1 /day over the array (S7 extension E-6), and the
  simulator's training rate 0.00015 /s (obdh_basic.py, NUMBERS H5c).
  Scrub period 20 min (obdh_basic.py: 5 %/min).
  memory/memory_map.yaml aocs_gains region (big-endian float32, offsets 0/4/8).

Method: upsets are a Poisson process, uniform over words. For one word with mean
mu = lambda_w * T upsets in a scrub interval, P(>=2) = 1 - e^-mu (1 + mu) ~ mu^2/2.
Expected number of words with two or more upsets per interval is N * P(>=2).
Independent checks: (a) the small-mu approximation against the exact form;
(b) limiting case with no scrubbing over the 3-year design life; (c) a direct
Monte-Carlo run at an artificially high rate where the probability is measurable,
compared with the closed form at the same rate.
"""
from __future__ import annotations

import json
import math
import random
import struct
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
mm = yaml.safe_load((CFG / "memory" / "memory_map.yaml").read_text())

out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}


RAM_B = 256 * 2**20
WORD_DATA_BITS = 64
N = RAM_B * 8 // WORD_DATA_BITS          # number of codewords
T_SCRUB = 20 * 60.0
DAY = 86400.0
YEAR = 365.25 * DAY
LIFE = 3 * YEAR                          # eps.yaml design_life_years = 3.0
rates = {"flight_E6": 1.0 / DAY, "training_H5c": 0.00015}


def p_ge2(mu):
    return -math.expm1(-mu) - mu * math.exp(-mu)   # 1 - e^-mu - mu e^-mu, stable


rec("words", N, "codewords", "256 MiB / 8 octets")
for name, lam in rates.items():
    lam_w = lam / N
    mu = lam_w * T_SCRUB
    p = p_ge2(mu)
    approx = mu * mu / 2
    per_interval = N * p
    per_year = per_interval * YEAR / T_SCRUB
    mu_life = lam_w * LIFE
    life_no_scrub = N * p_ge2(mu_life)
    rec(f"{name}_rate_per_day", round(lam * DAY, 2), "upset/day", "")
    rec(f"{name}_upsets_per_scrub", round(lam * T_SCRUB, 5), "upset", "lambda T over the array")
    rec(f"{name}_double_per_year", float(f"{per_year:.3g}"), "words/year", "20 min scrub")
    rec(f"{name}_mtbf_double_years", float(f"{1/per_year:.3g}"), "years", "")
    rec(f"{name}_approx_rel_err", float(f"{abs(approx - p)/p:.2e}"), "-", "mu^2/2 vs exact")
    rec(f"{name}_noscrub_life_expected", float(f"{life_no_scrub:.3g}"), "words",
        "no scrub, 3 years: expected words with >=2 upsets")
    rec(f"{name}_noscrub_life_prob", float(f"{-math.expm1(-life_no_scrub):.3g}"), "-",
        "P(at least one uncorrectable word in 3 years)")

# scrub period for a target: at most 1e-3 uncorrectable words per mission
target = 1e-3
for name, lam in rates.items():
    # N * (lam/N * T)^2 / 2 * LIFE / T = target -> T = 2 N target / (lam^2 LIFE)
    T_req = 2 * N * target / (lam * lam * LIFE)
    rec(f"{name}_scrub_for_1e-3_per_life_h", float(f"{T_req/3600:.3g}"), "h", "closed form")

lam1 = rates["flight_E6"]
mu1 = lam1 / N * T_SCRUB
per_year1 = N * p_ge2(mu1) * YEAR / T_SCRUB
rec("flight_E6_mu_per_word", float(f"{mu1:.3g}"), "-", "per word per scrub interval")
rec("flight_E6_life_20min", float(f"{per_year1 * 3:.3g}"), "words", "3 years, 20 min scrub")
lamt = rates["training_H5c"]
per_yeart = N * p_ge2(lamt / N * T_SCRUB) * YEAR / T_SCRUB
rec("training_life_20min", float(f"{per_yeart * 3:.3g}"), "words", "3 years, 20 min scrub")
rec("ratio_training_flight_risk", round(per_yeart / per_year1, 1), "-", "should be (12.96)^2")
rec("rate_ratio_sq", round((lamt * DAY) ** 2, 1), "-", "")
rec("margin_to_target_ratio", round(2 * N * target / (lam1 ** 2 * LIFE) / T_SCRUB), "-",
    "required scrub period / actual 20 min, at 1/day")
rec("margin_to_target_orders", round(math.log10(target / (per_year1 * 3)), 2), "decades", "")
lam_1min_1G = math.sqrt(2 * (4 * N) * target / (60.0 * LIFE))
rec("rate_needing_1min_scrub_1GiB", float(f"{lam_1min_1G*DAY:.3g}"), "upset/day", "4N words")
rec("p8_events", 12 * 180, "events", "12/s for 3 min")
rec("p8_fill_time_s", round(2000 / 12, 1), "s", "")

# scrub bandwidth
bw = RAM_B / T_SCRUB
rec("scrub_bw", round(bw / 2**20, 4), "MiB/s", "256 MiB per 20 min")
rec("scrub_bw_words", round(N / T_SCRUB), "word/s", "")
# with an 80 MHz processor and an assumed 10 cycles per word read+check+write-back
cyc = 10
rec("scrub_cpu_pct", round(N / T_SCRUB * cyc / 80e6 * 100, 3), "%",
    "[ASSUMPTION: 10 cycles per word] at 80 MHz")
# upset rate that would force a 1 min scrub for the same target
lam_1min = math.sqrt(2 * N * target / (60.0 * LIFE))
rec("rate_needing_1min_scrub", float(f"{lam_1min*DAY:.3g}"), "upset/day",
    "same 1e-3 per life target")

# Monte Carlo check at an inflated rate (mu large enough to observe doubles)
random.seed(1)
N_mc = 4096
lam_mc_per_word = 0.02                   # mean upsets per word per interval
trials = 400
hits = 0
for _ in range(trials):
    counts = [0] * N_mc
    n_up = 0
    # Poisson total, then uniform placement
    L = lam_mc_per_word * N_mc
    # Knuth Poisson
    lim, prod = math.exp(-L), 1.0
    while True:
        prod *= random.random()
        if prod < lim:
            break
        n_up += 1
    for _ in range(n_up):
        counts[random.randrange(N_mc)] += 1
    hits += sum(1 for c in counts if c >= 2)
mc = hits / trials
cf = N_mc * p_ge2(lam_mc_per_word)
rec("mc_check_simulated", round(mc, 3), "words/interval", f"N={N_mc}, mu=0.02, {trials} trials")
rec("mc_check_closed_form", round(cf, 3), "words/interval", "")

# ------------------------------------------------------------- WE10.3 patch
reg = next(r for r in mm["regions"] if r["name"] == "aocs_gains")
fy = next(f for f in reg["binding"]["fields"] if f["key"] == "y")
addr = reg["start"] + fy["offset"]
new = struct.pack(">f", 1.0)
bad = struct.pack(">f", 10.0)
app = bytes([0]) + struct.pack(">I", addr) + new       # memory_id + address + data
pkt_len = 6 + 3 + len(app) + 2
frame = 5 + pkt_len + 2
cltu = 2 + math.ceil(frame / 7) * 8 + 8
check_app = bytes([0]) + struct.pack(">IH", reg["start"], reg["size"])
rec("gain_y_addr", f"0x{addr:08X}", "", "aocs_gains start + offset 4")
rec("gain_y_bytes_new", new.hex().upper(), "", "IEEE-754 BE float32 of 1.0")
rec("gain_y_bytes_bad", bad.hex().upper(), "", "float32 of 10.0 (scenario 2)")
rec("memload_appdata", app.hex().upper(), "", "TC(6,2) application data")
rec("memload_packet_octets", pkt_len, "octet", "6 + 3 + 9 + 2")
rec("memload_cltu_octets", cltu, "octet", "")
rec("memcheck_appdata", check_app.hex().upper(), "", "TC(6,9) over the 12-octet region")


def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


one = struct.pack(">f", 1.0)
rec("crc_region_good", f"0x{crc16(one*3):04X}", "", "TM(6,10) CRC of gains 1,1,1")
rec("crc_region_bad", f"0x{crc16(one+bad+one):04X}", "", "TM(6,10) CRC of gains 1,10,1")

(HERE / "ch10_edac_scrub.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f"{k:40s} {v['value']!s:>14} {v['unit']:16s} {v['note']}")
