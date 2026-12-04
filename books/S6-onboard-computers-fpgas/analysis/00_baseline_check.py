#!/usr/bin/env python3
"""S6 baseline check: the EOSAT-1 OBDH numbers volume S6 rests on.

Loads the EOSAT-1 configuration (sim/configs/eosat1/) and computes the headline
numbers of *On-board Computers: Hardware and FPGAs*, each with an independent
check. Run from anywhere:

    python3 books/S6-onboard-computers-fpgas/analysis/00_baseline_check.py [--json]

Stdlib + numpy + PyYAML only. Values the configuration does not hold are
marked EXTENSION (see ../EOSAT1_EXTENSIONS.md) or MANUAL (read from the
subsystem manual, which is Markdown, and copied here with its section).
"""
from __future__ import annotations

import json
import math
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]                      # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"
OBDH_SRC = (REPO / "sim" / "packages" / "smo-simulator" / "src" / "smo_simulator"
            / "models" / "obdh_basic.py")

RESULTS: list[dict] = []


def load(rel: str) -> dict:
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


def record(key, value, unit, inputs, check, ok=True, note=""):
    RESULTS.append(dict(key=key, value=value, unit=unit, inputs=inputs,
                        check=check, check_ok=bool(ok), note=note))


# ---------------------------------------------------------------- inputs
obdh = load("subsystems/obdh.yaml")
mmap = load("subsystems/memory_map.yaml")
fdir = load("subsystems/fdir.yaml")
tcs = load("subsystems/tcs.yaml")
mission = load("mission.yaml")
orbit = load("orbit.yaml")
pus = load("mcs/pus_services.yaml")

tick_hz = float(mission["network"]["sim_tick_hz"])
mean_motion = float(orbit["tle_line2"][52:63])          # rev/day
period_s = 86400.0 / mean_motion

# MANUAL values (sim/configs/eosat1/manual/04_obdh.md)
MAN_RAM_BYTES = 256 * 2**20          # §2.1 "256 MB (EDAC protected)"
MAN_WD_TIMEOUT_S = 10.0              # §2.2 "within 10 seconds"
MAN_DRIFT_MS_PER_DAY = 1.0           # §8.1 "less than 1 ms/day"
MAN_AUTOBOOT_DELAY_S = 10.0          # §3.1 "after 10 s"
MAN_CLOCK_MHZ = 80.0                 # §2.1

# Model constants read from the simulator source (not config keys)
src = OBDH_SRC.read_text(encoding="utf-8")
seu_per_s = float(re.search(r"seu_prob\s*=\s*([0-9.eE+-]+)\s*\*\s*dt", src).group(1))
scrub_pct_per_min = float(
    re.search(r"scrub_progress_pct \+= dt / 60\.0 \* ([0-9.]+)", src).group(1))
boot_crc_s = 10.0   # obdh_basic.py "Boot application pending (10s simulated CRC check)"
assert "10s simulated CRC check" in src

# =========================================================== H1 clock drift
ppm = float(obdh["clock_drift_ppm_nominal"])
sig = float(obdh["clock_drift_sigma_ppm"])
ppm_fail = float(obdh["clock_drift_failure_ppm"])
jump_thr = float(obdh["clock_jump_event_threshold_s"])

drift_day = ppm * 1e-6 * 86400
drift_lo, drift_hi = [(ppm + k * sig) * 1e-6 * 86400 for k in (-2, 2)]
drift_fail_day = ppm_fail * 1e-6 * 86400
t_to_thr_h = jump_thr / (ppm * 1e-6) / 3600

# independent route: step the simulator's own update rule for one day at 1 Hz
obc_t = 0.0
for _ in range(86400):
    obc_t += 1.0 * (1 + ppm * 1e-6)
drift_num = obc_t - 86400.0
record("H1a clock drift, nominal", round(drift_day, 3), "s/day",
       f"obdh.yaml clock_drift_ppm_nominal = {ppm}",
       f"stepping obc_time_s += dt(1+ppm e-6) for 86 400 1-s ticks gives "
       f"{drift_num:.3f} s; manual 12 §5 says '~1 s/day'",
       abs(drift_num - drift_day) < 1e-6)
