# Fig 10.9: coherent FFT gain of a tone with constant Doppler rate k. Noise-free; gain = peak-bin power / noise power per bin
# for unit per-sample SNR at fs = 4 kS/s (so a steady carrier gains 10 log10(fs T): 36 dB at 1 s).
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
fs=4000.
Ts=np.logspace(-2,np.log10(20),90)
def gain(k,T):
    n=int(round(fs*T)); t=(np.arange(n)-n/2)/fs
    x=np.exp(1j*np.pi*k*t**2)
    return 10*np.log10(np.max(abs(np.fft.fft(x))**2)/n)
fig,ax=plt.subplots(figsize=(W,2.45))
ax.semilogx(Ts,10*np.log10(fs*Ts),color=INK,label="no Doppler rate")
for k,c,ls in [(5,ORANGE,"--"),(30,TEAL,"-."),(131,MAG,(0,(1.2,1.2)))]:   # >3 series: line style as well as colour
    ax.semilogx(Ts,[gain(k,T) for T in Ts],color=c,ls=ls,label=f"{k} Hz/s")
    T0=1/np.sqrt(k); ax.plot(T0,gain(k,T0),"o",color=c)
    print(k,"T0",round(T0,3),"gain at 1 s",round(gain(k,1.0),1))
ax.set_xlabel("coherent integration time T (s, log scale)"); ax.set_ylabel("coherent gain of one FFT bin (dB)")
ax.legend(loc="upper left",title="Doppler rate",title_fontsize=7.5,borderaxespad=0.2)
fig.tight_layout(); save(fig,"ch10_doppler_smear")
