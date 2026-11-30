# Fig 11.5: spectra of x, x^2, x^4 for BPSK/QPSK/OQPSK, 9600 Bd, RRC 0.35 (transmit filter only), 8 sps, offset 1 kHz, light noise
# (noise sd 0.1 per complex sample on unit signal power, 4096 symbols, seed 38). Line height = peak / median of the whole spectrum.
import numpy as np
from pl_common import sig, fs, lines
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
Ns=4096; nsd=0.1; seed=38
print("line heights above median (dB): BPSK x2, QPSK x4, OQPSK x4:",np.round(lines(Ns,nsd,seed),1))
fig,axs=plt.subplots(3,3,figsize=(W,3.05),sharex=True,sharey=True)
cols=[TEAL,ORANGE,MAG]
for i,kind in enumerate(("BPSK","QPSK","OQPSK")):
    rng=np.random.default_rng(seed); x=sig(kind,Ns,rng); n=np.arange(len(x))
    x=x*np.exp(2j*np.pi*1000*n/fs)+nsd*(rng.normal(size=len(x))+1j*rng.normal(size=len(x)))/np.sqrt(2)
    f=np.fft.fftshift(np.fft.fftfreq(len(x),1/fs))/1e3
    for j,M in enumerate((1,2,4)):
        P=np.fft.fftshift(abs(np.fft.fft(x**M))**2); P=10*np.log10(P/np.median(P))
        a=axs[i,j]; a.plot(f,P,color=cols[j],lw=0.3); a.axvline(M,color=INK,ls=":",lw=0.6)
        a.set_xlim(-14,14); a.set_ylim(-15,70); a.set_yticks([0,30,60]); a.grid(lw=0.4)
        if i==0: a.set_title(["x(t)","x²(t)","x⁴(t)"][j],fontsize=8)
        if j==0: a.set_ylabel(kind+"\n(dB re median)",fontsize=7.5)
        if i==2: a.set_xlabel("freq. (kHz)",fontsize=7.5)
fig.tight_layout(pad=0.3,h_pad=0.3,w_pad=0.4); save(fig,"ch11_power_law")
