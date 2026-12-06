# EOSAT-1 imager on its bracket under the protoflight random envelope (S1 WE 9.1; NUMBERS H5, R9.1-R9.9)

*Method status: validated against a published open benchmark*

**Random response**

| item | fn Hz | Q | ASD at fn g2/Hz | Miles grms | direct grms | Miles error % | 3-sigma g | force N |
|---|---|---|---|---|---|---|---|---|
| imager (E-13) | 300 | 10 | 0.04 | 13.73 | 13.74 | -0.08 | 41.2 | 444 |
| imager at the Ch. 8 bracket allocation | 384.7 | 10 | 0.04 | 15.55 | 15.56 | -0.11 | 46.6 | 503 |
| imager Q 25 | 300 | 25 | 0.04 | 21.71 | 21.69 | +0.08 | 65.1 | 703 |

## Result

```yaml
spectra:
- name: SpaceX RPUG v11 MPE + 3 dB
  grms: 7.874090469300458
- name: GEVS workmanship
  grms: 6.789244567073062
input_grms: 8.188900853911862
responses:
  imager (E-13):
    fn_hz: 300.0
    q: 10.0
    asd_at_fn: 0.04000000000000001
    miles_grms: 13.729368492956537
    direct_grms: 13.740794766149145
    miles_error_pct: -0.0831558391422682
    peak_g: 41.18810547886961
    sigma: 3.0
    mass_kg: 1.1
    force_N: 444.3090680537923
  imager at the Ch. 8 bracket allocation:
    fn_hz: 384.7
    q: 10.0
    asd_at_fn: 0.04000000000000001
    miles_grms: 15.547158543193632
    direct_grms: 15.564184776354805
    miles_error_pct: -0.10939367146963752
    peak_g: 46.641475629580896
    sigma: 3.0
    mass_kg: 1.1
    force_N: 503.13628968111243
  imager Q 25:
    fn_hz: 300.0
    q: 25.0
    asd_at_fn: 0.04000000000000001
    miles_grms: 21.70803763674803
    direct_grms: 21.689628319758995
    miles_error_pct: 0.08487612935379474
    peak_g: 65.1241129102441
    sigma: 3.0
    mass_kg: 1.1
    force_N: 702.5143200583699
```
