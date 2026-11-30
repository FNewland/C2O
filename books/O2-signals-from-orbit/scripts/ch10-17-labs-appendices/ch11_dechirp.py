# Fig 11.13: 2 s tone sweeping at -130.8 Hz/s (centre 70 Hz), raw vs dechirped spectrum. fs = 1 kHz, light noise.
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
fs=1000.; T=2.0; k=-130.8; fc=70.; n=np.arange(int(fs*T)); t=n/fs
rng=np.random.default_rng(5)
x=np.exp(1j*(2*np.pi*fc*(t-T/2)+np.pi*k*(t-T/2)**2))+0.5*(rng.normal(size=len(t))+1j*rng.normal(size=len(t)))/np.sqrt(2)
y=x*np.exp(-1j*np.pi*k*(t-T/2)**2)
Nf=1<<14; f=np.fft.fftshift(np.fft.fftfreq(Nf,1/fs))
X=np.fft.fftshift(abs(np.fft.fft(x,Nf))**2); Y=np.fft.fftshift(abs(np.fft.fft(y,Nf))**2)
ref=Y.max(); print(f"dechirped peak above raw peak: {10*np.log10(Y.max()/X.max()):.1f} dB; sweep |k|T = {abs(k)*T:.0f} Hz; line at {f[np.argmax(Y)]:.1f} Hz")
fig,ax=plt.subplots(figsize=(W,2.3))
ax.plot(f,10*np.log10(X/ref),color=GREY,lw=0.5,label=f"raw: smeared over |k|·T = {abs(k)*T:.0f} Hz")
ax.plot(f,10*np.log10(Y/ref),color=TEAL,lw=0.5,label="dechirped, k = −130.8 Hz/s: one line")
ax.set_xlim(-250,400); ax.set_ylim(-45,17)
ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("dB re dechirped peak")
ax.legend(loc="upper right",borderaxespad=0.1)
fig.tight_layout(); save(fig,"ch11_dechirp")
