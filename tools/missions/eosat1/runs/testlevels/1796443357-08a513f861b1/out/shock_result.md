# EOSAT-1 shock levels (books/S1 WE 2.4, V1 Ch. 9 section K)

| model | SRS break points | source |
|---|---|---|
| protoflight | 100 Hz 42.38 g, 1000 Hz 1413 g, 10000 Hz 1413 g | nasa-std-7003 Table 1 (externally induced: MEFE + 3 dB, 1.4 x MEFE) (V) |

## Result

```yaml
mefe:
  name: ''
  unit: g
  source: ''
  breakpoints:
  - - 100.0
    - 30.0
  - - 1000.0
    - 1000.0
  - - 10000.0
    - 1000.0
  slopes_db_per_oct:
  - - 100.0
    - 1000.0
    - 9.168643641770183
  - - 1000.0
    - 10000.0
    - 0.0
q: 10.0
protoflight:
  name: protoflight SRS (+3 dB)
  unit: g
  source: 'nasa-std-7003 Table 1 (externally induced: MEFE + 3 dB, 1.4 x MEFE) (V)'
  breakpoints:
  - - 100.0
    - 42.37612633868263
  - - 1000.0
    - 1412.5375446227545
  - - 10000.0
    - 1412.5375446227545
  slopes_db_per_oct:
  - - 100.0
    - 1000.0
    - 9.168643641770183
  - - 1000.0
    - 10000.0
    - 0.0
  pseudo_velocity_m_s:
  - - 100.0
    - 0.6613967582404207
  - - 1000.0
    - 2.2046558608014024
  - - 10000.0
    - 0.22046558608014025
random_equivalent:
  points:
  - - 100.0
    - 23.779963785636063
  - - 500.0
    - 53.17361552716548
  - - 1000.0
    - 85.20723217747248
  - - 2000.0
    - 60.34678288062494
  source: 'lsp-317 Table 1 note 3 (random-equivalent shock: 3-sigma Miles response
    at Q = 10; above 2000 Hz the SRS is limited to 0.8 x f g, 50 in/s) (V)'
  from: eosat1_random_protoflight.yaml
  model: protoflight
```
