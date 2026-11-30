import sys, json, numpy as np
sys.path.insert(0, 'scripts/chapters-recordings/sim')
from vit import run_point, NXT, OUTB
mode = sys.argv[1]; soft = mode == 'soft'
grid = np.arange(0, 4.51, 0.5) if soft else np.arange(0, 6.01, 0.5)
res = {}
for k, eb in enumerate(grid):
    tot = [0, 0, 0]; bits = 0; chunk = 0
    while bits < 1e8 and tot[0] < 20000:
        b, by, nby = run_point(float(eb), 250, 4000, soft, 1000 * k + chunk + (0 if soft else 500000), NXT, OUTB)
        tot[0] += b; tot[1] += by; tot[2] += nby; bits += 1e6; chunk += 1
    res[float(eb)] = dict(bits=bits, berr=tot[0], ber=tot[0] / bits, byte_err=tot[1], nbytes=tot[2])
    print(mode, eb, res[float(eb)], flush=True)
    json.dump(res, open(f'ber_{mode}.json', 'w'), indent=1)
