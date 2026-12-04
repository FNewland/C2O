#!/usr/bin/env python3
"""Figure 2.3 -- the one-shell source-sink model dN/dt = S - N/tau + alpha N^2 (analytic).
Left: dN/dt against N for three source rates (below, at and above the critical rate), with
the stable and unstable equilibria. Right: N(t) from three starting populations at S below
critical, showing the separatrix. Non-dimensional: N in units of 1/(alpha tau), S in units of
S_c = 1/(4 alpha tau^2), t in units of tau."""
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

c.apply_style()
C = c.COLORS
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.1))
n = np.linspace(0, 1.2, 400)
# nondimensional: dn/dt' = s/4 - n + n^2  (n = alpha tau N, s = S/S_c, t' = t/tau)
for s, col, lab in ((0.6, C["accent_3"], r"$S = 0.6\,S_c$"), (1.0, C["accent"], r"$S = S_c$"),
                    (1.4, C["accent_2"], r"$S = 1.4\,S_c$")):
    a1.plot(n, s / 4 - n + n ** 2, color=col, lw=1.3, label=lab)
a1.axhline(0, color=C["ink"], lw=0.6)
s = 0.6
disc = np.sqrt(1 - s)
n1, n2 = (1 - disc) / 2, (1 + disc) / 2
a1.plot(n1, 0, "o", color=C["accent_3"], ms=5)
a1.plot(n2, 0, "o", mfc="white", mec=C["accent_3"], ms=5)
a1.annotate("stable", (n1, 0), (n1 - 0.05, -0.12), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5))
a1.annotate("unstable", (n2, 0), (n2 - 0.1, 0.12), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5))
a1.set_xlabel(r"Population $\alpha\tau N$")
a1.set_ylabel(r"Growth rate $\tau\,\alpha\tau\,\mathrm{d}N/\mathrm{d}t$")
a1.set_ylim(-0.2, 0.4)
a1.legend(fontsize=7, loc="upper left")

for n0, col in ((0.05, C["accent"]), (0.6, C["accent_3"]), (0.85, C["accent_2"])):
    sol = solve_ivp(lambda t, y: [s / 4 - y[0] + y[0] ** 2], (0, 8), [n0], max_step=0.02,
                    events=lambda t, y: y[0] - 1.5)
    a2.plot(sol.t, np.minimum(sol.y[0], 1.5), color=col, lw=1.3, label=f"start {n0:g}")
a2.axhline(n1, color=C["grey"], lw=0.6, ls="--")
a2.axhline(n2, color=C["grey"], lw=0.6, ls=":")
a2.text(7.9, n1 + 0.02, "stable equilibrium", fontsize=6.8, ha="right", color=C["grey"])
a2.text(7.9, n2 + 0.02, "separatrix (unstable)", fontsize=6.8, ha="right", color=C["grey"])
a2.set_ylim(0, 1.5)
a2.set_xlim(0, 8)
a2.set_xlabel(r"Time $t/\tau$")
a2.set_ylabel(r"$\alpha\tau N$")
a2.legend(fontsize=7, loc="upper left", title=r"$S = 0.6\,S_c$", title_fontsize=7)
fig.tight_layout(w_pad=2.0)
c.save(fig, "fig_l2_2_3_sourcesink")
