#!/usr/bin/env python3
"""S3 chapter 9, WE9.1 -- series (buck) MPPT converter for one EOSAT-1 string channel.

Architecture (chapters 5 and 8, EXT-S3-03, EXT-S3-10): one synchronous buck
channel per 18-cell string -- two per wing and one per +-X face (six buck
channels) -- plus boost channels for the short +-Y and +Z body strings. Each
buck channel feeds the battery-clamped bus (24.0-33.6 V OCV, capped at 33.4 V
by eps_basic). The channel designed here is a wing string, the largest and
most steadily loaded; a +-X face string has the same area share and a
smaller orbit-average load.

Inputs (source in brackets):
  K_BOL 291.2 W/m2 incl. MPPT 0.97 and harness 0.95      [00_baseline H2.1]
  converter input constant K_in = K/0.97 (before the converter)
  areas: wing 0.120 m2; +X/-X 0.060, +Y/-Y 0.030, +Z 0.018 [eps.yaml]
  string voltages from ch09_cell_model (EXT-S3-01/02/03)
  bus window 24.0-33.6 V, cap 33.4 V                         [eps.yaml, eps_basic]
  power temperature coefficient -0.0020 /K                    [eps.yaml]
  string area share: half a wing, 0.060 m2 (configured area / 2 strings)
Design assumptions [ASSUMPTION, typical small 100 V-class synchronous buck]:
  f_sw 150 kHz; Rds,on 50 mOhm at 25 C x 1.5 hot; switching transition
  20 ns per edge, turn-on and turn-off each (P_sw = 0.5 V I t_tr f_s x 2); gate charge 6 nC per FET at 10 V;
  dead time 30 ns per edge, body diode 0.8 V; inductor DCR 0.15 ohm; core loss
  0.04 W; channel control and sensing 0.08 W (the MPPT microcontroller is
  shared by all channels and not counted here); inductor ripple design 30 %
  of output current at the BOL hot design point; Dmax 0.95.

Outputs: channel peak input power, operating points, duty, inductor, ripple,
loss breakdown and efficiency at three points; JSON to out/ch09_buck.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from ch09_cell_model import Cell, StringChannel, N_SERIES

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

K_BOL = 291.2094
MPPT_EFF_SIM = 0.97
K_IN_BOL = K_BOL / MPPT_EFF_SIM
AGE_EOL = 0.9175
A_WING = 0.120
A = {"px": 0.060, "mx": 0.060, "py": 0.030, "my": 0.030, "pz": 0.018}
BETA_MIN, BETA_MAX = -20.62, -30.66     # deg, 00_baseline H1.4
TCOEF = -0.0020

F_SW = 150e3
RDS = 50e-3 * 1.5
T_TR = 20e-9
QG = 6e-9
VDRV = 10.0
T_DEAD = 30e-9
VF_BODY = 0.8
DCR = 0.15
P_CORE = 0.04
P_CTRL = 0.08
A_STRING = A_WING / 2
RIPPLE_RATIO = 0.30
D_MAX = 0.95
V_CAP = 33.4


def channel_peak_area(beta_deg: float) -> dict:
    """Peak projected area of a wing-string channel and a +X face channel."""
    b = math.radians(beta_deg)
    return {"wing_string": A_STRING * math.cos(b), "px_face": A["px"] * math.cos(b)}


def group_peak_area(beta_deg: float) -> dict:
    """Max projected cell area of string groups A and B (the simulator's grouping)."""
    b = math.radians(beta_deg)
    phi = np.linspace(-math.pi, math.pi, 7201)
    s = np.stack([np.cos(b) * np.sin(phi), np.full_like(phi, np.sin(b)), np.cos(b) * np.cos(phi)])
    wing = A_WING * math.cos(b)
    a_ch = wing + A["px"] * np.maximum(0, s[0]) + A["py"] * np.maximum(0, s[1]) + A["pz"] * np.maximum(0, s[2])
    b_ch = wing + A["mx"] * np.maximum(0, -s[0]) + A["my"] * np.maximum(0, -s[1])
    return {"A": float(a_ch.max()), "B": float(b_ch.max())}


def losses(vin: float, vout: float, pin_target: float, L: float) -> dict:
    """Iterate output power until input power matches the array power."""
    pout = 0.96 * pin_target
    for _ in range(50):
        iout = pout / vout
        d = vout / vin
        di = (vin - vout) * d / (L * F_SW)
        irms_l = math.sqrt(iout ** 2 + di ** 2 / 12)
        p_hs = d * irms_l ** 2 * RDS
        p_ls = (1 - d) * irms_l ** 2 * RDS
        p_sw = 0.5 * vin * iout * T_TR * F_SW * 2      # turn-on + turn-off
        p_gate = 2 * QG * VDRV * F_SW
        p_dead = 2 * VF_BODY * iout * T_DEAD * F_SW
        p_dcr = irms_l ** 2 * DCR
        p_loss = p_hs + p_ls + p_sw + p_gate + p_dead + p_dcr + P_CORE + P_CTRL
        pout = pin_target - p_loss
    d = (vout + iout * (RDS + DCR)) / vin   # duty including resistive drop
    return {"vin": vin, "vout": vout, "pin": pin_target, "pout": pout, "iout": iout,
            "iin": pin_target / vin, "duty": d, "ripple_a": di,
            "p_cond": p_hs + p_ls, "p_sw": p_sw, "p_gate": p_gate, "p_dead": p_dead,
            "p_dcr": p_dcr, "p_core": P_CORE, "p_ctrl": P_CTRL,
            "p_loss": p_loss, "eff": pout / pin_target,
            "irms_cin": iout * math.sqrt(d * (1 - d))}


def main():
    res = {}
    areas = channel_peak_area(BETA_MIN)
    a_peak = max(areas.values())
    res["channel_peak_area_m2"] = areas
    # converter input power: BOL at 65 C (K_in), cold eclipse exit at -60 C
    p_bol_hot = a_peak * K_IN_BOL
    # K_BOL already contains the 65 C factor 0.926; cold factor relative to it:
    f65 = 1 + TCOEF * (65 - 28)
    fm60 = 1 + TCOEF * (-60 - 28)
    p_cold = a_peak * K_IN_BOL * fm60 / f65
    res["p_in_peak_bol_65C_W"] = p_bol_hot
    res["p_in_peak_cold_m60C_W"] = p_cold
    res["temp_factor_65C"] = f65
    res["temp_factor_m60C"] = fm60

    # string voltages
    pts = {}
    for name, T, eol in (("bol_28", 28, False), ("bol_65", 65, False),
                         ("eol_65", 65, True), ("bol_m60", -60, False)):
        c = Cell(T, eol)
        vm, pm, voc = StringChannel(T, eol).mpp()
        pts[name] = {"vmp_string": vm, "voc_string": voc}
    res["string_voltages"] = pts
    # headroom at the top of the bus with the hot EOL string
    vin_min_needed = V_CAP / D_MAX
    res["vin_min_for_cap_at_Dmax_V"] = vin_min_needed
    res["headroom_eol_hot_V"] = pts["eol_65"]["vmp_string"] - vin_min_needed
    res["vmp_eol_hot_17cells_V"] = pts["eol_65"]["vmp_string"] * 17 / 18
    res["cold_minus_hot_eol_vmp_V"] = pts["bol_m60"]["vmp_string"] - pts["eol_65"]["vmp_string"]
    # switch rating: cold open-circuit voltage / derating
    voc_cold = pts["bol_m60"]["voc_string"]
    res["voc_cold_V"] = voc_cold
    res["switch_rating_needed_V_at_0p75_derating"] = voc_cold / 0.75

    # inductor at design point 1 (BOL hot, peak power, bus 30.0 V)
    vin1 = pts["bol_65"]["vmp_string"]
    vout1 = 30.0
    iout1 = 0.96 * p_bol_hot / vout1
    d1 = vout1 / vin1
    L = vout1 * (1 - d1) / (RIPPLE_RATIO * iout1 * F_SW)
    res["L_H"] = L
    # three operating points
    ops = {
        "OP1_BOL_hot_peak": losses(vin1, vout1, p_bol_hot, L),
        "OP2_EOL_hot_at_cap": losses(pts["eol_65"]["vmp_string"], V_CAP, p_bol_hot * AGE_EOL, L),
        "OP3_cold_eclipse_exit": losses(pts["bol_m60"]["vmp_string"], 31.4, p_cold, L),
        "OP4_BOL_hot_quarter_power": losses(vin1, vout1, 0.25 * p_bol_hot, L),
    }
    res["operating_points"] = ops
    # output capacitor for 50 mV peak-peak ripple (battery absent, worst ripple OP3)
    di_max = max(o["ripple_a"] for o in ops.values())
    res["ripple_max_A"] = di_max
    res["Cout_for_50mV_F"] = di_max / (8 * F_SW * 0.050)
    # orbit-weighted efficiency, EOL, worst-generation beta, the six buck channels
    b = math.radians(BETA_MAX)
    f_ecl = 0.35756
    phi = np.linspace(-math.pi, math.pi, 721)
    e_in = e_out = 0.0
    for ph in phi:
        if abs(ph) >= math.pi * (1 - f_ecl):
            continue
        s = (math.cos(b) * math.sin(ph), math.sin(b), math.cos(b) * math.cos(ph))
        wing_str = A_STRING * math.cos(b)
        chans = [wing_str] * 4 + [A["px"] * max(0, s[0]), A["mx"] * max(0, -s[0])]
        for a_ch in chans:
            if a_ch <= 1e-9:
                continue
            p = a_ch * K_IN_BOL * AGE_EOL
            o = losses(pts["eol_65"]["vmp_string"], 31.0, p, L)
            e_in += p
            e_out += o["pout"]
    res["orbit_weighted_eff_EOL_worst_beta"] = e_out / e_in
    print(f"orbit-weighted converter efficiency EOL worst beta: {e_out/e_in:.4f}")
    mp = OUT / "ch09_mppt.json"
    if mp.exists():   # combine with the P&O tracking efficiency (0.3 V step) of ch09_mppt_sim
        trk = next(r["eff"] for r in json.loads(mp.read_text())["runs"]
                   if r["tracker"] == "po" and abs(r["step_v"] - 0.3) < 1e-9)
        res["tracking_eff_po_0p3"] = trk
        res["converter_x_tracking"] = trk * e_out / e_in
        print(f"converter x tracking = {e_out/e_in:.4f} x {trk:.4f} = {trk*e_out/e_in:.4f} "
              f"(simulator constant 0.97)")
    (OUT / "ch09_buck.json").write_text(json.dumps(res, indent=1))

    print(f"channel peak projected area wing string {areas['wing_string']:.4f} m2, +X face {areas['px_face']:.4f} m2 "
          f"(beta {BETA_MIN})")
    print(f"peak converter input power BOL 65C {p_bol_hot:.2f} W; cold -60C {p_cold:.2f} W "
          f"(factors {f65:.3f}, {fm60:.3f})")
    for k, v in pts.items():
        print(f"string {k}: Vmp {v['vmp_string']:.2f} V Voc {v['voc_string']:.2f} V")
    print(f"Vin needed for {V_CAP} V at Dmax {D_MAX}: {vin_min_needed:.2f} V; EOL hot headroom "
          f"{res['headroom_eol_hot_V']:.2f} V")
    print(f"17-cell hot EOL Vmp {res['vmp_eol_hot_17cells_V']:.2f} V; cold BOL - hot EOL Vmp "
          f"{res['cold_minus_hot_eol_vmp_V']:.2f} V")
    print(f"cold Voc {voc_cold:.2f} V -> switch rating >= {voc_cold/0.75:.1f} V at 0.75 derating")
    print(f"L = {L*1e6:.1f} uH")
    for k, o in ops.items():
        print(f"{k}: Vin {o['vin']:.2f} Vout {o['vout']:.2f} Pin {o['pin']:.2f} Pout {o['pout']:.2f} "
              f"Iout {o['iout']:.3f} Iin {o['iin']:.3f} D {o['duty']:.3f} dI {o['ripple_a']:.3f} A "
              f"cond {o['p_cond']:.3f} sw {o['p_sw']:.3f} gate {o['p_gate']:.3f} dead {o['p_dead']:.3f} "
              f"dcr {o['p_dcr']:.3f} loss {o['p_loss']:.3f} W eff {o['eff']:.4f} Icin_rms {o['irms_cin']:.3f}")
    print(f"max ripple {di_max:.3f} A; Cout for 50 mV pp {res['Cout_for_50mV_F']*1e6:.1f} uF")


if __name__ == "__main__":
    main()
