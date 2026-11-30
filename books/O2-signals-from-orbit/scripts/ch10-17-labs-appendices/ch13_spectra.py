# Fig 13.3: power spectra of six classes at Es/N0 = 25 dB (RRC 0.35 linear; GMSK BT 0.3 h 0.5; 2-FSK h 1). Welch average.
import numpy as np
from scipy import signal
from c13 import gen, awgn, SPS
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(31)
cls=["BPSK","QPSK","OQPSK","16QAM","GMSK","2FSK"]; col=[TEAL,TEAL,TEAL,TEAL,MAG,INK]
fig,axs=plt.subplots(2,3,figsize=(W,2.7),sharex=True,sharey=True)
for a,c,cc in zip(axs.flat,cls,col):
    x=awgn(gen(c,8192,rng),25,rng)
    f,P=signal.welch(x,fs=SPS,nperseg=512,return_onesided=False,detrend=False); o=np.argsort(f)
    a.plot(f[o],10*np.log10(P[o]/P.max()),color=cc,lw=0.9); a.set_title(c,fontsize=8)
    a.set_xlim(-2.5,2.5); a.set_ylim(-45,4); a.set_xticks([-2,-1,0,1,2])
for a in axs[1]: a.set_xlabel("f / symbol rate",fontsize=7.5)
for a in axs[:,0]: a.set_ylabel("PSD (dB)")
fig.tight_layout(pad=0.3,h_pad=0.4,w_pad=0.4); save(fig,"ch13_spectra")
