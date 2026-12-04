"""Reviewer's independent recomputations (different route from the authors' scripts)."""
import yaml, struct, math, datetime, random, pathlib
R = pathlib.Path(__file__).resolve().parents[3]
cfg = R/'sim/configs/eosat1'
hk = yaml.safe_load(open(cfg/'telemetry/hk_structures.yaml'))['structures']
out = {}
# 1 H1a: struct.calcsize of the concatenated big-endian format plus fixed overhead 6+9+2+2
bits = 0; pk = 0; sizes = {}
for s in hk:
    fmt = '>' + ''.join(p['pack_format'] for p in s['parameters'])
    n = 6 + 9 + 2 + struct.calcsize(fmt) + 2
    sizes[s['sid']] = n; bits += 8*n/s['interval_s']; pk += 1/s['interval_s']
out['1 H1a bit/s'] = round(bits, 1)
boot = sum(8*sizes[k]/next(s['interval_s'] for s in hk if s['sid']==k) for k in (1, 11))
out['2 H1b bit/s'] = round(boot, 1)
# 3 H1c by counting channel octets per frame rather than ratio
frames_per_s = bits/8/1107; out['3 H1c bit/s'] = round(frames_per_s*(1115 + 1115*32/223)*8, 1)
out['4 LOW/SAFE duty %'] = (round(100*out['3 H1c bit/s']/16000, 2), round(100*out['3 H1c bit/s']/1000, 1))
out['5 H2 endurance h'] = round(18000/pk/3600, 3)
# 6 drift and rollover via datetime
out['6 drift s/day nom/+3s/fail'] = [round(p*1e-6*86400, 3) for p in (12, 24, 500)]
out['7 CUC rollover'] = str((datetime.datetime(2000,1,1,12) + datetime.timedelta(seconds=2**32)).date())
# 8 CLTU by building octet list
frame = 5 + (1+4+512 + 6+4+2) + 2  # TC frame: header + packet(6 hdr + 5 secondary(PUS-C TC sec hdr) ...)
out['8 CLTU octets (frame 535)'] = 2 + 8*math.ceil(535/7) + 8
out['8b image upload s'] = round(1024*626*8/4000, 1)
# 9 RTA by simulation in 1 ms steps rather than iteration
tasks = [(500, 70), (1000, 120), (10000, 300)]; rem = [0]*3; rel = [0]*3; worst = [0]*3
for t in range(10000):
    for i, (T, C) in enumerate(tasks):
        if t % T == 0: rem[i] = C; rel[i] = t
    for i in range(3):
        if rem[i]:
            rem[i] -= 1
            if rem[i] == 0: worst[i] = max(worst[i], t+1-rel[i])
            break
out['9 RTA ms'] = worst
# 10 EDAC: exact binomial per word over scrub interval
N = 256*2**20//8; lam = 1/86400; T = 20*60; m = lam*T/N
p2 = -math.expm1(-m) - m*math.exp(-m)
out['10 uncorrectable words/yr'] = N*p2*(365.25*86400/T)
# 11 coupon collector by Monte Carlo
random.seed(1); tot = 0
for _ in range(400):
    seen = set(); k = 0
    while len(seen) < 126:
        k += 1
        if random.random() < 0.5: seen.add(random.randrange(126))
    tot += k
out['11 coupon mean (MC)'] = tot/400; out['11 coupon closed'] = 252*sum(1/i for i in range(1,127))
# 12 false triggers/day
p = 0.02; out['12 false/day R1,R5'] = (86400*p*(1-p), 86400*p**5*(1-p))
out['13 CADU ms at HIGH'] = round(10232/128000*1e3, 2)
out['14 LL limit'] = (round(2*(2**0.5-1), 4), round(math.log(2), 4))
for k, v in out.items(): print(k, v)
print('sizes', sizes)
