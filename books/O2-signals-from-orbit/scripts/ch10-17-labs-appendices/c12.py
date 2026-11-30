import numpy as np
from rrc import rrc
def bpsk(Ns,sps,beta=0.35,rng=None,mf=True,span=8):
    """BPSK symbols -> RRC TX (and RRC MF if mf). Returns (y, a, delay-compensated so y[k*sps] is symbol k)."""
    rng=rng or np.random.default_rng(0)
    a=rng.choice([-1.,1.],Ns); h=rrc(beta,sps,span)
    u=np.zeros(Ns*sps); u[::sps]=a
    g=np.convolve(h,h) if mf else h
    d=(len(g)-1)//2
    y=np.convolve(u,g)[d:d+Ns*sps]
    return y/ (np.sqrt(sps) if False else 1), a
def cubic(x,n,mu):
    xm1,x0,x1,x2=x[n-1],x[n],x[n+1],x[n+2]
    c1=x1-xm1/3-x0/2-x2/6; c2=(xm1+x1)/2-x0; c3=(x2-xm1)/6+(x0-x1)/2
    return ((c3*mu+c2)*mu+c1)*mu+x0
def gains(BnT,zeta=0.707,Kp=1.0):
    th=BnT/(zeta+1/(4*zeta)); d=1+2*zeta*th+th**2
    return 4*zeta*th/d/Kp, 4*th**2/d/Kp
def costas(r,BnT,phi0=0.0,dd_qpsk=False):
    """Second-order decision-directed loop at 1 sample/symbol. BPSK: e=sign(I)Q. Returns phase estimates (rad)."""
    k1,k2=gains(BnT)
    phi=phi0; integ=0.0; est=np.empty(len(r))
    for n,x in enumerate(r):
        y=x*np.exp(-1j*phi); est[n]=phi
        if dd_qpsk:
            d=(np.sign(y.real)+1j*np.sign(y.imag))/np.sqrt(2); e=np.angle(y*np.conj(d))
        else:
            e=np.sign(y.real)*y.imag
        integ+=k2*e; phi+=k1*e+integ
    return est
