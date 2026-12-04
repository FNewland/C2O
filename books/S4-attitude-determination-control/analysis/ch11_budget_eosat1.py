#!/usr/bin/env python3
"""Chapter 11: EOSAT-1 knowledge, pointing and stability budgets.

Method: ESSB-HB-E-003 steps (identify sources, classify by time behaviour,
transfer to the line of sight, combine per index), written out here because
tools/pointing_budget (T2/T8) is not built yet.

Line of sight (LOS) = imager boresight, body -Z. Cross-boresight axes X, Y
move the LOS; rotation about Z rotates the image about the boresight and is
budgeted separately as a swath-edge displacement.

Inputs [config] aocs.yaml sensors (NEA 6"/40" 1s, LF 3" 1s, misalignment
15", gyro ARW 0.001 deg/rt s, bias Markov 2.8e-5 deg/s, tau 1800 s),
control.modes FINE_POINT pointing_sigma 0.007 deg, deadband 0.005 deg;
payload.yaml (IFOV 13.43", swath); GPS 5 m x PDOP (aocs_basic).
[ASSUMPTION] values are listed in EXTENSIONS_ch11.md and flagged below.

Second method: the simulator's FINE_POINT run (out/ch10_sim.json, truth vs
reference error vectors at 1 s): APE statistics and RPE over 8.4 s windows.
Writes out/ch11_budget.json.
"""
import json, math
import numpy as np
import yaml
from pathlib import Path

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
aocs = yaml.safe_load(open(CFG / "subsystems/aocs.yaml", encoding="utf-8"))
pay = yaml.safe_load(open(CFG / "subsystems/payload.yaml", encoding="utf-8"))
AS = math.pi / 180 / 3600
DEG = math.pi / 180
st = aocs["sensors"]["star_tracker"]; gy = aocs["sensors"]["gyro"]
NEA_C, NEA_R, LF, MIS = st["nea_cross_arcsec"], st["nea_roll_arcsec"], st["lf_bias_arcsec"], st["misalign_arcsec"]
ARW = gy["arw_dps_rtsec"] * DEG
SB, TAU = gy["bias_ss_dps"] * DEG, gy["bias_tau_s"]
QB = 2 * SB * SB / TAU
ALT = 513e3
IFOV = 5.5e-6 / 84.5e-3 / AS                      # arcsec
# assumptions (EXTENSIONS_ch11.md)
ALIGN_IMG = 15.0     # X11-1 imager-to-ST alignment knowledge 1s per axis (uncalibrated), arcsec
TE_AMP = 5.0         # X11-2 thermoelastic ST-to-imager, orbit-periodic amplitude per axis, arcsec
PDOP = 2.0           # X11-3 GPS PDOP
DT_TAG = 1e-3        # X11-4 time-tag mismatch image line vs attitude, s


def riccati(nea, n_avg, dt=1.0, bias_infl=math.hypot(LF, MIS), steps=20000):
    """Single-axis MEKF model [theta, b] as MEKF6: returns the filter's own
    sigma and the actual NEA- and ARW-driven error sigma (suboptimal gain)."""
    Phi = np.array([[1.0, -dt], [0.0, 1.0 - dt / TAU]])
    Q = np.diag([ARW ** 2 * dt, QB * dt])
    H = np.array([[1.0, 0.0]])
    Rf = (nea * AS) ** 2 / n_avg + (bias_infl * AS) ** 2
    P = np.diag([(10 * DEG) ** 2, (0.05 * DEG) ** 2])
    for _ in range(steps):
        P = Phi @ P @ Phi.T + Q
        S = H @ P @ H.T + Rf
        K = P @ H.T / S
        P = (np.eye(2) - K @ H) @ P @ (np.eye(2) - K @ H).T + K * Rf @ K.T
    Kss = K
    # actual error covariance with true white noise R = NEA^2/n only
    Ra = (nea * AS) ** 2 / n_avg
    A = np.zeros((2, 2))
    for _ in range(steps):
        A = Phi @ A @ Phi.T + Q
        A = (np.eye(2) - Kss @ H) @ A @ (np.eye(2) - Kss @ H).T + Kss * Ra @ Kss.T
    # gain to a constant bias in the measurement: 1 in steady state (pass-through)
    return math.sqrt(P[0, 0]) / AS, math.sqrt(A[0, 0]) / AS, float(Kss[0, 0])


def rss(*x):
    return math.sqrt(sum(v * v for v in x))


res = {}
for mode, n_avg in (("NOMINAL", 1), ("FINE", 4)):
    fx, ax, kx = riccati(NEA_C, n_avg)
    fz, az, kz = riccati(NEA_R, n_avg)
    res[f"est_{mode}"] = dict(filter_xy=fx, actual_xy=ax, filter_z=fz, actual_z=az, K_xy=kx, K_z=kz)
    print(f"estimator {mode} (n_avg {n_avg}): X/Y filter sigma {fx:.2f}\", actual noise-driven {ax:.2f}\" "
          f"(gain {kx:.3f}); Z filter {fz:.2f}\", actual {az:.2f}\"")
    print(f"   filter's own 3-sigma total (as 0x02A7): {3*rss(fx,fx,fz)/3600:.4f} deg")

