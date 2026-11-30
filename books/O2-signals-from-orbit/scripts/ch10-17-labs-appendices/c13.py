import numpy as np
from rrc import rrc
SPS=8
QAM16=np.array([a+1j*b for a in (-3,-1,1,3) for b in (-3,-1,1,3)])/np.sqrt(10)
def _lin(sym,sps,beta=0.35):
    h=rrc(beta,sps,8); u=np.zeros(len(sym)*sps,complex); u[::sps]=sym
    return np.convolve(u,h)[(len(h)-1)//2:][:len(u)]
def gen(cls,Ns,rng,sps=SPS):
    """Unit-power complex baseband at sps samples/symbol."""
    if cls=="BPSK": x=_lin(rng.choice([-1.,1.],Ns)+0j,sps)
    elif cls=="QPSK": x=_lin(np.exp(1j*(np.pi/4+np.pi/2*rng.integers(0,4,Ns))),sps)
    elif cls=="8PSK": x=_lin(np.exp(1j*np.pi/4*rng.integers(0,8,Ns)),sps)
    elif cls=="16QAM": x=_lin(QAM16[rng.integers(0,16,Ns)],sps)
    elif cls=="OQPSK":
        i=_lin(rng.choice([-1.,1.],Ns)+0j,sps).real; q=_lin(rng.choice([-1.,1.],Ns)+0j,sps).real
        x=i+1j*np.roll(q,sps//2)
    elif cls=="GMSK":
        bt=0.3; t=np.arange(-2*sps,2*sps+1)/sps
        g=np.exp(-2*np.pi**2*bt**2*t**2/np.log(2)); g/=g.sum()
        f=np.convolve(np.repeat(rng.choice([-1.,1.],Ns),sps),g,'same')     # sums to +-1 per symbol
        x=np.exp(1j*np.pi*0.5*np.cumsum(f)/sps*1.0*1)                         # h=0.5: pi*h per symbol
        x=np.exp(1j*np.cumsum(np.pi*0.5*f/sps))
    elif cls=="2FSK":
        f=np.repeat(rng.choice([-1.,1.],Ns),sps)
        x=np.exp(1j*np.cumsum(np.pi*1.0*f/sps))                               # h=1: +-pi per symbol
    else: raise ValueError(cls)
    return x/np.sqrt(np.mean(abs(x)**2))
def awgn(x,esn0db,rng,sps=SPS):
    s=np.sqrt(sps*10**(-esn0db/10)/2)
    return x+s*(rng.normal(size=len(x))+1j*rng.normal(size=len(x)))
def mf_symbols(cls,Ns,esn0db,rng,sps=SPS):
    """Matched-filtered symbol samples with genie timing (linear classes)."""
    x=awgn(gen(cls,Ns,rng,sps),esn0db,rng,sps)
    h=rrc(0.35,sps,8); y=np.convolve(x,h)[(len(h)-1)//2:][:len(x)]
    y=y[::sps]; return y
def mf_noise(n,esn0db,rng,sps=SPS):
    """Noise-only symbol-spaced samples through the same awgn + matched filter as mf_symbols."""
    z=awgn(np.zeros(n*sps,complex),esn0db,rng,sps)
    h=rrc(0.35,sps,8); return np.convolve(z,h)[(len(h)-1)//2:][:len(z)][::sps]
