#!/usr/bin/env python3
"""S6 Ch 13 WE13.3 -- parts-count reliability of one EOSAT-1 OBC board (MIL-HDBK-217F N2 App. A).

lambda_board = sum_i N_i * lambda_g,i * pi_Q,i   (failures per 10^6 h), environment S_F
Generic rates and quality factors read from MIL-HDBK-217F Notice 2 Appendix A, S_F column
(pages A-2, A-3, A-5, A-6, A-7, A-8, A-9, A-10; quality factors A-4, A-6, A-7, A-8, A-11).
The part list is representative [ASSUMPTION: a GR712RC OBC with the E2/E3 memories, two CAN
and one RS-422 transceiver, a TCXO, point-of-load conversion and latch-up protection; part
counts for passives and solder joints estimated from comparable single-board computers].
Quality levels [ASSUMPTION]: processor and boot PROM Class S (pi_Q 0.25); SDRAM and flash
commercial upscreened, treated as 'commercial or unknown screening' (10); transceivers,
regulators and supervisor Class B (1.0); passives MIL-SPEC (3.0); discretes JANTXV (0.70).
Mission: design life 3 years (series baseline) = 26 298 h; active phase 2 years.
"""
import json, math, random
from pathlib import Path
HERE = Path(__file__).resolve().parent

parts = [
    # name, N, lambda_g (SF), pi_Q, 217F category
    ("GR712RC processor", 1, 0.19, 0.25, "Microprocessor MOS up to 32 bits"),
    ("SDRAM 1 Gbit x16 (3 devices: 32 data + 16 RS check bits)", 3, 0.011, 10.0, "DRAM 256K-1MB (largest listed)"),
    ("Boot PROM 64 KiB (primary, backup)", 2, 0.012, 0.25, "PROM/EEPROM 256K-1MB"),
    ("NOR flash 16 MiB (images, config, S15 stores)", 1, 0.012, 10.0, "PROM/EEPROM 256K-1MB (largest listed)"),
    ("NAND flash 2 GB mass memory", 1, 0.012, 10.0, "PROM/EEPROM 256K-1MB (largest listed)"),
    ("CAN transceiver", 2, 0.017, 1.0, "Linear MOS 101-300 transistors"),
    ("RS-422 transceiver (payload link)", 1, 0.017, 1.0, "Linear MOS 101-300 transistors"),
    ("Reset supervisor / external watchdog", 1, 0.0095, 1.0, "Linear MOS 1-100 transistors"),
    ("Buck converter 28.8 V -> 3.3 V", 1, 0.033, 1.0, "Linear MOS 301-1000 transistors"),
    ("Buck converter 3.3 V -> 1.8 V core (WE13.1 choice)", 1, 0.033, 1.0, "Linear MOS 301-1000 transistors"),
    ("Current-sense amplifier (SEL detection)", 2, 0.017, 1.0, "Linear MOS 101-300 transistors"),
    ("Glue logic", 4, 0.010, 1.0, "Digital MOS 101-1000 gates"),
    ("TCXO (crystal)", 1, 0.016, 2.1, "Quartz crystal, non-MIL"),
    ("TCXO (oscillator IC)", 1, 0.017, 10.0, "Linear MOS 101-300 transistors"),
    ("Power MOSFET (SEL switch, input protection)", 3, 0.049, 0.70, "Si FET <= 400 MHz"),
    ("Switching diode", 6, 0.012, 0.70, "Diode, switching"),
    ("TVS diode", 2, 0.0016, 0.70, "Transient suppressor"),
    ("Ceramic chip capacitor", 140, 0.0017, 3.0, "Capacitor ceramic chip CDR"),
    ("Tantalum chip capacitor", 6, 0.000068, 3.0, "Capacitor tantalum chip CWR"),
    ("Chip resistor", 90, 0.0018, 3.0, "Resistor film chip RM"),
    ("Power inductor", 2, 0.00002, 1.0, "Coil, fixed inductor"),
    ("Rectangular connector (stack, debug)", 2, 0.025, 1.0, "Connector rectangular"),
    ("SMT circuit board (8-layer)", 1, 0.0025, 1.0, "SMT circuit board"),
    ("Reflow solder joints", 2600, 3.5e-5, 1.0, "Connection, reflow solder"),
]
rows = []
tot = 0.0
for n, N, lg, pq, cat in parts:
    lam = N * lg * pq
    tot += lam
    rows.append({"part": n, "N": N, "lambda_g": lg, "pi_Q": pq, "category": cat, "lambda": lam})