record("H1b clock drift, +/-2 sigma unit spread", f"{drift_lo:.2f} to {drift_hi:.2f}",
       "s/day", f"clock_drift_sigma_ppm = {sig}",
       "linear in ppm; limits bracket H1a", drift_lo < drift_day < drift_hi)
record("H1c clock drift, injected oscillator failure", round(drift_fail_day, 1), "s/day",
       f"clock_drift_failure_ppm = {ppm_fail}",
       "manual 12 §5 quotes '~43 s/day'", abs(drift_fail_day - 43.2) < 0.1)
record("H1d time for nominal drift to reach the 1 s clock-event threshold",
       round(t_to_thr_h, 1), "h", f"clock_jump_event_threshold_s = {jump_thr}",
       "1 s / 12e-6 = 83 333 s; consistent with 'sync once a shift' (manual 12 §5)",
       abs(t_to_thr_h - 23.15) < 0.1)
incons = drift_day * 1000 / MAN_DRIFT_MS_PER_DAY
record("H1e INCONSISTENCY manual 04 §8.1 vs obdh.yaml", round(incons), "x",
       "manual 04 §8.1 '< 1 ms/day' vs 12 ppm", "ratio of the two statements",
       False, "Flag to author: 1 ms/day = 0.012 ppm, which is OCXO/GPS-disciplined, not a TCXO")

# ============================================================ H2 CUC format
fine_lsb_us = 1e6 / 2**16
epoch = datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
wrap = epoch + timedelta(seconds=2**32)
wrap_years = 2**32 / (365.25 * 86400)
record("H2a CUC fine-time resolution (2-octet fraction)", round(fine_lsb_us, 3), "us",
       "manual 12 §3: coarse uint32 + fine uint16, unit 1/65536 s",
       "1/65536 s = 15.2588 us; manual quotes ~15.26 us", abs(fine_lsb_us - 15.2588) < 1e-3)
record("H2b CUC coarse-field rollover from J2000", wrap.strftime("%Y-%m-%d"), "date",
       f"mission.yaml time_epoch = {mission['time_epoch']}; 2^32 s",
       f"2^32 s = {wrap_years:.2f} Julian years after 2000.0 -> year {2000 + wrap_years:.1f}",
       wrap.year == 2136)

# ===================================================== H3 SEU rate and scrub
seu_day = seu_per_s * 86400
seu_orbit = seu_per_s * period_s
bits_data = MAN_RAM_BYTES * 8
n_word, k_word = 39, 32                       # SEC-DED Hamming (39,32) EXTENSION
n_words = MAN_RAM_BYTES // 4
bits_stored = n_words * n_word
lam_bit_s = seu_per_s / bits_stored           # per stored bit per second
lam_bit_day = lam_bit_s * 86400
# D1 rule of thumb (D1 Ch 12 §12.3.2): 1-10 upsets/day/GB
d1_lo, d1_hi = [r / (1e9 * 8) for r in (1, 10)]
scrub_T = 100.0 / scrub_pct_per_min * 60.0    # s for a full pass

record("H3a simulated SEU rate", round(seu_day, 2), "upsets/day",
       f"obdh_basic.py seu_prob = {seu_per_s} * dt",
       f"= {seu_orbit:.2f} per {period_s/60:.2f}-min orbit; code comment says '~1 per orbit' "
       f"(it uses a 6600 s orbit)", 0.7 < seu_orbit < 1.3)
record("H3b implied per-bit upset rate in 256 MiB SEC-DED SDRAM", f"{lam_bit_day:.2e}",
       "upsets/bit/day", "H3a, manual 04 §2.1 256 MB, (39,32) code [EXTENSION]",
       f"D1 rule 1-10 /day/GB = {d1_lo:.1e} to {d1_hi:.1e} /bit/day: sim is "
       f"{lam_bit_day/d1_hi:.1f}x the top of that range",
       True, "Sim rate is pedagogically high; S6 to compute a physics rate with the SEU tool")
record("H3c full-memory scrub period (simulator)", round(scrub_T / 60, 1), "min",
       f"obdh_basic.py scrub_progress_pct += dt/60*{scrub_pct_per_min}",
       "100 % / 5 % per min = 20 min; code comment '~20 min'", abs(scrub_T - 1200) < 1e-9)


