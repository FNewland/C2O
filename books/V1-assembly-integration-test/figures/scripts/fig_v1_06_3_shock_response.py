"""Fig 6.3 Spacecraft response to a 15 g, 6 ms half-sine container-floor shock: on 15 Hz isolators vs hard-mounted.
Same model as analysis/ch06_handling_transport.py (inputs are assumptions stated there)."""
import math, numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from _v1b_style import apply, save, INK, BLUE, ORANGE, GREY
apply(); g0 = 9.80665; A, T = 15.0, 0.006
def run(fn, z):
    wn = 2 * math.pi * fn
    acc = lambda t: A * g0 * math.sin(math.pi * t / T) if t < T else 0.0
    s = solve_ivp(lambda t, y: [y[1], -acc(t) - 2*z*wn*y[1] - wn**2*y[0]], (0, 0.15), [0, 0], max_step=T/200, rtol=1e-9, atol=1e-12)
    return s.t, -(2*z*wn*s.y[1] + wn**2*s.y[0]) / g0
fig, ax = plt.subplots(figsize=(7.0, 3.2))
tt = np.linspace(0, 0.15, 3000); inp = np.where(tt < T, A*np.sin(np.pi*tt/T), 0)
ax.plot(tt*1e3, inp, color=GREY, lw=1, label="floor input 15 g, 6 ms")
t1, a1 = run(300, 0.05); ax.plot(t1*1e3, a1, color=ORANGE, lw=1, label=f"hard-mounted (300 Hz): peak {np.max(np.abs(a1)):.1f} g")
t2, a2 = run(15, 0.10); ax.plot(t2*1e3, a2, color=BLUE, lw=1.4, label=f"on 15 Hz isolators: peak {np.max(np.abs(a2)):.2f} g")
ax.axhline(0, color=INK, lw=0.5); ax.set_xlabel("Time (ms)"); ax.set_ylabel("Acceleration (g)")
ax.legend(frameon=False, fontsize=7.5, loc="upper right")
save(fig, "fig_v1_06_3_shock_response")
