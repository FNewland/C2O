#!/usr/bin/env python3
"""Ch 13 - harmonic and intermodulation screen of EOSAT-1's on-board emitters.

Extends NUMBERS.md S3 (fifth order, two transmitters) to seventh order and adds
the OBC clock (80 MHz, S6 E1 / series baseline), its mixing with the S-band carrier,
and an assumed 500 kHz DC/DC converter in the transceiver [ASSUMPTION].
Victims: S-band TC receiver channel 2025.0 MHz and its preselector band 2025-2110 MHz,
GPS L1 1575.42 MHz and L2 1227.60 MHz (IS-GPS-200N). Screening window +/-15 MHz (as S3).
Independent check: the number of distinct two-tone products of order <= N is N^2 + N,
compared with enumeration; the S3 fifth-order result is reproduced.
"""
import json
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[3]
ttc = yaml.safe_load(open(REPO/"sim/configs/eosat1/subsystems/ttc.yaml", encoding="utf-8"))
f_s = float(ttc["dl_freq_mhz"]); f_rx = float(ttc["ul_freq_mhz"]); f_u = float(ttc["beacon"]["dl_freq_mhz"])
f_clk = 80.0       # OBC clock, S6 E1
f_dcdc = 0.5       # [ASSUMPTION] transceiver DC/DC switching frequency
victims = {"S-band RX channel": (f_rx, 15.0), "GPS L1": (1575.42, 15.0), "GPS L2": (1227.60, 15.0)}
presel = (2025.0, 2110.0)

def two_tone(f1, f2, N):
    prods = {}
    for m in range(-N, N+1):
        for n in range(-N, N+1):
            o = abs(m)+abs(n)
            if o == 0 or o > N: continue
            f = m*f1 + n*f2
            if f <= 0: continue
            prods[(m, n)] = (f, o)
    return prods

def count_distinct(N):
    return len(two_tone(1000.0, 1.0*3.14159265, N))   # incommensurate tones -> all distinct

out = {"inputs": dict(f_s=f_s, f_rx=f_rx, f_u=f_u, f_clk=f_clk, f_dcdc=f_dcdc)}
res = {}
for N in (5, 7):
    prods = two_tone(f_s, f_u, N)
    for vname, (fv, w) in victims.items():
        best = min(prods.items(), key=lambda kv: abs(kv[1][0]-fv))
        hits = [(k, v) for k, v in prods.items() if abs(v[0]-fv) <= w]
        res[f"N{N}_{vname}"] = dict(nearest_mn=best[0], nearest_f=round(best[1][0], 3),
                                    offset_mhz=round(best[1][0]-fv, 3), order=best[1][1], hits=len(hits))
    inpresel = sorted({round(v[0], 3) for v in prods.values() if presel[0] <= v[0] <= presel[1]})
    res[f"N{N}_in_preselector"] = inpresel
out["two_transmitter"] = res
out["count_check"] = {N: (count_distinct(N), N*N+N) for N in (3, 5, 7)}

# OBC clock harmonics up to 30th
clk = {}
for vname, (fv, w) in victims.items():
    k = round(fv/f_clk)
    clk[vname] = dict(k=k, f=k*f_clk, offset=round(k*f_clk-fv, 3), in_window=abs(k*f_clk-fv) <= w)
out["clock_harmonics"] = clk
out["clock_harmonics_in_preselector"] = [k*f_clk for k in range(1,40) if presel[0] <= k*f_clk <= presel[1]]
# clock harmonic mixed with S-band carrier (|f_s +/- k f_clk|), k<=5, and with UHF
mix = []
for k in range(1, 6):
    for sgn in (+1, -1):
        for base, bname in ((f_s, "S"), (f_u, "UHF")):
            f = base + sgn*k*f_clk
            for vname, (fv, w) in victims.items():
                if abs(f-fv) <= w:
                    mix.append(dict(base=bname, k=k*sgn, f=f, victim=vname, offset=round(f-fv, 3)))
            if bname == "S" and presel[0] <= f <= presel[1]:
                mix.append(dict(base=bname, k=k*sgn, f=f, victim="preselector band", offset=round(f-f_rx, 3)))
out["clock_mixing"] = mix
# DC/DC sidebands on the carrier
out["dcdc_sidebands_mhz"] = [round(f_s + k*f_dcdc, 3) for k in (-3, -2, -1, 1, 2, 3)]
out["dcdc_harmonic_order_at_rx"] = f_rx/f_dcdc
# UHF harmonics
out["uhf_harmonics"] = {k: k*f_u for k in range(2, 8)}
out["uhf_h5_offset_from_rx"] = 5*f_u - f_rx
out["uhf_h5_offset_from_dl"] = 5*f_u - f_s
out["uhf_h5_above_presel_edge"] = 5*f_u - presel[1]
print(json.dumps(out, indent=1, default=str))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1, default=str))