# ---------- AKE, FINE, per LOS axis (X or Y), 1 sigma arcsec ----------
e = res["est_FINE"]
gps_ang = 5.0 * PDOP / ALT / AS
tag = 0.0632 * 3600 * DT_TAG
lines = [  # name, class, 1s arcsec (per axis), basis
    ("Estimator noise (ST NEA + gyro ARW)", "random (white, filtered)", e["actual_xy"], "Riccati, NEA 6\" at 4 Hz, ARW 0.001 deg/rt s"),
    ("ST low-frequency error", "periodic (orbit)", LF, "aocs.yaml lf_bias 3\" 1s"),
    ("ST mounting misalignment", "bias", MIS, "aocs.yaml misalign 15\""),
    ("Imager-to-ST alignment knowledge", "bias", ALIGN_IMG, "X11-1 [ASSUMPTION]"),
    ("Thermoelastic ST-imager", "periodic (orbit)", TE_AMP / math.sqrt(2), "X11-2 5\" amplitude, sine"),
    ("Orbit knowledge (GPS)", "random", gps_ang, "5 m x PDOP 2 / 513 km"),
    ("Time-tag mismatch", "bias", tag, "1 ms x 0.0632 deg/s"),
]
ake_1s = rss(*[l[2] for l in lines])
bias_1s = rss(*[l[2] for l in lines if l[1] == "bias"])
print("\nAKE (FINE) per LOS axis, 1 sigma arcsec:")
for l in lines:
    print(f"  {l[0]:34s} {l[1]:26s} {l[2]:7.2f}   {l[3]}")
print(f"  RSS 1s {ake_1s:.2f}\", 3s {3*ake_1s:.1f}\" = {3*ake_1s/3600:.4f} deg per axis; "
      f"LOS radial 3s (2 axes) {3*ake_1s*math.sqrt(2)/3600:.4f} deg; requirement 0.05 deg")
res["ake"] = dict(lines=lines, rss1=ake_1s, ake3_axis_deg=3 * ake_1s / 3600,
                  ake3_radial_deg=3 * ake_1s * math.sqrt(2) / 3600, bias1=bias_1s)
# after in-flight alignment calibration [ASSUMPTION residual 3" each bias]
cal = [l if l[1] != "bias" or l[0].startswith("Time") else (l[0], l[1], 3.0, "calibrated residual") for l in lines]
ake_cal = rss(*[l[2] for l in cal])
print(f"  after in-flight calibration of the two alignments (residual 3\" each): 3s {3*ake_cal:.1f}\" "
      f"= {3*ake_cal/3600:.4f} deg per axis")
res["ake_cal3_deg"] = 3 * ake_cal / 3600
# ST2 only: roll weak axis projects onto body Y at 45 deg
sy = rss(NEA_C * math.cos(math.pi / 4), NEA_R * math.sin(math.pi / 4))
fy2, ay2, _ = riccati(sy, 4)
print(f"ST2 only: raw body-Y NEA {sy:.1f}\" -> after MEKF {ay2:.2f}\" (vs {e['actual_xy']:.2f}\" with ST1)")
res["st2_y"] = dict(raw=sy, actual=ay2)

# ---------- APE (FINE) ----------
ctrl_cfg = aocs["control"]["modes"]["FINE_POINT"]["pointing_sigma_deg"] * 3600
ctrl_axis = ctrl_cfg / math.sqrt(2)          # configured sigma is total (2-axis) -> per axis
ape_1s = rss(ake_1s, ctrl_axis)
print(f"\nAPE (FINE): control error per axis {ctrl_axis:.1f}\" (from 0.007 deg total); "
      f"APE 1s {ape_1s:.1f}\", 3s {3*ape_1s/3600:.4f} deg per axis, radial {3*ape_1s*math.sqrt(2)/3600:.4f} deg; "
      f"requirement 0.10 deg")
red = rss(e["actual_xy"], LF, MIS, ctrl_axis)
print(f"APE with only the terms the simulator models (estimator, LF, misalignment, control): 1s {red:.2f}\", "
      f"radial 3s {3*red*math.sqrt(2)/3600:.4f} deg")
res["ape_simterms"] = dict(rss1=red, rad3=3 * red * math.sqrt(2) / 3600)
res["ape"] = dict(ctrl_axis=ctrl_axis, ape3_axis_deg=3 * ape_1s / 3600, ape3_radial_deg=3 * ape_1s * math.sqrt(2) / 3600)

# swath-edge effect of rotation about the boresight
fz_a = res["est_FINE"]["actual_z"]
roll_1s = rss(fz_a, LF, MIS, ALIGN_IMG)
swath = 2 * ALT * (8192 * 5.5e-6 / 2) / 84.5e-3      # payload.yaml derivation: 8192 px x 5.5 um, f 84.5 mm
edge = 3 * roll_1s * AS * swath / 2
print(f"rotation about LOS 1s {roll_1s:.1f}\"; swath {swath/1e3:.0f} km; 3s edge displacement {edge:.0f} m "
      f"({edge/33.4:.2f} GSD)")
