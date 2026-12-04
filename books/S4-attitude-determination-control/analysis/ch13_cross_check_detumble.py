"""WE13.2 - independent cross-check of the simulator's DETUMBLE (B-dot) against a
separately written rigid-body model (no code shared with sim/).

Case: stowed configured inertia (aocs.yaml), 14 deg/s split equally over the
body axes, k = 5e5 A m2/(T/s), m_max = 1.6 A m2, exit when |w| < 0.5 deg/s held
30 s, circular 97.39 deg orbit at 513 km, tilted dipole (B0 = 3.12e-5 T,
pole tilt 9.41 deg, as smo_common.attitude). Independent model: RK4, h = 0.5 s,
ideal noise-free differenced B-dot (the H6 model of 00_baseline_check.py, here
logging its time history). Simulator: AOCSBasicModel in DETUMBLE, 1 s ticks,
magnetometer noise 50 nT and the model's IIR filter, seed fixed.
Writes out/ch13_detumble_xcheck.csv.
"""
import csv, math, sys
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import make_model, make_orbit, np, DEG, ROOT

CFG = ROOT / "sim/configs/eosat1/subsystems/aocs.yaml"
aocs = yaml.safe_load(CFG.read_text())
I = np.array(aocs["mass_properties"]["inertia_kgm2"], float)
k = float(aocs["magnetorquers"]["bdot_gain_am2_per_tps"])
m_max = float(aocs["magnetorquers"]["max_dipole_am2"])
MU, RE, B0 = 3.986004418e14, 6378.137e3, 3.12e-5
ALT = 513e3
r = RE + ALT
n = math.sqrt(MU / r**3)
P_TLE = 1440 / 15.24 * 60          # s, orbit.yaml TLE period (NUMBERS H1)
w0 = 14.0 * DEG
w_exit = 0.5 * DEG
T_END = 3.0 * P_TLE


def independent(d=None):
    d = np.ones(3)/math.sqrt(3) if d is None else d
    inc = 97.39 * DEG
    mh_e = np.array([math.sin(9.41*DEG)*math.cos(-72.7*DEG),
                     math.sin(9.41*DEG)*math.sin(-72.7*DEG), math.cos(9.41*DEG)])
    we = 7.2921159e-5

    def B_eci(t):
        ph = n * t
        rv = np.array([math.cos(ph), math.sin(ph)*math.cos(inc), math.sin(ph)*math.sin(inc)])
        g = we * t
        Rz = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])
        mh = Rz @ mh_e
        return B0 * (RE / r)**3 * (3 * (mh @ rv) * rv - mh)

    def dcm(q):
        x, y, z, w = q
        return np.array([[1-2*(y*y+z*z), 2*(x*y+z*w), 2*(x*z-y*w)],
                         [2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w)],
                         [2*(x*z+y*w), 2*(y*z-x*w), 1-2*(x*x+y*y)]])

    def qdot(q, w):
        x, y, z, s = q
        wx, wy, wz = w
        return 0.5*np.array([s*wx+y*wz-z*wy, s*wy-x*wz+z*wx, s*wz+x*wy-y*wx, -x*wx-y*wy-z*wz])
    Iinv = np.linalg.inv(I)
    h = 0.5
    q = np.array([0, 0, 0, 1.0]); w = w0*d
    Bp = dcm(q) @ B_eci(0.0)
    t, hold, t_exit, hist = 0.0, 0.0, None, []
    while t < T_END:
        Bb = dcm(q) @ B_eci(t)
        Bdot = (Bb - Bp)/h if t > 0 else -np.cross(w, Bb)
        Bp = Bb
        mc = -k*Bdot
        mc *= min(1.0, m_max/max(np.abs(mc).max(), 1e-30))
        tau = np.cross(mc, Bb)

        def f(qq, ww):
            return qdot(qq, ww), Iinv @ (tau - np.cross(ww, I @ ww))
        k1q, k1w = f(q, w); k2q, k2w = f(q+h/2*k1q, w+h/2*k1w)
        k3q, k3w = f(q+h/2*k2q, w+h/2*k2w); k4q, k4w = f(q+h*k3q, w+h*k3w)
        q = q + h/6*(k1q+2*k2q+2*k3q+k4q); q /= np.linalg.norm(q)
        w = w + h/6*(k1w+2*k2w+2*k3w+k4w)
        t += h
        if abs(t - round(t)) < 1e-9 and int(round(t)) % 10 == 0:
            hist.append((t, np.linalg.norm(w)/DEG))
        hold = hold + h if np.linalg.norm(w) < w_exit else 0.0
        if hold >= 30.0 and t_exit is None:
            t_exit = t
    return t_exit, hist


