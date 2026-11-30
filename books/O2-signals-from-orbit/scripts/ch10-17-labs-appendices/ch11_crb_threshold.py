# Fig 11.3: RMS error of three FFT-peak estimators vs CRB, N=256 tone, 1500 trials per point.
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
N=256; M=1500; rng=np.random.default_rng(11)
snrs=np.arange(-24,11,2); n=np.arange(N)
res={"c":[],"j":[],"z":[]}
for sdb in snrs:
    snr=10**(sdb/10)
    f=rng.uniform(-0.25,0.25,(M,1))*N               # true frequency in bins
    x=np.sqrt(snr)*np.exp(1j*(2*np.pi*f*n/N+rng.uniform(0,2*np.pi,(M,1))))+(rng.normal(size=(M,N))+1j*rng.normal(size=(M,N)))/np.sqrt(2)
    X=np.fft.fft(x,axis=1); k=np.argmax(abs(X),1); r=np.arange(M)
    Xm,X0,Xp=X[r,(k-1)%N],X[r,k],X[r,(k+1)%N]
    kk=np.where(k>N/2,k-N,k)
    d=np.real((Xm-Xp)/(2*X0-Xm-Xp))
    Z=np.fft.fft(x,8*N,axis=1); kz=np.argmax(abs(Z),1); a,b,c=abs(Z[r,(kz-1)%(8*N)]),abs(Z[r,kz]),abs(Z[r,(kz+1)%(8*N)])
    dz=0.5*(a-c)/(a-2*b+c); kzz=np.where(kz>4*N,kz-8*N,kz)
    for key,est in (("c",kk),("j",kk+d),("z",(kzz+dz)/8)):
        e=est-f[:,0]; e=(e+N/2)%N-N/2; res[key].append(np.sqrt(np.mean(e**2)))
crb=np.sqrt(6/((2*np.pi)**2*10**(snrs/10)*N*(N**2-1)))*N      # in bins (fs=1 => bin = 1/N)
for i,s in enumerate(snrs): print(s, *(round(res[k][i]/(crb[i] if k!="c" else 1),3) for k in "cjz"))
fig,ax=plt.subplots(figsize=(W,2.7))
ax.axvspan(-24,-11,color=MAG,alpha=0.09,lw=0)
ax.semilogy(snrs,res["c"],"o-",color=GREY,ms=3,label="FFT peak, no interpolation")
ax.semilogy(snrs,res["j"],"s-",color=ORANGE,ms=3,label="FFT peak + Jacobsen three-bin")
ax.semilogy(snrs,res["z"],"^-",color=TEAL,ms=3,label="zero-padded ×8 + parabola")
ax.semilogy(snrs,crb,"--",color=INK,lw=1.1,label="Cramér–Rao bound")
ax.axhline(1/np.sqrt(12),color=GREY,ls=":",lw=0.7); ax.text(10,0.33,"1/√12 bin: rounding to a bin",color=GREY,fontsize=7,ha="right",va="bottom")
ax.text(-23.5,0.0065,"threshold region:\noutliers dominate",color=MAG,fontsize=7,va="bottom")
ax.set_xlabel("per-sample SNR (dB), N = 256 samples"); ax.set_ylabel("RMS frequency error (FFT bins)")
ax.set_xlim(-25,11); ax.set_ylim(5e-3,300)
ax.legend(loc="upper right",borderaxespad=0.1)
fig.tight_layout(); save(fig,"ch11_crb_threshold")
