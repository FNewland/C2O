#!/usr/bin/env python3
"""Figure 14.2 -- flasher measurement of one EOSAT-1 wing (synthetic, WE14.2):
measured points at 1300 W/m2 and 25 C, the curve translated to AM0 and 28 C
with its k = 2 measurement-uncertainty band, and the true model.
Data: out/ch14_iv_translation.json."""
from s3a_style import apply, save, plt, data, C
import numpy as np

apply()
d = data("ch14_iv_translation.json")
c = d["curves"]; u = c["u_meas"]
vm, im = np.array(c["v_m"]), np.array(c["i_m"])
vc, ic = np.array(c["v_c"]), np.array(c["i_c"])
vt, it = np.array(c["v_true"]), np.array(c["i_true"])
fig, (a, b) = plt.subplots(1, 2, figsize=(7.6, 3.4))
a.plot(vm[::3], im[::3], "o", ms=2.5, color=C[6], label="measured, 1300 W/m2, 25 C")
a.fill_between(vc, ic * (1 - 2 * u), ic * (1 + 2 * u), color=C[0], alpha=0.18, lw=0, label="translated, k = 2 band")
a.plot(vc, ic, color=C[0], label="translated to AM0, 28 C")
a.plot(vt, it, color=C[1], ls="--", lw=1.1, label="true wing (model)")
a.set_xlabel("wing voltage (V)"); a.set_ylabel("current (A)"); a.set_xlim(0, 50); a.set_ylim(0, 1.15)
a.legend(fontsize=6.8, loc="lower left")
b.plot(vm, vm * im, color=C[6], lw=1, label="measured")
b.fill_between(vc, vc * ic * (1 - 2 * u), vc * ic * (1 + 2 * u), color=C[0], alpha=0.18, lw=0)
b.plot(vc, vc * ic, color=C[0], label="translated")
b.plot(vt, vt * it, color=C[1], ls="--", lw=1.1, label="true")
b.set_xlabel("wing voltage (V)"); b.set_ylabel("power (W)"); b.set_xlim(30, 50); b.set_ylim(25, 46)
b.legend(fontsize=7, loc="lower left")
fig.tight_layout()
save(fig, "fig_s3_14_2_iv_cal")
