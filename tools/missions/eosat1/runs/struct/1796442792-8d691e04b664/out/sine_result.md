# EOSAT-1 sine response, sweep rate and sine-burst frequency (S1 Ch. 8, 9, 13; NUMBERS N8.1-N8.2, R9.37-R9.41, 13.16-13.17)

*Method status: engineering estimate (no published benchmark yet; may not close a verification item)*

**Sine response**

| mode | fn Hz | Q | input g | \|H(fn)\| | steady g | response at f g | eta | cycles in half-power band | notch dB |
|---|---|---|---|---|---|---|---|---|---|
| imager signature survey | 300 | 10 | 0.25 | 10.050 | 2.51 | - | 0.008 | 1300 | - |
| spacecraft mode protoflight sine | 100 | 10 | 1.75 | 10.050 | 17.59 | - | 0.046 | 217 | - |
| spacecraft mode Q 25 | 100 | 25 | 1.75 | 25.020 | 43.78 | - | 0.289 | 87 | - |
| P9.5 Q 25 mode | 80 | 25 | 1 | 25.020 | 25.02 | - | 0.361 | 69 | - |
| imager under 100 Hz sine | 300 | 10 | 1.5 | 10.050 | 15.07 | 1.687 | - | - | - |
| Q 5 mode | 100 | 5 | 1 | 5.099 | 5.10 | - | - | - | - |

## Notes

- imager signature survey: sweep parameter eta = 0.008 (below 0.1: the steady-state peak Q x input is reached)
- spacecraft mode protoflight sine: sweep parameter eta = 0.046 (below 0.1: the steady-state peak Q x input is reached)
- spacecraft mode Q 25: sweep parameter eta = 0.289 (not small: the swept peak falls below Q x input; check with a transient run)
- P9.5 Q 25 mode: sweep parameter eta = 0.361 (not small: the swept peak falls below Q x input; check with a transient run)

## Result

```yaml
modes:
  imager signature survey:
    fn_hz: 300.0
    q: 10.0
    input_g: 0.25
    H_at_fn: 10.04987562112089
    H_peak: 10.062213725341282
    r_peak: 0.9975216206282362
    steady_response_g: 2.5124689052802225
    t_halfpower_s: 4.331697280055248
    cycles_halfpower: 1299.5091840165742
    eta: 0.007701635339554948
  spacecraft mode protoflight sine:
    fn_hz: 100.0
    q: 10.0
    input_g: 1.75
    H_at_fn: 10.04987562112089
    H_peak: 10.062213725341282
    r_peak: 0.9975216206282362
    steady_response_g: 17.587282336961557
    t_halfpower_s: 2.165848640027624
    cycles_halfpower: 216.58486400276237
    eta: 0.046209812037329684
  spacecraft mode Q 25:
    fn_hz: 100.0
    q: 25.0
    input_g: 1.75
    H_at_fn: 25.019992006393608
    H_peak: 25.024981528842943
    r_peak: 0.9996005589462635
    steady_response_g: 43.78498601118881
    t_halfpower_s: 0.8657324678443116
    cycles_halfpower: 86.57324678443116
    eta: 0.2888113252333105
  P9.5 Q 25 mode:
    fn_hz: 80.0
    q: 25.0
    input_g: 1.0
    H_at_fn: 25.019992006393608
    H_peak: 25.024981528842943
    r_peak: 0.9996005589462635
    steady_response_g: 25.019992006393608
    t_halfpower_s: 0.8657324678443069
    cycles_halfpower: 69.25859742754456
    eta: 0.36101415654163815
  imager under 100 Hz sine:
    fn_hz: 300.0
    q: 10.0
    input_g: 1.5
    H_at_fn: 10.04987562112089
    H_peak: 10.062213725341282
    r_peak: 0.9975216206282362
    steady_response_g: 15.074813431681335
    at_hz: 100.0
    H_at: 1.1248342052897933
    response_at_g: 1.68725130793469
  Q 5 mode:
    fn_hz: 100.0
    q: 5.0
    input_g: 1.0
    H_at_fn: 5.0990195135927845
    H_peak: 5.122773579639166
    r_peak: 0.990334344316687
    steady_response_g: 5.0990195135927845
bursts:
  lateral burst:
    f1_hz: 122.5
    f_max_hz: 26.73169155390908
    H_at_burst: 1.04344007648551
```
