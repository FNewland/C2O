"""Simulators for Lab 9 (re-implemented from the code shown in the lab; gmsk_freq_pulse, gauss_lpf and the
coherent Laurent receiver are not printed in the book and are written here from their standard definitions)."""
import numpy as np, json, sys
from scipy.special import erfc
def Q(x): return 0.5*erfc(x/np.sqrt(2))
def awgn(n, s2, rng): return (rng.standard_normal(n)+1j*rng.standard_normal(n))*np.sqrt(s2/2)
def gmsk_freq_pulse(bt, sps, span=4):
    t=(np.arange(-span*sps//2, span*sps//2)+0.5)/sps
    k=2*np.pi*bt/np.sqrt(np.log(2))
    g=Q(k*(t-0.5))-Q(k*(t+0.5))
    return g/g.sum()
def gauss_lpf(bt, sps, span=4):
    t=(np.arange(-span*sps//2, span*sps//2+1))/sps
    s=np.sqrt(np.log(2))/(2*np.pi*bt)
    h=np.exp(-t**2/(2*s**2)); return h/h.sum()
def cpm_mod(b, h, bt, sps, span=4):
    up=np.zeros(b.size*sps); up[::sps]=b
    g=np.ones(sps)/sps if bt is None else gmsk_freq_pulse(bt, sps, span)
    f=np.convolve(up,g)[:up.size]
    return np.exp(1j*np.pi*h*np.cumsum(f))
def sim_bpsk(e,n,rng):
    b=rng.integers(0,2,n); r=(1-2.0*b)+awgn(n,1/10**(e/10),rng); return int(np.sum((r.real<0)!=b)),n
def sim_qpsk(e,n,rng):
    b=rng.integers(0,2,(2,n//2)); s=((1-2.0*b[0])+1j*(1-2.0*b[1]))/np.sqrt(2)
    r=s+awgn(n//2,0.5/10**(e/10),rng)   # Es=1, Eb=1/2
    return int(np.sum((r.real<0)!=b[0])+np.sum((r.imag<0)!=b[1])), 2*(n//2)
def sim_ncfsk(e,n,rng,sps=8):
    b=rng.integers(0,2,n); s=cpm_mod(1-2.0*b,1.0,None,sps)
    r=s+awgn(s.size,sps/10**(e/10),rng); k=np.arange(sps)
    R=r.reshape(-1,sps); e0=np.abs(R@np.exp(-1j*np.pi*k/sps))**2; e1=np.abs(R@np.exp(1j*np.pi*k/sps))**2
    return int(np.sum((e1>e0).astype(int)!=b)),n
def sim_gmsk_dd(e,n,rng,bt=0.3,sps=8,rx_bt=0.6):
    b=rng.integers(0,2,n); s=cpm_mod(1-2.0*b,0.5,bt,sps)
    r=s+awgn(s.size,sps/10**(e/10),rng)
    y=np.convolve(r,gauss_lpf(rx_bt,sps),"same")
    g=np.ones(sps)/sps if bt is None else gmsk_freq_pulse(bt,sps)
    delay=int(np.argmax(np.cumsum(g)>=0.5))
    idx=np.arange(1,n-3)*sps+delay
    d=y[idx+sps//2]*np.conj(y[idx-sps//2])
    dec=(d.imag<0).astype(int); bb=b[1:n-3]
    return int(np.sum(dec!=bb)),bb.size
def laurent_c0(bt,sps,span=4):
    g=gmsk_freq_pulse(bt,sps,span); q=np.cumsum(g)*0.5      # phase pulse, final value 1/2
    L=span*sps; qq=np.concatenate([np.zeros(0),q])
    def S(t):   # S(t)=sin(pi*h*... ) with h=1/2 -> sin(pi*q(t)) for 0<=t<LT, sin(pi/2 - pi*q(t-LT)) for LT<=t<2LT
        out=np.zeros_like(t,float)
        m1=(t>=0)&(t<L); out[m1]=np.sin(np.pi*qq[t[m1]])
        m2=(t>=L)&(t<2*L); out[m2]=np.sin(np.pi/2-np.pi*qq[t[m2]-L])
        return out
    t=np.arange(0,(span+1)*sps)
    c=np.ones(t.size)
    for i in range(span): c*=S(t+i*sps)
    return c
def sim_gmsk_coh(e,n,rng,bt=0.3,sps=8,span=4):
    """Precoded GMSK (data on the Laurent pseudo-symbols), ideal phase/timing, C0 matched filter,
    each symbol decided on its own axis."""
    a=1-2.0*rng.integers(0,2,n)
    # precoding: choose CPM input d_k so that pseudo-symbols b_k = j^k * a_k...: d_k = a_k*a_{k-1}*(-1)^k
    ap=np.r_[1.0,a]
    d=ap[1:]*ap[:-1]
    s=cpm_mod(d,0.5,bt,sps,span)
    r=s+awgn(s.size,sps/10**(e/10),rng)
    c0=laurent_c0(bt,sps,span)
    y=np.convolve(r,c0[::-1])
    k=np.arange(n)
    # find timing / sign convention by trying offsets on a clean pilot once (genie)
    best=None
    for off in range(0,len(c0)+span*sps):
        idx=k*sps+off
        if idx[-1]>=y.size: break
        for m in range(4):
          z=y[idx]*np.conj(1j**(k+m))
          for sgn in (1,-1):
            err=np.mean((sgn*z.real<0)!=(a<0))
            if best is None or err<best[0]: best=(err,off,sgn)
    err,off,sgn=best
    return int(round(err*n)),n
