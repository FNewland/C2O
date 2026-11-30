# Fig 11.2: 123.4 Hz tone, 64 samples at 1 kHz; FFT bins, zero-padded sinc, Jacobsen estimate. Noise-free.
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
fs=1000.; N=64; f0=123.4
n=np.arange(N); x=np.exp(2j*np.pi*f0*n/fs)
X=np.fft.fft(x); k=np.argmax(abs(X)); df=fs/N
d=np.real((X[k-1]-X[k+1])/(2*X[k]-X[k-1]-X[k+1])); fj=(k+d)*df
l=np.log(abs(X[k-1:k+2])); dp=0.5*(l[0]-l[2])/(l[0]-2*l[1]+l[2]); fp=(k+dp)*df
print(f"largest bin {k*df:.2f} Hz; Jacobsen {fj:.3f} Hz; log-parabola {fp:.2f} Hz")
Z=np.fft.fft(x,N*16); fz=np.arange(N*16)*fs/(N*16); m=(fz>60)&(fz<190)
fig,ax=plt.subplots(figsize=(W,2.75))
ax.plot(fz[m],abs(Z[m]),color=GREY,lw=0.9,label="zero-padded ×16 (underlying sinc)")
kb=np.arange(4,13); ax.vlines(kb*df,0,abs(X[kb]),color=TEAL,lw=1.2); ax.plot(kb*df,abs(X[kb]),"o",color=TEAL,label=f"N = 64 FFT bins ({df:.1f} Hz apart)")
ax.axvline(f0,color=MAG,ls="--",lw=1,label="true frequency 123.4 Hz")
ax.plot(fj,abs(Z[m]).max(),"D",color=ORANGE,ms=5,label=f"Jacobsen estimate {fj:.2f} Hz")
ax.set_xlabel("frequency (Hz)"); ax.set_ylabel("|X(f)|"); ax.set_ylim(0,70)
ax.legend(loc="upper center",bbox_to_anchor=(0.5,-0.28),ncol=2,fontsize=7,columnspacing=1.0)
ax.set_title(f"Largest bin {k*df:.1f} Hz (error +{k*df-f0:.1f} Hz); Jacobsen error {fj-f0:+.2f} Hz",fontsize=8)
fig.tight_layout(); save(fig,"ch11_fft_peak")
