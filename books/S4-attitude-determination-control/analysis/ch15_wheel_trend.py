"""WE15.3 - 30-day wheel trending and the CTG-007 decision point.

Synthetic telemetry built on the simulator's own wheel housekeeping laws
(aocs_basic._tick_wheels): current I = 0.05 + 0.15|w|/w_max + 0.2|tau|/tau_max
+ 0.3 d [A]; equilibrium temperature T = 20 + 0.006 |rpm| (1 + 5 d) [deg C],
where d is the bearing degradation the simulator injects (friction x(1+10d)).
[ASSUMPTION] RW3 starts degrading on day 10 and d grows linearly to 0.15 on
day 40 (the 30-day trend window is days 10-40 of a 40-day record); the wheel
sits at its 1200 rpm bias with |tau| ~ 5 uN m; day-to-day scatter of the daily
median current 0.002 A (1 sigma) from speed and load changes over the day.
Detection rules compared: (a) CTG-007 entry criteria (temperature > 60 C, speed
oscillation > 500 rpm in 10 s, stuck wheel); (b) a level rule on the daily
median current, mean + 5 sigma of a 10-day reference; (c) a 7-day least-squares
slope test at 3 sigma.
Writes out/ch15_wheel_trend.csv.
"""
import csv, math
from pathlib import Path
import numpy as np

rng = np.random.default_rng(1507)
W_RPM, W_MAX, TAU, TAU_MAX = 1200.0, 5500.0, 5e-6, 2e-3
SIG = 0.002
days = np.arange(0, 41)
d = np.clip((days - 10)/30*0.15, 0, None)
I_true = 0.05 + 0.15*W_RPM/W_MAX + 0.2*TAU/TAU_MAX + 0.3*d
I_meas = I_true + rng.normal(0, SIG, days.size)
T_eq = 20 + 0.006*W_RPM*(1 + 5*d)
ref = I_meas[:10]
thr = ref.mean() + 5*ref.std(ddof=1)
day_level = next(int(k) for k in days if k >= 10 and I_meas[k] > thr)
day_slope = None
for k in range(16, days.size):
    x = days[k-6:k+1]; y = I_meas[k-6:k+1]
    A = np.c_[x, np.ones_like(x)]
    coef, res, *_ = np.linalg.lstsq(A, y, rcond=None)
    s2 = res[0]/(len(x)-2) if res.size else 0.0
    se = math.sqrt(s2/np.sum((x - x.mean())**2))
    if coef[0] > 3*se and coef[0] > 0:
        day_slope = int(k); break
d_60 = (60 - 20)/(0.006*W_RPM)/5 - 1/5
print(f"baseline current {I_true[0]:.4f} A; reference mean {ref.mean():.4f}, sd {ref.std(ddof=1):.4f}; level threshold {thr:.4f} A")
print(f"level rule first alarm: day {day_level} (d = {d[day_level]:.3f}, {day_level-10} days after onset)")
print(f"7-day slope rule first alarm: day {day_slope} (d = {d[day_slope]:.3f})")
print(f"temperature at day 40: {T_eq[-1]:.1f} C; d needed for 60 C at 1200 rpm: {d_60:.2f}")
print(f"current rise at day 40: {I_true[-1]-I_true[0]:.4f} A ({100*(I_true[-1]/I_true[0]-1):.0f} %)")
print(f"friction at 1200 rpm: healthy {(2e-6 + 1e-8*W_RPM*2*math.pi/60)*1e6:.2f} uN m, day 40 {(2e-6*(1+10*d[-1]) + 1e-8*W_RPM*2*math.pi/60)*1e6:.2f} uN m")
with (Path(__file__).parent/"out"/"ch15_wheel_trend.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["day", "d", "I_true_A", "I_meas_A", "T_eq_C"])
    for row in zip(days, d, I_true, I_meas, T_eq):
        w.writerow([int(row[0])] + [f"{v:.5f}" for v in row[1:]])
print(f"threshold_A {thr:.5f}")

# NOMINAL pointing offset from the excess (uncompensated) friction, PD law with
# no integral (Chapter 6 WE6.4, finding S4-DR-63): theta = Kp^-1 tau,
# Kp = 2 I wn^2, tau = 10 d c_coulomb along RW3's axis.
import sys as _s
_s.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import make_model as _mm
_m = _mm(); _A = np.array(_m._A); _I = np.array(_m._inertia)
Kp = 2*_I*0.040**2
for dd, lab in ((d[15], "day 15 (level alarm)"), (d[-1], "day 40"), (0.5, "d = 0.5 (Chapter 6 case, RW3)")):
    tau = 10*dd*2e-6*_A[:, 2]
    th = np.degrees(np.linalg.norm(np.linalg.solve(Kp, tau)))
    print(f"NOMINAL steady pointing offset at {lab}, d = {dd:.3f}: {th:.3f} deg")
d_yellow = None
for dd in np.linspace(0, 1, 100001):
    if np.degrees(np.linalg.norm(np.linalg.solve(Kp, 10*dd*2e-6*_A[:, 2])))> 1.0:
        d_yellow = dd; break
print(f"d at which the NOMINAL offset reaches the 1 deg yellow limit: {d_yellow:.3f}")