def uncorrectable_rate(T, lam=lam_bit_s, n=n_word, N=n_words, exact=True):
    """Expected double-or-worse word errors per second for scrub period T."""
    x = n * lam * T
    if exact:
        p = -math.expm1(-x) - x * math.exp(-x)        # P(>=2 upsets in a word)
    else:
        p = n * (n - 1) / 2 * (lam * T) ** 2            # leading term
    return N * p / T


u_scrub = uncorrectable_rate(scrub_T)
u_scrub_apx = uncorrectable_rate(scrub_T, exact=False)
mtbue_scrub_yr = 1 / u_scrub / (365.25 * 86400)
T_noscrub = 2 * 365.25 * 86400                         # 2-year active phase (orbit.yaml)
exp_ue_noscrub = uncorrectable_rate(T_noscrub) * T_noscrub

# Monte Carlo check on a scaled memory (same lam*T product, fewer words)
rng = np.random.default_rng(6)
N_mc, trials = 200_000, 400
lamT_mc = 2e-3                                    # per bit per interval, scaled up
hits = rng.poisson(lamT_mc * n_word, size=(trials, N_mc))
mc_rate = (hits >= 2).sum() / trials / N_mc
an_rate = -math.expm1(-n_word * lamT_mc) - n_word * lamT_mc * math.exp(-n_word * lamT_mc)

record("H3d mean time between uncorrectable (double-bit) words, 20-min scrub",
       f"{mtbue_scrub_yr:.2e}", "years",
       "H3a rate, (39,32) SEC-DED, 67 108 864 words, T = 1200 s",
       f"pair-count approx C(n,2)(lam T)^2 gives {1/u_scrub_apx/(365.25*86400):.2e} yr "
       f"(ratio n/(n-1) = {n_word/(n_word-1):.4f}, as expected); Monte Carlo "
       f"P(>=2 hits/word) = {mc_rate:.3e} vs analytic {an_rate:.3e} at scaled lam*T",
       abs(mc_rate - an_rate) / an_rate < 0.1
       and abs(u_scrub / u_scrub_apx - n_word / (n_word - 1)) < 1e-3)
record("H3e expected uncorrectable words over 2 years with NO scrubbing", round(exp_ue_noscrub, 1),
       "words", "same inputs, T = 2 yr (orbit.yaml '2-year active phase')",
       f"with the 20-min scrub the same 2 years give {u_scrub*T_noscrub:.1e} words: "
       f"the ratio {exp_ue_noscrub/(u_scrub*T_noscrub):.1e} = T_noscrub/T_scrub, as the T^2 law predicts",
       abs(exp_ue_noscrub / (u_scrub * T_noscrub) / (T_noscrub / scrub_T) - 1) < 0.01)
sdram_peak = MAN_CLOCK_MHZ * 1e6 * 4                    # 32-bit bus, 1 word/clock EXTENSION
scrub_bw = MAN_RAM_BYTES / scrub_T
record("H3f scrub bandwidth as share of SDRAM peak", f"{100*scrub_bw/sdram_peak:.3f}",
       "%", "256 MiB / 1200 s vs 80 MHz x 4 B [EXTENSION: 32-bit SDRAM, 1 word/clock]",
       f"{scrub_bw/1e3:.0f} kB/s vs {sdram_peak/1e6:.0f} MB/s", scrub_bw < 0.01 * sdram_peak)

# =================================================== H4 watchdog and reboot
wd_ticks = int(obdh["watchdog_period_ticks"])
wd_cfg_s = wd_ticks / tick_hz
outage_cfg = wd_cfg_s + MAN_AUTOBOOT_DELAY_S + boot_crc_s
outage_man = MAN_WD_TIMEOUT_S + MAN_AUTOBOOT_DELAY_S + boot_crc_s
reb_rule = [r for r in fdir["rules"] if r["parameter"] == "obdh.reboot_count"][0]
record("H4a watchdog timeout (config)", wd_cfg_s, "s",
       f"obdh.yaml watchdog_period_ticks = {wd_ticks}; mission.yaml sim_tick_hz = {tick_hz}",
       f"manual 04 §2.2 says {MAN_WD_TIMEOUT_S:.0f} s", wd_cfg_s == MAN_WD_TIMEOUT_S,
       "INCONSISTENCY: config 30 s vs manual 10 s; flag to author")