def simulator(seed=20261201, d=None):
    d = np.ones(3)/math.sqrt(3) if d is None else d
    m = make_model(seed=seed)
    o = make_orbit(alt_km=513.0)
    s = m._state
    s.omega_true = [float(x) for x in w0*d]
    m.handle_command({"command": "set_mode", "mode": 2})
    p, hist, t_exit = {}, [], None
    for i in range(int(T_END)):
        m.tick(1.0, o, p)
        t = i + 1
        if t % 10 == 0:
            hist.append((t, float(np.linalg.norm(s.omega_true))/DEG))
        if s.mode == 3 and t_exit is None:
            t_exit = t
            simulator.exit_rates = (float(np.linalg.norm(s.omega_true))/DEG,
                                    math.sqrt(s.rate_roll**2 + s.rate_pitch**2 + s.rate_yaw**2))
            break
    return t_exit, hist



def spread(nruns=8):
    """Sensitivity: same two models over nruns random initial rate directions
    (|w0| = 14 deg/s), to set the acceptance band of the cross-check."""
    rs = np.random.default_rng(13)
    res = []
    for j in range(nruns):
        d = rs.normal(size=3); d /= np.linalg.norm(d)
        res.append(d)
    return res


if __name__ == "__main__":
    ti, hi = independent()
    ts, hs = simulator()
    out = Path(__file__).parent / "out" / "ch13_detumble_xcheck.csv"
    with out.open("w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["model", "t_s", "rate_dps"])
        for t, v in hi: wr.writerow(["independent", t, f"{v:.5f}"])
        for t, v in hs: wr.writerow(["simulator", t, f"{v:.5f}"])
    print(f"orbit period (TLE) {P_TLE:.1f} s")
    print(f"independent RK4 exit: {ti:.0f} s = {ti/P_TLE:.2f} orbit")
    print(f"simulator DETUMBLE->COARSE_SUN: {ts} s = {ts/P_TLE:.2f} orbit" if ts else "simulator: no exit")
    print(f"at the simulator's exit: true |w| {simulator.exit_rates[0]:.3f} deg/s, published (guard) |w| {simulator.exit_rates[1]:.3f} deg/s")
    if ts:
        print(f"difference sim vs independent: {100*(ts-ti)/ti:+.1f} %")
    if "--spread" in sys.argv:
        di, ds = [], []
        for j, d in enumerate(spread()):
            a, _ = independent(d); b, _ = simulator(seed=500+j, d=d)
            di.append(a); ds.append(b)
            tr, pb = simulator.exit_rates
            print(f"  dir {j}: independent {a:.0f} s, simulator {b} s, diff {100*(b-a)/a:+.1f} %; at sim exit true {tr:.3f}, guard {pb:.3f} deg/s")
        di, ds = np.array(di, float), np.array(ds, float)
        print(f"spread independent {di.min():.0f}-{di.max():.0f} s (mean {di.mean():.0f}), simulator {ds.min():.0f}-{ds.max():.0f} s (mean {ds.mean():.0f})")
        print(f"mean ratio sim/independent {np.mean(ds/di):.3f}, range {np.min(ds/di):.3f}-{np.max(ds/di):.3f}")

