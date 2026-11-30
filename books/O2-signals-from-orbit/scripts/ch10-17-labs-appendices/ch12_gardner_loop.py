# Fig 12.7 (worked example 12.2): Gardner loop, cubic interpolator, 4 sps, Es/N0 10 dB, start 0.37 symbol off, clock +400 ppm, BnT 0.01.
import numpy as np
from rrc import rrc
from c12 import cubic, gains
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(22)
sps=4; Ns=3000; ppm=400e-6; beta=0.35
a=rng.choice([-1.,1.],Ns)
# transmit at a fast clock: symbol k at time (k + 0.37)*sps/(1+ppm) samples; build with fine oversampling then decimate
up=64; Tsym=sps*up/(1+ppm)
L=int((Ns+10)*Tsym)+1; u=np.zeros(L)
pos=((np.arange(Ns)+0.37)*Tsym).astype(int); u[pos]=a
h=rrc(beta,sps*up,8); x=np.convolve(u,h)[(len(h)-1)//2:][:L][::up]
es=np.mean(x**2)*sps
x=x+rng.normal(size=len(x))*np.sqrt(es/sps*sps*10**(-1.0)/2)   # Es/N0 = 10 dB
hm=rrc(beta,sps,8); y=np.convolve(x,hm)[(len(hm)-1)//2:][:len(x)]
power=np.mean(y[::sps]**2)
k1,k2=gains(0.01,Kp=1.0)
# detector gain Kp from slope of normalised Gardner S-curve (~2*pi*0.5); estimate numerically
Kp=2.4; k1/=Kp; k2/=Kp
pos=float(sps); prev=0; integ=0; out=[]; spac=[]
while pos<len(y)-sps-3:
    cur=cubic(y,int(pos),pos%1); mid=cubic(y,int(pos-sps/2),(pos-sps/2)%1)
    e=(prev-cur)*mid/power
    integ+=k2*e; step=sps+k1*e+integ; spac.append(step); pos+=step; prev=cur; out.append(cur)
out=np.array(out)[:Ns-12]/np.sqrt(power); spac=np.array(spac)
d=np.sign(out)
# align decisions with sent symbols (search a small lag and sign)
best=None
for lag in range(-3,4):
    for s in (1,-1):
        aa=a[max(lag,0):][:len(d)-max(-lag,0)]; dd=s*d[max(-lag,0):][:len(aa)]
        err=np.mean(aa[300:2300]!=dd[300:2300]); best=min(best or (9,0,0),(err,lag,s))
print("errors in symbols 300-2300:",round(best[0]*2000),"mean spacing after 1000:",round(spac[1000:].mean(),4),"true",round(sps/(1+ppm),4),
      "-> integrator ppm",round((sps/spac[1000:].mean()-1)*1e6))
fig,(l,r)=plt.subplots(1,2,figsize=(W,2.35),gridspec_kw=dict(width_ratios=[1.6,1]))
l.plot(out,".",color=TEAL,ms=1.2); l.axvline(300,color=GREY,ls=":",lw=0.9)
l.set_xlabel("symbol index"); l.set_ylabel("interpolated strobe"); l.set_ylim(-2.2,2.2)
l.set_title("Locks within ~300 symbols",fontsize=8)
r.hist(out[300:],bins=60,color=TEAL); r.set_xlabel("strobe value\nafter symbol 300"); r.set_title("Two clean clusters",fontsize=8)
fig.tight_layout(w_pad=0.6); save(fig,"ch12_gardner_loop")
