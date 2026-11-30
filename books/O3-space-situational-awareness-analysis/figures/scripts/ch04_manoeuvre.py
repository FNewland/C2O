"""Ch04: manoeuvre detection from an element-set history with robust z-scores, run through
Orrery's own detector (orrery.analytics.manoeuvre). A synthetic 550 km, 53 deg payload with
GP-like noise decays under drag for 40 days and makes one 1.5 km orbit-raising burn on day
22. Panels: (a) mean semi-major axis altitude of each element set; (b) robust z-score of the
drag-corrected change in semi-major axis; (c) robust z-score of the along-track residual.
Synthetic data (not a real object); seed fixed, deterministic.
Run from book/: python figures/scripts/ch04_manoeuvre.py
"""
import pathlib, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orrery.core.models import OMMElements, OrbitState
from orrery.analytics import manoeuvre as mv
from orrery.state.propagate import satrec_from_omm

OUT = pathlib.Path(__file__).resolve().parents[1] / "generated" / "ch04_manoeuvre.pdf"
MU, RE = 398600.4418, 6378.137
rng = np.random.default_rng(20261113)
t0 = datetime(2026, 10, 1, tzinfo=timezone.utc)
a, inc, raan, argp, M = RE + 550.0, 53.0, 120.0, 90.0, 0.0
decay = -0.05                      # km/day of semi-major axis (drag)
burn_day, burn_da = 22.0, 1.5      # km
states, t_days = [], []
t = 0.0
while t <= 40.0:
    n_rev = np.sqrt(MU / a**3) * 86400 / (2 * np.pi)
    noisy = dict(mean_motion=n_rev * (1 + rng.normal(0, 3e-6)),          # ~10 m in a
                 inclination=inc + rng.normal(0, 3e-4),
                 mean_anomaly=(M + rng.normal(0, 0.003)) % 360)          # ~0.35 km along-track
    omm = OMMElements(epoch=t0 + timedelta(days=t), eccentricity=1e-4, ra_of_asc_node=raan % 360,
                      arg_of_pericenter=argp % 360, bstar=2e-4, **noisy)
    states.append(OrbitState(norad_id=799001, source="spacetrack_gp", kind="omm",
                             epoch=omm.epoch, omm=omm))
    t_days.append(t)
    sat = satrec_from_omm(omm)
    dt = float(rng.uniform(0.25, 0.75))                              # 6-18 h between sets
    # secular J2 rates (rad/min) from SGP4's own initialisation
    M += np.degrees(sat.mdot) * dt * 1440
    raan += np.degrees(sat.nodedot) * dt * 1440
    argp += np.degrees(sat.argpdot) * dt * 1440
    a_new = a + decay * dt
    if t < burn_day <= t + dt:
        a_new += burn_da
    a, t = a_new, t + dt

events = mv.detect_manoeuvres(states)
steps = mv.element_steps(states)
dt_d = np.array([s["dt_s"] for s in steps]) / 86400.0
da = np.array([s["da"] for s in steps])
at = np.array([s["at"] for s in steps])
rate = np.median(da / np.maximum(dt_d, 1e-3))
da_res = da - rate * dt_d
za = da_res / mv._robust_sigma(da_res, mv.FLOOR_DA_KM)
at_n = at / np.sqrt(np.maximum(dt_d, 0.1))
zat = at_n / mv._robust_sigma(at_n, mv.FLOOR_AT_KM)
ts = np.array([(s["cur"].epoch - t0).total_seconds() / 86400 for s in steps])

plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(6.3, 5.0), sharex=True)
alt = [(MU / (s.omm.mean_motion * 2 * np.pi / 86400) ** 2) ** (1 / 3) - RE for s in states]
a1.plot(t_days, alt, "o", ms=2.5, color="#0072B2")
a1.set_ylabel("Mean $a-R_\\oplus$ (km)")
a2.plot(ts, za, "s", ms=2.5, color="black")
a2.axhline(mv.Z_JUMP, color="#D55E00", ls="--", lw=1)
a2.axhline(-mv.Z_JUMP, color="#D55E00", ls="--", lw=1)
a2.set_ylabel("$z$, drag-corrected $\\Delta a$")
a3.plot(ts, zat, "^", ms=2.5, color="black")
a3.axhline(mv.Z_AT, color="#D55E00", ls="--", lw=1)
a3.axhline(-mv.Z_AT, color="#D55E00", ls="--", lw=1)
a3.set_ylabel("$z$, along-track")
a3.set_xlabel("Days since first element set")
for ev in events:
    x = (ev.time - t0).total_seconds() / 86400
    for ax in (a1, a2, a3):
        ax.axvline(x, color="0.5", lw=0.8, ls=":")
    a1.annotate(f"detected: {ev.label}, $\\Delta v$ = {ev.value:.2f} m/s", (x, alt[0] - 1.0),
                xytext=(x + 1.0, alt[0] - 0.6), fontsize=8.5)
for ax, lab in zip((a1, a2, a3), "abc"):
    ax.text(0.01, 0.97, f"({lab})", transform=ax.transAxes, va="top", fontsize=10.5, fontweight="bold")
    ax.grid(True, color="0.93", lw=0.5)
a2.set_yscale("symlog", linthresh=10)
a2.set_yticks([-10, -6, 0, 6, 10, 50])
a2.set_yticklabels(["-10", "-6", "0", "6", "10", "50"])
a3.set_yticks([-8, -4, 0, 4, 8])
fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
for ev in events:
    print(ev.time, ev.label, ev.value, {k: v for k, v in ev.components.items() if k.startswith("z") or k in ("da_km", "kind")})
print("robust drift km/day", rate, "sigma_a", mv._robust_sigma(da_res, mv.FLOOR_DA_KM))
