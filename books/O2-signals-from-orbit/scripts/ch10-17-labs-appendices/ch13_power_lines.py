# Fig 13.6: spectra of |x|^2, x^2, x^4 for BPSK, QPSK, GMSK; residual carrier offset 0.1 Rs, Es/N0 = 10 dB, 2048 symbols.
import numpy as np
from c13 import gen, awgn, SPS
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(36)
fig,axs=plt.subplots(3,3,figsize=(W,3.0),sharex=True,sharey=True)
for i,(c,cc) in enumerate((("BPSK",TEAL),("QPSK",ORANGE),("GMSK",MAG))):
    x=gen(c,2048,rng); n=np.arange(len(x)); x=x*np.exp(2j*np.pi*0.1*n/SPS); x=awgn(x,10,rng)
    X=np.fft.fft(x); f=np.fft.fftfreq(len(x),1/SPS); X[abs(f)>0.75]=0; x=np.fft.ifft(X)   # channel filter
    for j,(lab,y) in enumerate((("|x|²",abs(x)**2),("x²",x**2),("x⁴",x**4))):
        y=y-y.mean(); P=np.fft.fftshift(abs(np.fft.fft(y))**2); ff=np.fft.fftshift(f); P=10*np.log10(np.maximum(P,1e-30)/np.median(P[abs(ff)<1.4]))
        a=axs[i,j]; a.plot(ff,P,color=cc,lw=0.3); a.set_xlim(-1.7,1.7); a.set_ylim(-5,45); a.set_yticks([0,20,40])
        if i==0: a.set_title(lab,fontsize=8)
        if j==0: a.set_ylabel(c+"\n(dB re median)",fontsize=7.5)
        if i==2: a.set_xlabel("f / symbol rate",fontsize=7.5)
fig.tight_layout(pad=0.3,h_pad=0.3,w_pad=0.4); save(fig,"ch13_power_lines")
