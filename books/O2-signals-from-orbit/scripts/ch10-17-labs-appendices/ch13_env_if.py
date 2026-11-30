# Fig 13.4: envelope and instantaneous-frequency histograms after a +-0.75 Rs channel filter, Es/N0 = 15 dB.
import numpy as np
from c13 import gen, awgn, SPS
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(32)
cls=["BPSK","QPSK","OQPSK","GMSK","2FSK"]; col=[TEAL,TEAL,TEAL,MAG,INK]
fig,axs=plt.subplots(2,5,figsize=(W,2.6),sharey="row")
for j,(c,cc) in enumerate(zip(cls,col)):
    x=awgn(gen(c,8192,rng),15,rng)
    X=np.fft.fft(x); f=np.fft.fftfreq(len(x),1/SPS); X[abs(f)>0.75]=0; x=np.fft.ifft(X)
    e=abs(x)/np.sqrt(np.mean(abs(x)**2)); fi=np.angle(x[1:]*np.conj(x[:-1]))*SPS/(2*np.pi)
    print(c,"IF std (cycles/symbol):",round(np.std(fi),3))
    axs[0,j].hist(e,bins=np.linspace(0,2.2,45),density=True,color=cc); axs[0,j].set_title(c,fontsize=7.5)
    axs[1,j].hist(fi,bins=np.linspace(-1.2,1.2,61),density=True,color=cc,log=True)
    axs[0,j].set_xticks([0,1,2]); axs[1,j].set_xticks([-1,0,1]); axs[1,j].set_ylim(5e-3,20)
    axs[0,j].set_xlabel("|x| / rms",fontsize=7,labelpad=1); axs[1,j].set_xlabel("cyc./sym.",fontsize=7,labelpad=1)
    for a in axs[:,j]: a.tick_params(labelsize=7)
axs[0,0].set_ylabel("envelope\ndensity",fontsize=7.5); axs[1,0].set_ylabel("inst. freq.\ndensity (log)",fontsize=7.5)
fig.tight_layout(pad=0.3,h_pad=0.6,w_pad=0.2); save(fig,"ch13_env_if")
