"""Lab 8 step 5: the strongest CANVAS beacon (105.40-105.73 s, +-50 ms) mixed to 0 Hz, low-passed (10 kHz) and
decimated by 4 (25 kS/s): left, its waterfall; right, 20 ms of the FM-discriminator output.
Left panel: frequency across, time down (series waterfall convention)."""
from sr3_common import *
import lab08_explore as L
apply_style()
b3 = L.step3(); s5 = L.step5(b3)
bb, fs2, inst = s5["bb"], s5["fs2"], s5["inst"]
print("centre %.0f Hz; %d samples; discriminator rms %.0f Hz" % (s5["fc"], len(bb), np.sqrt(np.mean(inst**2))))
nfft, hop = 64, 16
k = (len(bb)-nfft)//hop
S = np.array([np.abs(np.fft.fftshift(np.fft.fft(bb[i*hop:i*hop+nfft]*np.hanning(nfft))))**2 for i in range(k)])
Sdb = 10*np.log10(S + 1e-30); ff = np.fft.fftshift(np.fft.fftfreq(nfft, 1/fs2))/1e3
T = len(bb)/fs2*1e3
fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.7), layout="constrained", gridspec_kw=dict(width_ratios=[1, 1.7]))
med = np.median(Sdb)
show_waterfall(a1, Sdb, ff, 0, T, med-2, med+20)
a1.grid(False); a1.set_xlim(-12.5, 12.5); a1.set_xticks([-10, 0, 10])
a1.set_xlabel("frequency (kHz)"); a1.set_ylabel("time in burst (ms)")
a1.set_title("Burst at 25 kS/s", fontsize=8)
t0 = 209.0
i0 = int(t0*1e-3*fs2); n20 = int(0.020*fs2)
tt = (np.arange(i0, i0+n20)+0.5)/fs2*1e3
a2.plot(tt, inst[i0:i0+n20]/1e3, color=TEAL, lw=0.6)
for v in (-2.4, 2.4):
    a2.axhline(v, color=MAG, lw=0.8, ls="--")
a2.text(t0+20.2, 2.4, "+2.4", color=MAG, ha="left", va="center", fontsize=7.5)
a2.text(t0+20.2, -2.4, "−2.4", color=MAG, ha="left", va="center", fontsize=7.5)
a2.set_xlim(t0, t0+20); a2.set_ylim(-5, 5); a2.set_yticks([-4, -2, 0, 2, 4]); a2.set_xticks([210, 215, 220, 225])
a2.set_ylabel("instantaneous frequency (kHz)"); a2.set_xlabel("time in burst (ms)")
a2.set_title("20 ms of discriminator output", fontsize=8)
save(fig, "lab08_burst")
