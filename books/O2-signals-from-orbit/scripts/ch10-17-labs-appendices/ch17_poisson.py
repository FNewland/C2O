"""ch17_poisson: Poisson distribution of false passes for chance expectations 0.26 and 2.6."""
import numpy as np
from scipy.stats import poisson
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
k = np.arange(0, 9)
fig, axs = plt.subplots(1, 2, figsize=(W, 1.9), gridspec_kw=dict(wspace=0.35))
for ax, lam, c in zip(axs, (0.26, 2.6), (TEAL, MAG)):
    ax.bar(k, poisson.pmf(k, lam), color=c, alpha=0.85, width=0.75)
    ax.set_title(f"E = {lam} ({'tuned' if lam < 1 else 'blind'} search)"); ax.set_xticks(k); ax.set_axisbelow(True)
    ax.set_xlabel("false passes in one run"); ax.set_ylabel("probability")
    print(lam, np.round(poisson.pmf(k, lam), 3))
save(fig, "ch17_poisson")
