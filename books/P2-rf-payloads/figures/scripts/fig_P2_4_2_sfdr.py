"""Fig 4.2 -- spurious-free dynamic range of the EOSAT-1/AIS LNA (PSA4-5043+ class,
interpolated to 162 MHz): input-referred fundamental and IM3 lines, IIP3, input P1dB,
and the noise floor in 25 kHz of the baseline cascade. Data: analysis/ch04_front_end.py."""
import matplotlib.pyplot as plt
import numpy as np

import p2style as S

S.apply()
fe = S.load_module("ch04_front_end")
iip3 = fe.LNA162["iip3_dbm"]; ip1 = fe.LNA162["ip1db_dbm"]; nf = fe.R["sfdr"]["noise_floor_dbm"]
pin = np.linspace(-140, 15, 300)
fund = pin
im3 = 3 * pin - 2 * iip3
fig, ax = plt.subplots(figsize=(7.0, 4.3))
ax.plot(pin, fund, color=S.COL["blue"], label="fundamental (input-referred)")
ax.plot(pin, im3, color=S.COL["orange"], label="third-order product, 3 P_in - 2 IIP3")
ax.axhline(nf, color=S.COL["grey"], ls=":")
ax.text(-138, nf + 2, f"noise floor in 25 kHz: {nf:.1f} dBm", fontsize=7.8, color=S.COL["grey"])
ax.plot(iip3, iip3, "o", color=S.COL["ink"], ms=4)
ax.annotate(f"IIP3 {iip3:.1f} dBm", xy=(iip3, iip3), xytext=(-25, 5), fontsize=7.8, arrowprops=dict(arrowstyle="-", lw=0.5))
ax.axvline(ip1, color=S.COL["purple"], ls="--", lw=1)
ax.text(ip1 - 2, -60, f"input P1dB {ip1:.1f} dBm", rotation=90, ha="right", fontsize=7.6, color=S.COL["purple"])
p_s = fe.R["sfdr"]["pin_at_sfdr_dbm"]
ax.annotate("", xy=(p_s, p_s), xytext=(p_s, nf), arrowprops=dict(arrowstyle="<->", lw=0.9))
ax.text(p_s + 2, (p_s + nf) / 2, f"SFDR {fe.R['sfdr']['sfdr_db']:.1f} dB", fontsize=8)
ax.axvline(-95.87, color=S.COL["green"], lw=0.8); ax.axvline(-117.95, color=S.COL["green"], lw=0.8)
ax.text(-95, -150, "strongest ship\n(nadir)", fontsize=7, color=S.COL["green"])
ax.text(-136, -150, "weakest ship\n(Class B, horizon)", fontsize=7, color=S.COL["green"])
ax.set_xlim(-140, 15); ax.set_ylim(-160, 20)
ax.set_xlabel("Input power per tone (dBm)"); ax.set_ylabel("Input-referred power (dBm)")
ax.legend(fontsize=7.8, loc="upper left")
S.save(fig, "fig_P2_4_2_sfdr")
