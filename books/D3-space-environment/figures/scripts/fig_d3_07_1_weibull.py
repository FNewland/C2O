"""Figure 7.1: Weibull fit to synthetic heavy-ion test data (teaching data generated from a known curve)."""
import json
import numpy as np
import matplotlib.pyplot as plt
from _style_ch05_08 import setup, save, ANA, load
setup()
see = load("see", "ch07_see_rate.py")
r = json.loads((ANA / "ch07_see_rate.out.json").read_text())["weibull_demo"]
L = np.linspace(0, 90, 400)
fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.semilogy(r["L"], r["sigma"], "o", label="synthetic test points")
ax.semilogy(L, np.maximum(see.weibull(L, *r["true"]), 1e-14), "k:", label="generating curve")
ax.semilogy(L, np.maximum(see.weibull(L, *r["fit"]), 1e-14), label="least-squares Weibull fit")
ax.set_ylim(1e-12, 5e-9); ax.set_xlim(0, 90)
ax.set_xlabel(r"Effective LET (MeV cm$^2$/mg)"); ax.set_ylabel(r"Cross section (cm$^2$/device)")
ax.legend(loc="lower right")
save(fig, "fig_d3_07_1_weibull.png")
