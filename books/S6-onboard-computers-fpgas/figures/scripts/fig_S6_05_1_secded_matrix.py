#!/usr/bin/env python3
"""Fig 5.1 -- parity-check matrix of the (39,32) extended Hamming SEC-DED code built in
analysis/ch05_secded.py: rows = six syndrome bits + overall parity, columns = codeword positions."""
import numpy as np
from s6_ch05_08_style import apply, save, C
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

apply()
CHK = [1, 2, 4, 8, 16, 32]
H = np.zeros((7, 39), int)
for p in range(1, 39):
    for r, k in enumerate(CHK):
        H[r, p] = 1 if p & k else 0
H[6, :] = 1
kind = np.zeros_like(H)
for p in range(39):
    if p == 0: kind[:, p] = 3
    elif p in CHK: kind[:, p] = 2
    else: kind[:, p] = 1
img = np.where(H == 1, kind, 0)
cmap = ListedColormap(["white", C["blue"], C["orange"], C["green"]])
fig, ax = plt.subplots(figsize=(7.0, 2.4))
ax.imshow(img, cmap=cmap, vmin=0, vmax=3, aspect="auto", interpolation="nearest")
ax.set_yticks(range(7)); ax.set_yticklabels([f"$s_{{{k}}}$" for k in CHK] + ["$p_0$"])
ax.set_xticks(range(0, 39, 2)); ax.set_xticklabels(range(0, 39, 2), fontsize=7)
ax.set_xlabel("Codeword position (0 = overall parity, 1-38 = Hamming positions)")
for x in np.arange(-0.5, 39, 1): ax.axvline(x, color=C["light"], lw=0.3)
for y in np.arange(-0.5, 7, 1): ax.axhline(y, color=C["light"], lw=0.3)
ax.spines[:].set_visible(False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=C["blue"], label="data bit"), Patch(color=C["orange"], label="check bit"),
                   Patch(color=C["green"], label="overall parity")], ncol=3, loc="upper center",
          bbox_to_anchor=(0.5, 1.28), fontsize=8)
save(fig, "fig_S6_05_1_secded_matrix")
