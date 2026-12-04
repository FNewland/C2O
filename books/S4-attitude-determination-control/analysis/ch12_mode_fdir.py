#!/usr/bin/env python3
"""Chapter 12: EOSAT-1 mode table, AOCS FDIR rules and persistence analysis.

1. Mode table generated from aocs/aocs_mode_codes.yaml and aocs.yaml
   control.modes / control.transitions (dwell, power, pointing sigma).
2. AOCS-related FDIR rules from subsystems/fdir.yaml.
3. Persistence of rule aocs.att_error > 5 deg: commanded-transient budget
   (acquisition at the 0.5 deg/s cap) and false-alarm probability of a
   threshold test with persistence on a Gauss-Markov error signal.
4. Safe-mode (COARSE_SUN) attitude-control power share and the energy
   that one orbit of each mode costs.
5. Debris-strike exercise: features extracted from the 38-channel CSV that
   sim/ADCS_failure_sim/cubesat_adcs_sim.py ships (read as data).
Writes out/ch12_modes.json.
"""
import csv, json, math
from pathlib import Path
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
codes = yaml.safe_load(open(CFG / "aocs/aocs_mode_codes.yaml", encoding="utf-8"))["modes"]
aocs = yaml.safe_load(open(CFG / "subsystems/aocs.yaml", encoding="utf-8"))
fdir = yaml.safe_load(open(CFG / "subsystems/fdir.yaml", encoding="utf-8"))
ctrl = aocs["control"]
P = 5669.0
res = {}

print("Mode table")
rows = []
for k in sorted(codes):
    name = codes[k]["name"]
    c = ctrl["modes"].get(name, {})
    rows.append(dict(id=k, name=name, dwell=c.get("min_dwell_s"), power=c.get("power_w"),
                     sigma=c.get("pointing_sigma_deg"), wn=c.get("omega_n_rad_s"), zeta=c.get("zeta")))
    print(f"  {k} {name:10s} dwell {c.get('min_dwell_s')} s, power {c.get('power_w')} W, "
          f"sigma {c.get('pointing_sigma_deg')}, wn {c.get('omega_n_rad_s')}, zeta {c.get('zeta')}")
res["modes"] = rows
res["transitions"] = ctrl["transitions"]
print("transitions:", ctrl["transitions"])

print("\nAOCS-related FDIR rules (fdir.yaml)")
fr = []
for r in fdir["rules"]:
    if r["parameter"].startswith("aocs.") or r.get("action", "").startswith("safe_mode_aocs") or "rw" in r.get("action", ""):
        fr.append(dict(parameter=r["parameter"], condition=r["condition"], level=r["level"],
                       action=r["action"], persist=r.get("persist_s"), min_phase=r.get("min_phase")))
        print(f"  {r['parameter']} {r['condition']} -> {r['action']} (level {r['level']}, persist "
              f"{r.get('persist_s')}, min_phase {r.get('min_phase')})")
res["fdir"] = fr

# persistence budget
cap = 0.5
for ang in (120.0, 166.0, 180.0):
    print(f"commanded transient {ang:.0f} deg at {cap} deg/s: {(ang-5)/cap:.0f} s above 5 deg (rate-limited part)")
res["transient_s"] = {str(a): (a - 5) / cap for a in (120.0, 166.0, 180.0)}

# false alarm: threshold test with persistence on a first-order Gauss-Markov signal
def p_false(sigma, thr, persist, tau, dt=1.0, n=400000, seed=1):
    rng = np.random.default_rng(seed)
    a = math.exp(-dt / tau)
    x = 0.0; run_ = 0; trips = 0
    e = rng.normal(0, sigma * math.sqrt(1 - a * a), n)
    for i in range(n):
        x = a * x + e[i]
        run_ = run_ + 1 if abs(x) > thr else 0
        if run_ * dt >= persist:
            trips += 1; run_ = 0
    return trips / (n * dt) * 86400.0
