import numpy as np
from scipy.special import erfc, i0e
Q = lambda x: 0.5*erfc(x/np.sqrt(2))
def rrc(beta, sps, span):
    t = np.arange(-span*sps, span*sps+1)/sps; h = np.zeros_like(t)
    for i, x in enumerate(t):
        if abs(x) < 1e-12: h[i] = 1 - beta + 4*beta/np.pi
        elif beta > 0 and abs(abs(x) - 1/(4*beta)) < 1e-9:
            h[i] = beta/np.sqrt(2)*((1+2/np.pi)*np.sin(np.pi/(4*beta)) + (1-2/np.pi)*np.cos(np.pi/(4*beta)))
        else: h[i] = (np.sin(np.pi*x*(1-beta)) + 4*beta*x*np.cos(np.pi*x*(1+beta)))/(np.pi*x*(1-(4*beta*x)**2))
    return h/np.sqrt(np.sum(h**2))
def gauss_pulse(BT, sps, span=4):
    t = np.arange(-span*sps/2, span*sps/2+1)/sps
    a = np.sqrt(np.log(2)/2)/BT
    g = (erfc(-np.pi/a*(t+0.5)*np.sqrt(2)/np.sqrt(2)*1) - erfc(-np.pi/a*(t-0.5)))  # placeholder, replaced below
    # frequency pulse = rect(T) * gaussian(BT); normalised so its integral is 1/2 (h=0.5 MSK phase step pi/2 per symbol)
    sig = np.sqrt(np.log(2))/(2*np.pi*BT)
    from scipy.stats import norm
    g = norm.cdf((t+0.5)/sig) - norm.cdf((t-0.5)/sig)
    return g/np.sum(g)
def cpm(bits, h, sps, BT=None):
    d = 2*np.asarray(bits) - 1
    up = np.zeros(len(d)*sps); up[::sps] = d
    if BT is None: g = np.ones(sps)/sps
    else: g = gauss_pulse(BT, sps)
    f = np.convolve(up, g)[:len(up)+len(g)-1]
    ph = np.pi*h*np.cumsum(f)   # each symbol adds +-pi*h (pulse g integrates to 1)
    return np.exp(1j*ph)
def ncfsk_pb(M, ebn0_db):
    """Non-coherent orthogonal M-FSK bit error rate, by numerical integration."""
    k = np.log2(M); es = k*10**(ebn0_db/10); r = np.linspace(0, np.sqrt(2*es)+12, 6000); dr = r[1]-r[0]
    a = np.sqrt(2*es)
    pdf1 = r*np.exp(-(r-a)**2/2)*i0e(r*a)       # Rice
    pc = (1 - np.exp(-r**2/2))**(M-1)
    ps = 1 - np.sum(pdf1*pc)*dr
    return ps*M/2/(M-1)
def mpsk_pb(M, ebn0_db):
    k = np.log2(M); es = k*10**(ebn0_db/10)
    if M == 2: return Q(np.sqrt(2*es))
    th = np.linspace(-np.pi, np.pi, 4001)
    # symbol error by numerical integration of the phase pdf
    g = np.sqrt(es); pts = []
    from scipy.special import erf
    p = np.exp(-es)/(2*np.pi)*(1 + np.sqrt(np.pi)*g*np.cos(th)*np.exp(es*np.cos(th)**2)*(1+erf(g*np.cos(th))))
    inside = np.abs(th) <= np.pi/M
    ps = 1 - np.trapezoid(p[inside], th[inside])
    return ps/k
def mqam_pb(M, ebn0_db):
    k = np.log2(M); es = k*10**(ebn0_db/10); m = np.sqrt(M)
    p = 2*(1-1/m)*Q(np.sqrt(3*es/(M-1))); ps = 1-(1-p)**2; return ps/k
def req(f, target=1e-5, lo=-2, hi=30):
    for _ in range(60):
        mid = 0.5*(lo+hi)
        if f(mid) > target: lo = mid
        else: hi = mid
    return 0.5*(lo+hi)