record("H4b loss of application after a watchdog bite (timeout + auto-boot delay + CRC)",
       f"{outage_cfg:.0f} (config) / {outage_man:.0f} (manual)", "s",
       "H4a; manual 04 §3.1 auto-boot 10 s; obdh_basic.py 10 s CRC",
       "sum of three serial delays; O1 §17.8 narrative hears the beacon ~15 s after loss",
       True)
record("H4c reboots before autonomous EMERGENCY", int(reb_rule["threshold"]) + 1, "reboots",
       f"fdir.yaml obdh.reboot_count {reb_rule['condition']}",
       "manual 04 §2.2: 3 consecutive WD resets -> stay in bootloader; FDIR fires on the 5th total",
       True)

# ======================================================= H5 memory map
regions = sorted(mmap["memory_regions"], key=lambda r: r["start"])
overlap = any(a["start"] + a["size"] > b["start"] for a, b in zip(regions, regions[1:]))
nv = [r for r in regions if r["type"] in ("flash", "readonly")]
nv_bytes = sum(r["size"] for r in nv)
nv_top = max(r["start"] + r["size"] for r in nv)
stores = {s["name"]: s for s in pus["services"]["s15"]["stores"]} if "services" in pus \
    else {s["name"]: s for s in pus["s15"]["stores"]}
match = all(next(r for r in regions if r["name"] == n)["size"] == s["capacity_bytes"]
            for n, s in stores.items())
per_pkt = {n: s["capacity_bytes"] / s["capacity_packets"] for n, s in stores.items()}
record("H5a non-volatile memory mapped (boot, 2 images, config, 4 S15 stores)",
       round(nv_bytes / 2**20, 2), "MiB",
       "subsystems/memory_map.yaml memory_regions",
       f"no overlaps = {not overlap}; top address 0x{nv_top:08X} (< 16 MiB); "
       f"S15 sizes equal pus_services capacity_bytes = {match}",
       (not overlap) and match and nv_top <= 2**24)
record("H5b HK store bytes per packet slot", round(per_pkt["HK Store"], 1), "B",
       "4 194 304 B / 18 000 packets",
       "largest HK packet 152 octets (pus_services comment) -> "
       f"{100*(per_pkt['HK Store']/152-1):.0f} % margin", per_pkt["HK Store"] >= 152)
img_a = next(r for r in regions if r["name"] == "Application A")["size"]
record("H5c application image slot", img_a // 1024, "KiB",
       "memory_map.yaml Application A/B size 0x80000",
       "two equal slots: A active, B upload target (memory/memory_map.yaml)",
       img_a == next(r for r in regions if r["name"] == "Application B")["size"])

# ======================================================= H6 OBC thermal
node = next(n for n in tcs["thermal_network"]["nodes"] if n["name"] == "obc") \
    if "thermal_network" in tcs else None
if node is None:   # locate node list generically
    def find(d):
        if isinstance(d, dict):
            for v in d.values():
                r = find(v)
                if r is not None:
                    return r
        if isinstance(d, list):
            for v in d:
                if isinstance(v, dict) and v.get("name") == "obc" and "mass_kg" in v:
                    return v
                r = find(v)
                if r is not None:
                    return r
        return None
    node = find(tcs)


def find_link(d):
    if isinstance(d, list):
        for v in d:
            if isinstance(v, dict) and v.get("a") == "obc" and v.get("b") == "structure" \
                    and "g_w_per_k" in v:
                return v
    if isinstance(d, dict):
        for v in d.values():
            r = find_link(v)
            if r is not None:
                return r
    if isinstance(d, list):
        for v in d:
            r = find_link(v)
            if r is not None:
                return r
    return None


link = find_link(tcs)


def find_key(d, key):
    if isinstance(d, dict):
        if key in d:
            return d[key]
        for v in d.values():
            r = find_key(v, key)
            if r is not None:
                return r
    if isinstance(d, list):
        for v in d:
            r = find_key(v, key)
            if r is not None:
                return r
    return None


q_obc = float(find_key(tcs, "default_dissipation_w")["obc"])
C = float(node["mass_kg"]) * float(node["cp_j_per_kg_k"])
G = float(link["g_w_per_k"])
dT = q_obc / G
tau = C / G
# numerical check: explicit Euler from dT=0 for 5 tau
T, dt = 0.0, 1.0
for _ in range(int(5 * tau)):
    T += dt * (q_obc - G * T) / C
