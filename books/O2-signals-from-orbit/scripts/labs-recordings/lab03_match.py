"""Lab 3 step 6 (rebuild of the lost scripts/lab03_figs.py). The decoded frame (from step 2:
satlink/field/decode_g3ruh.py on 30-60 s, --baud 9600) is rebuilt as HDLC bits (flag + stuffed bits + flag = 678).
Crude demodulator: carrier to 0 Hz (+2160 Hz), 6 kHz low-pass, FM discriminator, one average per symbol
(100000/9600 samples, phase 0), hard decision at the median, G3RUH descramble, NRZI decode.
Slide the pattern along 200 ms from 42.86 s (burst) and from 60.0 s (noise-only control)."""
import json, os, subprocess
from sr3_common import *
apply_style()
FRAME = ("a8a49e9c8ea6e0a8a49e9c4064e103f0b3110133f60501510001215c3e3e222200000000000000000000000000000f0f0f"
         "00000201018f3d65570d0a6400032c00000000000000000000000000000000983f")   # legal_hex[0] of tms30.json (step 2)
b = bytes.fromhex(FRAME)
bits, ones = [], 0
for byte in b:
    for k in range(8):
        v = (byte >> k) & 1
        bits.append(v); ones = ones + 1 if v else 0
        if ones == 5:
            bits.append(0); ones = 0
FLAG = [0, 1, 1, 1, 1, 1, 1, 0]
pat = np.array(FLAG + bits + FLAG, np.uint8); L = len(pat)
x, fs, _ = load("tms")
h = np.sinc(2*6000/fs*(np.arange(101)-50)) * np.hamming(101); h /= h.sum()
def hard_bits(t0, dur=0.2, fc=2160, sps=fs/9600):
    z = x[int(t0*fs):int((t0+dur)*fs)].astype(complex)
    z *= np.exp(-2j*np.pi*fc*np.arange(len(z))/fs); z = np.convolve(z, h, 'same')
    d = np.angle(z[1:]*np.conj(z[:-1]))                       # FM discriminator
    n = int(len(d)//sps) - 1
    v = np.array([d[int(round(k*sps)):int(round((k+1)*sps))].mean() for k in range(n)])
    hb = (v > np.median(v)).astype(np.uint8)
    xb = hb[17:] ^ hb[5:-12] ^ hb[:-17]                       # G3RUH descramble
    return (xb[1:] == xb[:-1]).astype(np.uint8)               # NRZI decode
def slide(bb):
    return np.array([(bb[o:o+L] == pat).sum() for o in range(len(bb)-L+1)])
mb, mc = slide(hard_bits(42.86)), slide(hard_bits(60.0))
print(f"pattern {L} bits")
print(f"burst: best {mb.max()}/{L} at offset {mb.argmax()}; median {np.median(mb):.0f}")
print(f"control: best {mc.max()}/{L}; median {np.median(mc):.0f}")
mu, sd = L/2, np.sqrt(L)/2
print(f"chance: mean {mu:.0f}, s.d. {sd:.1f}; burst peak is {(mb.max()-mu)/sd:.0f} s.d. above chance")
fig, ax = plt.subplots(figsize=(W, 2.5), layout="constrained")
ax.plot(mc, color=GREY, lw=0.7, label=f"noise-only stretch (60 s): best {mc.max()}")
ax.plot(mb, color=MAG, lw=0.8, label=f"burst at 42.86 s: best {mb.max()} of {L}")
ax.axhline(mu, color=TEAL, lw=1.0, ls="--", label=f"chance: {mu:.0f} ± {sd:.0f}")
ax.set_ylim(250, 700); ax.set_xlim(-20, len(mb)+20)
ax.set_xlabel("offset of the pattern in the decoded stream (bits)"); ax.set_ylabel("agreeing bits")
ax.set_title("Is this frame in this burst? Sliding its bits along the stream")
ax.legend(loc="upper left", handlelength=1.6)
save(fig, "lab03_match")
