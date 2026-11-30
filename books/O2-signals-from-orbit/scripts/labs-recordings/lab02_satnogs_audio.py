"""Lab 2 step 2: SatNOGS audio. Top: AO-73 (obs 15117141) audio spectrum averaged over 120-180 s (satellite high)
against 2-12 s (just after rise). Bottom: 20 s spectrogram of CANVAS (obs 15108081) FM-discriminator audio.
Audio fetched from network.satnogs.org (third-party data, SatNOGS Network) and converted with
  ffmpeg -i X.ogg -f f32le -ac 1 -ar 48000 X.f32
Same FFT recipe as Lab 1. Time runs down in the spectrogram (series waterfall convention)."""
import os
from sr3_common import *
apply_style()
DL = os.environ.get("SR3_SATNOGS", "data/satnogs")
fs = 48000
a = np.fromfile(os.path.join(DL, "ao73.f32"), np.float32)
c = np.fromfile(os.path.join(DL, "canvas.f32"), np.float32)
print("durations %.1f s, %.1f s" % (len(a)/fs, len(c)/fs))

def psd(z, n=4096):
    k = len(z)//n; w = z[:k*n].reshape(k, n)*np.hanning(n)
    return (np.abs(np.fft.rfft(w, axis=1))**2).mean(0)
f = np.fft.rfftfreq(4096, 1/fs)
Ph, Pl = psd(a[120*fs:180*fs]), psd(a[2*fs:12*fs])
m = (f > 10e3) & (f < 14e3)
ex = np.clip(Ph/np.median(Ph[(f > 5e3) & (f < 10e3)]) - 1, 0, None)
print("AO-73 hump centre %.1f kHz" % ((f[m]*ex[m]).sum()/ex[m].sum()/1e3))

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(W, 3.45), sharex=True, layout="constrained",
                               gridspec_kw=dict(height_ratios=[1, 1.15]))
ax1.plot(f/1e3, 10*np.log10(Ph/np.median(Ph)), color=TEAL, lw=0.9, label="120–180 s (satellite high)")
ax1.plot(f/1e3, 10*np.log10(Pl/np.median(Pl)), color=GREY, lw=0.8, ls="--", label="2–12 s (just after rise)")
ax1.set_ylim(-15, 13); ax1.set_ylabel("dB re median")
ax1.set_title("AO-73 audio (SatNOGS 15117141): BPSK hump near 12 kHz", fontsize=8)
ax1.legend(loc="lower center", ncol=1, handlelength=1.6, borderaxespad=0.2)

nfft = 1024
seg = c[150*fs:170*fs]
rows = len(seg)//nfft
S = (np.abs(np.fft.rfft(seg[:rows*nfft].reshape(rows, nfft)*np.hanning(nfft), axis=1))**2)
S = S[:rows//4*4].reshape(-1, 4, S.shape[1]).mean(1)
Sdb = 10*np.log10(S + 1e-20)
fa = np.fft.rfftfreq(nfft, 1/fs)/1e3
show_waterfall(ax2, Sdb, fa, 150, 170, np.percentile(Sdb, 5), np.percentile(Sdb, 99.5))
ax2.grid(False); ax2.set_yticks([150, 155, 160, 165, 170])
ax2.set_xlim(0, 24); ax2.set_xlabel("audio frequency (kHz)"); ax2.set_ylabel("time in obs. (s)")
ax2.set_title("CANVAS audio (SatNOGS 15108081), 20 s: bursts quiet the noise", fontsize=8)
save(fig, "lab02_satnogs_audio")
