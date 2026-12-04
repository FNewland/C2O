"""WE13.3 - Monte Carlo of FINE_POINT pointing error on the EOSAT-1 simulator.

Each run: fresh model, its own RNG seed (sensor noise, gyro bias draw), a random
initial attitude offset (uniform axis, angle U[0,10] deg) and random initial
body rate (each axis U[-0.2,0.2] deg/s); star tracker 1 on, NOMINAL for 1200 s,
FINE_POINT commanded, 400 s settle, then 300 s sampled at 1 s.
Output: out/ch13_fine_mc.csv (one row per run) and a summary on stdout.
N = 299 runs: the smallest zero-failure sample that supports a 99 %/95 %
(content/confidence) statement on the per-run maximum (1 - 0.99^299 = 0.950).
"""
import csv, math, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ch13_sim_harness import make_model, make_orbit, att, np, DEG

N = int(sys.argv[1]) if len(sys.argv) > 1 else 299
OUT = Path(__file__).parent / "out" / "ch13_fine_mc.csv"
GATE = 0.05          # deg, payload capture gate (activity_types.yaml)


def one_run(k):
    rs = np.random.default_rng(1000 + k)
    m = make_model(seed=7000 + k)
    o = make_orbit()
    s = m._state
    ax = rs.normal(size=3); ax /= np.linalg.norm(ax)
    ang = rs.uniform(0, 10) * DEG
    dq = np.r_[ax * math.sin(ang / 2), math.cos(ang / 2)]
    s.q_true = [float(x) for x in att.quat_normalize(att.quat_mult(np.array(s.q_true), dq))]
    s.omega_true = [float(x) for x in rs.uniform(-0.2, 0.2, 3) * DEG]
    p = {}
    m.handle_command({"command": "st_power", "unit": 1, "on": True})
    m.handle_command({"command": "set_mode", "mode": 4})
    for _ in range(1200):
        m.tick(1.0, o, p)
    r = m.handle_command({"command": "set_mode", "mode": 5})
    if not r.get("success"):
        return dict(run=k, ok=0, mean=float('nan'), p99=float('nan'), mx=float('nan'))
    for _ in range(400):
        m.tick(1.0, o, p)
    e = []
    for _ in range(300):
        m.tick(1.0, o, p)
        e.append(s.att_error)
    e = np.array(e)
    return dict(run=k, ok=int(s.mode == 5), init_deg=ang / DEG, mean=e.mean(),
                p99=float(np.percentile(e, 99)), mx=e.max(),
                kn3=s.knowledge_err_3sig_deg)


def main():
    t0 = time.time()
    rows = [one_run(k) for k in range(N)]
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    ok = [r for r in rows if r["ok"]]
    mx = np.array([r["mx"] for r in ok]); mean = np.array([r["mean"] for r in ok])
    print(f"runs {N}, FINE held in {len(ok)}")
    print(f"per-run mean error: median {np.median(mean):.4f} deg, mean {mean.mean():.4f}")
    print(f"per-run max error: median {np.median(mx):.4f}, 95th pct {np.percentile(mx,95):.4f}, largest {mx.max():.4f} deg")
    print(f"runs with max above gate {GATE}: {(mx > GATE).sum()}")
    print(f"zero-failure confidence that P(max<=largest)>=0.99: {1-0.99**len(ok):.3f}")
    print(f"elapsed {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main()
