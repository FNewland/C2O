"""ch15_tms_burst_flags: Worked example 15.3 on the burst at t = 102.33 s. Lab 14 chain (carrier -572 Hz, 7 kHz
low-pass, one-symbol-averaged discriminator, 1651 channel bits); the timing offset is the one of 24 trial offsets
that gives an FCS-valid frame under this code (8.68 samples). Top: soft values around the frame start.
Bottom: every 0x7E found after G3RUH descrambling and NRZI decoding, with the 82-byte frame shaded."""
from sfo_data import *
from tms_frame import disc, soft_at, chain, destuff, crc16_x25, sps
import matplotlib.pyplot as plt
apply_style()
fi, fc = disc()
valid = []
for k in range(24):
    s = soft_at(fi, k * sps / 24); hard = (s > 0).astype(np.uint8); d, nr, fl = chain(hard)
    for a, b in zip(fl[:-1] + 8, fl[1:]):
        out, ns = destuff(nr[a:b])
        if out is None or len(out) < 80 or len(out) % 8:
            continue
        by = np.packbits(out.reshape(-1, 8)[:, ::-1]).tobytes()
        if crc16_x25(by[:-2]) == int.from_bytes(by[-2:], "little"):
            valid.append((k, a, b, len(by), ns, s, fl))
k, a0, b0, nbytes, nst, soft, fl = valid[0]
print("valid offsets:", [v[0] for v in valid], "offset %.2f samples; %d bits; flags %s; frame %d-%d, %d bytes, %d stuffed"
      % (k * sps / 24, len(soft), list(fl), a0, b0, nbytes, nst))
fig, (t, b) = plt.subplots(2, 1, figsize=(4.43, 3.3), gridspec_kw=dict(height_ratios=[1.35, 1]))
rel = np.arange(len(soft)) - a0
m = (rel >= -72) & (rel <= 55)
t.axvspan(-48.5, -0.5, color=COLORS["band"], lw=0)
t.plot(rel[m], soft[m] / 2400, "-o", color=TEAL, lw=0.7, ms=1.8)
t.axhline(0, color=INK, lw=0.6)
t.text(-24.5, 3.1, "flag idle (scrambled)", ha="center", fontsize=7.5, color=TEAL)
t.text(27, 3.1, "frame: address field", ha="center", fontsize=7.5, color=MAG)
t.set_ylim(-3.6, 3.8); t.set_xlim(-75, 58)
t.set_xlabel("channel bit relative to the first frame bit")
t.set_ylabel("soft value / 2.4 kHz")
b.axvspan(a0, b0, color=COLORS["band_2"], lw=0)
b.vlines(fl, 0, 1, color=TEAL, lw=0.9)
b.text((a0 + b0) / 2, 0.5, "frame: %d bytes, FCS valid" % nbytes, ha="center", va="center", fontsize=7.5, color=MAG)
b.set_ylim(0, 1.15); b.set_yticks([]); b.set_xlim(0, len(soft))
b.spines["left"].set_visible(False); b.grid(axis="y", visible=False)
b.set_xlabel("bit index in the burst")
b.set_title("0x7E found after descrambling and NRZI decoding", fontsize=8)
fig.tight_layout(h_pad=0.6)
save(fig, "ch15_tms_burst_flags")