fa = {}
for persist in (1.0, 5.0, 10.0, 30.0):
    r_ = p_false(1.0, 3.0, persist, tau=10.0)
    fa[str(persist)] = r_
    print(f"(simulated {400000/86400:.1f} days) false alarms per day, signal sigma 1 (tau 10 s), threshold 3 sigma, persistence {persist:.0f} s: {r_:.2f}")
res["false_alarm"] = fa

# safe-mode power: AOCS share
pw = {r["name"]: r["power"] for r in rows}
print(f"\nAOCS power COARSE_SUN {pw['COARSE_SUN']} W vs NOMINAL {pw['NOMINAL']} W, FINE {pw['FINE_POINT']} W; "
      f"energy per orbit {pw['COARSE_SUN']*P/3600:.2f} / {pw['NOMINAL']*P/3600:.2f} / {pw['FINE_POINT']*P/3600:.2f} Wh")
res["power"] = pw

# debris-strike CSV features
csvp = REPO / "sim" / "ADCS_failure_sim" / "cubesat_adcs_telemetry.csv"
with open(csvp, newline="", encoding="utf-8") as f:
    rd = list(csv.DictReader(f))
t = np.array([float(r["t"]) for r in rd]); mode = [r["mode"] for r in rd]
tum = np.array([float(r["tumble_rate_dps"]) for r in rd])
hx = np.array([float(r["h_wheel_x"]) for r in rd]); hy = np.array([float(r["h_wheel_y"]) for r in rd])
tcx = np.array([float(r["tau_cmd_x"]) for r in rd]); tcy = np.array([float(r["tau_cmd_y"]) for r in rd])
chg = [(t[i], mode[i - 1], mode[i]) for i in range(1, len(mode)) if mode[i] != mode[i - 1]]
print(f"\ndebris CSV: {len(rd)} rows, {len(rd[0])} channels; mode changes {chg}")
i_imp = int(np.searchsorted(t, chg[0][0]))
print(f"  tumble rate at the first SAFE entry t = {t[i_imp]:.0f} s: {tum[i_imp-1]:.3f} -> {tum[i_imp]:.3f} deg/s")
i_big = int(np.argmax(np.diff(tum))) + 1
print(f"  largest tumble-rate step at t = {t[i_big]:.0f} s: {tum[i_big-1]:.3f} -> {tum[i_big]:.3f} deg/s; "
      f"rate at end {tum[-1]:.2f} deg/s")
rec = [c for c in chg if c[2] not in ("SAFE",)]
res["debris"] = dict(rows=len(rd), channels=len(rd[0]), changes=[(float(a), b, c) for a, b, c in chg],
                     t_impact=float(t[i_imp]), tum_before=float(tum[i_imp - 1]), tum_after=float(tum[i_imp]), t_big=float(t[i_big]), big_before=float(tum[i_big-1]), big_after=float(tum[i_big]), tum_end=float(tum[-1]))
for a, b, c in chg:
    if c != "SAFE" and b == "SAFE":
        j = int(np.searchsorted(t, a))
        k = j + 60
        print(f"  control re-enabled at {a:.0f} s: first 20 s |tau_cmd| X {np.max(np.abs(tcx[j:j+20]))*1e3:.3f} "
              f"vs Y {np.max(np.abs(tcy[j:j+20]))*1e3:.3f} mN m; |h_x| {abs(hx[j])*1e3:.1f} -> "
              f"{np.max(np.abs(hx[j:k]))*1e3:.1f} mN m s in 60 s, |h_y| max {np.max(np.abs(hy[j:k]))*1e3:.1f}")
        res["debris"]["recovery"] = dict(t=float(a), tcx=float(np.max(np.abs(tcx[j:j+20]))),
                                         tcy=float(np.max(np.abs(tcy[j:j+20]))),
                                         hx_max=float(np.max(np.abs(hx[j:k]))), hy_max=float(np.max(np.abs(hy[j:k]))))
json.dump(res, open(HERE / "out" / "ch12_modes.json", "w"), indent=1, default=str)
