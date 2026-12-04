"""Fig 11.2 -- simulated delay-Doppler map of an ocean specular reflection seen
by EOSAT-1 (nadir geometry, mss 0.02, 6 dBi, 1 ms coherent), expressed as SNR
per 1 ms look, from ch11_gnssr.py."""
from figstyle_ch09_12 import apply_style, save, load_json, C
import matplotlib.pyplot as plt
import numpy as np

apply_style()
d = load_json("ch11_gnssr.json"); r = d["results"]; m = d["ddm"]
snr = np.array(m["D_dBW"]) - r["noise_bin_dBW"]
fig, ax = plt.subplots(figsize=(6.0, 3.8))
im = ax.pcolormesh(np.array(m["fds"]) / 1e3, m["taus"], snr, shading="nearest", cmap="cividis",
                   vmin=-35, vmax=snr.max())
cb = fig.colorbar(im, ax=ax); cb.set_label("SNR per 1 ms look (dB)")
ax.set_xlabel("Doppler offset from specular (kHz)"); ax.set_ylabel("Delay offset (C/A chips)")
ax.invert_yaxis()
save(fig, "fig_P2_11_3_ddm")