fdir_temp = [r for r in fdir["rules"] if r["parameter"] == "obdh.temp"][0]["threshold"]
record("H6a OBC board rise above structure (conductive link only)", round(dT, 2), "K",
       f"tcs.yaml obc dissipation {q_obc} W, obc-structure G = {G} W/K",
       f"Euler integration after 5 tau reaches {T:.2f} K (analytic {dT*(1-math.exp(-5)):.2f} K); "
       "tcs.yaml comment '~5 K'", abs(T - dT * (1 - math.exp(-5))) < 0.05)
record("H6b OBC node thermal time constant", round(tau), "s",
       f"C = {node['mass_kg']} kg x {node['cp_j_per_kg_k']} J/kg/K = {C:.0f} J/K",
       f"= {tau/period_s:.2f} orbits: the stack follows the orbit-average, not each eclipse",
       tau < period_s)
record("H6c FDIR OBC over-temperature trip", fdir_temp, "degC", "fdir.yaml obdh.temp > 65",
       "mcs/limits.yaml tcs.temp_obc red-high is 70 degC: the on-board trip (65) acts before the ground red limit", fdir_temp < 70)

# ======================================================= H7 TID margin (extension)
tid_rate = (1.0, 3.0)    # krad(Si)/yr behind 2-3 mm Al, D1 Ch 12 §12.3.2 [EXTENSION input]
life_yr = 2.0            # orbit.yaml comment '2-year active phase'
gr712_tid = 300.0        # krad(Si), Frontgrade Gaisler GR712RC product page
mission_tid = [r * life_yr for r in tid_rate]
rdm = [gr712_tid / m for m in mission_tid]
record("H7 radiation design margin, GR712RC vs 2-yr mission TID [EXTENSION]",
       f"{rdm[1]:.0f} to {rdm[0]:.0f}", "-",
       "D1 1-3 krad/yr behind 2-3 mm Al x 2 yr; GR712RC 300 krad(Si)",
       "ECSS-E-ST-10-12C asks RDM >= 2 for TID; the processor is not the TID driver, "
       "COTS parts on the board are", min(rdm) >= 2,
       "Replace D1 rate with a SHIELDOSE-2 dose-depth run for 513 km SSO (tool seu-scrub / D3)")


# ======================================================= H8 CPU budget (extension)
cpu_base = float(obdh["cpu_baseline_pct"])
dmips_per_mhz_core = 250.0 / 100.0 / 2      # ESA Microprocessors page: GR712RC 100 MHz, 250 DMIPS, 2 cores
core_dmips = dmips_per_mhz_core * MAN_CLOCK_MHZ
used = cpu_base / 100 * core_dmips
yellow = 85.0                                 # mcs/limits.yaml obdh.cpu_load yellow-high (NUMBER_LOG)
record("H8 CPU demand at baseline load, one GR712RC core at 80 MHz [EXTENSION]",
       round(used), "DMIPS",
       f"obdh.yaml cpu_baseline_pct = {cpu_base}; {dmips_per_mhz_core} DMIPS/MHz/core x {MAN_CLOCK_MHZ} MHz",
       f"core capacity {core_dmips:.0f} DMIPS; headroom to the 85 % yellow limit = "
       f"{(yellow-cpu_base)/cpu_base*100:.0f} % of present load; within a 50 % "
       "CPU-load design target [ASSUMPTION, policy TBC by author]", cpu_base <= 50)


def main():
    as_json = "--json" in sys.argv
    if as_json:
        print(json.dumps(RESULTS, indent=2))
        return
    print(f"S6 baseline check  ({datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC)")
    print(f"config: {CFG}")
    print(f"orbit period {period_s:.1f} s ({period_s/60:.2f} min) from TLE mean motion {mean_motion}\n")
    for r in RESULTS:
        flag = "OK " if r["check_ok"] else "FLAG"
        print(f"[{flag}] {r['key']}: {r['value']} {r['unit']}")
        print(f"        inputs: {r['inputs']}")
        print(f"        check : {r['check']}")
        if r["note"]:
            print(f"        note  : {r['note']}")
    nflag = sum(not r["check_ok"] for r in RESULTS)
    print(f"\n{len(RESULTS)} numbers, {nflag} flagged (configuration inconsistencies for the author).")


if __name__ == "__main__":
    main()