for r in rows:
    r["share"] = r["lambda"] / tot
rows.sort(key=lambda r: -r["lambda"])
FIT = tot * 1e3
T3, T2 = 3 * 8766.0, 2 * 8766.0
R = {"rows": rows, "lambda_per_1e6h": tot, "FIT": FIT, "MTBF_years": 1e6 / tot / 8766.0}
R["R_single_3y"] = math.exp(-tot * 1e-6 * T3)
R["R_single_2y"] = math.exp(-tot * 1e-6 * T2)

def cold_pair(lam_fit, T, d=0.1):
    lt = lam_fit * 1e-9 * T
    return math.exp(-lt) * (1 + (1 - math.exp(-d * lt)) / d)

R["R_cold_pair_3y_d0.1"] = cold_pair(FIT, T3)
R["R_cold_pair_3y_d0.1_D4_1500FIT"] = cold_pair(1500, T3)      # D4 H2 check value 0.99917
R["R_cold_pair_3y_d0.1_S6_2000FIT"] = cold_pair(2000, T3)
# switch with imperfect success c: R = e^-lt [1 + c (1 - e^-d lt)/d]
lt = FIT * 1e-9 * T3
R["R_cold_pair_3y_c0.99"] = math.exp(-lt) * (1 + 0.99 * (1 - math.exp(-0.1 * lt)) / 0.1)
# Monte Carlo check of the cold pair (perfect switch, dormant factor 0.1)
rng = random.Random(13)
lam_h = FIT * 1e-9
n, ok = 400_000, 0
for _ in range(n):
    t1 = rng.expovariate(lam_h)
    if t1 >= T3:
        ok += 1; continue
    tdorm = rng.expovariate(0.1 * lam_h)
    if tdorm < t1:
        continue
    if t1 + rng.expovariate(lam_h) >= T3:
        ok += 1
R["MC_cold_pair_3y"] = ok / n
R["MC_sigma"] = math.sqrt(R["MC_cold_pair_3y"] * (1 - R["MC_cold_pair_3y"]) / n)
# sensitivity: memories at Class B (1.0) instead of commercial (10)
mem = sum(r["lambda"] for r in rows if ("SDRAM" in r["part"] or "flash" in r["part"]))
R["lambda_memories"] = mem
R["FIT_if_memories_classB"] = (tot - mem + mem / 10) * 1e3
R["FIT_if_all_passives_ER_S"] = (tot - sum(r["lambda"] for r in rows if r["part"] in ("Ceramic chip capacitor", "Chip resistor", "Tantalum chip capacitor"))
                                 + sum(r["lambda"] / 100 for r in rows if r["part"] in ("Ceramic chip capacitor", "Chip resistor", "Tantalum chip capacitor"))) * 1e3
R["passives_share"] = sum(r["share"] for r in rows if r["part"] in ("Ceramic chip capacitor", "Chip resistor", "Tantalum chip capacitor"))
R["n_parts"] = sum(p[1] for p in parts if p[0] != "Reflow solder joints")
(HERE / "results_ch13_parts.json").write_text(json.dumps(R, indent=1))
print(json.dumps({k: v for k, v in R.items() if k != "rows"}, indent=1))
for r in rows[:8]:
    print(f"{r['part'][:45]:45s} {r['lambda']:.4f} {r['share']:.3f}")