res["roll"] = dict(roll1=roll_1s, swath=swath, edge3_m=edge)

# ---------- second method: simulator FINE run ----------
sim = json.load(open(HERE / "out" / "ch10_sim.json"))
for key in ("fine4", "fine3"):
    ev = np.array(sim[key]["ev"]); md = np.array(sim[key]["mode_tr"])
    ok = md == 5
    # longest contiguous FINE arc
    runs, cur = [], []
    for i, f in enumerate(ok):
        if f: cur.append(i)
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    arc = max(runs, key=len)
    E = ev[arc] * 3600            # arcsec, columns X Y Z
    E = E[60:]                    # drop the first minute after entry
    ape_ax = np.percentile(np.abs(E[:, :2]), 99.73, axis=0)
    rad = np.hypot(E[:, 0], E[:, 1])
    W = 9                          # 8.4 s window at 1 s sampling -> 9 samples (8 s span)
    rpe = []
    for i in range(len(E) - W):
        win = E[i:i + W, :2]
        rpe.append(np.max(np.abs(win - win.mean(0)), axis=0))
    rpe = np.array(rpe)
    out = dict(n=len(E), mean_xy=E[:, :2].mean(0).tolist(), std_xy=E[:, :2].std(0).tolist(),
               ape9973_axis=ape_ax.tolist(), rad_mean=float(rad.mean()), rad_9973=float(np.percentile(rad, 99.73)),
               rpe_9973=np.percentile(rpe, 99.73, axis=0).tolist(), rpe_mean=rpe.mean(0).tolist())
    res[f"sim_{key}"] = out
    print(f"\nsimulator {key}: {len(E)} s of FINE; mean X {out['mean_xy'][0]:.1f}\" Y {out['mean_xy'][1]:.1f}\"; "
          f"std {out['std_xy'][0]:.1f}\" {out['std_xy'][1]:.1f}\"; 99.73 % |e| X {ape_ax[0]:.1f}\" Y {ape_ax[1]:.1f}\"; "
          f"radial mean {out['rad_mean']:.1f}\", 99.73 % {out['rad_9973']:.1f}\"")
    print(f"   RPE over 8 s windows: mean X {out['rpe_mean'][0]:.1f}\" Y {out['rpe_mean'][1]:.1f}\"; "
          f"99.73 % X {out['rpe_9973'][0]:.1f}\" Y {out['rpe_9973'][1]:.1f}\" against 6.7\"")
    if key == "fine4":
        res["fine4_E"] = E.tolist()

# ---------- deadband limit cycle (analytic) ----------
db = aocs["attitude_error_deadband_deg"] * DEG
for lab, T in (("RSS 0.65 uN m", 6.48e-7), ("aero 0.23 uN m", 2.29e-7)):
    a = T / 0.150
    t_exit = math.sqrt(2 * db / a)
    w_gate = 0.002 * DEG
    t_rate = w_gate / a
    print(f"deadband drift under {lab}: accel {a:.2e} rad/s2, leaves the {db/AS:.0f}\" band after "
          f"{t_exit:.1f} s (rate gate reached after {t_rate:.1f} s); drift in 8.4 s from rest "
          f"{0.5*a*8.4**2/AS:.1f}\"")
    res[f"deadband_{lab[:4]}"] = dict(a=a, t_exit=t_exit, t_rate=t_rate, drift84=0.5 * a * 8.4 ** 2 / AS)

# ---------- smear / rate gate ----------
gate = 0.005 * 3600
print(f"\nrate gate 0.005 deg/s = {gate:.0f}\"/s -> {gate*8.4:.0f}\" over 8.4 s against RPE 6.7\" "
      f"({gate*8.4/6.7:.0f}x); rate consistent with RPE 6.7\"/8.4 s = {6.7/8.4:.2f}\"/s")
res["gate"] = dict(gate_as=gate, over84=gate * 8.4, rate_rpe=6.7 / 8.4)

# ---------- wheel imbalance allocation (rigid body above control bandwidth) ----------
alloc = 2.0 * AS          # 2" (3s) allocation of the 6.7" RPE to wheel jitter [chapter choice]
Ixy = 0.150
Ud = alloc / 3 * Ixy        # 1-sigma convention: allocate 3s, design value as amplitude
Ud = alloc * Ixy
r = 0.05                  # wheel-to-CoM lever arm [ASSUMPTION X11-5]
Us = alloc * Ixy / r
print(f"\nwheel jitter allocation 2\": dynamic imbalance U_d <= {Ud:.2e} kg m2 = {Ud*1e9:.0f} g mm2; "
      f"static U_s <= {Us:.2e} kg m = {Us*1e6:.0f} g mm (lever arm {r} m); bias 1200 rpm = 20 Hz; "
      f"desat 200 rpm = {200/60:.2f} Hz; 1 Hz wing mode met at 60 rpm")
res["imbalance"] = dict(alloc_as=2.0, Ud=Ud, Us=Us, r=r)
print(f"IFOV {IFOV:.2f}\"; RPE requirement 6.7\" = {6.7/IFOV:.2f} pixel")
json.dump(res, open(HERE / "out" / "ch11_budget.json", "w"))
