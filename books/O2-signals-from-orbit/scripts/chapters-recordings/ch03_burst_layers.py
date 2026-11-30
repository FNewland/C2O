"""ch03_burst_layers: one T-MicroSat-2 burst (42.92 s). The 82-byte frame that the Lab 3 decoder recovers
(FCS 98 3f) is re-encoded (LSB first, bit stuffing, flags) and slid along the burst's crudely demodulated,
descrambled and NRZI-decoded bits (Lab 3, step 6); the best match fixes the time of every field.
Top: in-channel power in 1 ms blocks, shaded by layer. Bottom: instantaneous frequency over the last flag and
the first three address bytes, one value per symbol."""
from sfo_data import *
from tms_burst42 import FRAME, pattern, demod, descr_nrzi, match, fs, rs
import matplotlib.pyplot as plt
apply_style()
T0 = 42.86
p, v, d, fc = demod(T0, 0.2, 6000)
hard = (v > np.median(v)).astype(np.uint8)
pat, nst = pattern()
sc = match(descr_nrzi(hard), pat); i = int(sc.argmax())
sps = fs / rs
Tb = sps / fs * 1e3                                    # ms per bit
t_flag = (p / fs) * 1e3 + (i + 18) * Tb                # ms after T0: first bit of the opening flag
# field boundaries in on-air bits (stuffing included)
bits, ones, edges = [], 0, [0]
for byte in FRAME:
    for k in range(8):
        b = (byte >> k) & 1; bits.append(b); ones = ones + 1 if b else 0
        if ones == 5:
            bits.append(0); ones = 0
    edges.append(len(bits))
E = lambda nbyte: t_flag + (8 + edges[nbyte]) * Tb
# power in 1 ms blocks
z, _ = seg("tms", T0, T0 + 0.2)
pw = (np.abs(z) ** 2).reshape(-1, 100).mean(1)
noise = np.median(np.r_[pw[:45], pw[155:]])
pdb = 10 * np.log10(pw / noise); tb = np.arange(len(pw)) + 0.5
plateau = np.median(pw[70:130])
k = np.flatnonzero(pw > noise + 0.5 * (plateau - noise))[0]
t_edge = tb[k - 1] + (noise + 0.5 * (plateau - noise) - pw[k - 1]) / (pw[k] - pw[k - 1])
print("match %d/%d at offset %d, median %d; %d stuffed; opening flag at %.2f ms, power edge %.2f ms -> preamble"
      " %.1f ms = %.0f bits" % (sc[i], len(pat), i, np.median(sc), nst, t_flag, t_edge, t_flag - t_edge,
                                 (t_flag - t_edge) / Tb))
fig, (a, b) = plt.subplots(2, 1, figsize=(4.43, 3.5), gridspec_kw=dict(height_ratios=[1, 1.05]))
spans = [(t_edge, t_flag + 8 * Tb, COLORS["accent_3"]), (E(0), E(14), TEAL), (E(14), E(16), COLORS["accent_4"]),
         (E(16), E(80), ORANGE), (E(80), E(82), MAG)]
for s0, s1, c in spans:
    a.axvspan(s0, s1, color=c, alpha=0.18, lw=0)
a.text((E(16) + E(80)) / 2, 7.0, "information\n(64 bytes)", ha="center", va="top", fontsize=7.5, linespacing=1.1)
for lab, xt, (s0, s1) in [("preamble flags", 27, (t_edge, t_flag + 8 * Tb)), ("address", 70, (E(0), E(14))),
                          ("ctl+PID", 107, (E(14), E(16))), ("FCS", 152, (E(80), E(82)))]:
    a.annotate(lab, xy=((s0 + s1) / 2, 4.7), xytext=(xt, 10.0), fontsize=7.5, ha="center", va="center",
               arrowprops=dict(arrowstyle="-", lw=0.5, color=INK, shrinkA=3))
a.plot(tb, pdb, color=GREY, lw=0.9)
a.set_xlim(0, 200); a.set_ylim(-1.5, 11); a.set_yticks([0, 2, 4, 6])
a.set_xlabel("time (ms) from 42.86 s into the recording"); a.set_ylabel("power (dB re noise)")
# zoom: last flag + first three address bytes
z0, z1 = t_flag - 0.85, E(3) + 0.05
tt = np.arange(len(d)) / fs * 1e3
m = (tt >= z0) & (tt <= z1)
zspans = [(t_flag, t_flag + 8 * Tb, COLORS["accent_3"], "flag 7E"), (E(0), E(1), TEAL, "0xA8 “T”≪1"),
          (E(1), E(2), TEAL, "0xA4 “R”≪1"), (E(2), E(3), TEAL, "0x9E “O”≪1")]
for j, (s0, s1, c, lab) in enumerate(zspans):
    b.axvspan(s0, s1, color=c, alpha=0.20 if j % 2 == 0 else 0.10, lw=0)
    b.text((s0 + s1) / 2, 7.3, lab, ha="center", va="top", fontsize=7.5, linespacing=1.1)
dd = np.convolve(d, np.ones(5) / 5, "same")
b.plot(tt[m], dd[m] / 1e3, color=MAG, lw=0.9)
cen = (p / fs) * 1e3 + (np.arange(len(v)) + 0.5) * Tb
mc = (cen >= z0) & (cen <= z1)
b.plot(cen[mc], v[mc] / 1e3, "o", ms=2.6, color=TEAL, mec="none")
b.axhline(0, color=GREY, lw=0.6)
b.set_xlim(z0, z1); b.set_ylim(-6, 7.6); b.set_yticks([-5, -2.5, 0, 2.5, 5])
b.set_xlabel("time (ms) from 42.86 s"); b.set_ylabel("inst. frequency (kHz)")
fig.tight_layout(h_pad=0.8)
save(fig, "ch03_burst_layers")
