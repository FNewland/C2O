"""Cost S-curve for the EOSat-3U bottom-up estimate (Chapter 16 §16.1.6, 889.0 kCAD)
from a Monte Carlo over the cost-element distributions of §16.4.1, with P50/P70/P80
marked.  numpy only (no scipy).

Convention (author ruling 5, Nov 2026): the "± x %" of every element is its 1σ, i.e.
each element's standard deviation is x % of its estimate, whatever the distribution:
normal sd = x·CBE; lognormal with median = CBE and sd = x·CBE; symmetric triangular
with half-width x·√6·CBE; uniform with half-width x·√3·CBE."""
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from oer_style import apply_style, COLORS, save

apply_style()
rng = np.random.default_rng(16)
N = 200_000


def normal(cbe, s):      # sd = s·CBE
    return rng.normal(cbe, s * cbe, N)


def lognormal(cbe, s):   # median = CBE, sd = s·CBE → right-skewed
    # sd/median = sqrt(y (y − 1)) with y = exp(σ_ln²)  →  y = (1 + sqrt(1 + 4 s²)) / 2
    sig = np.sqrt(np.log((1 + np.sqrt(1 + 4 * s * s)) / 2))
    return cbe * np.exp(rng.normal(0.0, sig, N))


def triangular(cbe, s):  # symmetric, mode = CBE, sd = s·CBE → half-width s·√6
    h = s * np.sqrt(6)
    return rng.triangular(cbe * (1 - h), cbe, cbe * (1 + h), N)


def uniform(cbe, s):     # sd = s·CBE → half-width s·√3
    h = s * np.sqrt(3)
    return rng.uniform(cbe * (1 - h), cbe * (1 + h), N)


# §16.1.6 bottom-up column (kCAD) mapped onto the §16.4.1 element classes
elements = [
    ("COTS bus hardware (5.0)",   284.0, normal,     0.10),
    ("Custom payload (4.0)",       91.5, lognormal,  0.30),
    ("Integration and test (6.0)", 45.1, lognormal,  0.25),
    ("Software (7.0)",             30.0, triangular, 0.40),
    ("PM / SE / MA (1.0–3.0)",     48.8, uniform,    0.25),
    ("Launch (8.0)",              307.7, normal,     0.15),
    ("Ground segment (9.0)",       18.8, normal,     0.10),
    ("Operations (10.0)",          63.1, uniform,    0.25),
]
total = sum(f(c, s) for _, c, f, s in elements)
cbe = sum(c for _, c, _, _ in elements)
p50, p70, p80 = np.percentile(total, [50, 70, 80])
p_cbe = (total <= cbe).mean()
print(f"CBE={cbe:.1f}  P50={p50:.1f}  P70={p70:.1f}  P80={p80:.1f}  "
      f"P70/P50={p70 / p50:.3f}  P80/P50={p80 / p50:.3f}  P(cost<=CBE)={p_cbe:.3f}")

# ---- figure
fig, ax = plt.subplots(figsize=(5.2, 3.9))
xs = np.sort(total)
cdf = np.arange(1, N + 1) / N
ax.plot(xs, cdf, color=COLORS["accent"], lw=2.2, label="cumulative probability (S-curve)", zorder=4)

# histogram (density) behind, on a twin axis
ax2 = ax.twinx()
ax2.hist(total, bins=80, density=True, color=COLORS["band"], edgecolor="none", zorder=0)
ax2.set_yticks([])
ax2.set_ylim(0, ax2.get_ylim()[1] * 2.6)
ax2.grid(False)
ax2.spines["right"].set_visible(False)
ax2.spines["top"].set_visible(False)
ax.set_zorder(ax2.get_zorder() + 1)
ax.patch.set_visible(False)

xlo, xhi = 720, 1040
ax.set_xlim(xlo, xhi)
ax.set_ylim(0, 1.0)
ax.set_xlabel("Total mission cost (kCAD)")
ax.set_ylabel("Probability that cost ≤ x")
ax.set_yticks([0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0])

# confidence levels
for p, val, c in [(0.5, p50, COLORS["accent_3"]), (0.7, p70, COLORS["accent_5"]),
                  (0.8, p80, COLORS["accent_2"])]:
    ax.plot([xlo, val], [p, p], color=c, lw=1.0, ls="--", zorder=2)
    ax.plot([val, val], [0, p], color=c, lw=1.0, ls="--")
    ax.plot(val, p, "o", color=c, ms=6, zorder=5)
    ax.text(val + 3, p - 0.035, f"P{int(p * 100)} = {val:.0f} kCAD", ha="left", va="top",
            fontsize=8.5, color=c, fontweight="bold", zorder=6,
            bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))

# current best estimate (point estimate)
ax.plot([cbe, cbe], [0, p_cbe], color=COLORS["ink"], lw=1.2)
ax.plot(cbe, p_cbe, "s", color=COLORS["ink"], ms=5, zorder=5)
ax.annotate(f"point estimate (CBE)\n{cbe:.1f} kCAD → P{p_cbe * 100:.0f}", xy=(cbe, p_cbe),
            xytext=(xlo + 6, 0.975), ha="left", va="top", fontsize=8.5, zorder=6,
            arrowprops=dict(arrowstyle="-|>", color=COLORS["ink"], lw=0.9), linespacing=1.2)
ax.text(xhi - 5, 0.06, "right-skewed tail →", ha="right", va="bottom", fontsize=8.5,
        style="italic", color=COLORS["grey"], zorder=6,
        bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))
ax.text(p80 + 6, 0.275, "cost reserve P50 → P80\n" + f"= {p80 - p50:.0f} kCAD",
        ha="left", va="bottom", fontsize=8.5, color=COLORS["accent_2"], linespacing=1.2, zorder=6,
        bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))
ax.annotate("", xy=(p80, 0.26), xytext=(p50, 0.26),
            arrowprops=dict(arrowstyle="<->", color=COLORS["accent_2"], lw=1.0))

# element legend (distribution classes), set below the plot so it stays legible in print
txt = "Monte Carlo, 200 000 draws, elements independent (1σ as % of estimate):\n" + "\n".join(
    f"  {n}: {f.__name__}, 1σ = {int(s * 100)} %" for n, _, f, s in elements)
ax.text(-0.12, -0.2, txt, transform=ax.transAxes, ha="left", va="top", fontsize=8,
        color=COLORS["ink"], linespacing=1.2, zorder=3,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor=COLORS["grey_light"]))

save(fig, Path(__file__).stem)
