# EOSAT-1 boot-set HK (SIDs 1, 11) at the packet layer: EOSAT-1 dialect vs full PUS-C headers

## packets

| SID | Name | Interval (s) | Octets eosat1 | bit/s eosat1 | Octets pus-c | bit/s pus-c |
|---|---|---|---|---|---|---|
| 1 | EPS | 1 | 105 | 840.0 | 109 | 872.0 |
| 11 | Beacon | 30 | 29 | 7.733 | 33 | 8.8 |

## totals (SAFE 1000 bit/s)

| Profile | Total (bit/s) | Fraction of tier |
|---|---|---|
| eosat1 | 847.733 | 0.84773 |
| pus-c | 880.8 | 0.8808 |

## Checks

- **pass** HK fraction of tier (eosat1): 0.8477 <= 1
- **pass** HK fraction of tier (pus-c): 0.8808 <= 1
- **pass** expected sid1_eosat1_octets: 105 vs 105 ± 0 S7 NUMBERS per-SID sizes
- **pass** expected sid11_eosat1_octets: 29 vs 29 ± 0 S7 NUMBERS 5-27
- **pass** expected sid1_eosat1_bps: 840.0 vs 840 ± 1e-09 S7 NUMBERS SID 1 share 840 bit/s
- **pass** expected total_eosat1_bps: 847.7333333333333 vs 847.7 ± 0.05 S7 NUMBERS H1b 847.7 bit/s
