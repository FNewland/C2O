# EOSAT-1 stowed frame shell model with the iodine thruster unit

*Method status: validated by a published open benchmark*

*External programs: Gmsh 4.15.2, CalculiX ccx 2.21*

**Modes and effective masses**

| support | mode | f Hz | m_eff X kg | m_eff Y kg | m_eff Z kg |
|---|---|---|---|---|---|
| A | 1 | 123.55 | 3.146 | 0.000 | 0.000 |
| A | 2 | 127.76 | 0.000 | 0.000 | 0.000 |
| A | 3 | 145.75 | 0.000 | 0.001 | 0.021 |
| A | 4 | 151.70 | 0.002 | 0.000 | 0.000 |
| A | 5 | 174.12 | 1.735 | 0.000 | 0.000 |
| A | 6 | 180.27 | 0.000 | 0.017 | 0.006 |
| A | 7 | 190.27 | 0.000 | 1.049 | 0.203 |
| A | 8 | 258.70 | 1.753 | 0.000 | 0.000 |
| B | 1 | 127.44 | 2.218 | 0.000 | 0.000 |
| B | 2 | 127.76 | 0.000 | 0.000 | 0.000 |
| B | 3 | 145.83 | 0.000 | 0.001 | 0.021 |
| B | 4 | 151.85 | 0.001 | 0.000 | 0.000 |
| B | 5 | 180.36 | 0.000 | 0.010 | 0.005 |
| B | 6 | 180.44 | 1.384 | 0.000 | 0.000 |
| B | 7 | 192.64 | 0.000 | 0.851 | 0.209 |
| B | 8 | 277.22 | 1.358 | 0.000 | 0.000 |

**Random response of the unit**

| support | axis | g rms | dominant mode | f Hz | peak |H| | at Hz |
|---|---|---|---|---|---|---|
| A | x | 13.21 | 13 | 307.5 | 9.20 | 307.6 |
| A | y | 10.33 | 10 | 281.1 | 4.02 | 277.0 |
| A | z | 13.37 | 21 | 367.9 | 6.29 | 369.4 |
| B | x | 13.37 | 13 | 309.2 | 9.30 | 308.9 |
| B | y | 9.74 | 10 | 282.8 | 4.49 | 278.6 |
| B | z | 13.98 | 21 | 369.5 | 6.27 | 371.6 |

**Margins of safety (quasi-static design loads)**

| part | governing case | limit von Mises MPa | recovery | applied MPa | FoS yield / ult. | MoS yield | MoS ult. | material |
|---|---|---|---|---|---|---|---|---|
| dm | lateral | 5.53 | 2.933 | 16.23 | 1.65 / 1.875 | +8.00 | +8.53 | Al6061-T6 (S1 Ch. 10) |
| d0 | lateral | 12.86 | 1.000 | 12.86 | 1.65 / 1.875 | +10.36 | +11.03 | Al6061-T6 (S1 Ch. 10) |

## Notes

- [TYPICAL, NOT AN ALLOWABLE] Al7075-T6: books/S1 analysis/ch04_factor_chain.py (typical 7075-T6, NUMBERS H6.7) [ASSUMPTION: typical, not an allowable]
- [TYPICAL, NOT AN ALLOWABLE] Al6061-T6: books/S1 analysis/ch05_common.py MAT [ASSUMPTION: typical, not an allowable]
- CG against the budget (E-10): (+0.00, -0.05, +1.50) mm. The budget lumps the structure at the centre; the model places the deck masses at their decks.

## Checks

- **pass** first mode >= 100 Hz (support A): 123.55 Hz
- **pass** unit-g reactions = model mass x g0 (each axis): 12.3780 / 12.3780 / 12.3780 kg vs 12.3780 kg
- **pass** CG from reaction moments = CG of the model's masses (0.1 mm): (0.00, -5.15, 1.90) mm vs (0.00, -5.15, 1.90) mm
- **pass** model mass = mass budget (0.1 %): 12.3780 kg vs 12.3780 kg
- **pass** free-free: six rigid-body modes near 0 Hz: 6 below 1.28 Hz; first elastic 127.8 Hz
- **pass** rigid translation: strain energy <= 1E-3 J (ECSS-E-ST-32-03 typical): max 7.6e-16 J
- **pass** rigid translation: residual force <= 0.1 N: max 8.3e-05 N
- **pass** rigid rotation scaled to 1 rad: <= 1E-3 J and <= 0.1 N: 2.3e-18 J, 5.7e-06 N
- **pass** mass from the free-free run = model mass (0.1 %): 12.3782 kg vs 12.3780 kg
- **pass** dm: MoS >= 0 (yield and ultimate, ecss test KM 1.2): yield +8.00, ultimate +8.53
- **pass** d0: MoS >= 0 (yield and ultimate, ecss test KM 1.2): yield +10.36, ultimate +11.03
- **pass** first X mode within 3 % of the T3 stick model: FE 123.55 Hz vs c2o_struct 122.48 Hz (+0.88 %)

## Result

```yaml
model:
  rail_side_m: 0.005477225575051661
  rails_kg: 0.1234152
  wall_t_m: 0.003
  wall_E_Pa: 9560000000.0
  walls_areal_kg_m2:
    my: 19.341013778537665
    px: 19.227371919647002
    py: 19.341013778537665
    mx: 19.227371919647002
  decks:
    dm:
      t_m: 0.005889089017624652
      areal_kg_m2: 12.52212389380531
    d0:
      t_m: 0.003
      areal_kg_m2: 14.756637168141593
    dp:
      t_m: 0.003
      areal_kg_m2: 20.066371681415927
  window_area_m2: {}
  oscillator_k_N_per_m:
    wing_py:
    - 691767.0217850882
    - null
    - null
    wing_my:
    - 691767.0217850882
    - null
    - null
    imager:
    - 6426829.736796544
    - 6426829.736796544
    - 6426829.736796544
    prop:
    - 10116726.958287135
    - 10116726.958287135
    - 10116726.958287135
  materials:
    Al7075-T6: 'books/S1 analysis/ch04_factor_chain.py (typical 7075-T6, NUMBERS H6.7) [ASSUMPTION: typical, not
      an allowable]'
    Al6061-T6: 'books/S1 analysis/ch05_common.py MAT [ASSUMPTION: typical, not an allowable]'
mesh:
  route: geo
  nx: 10
  order: 2
  n_nodes: 9135
  n_shell: 3066
  n_beam: 144
  spider_snap_mm:
    wing_py: 2.436334909063502
    wing_my: 2.436334909063502
    imager: 0.6086956523255055
    prop: 1.043478260962058
    battery: 1.5000000002332174
    obc: 1.5000000002332174
    ttc: 1.6666666664639922
    aocs: 1.6666666664639922
mass_python_kg: 12.378
cg_python_mm:
- 0.0
- -5.15026660203587
- 1.8983276781386322
modal_A:
  f_Hz:
  - 123.5512
  - 127.7586
  - 145.7482
  - 151.7
  - 174.1226
  - 180.2657
  - 190.2732
  - 258.6955
  - 278.2594
  - 281.1081
  - 284.4996
  - 304.1095
  meff_first12_kg:
  - - 3.146067
    - 8.079663e-11
    - 3.758778e-16
  - - 6.963395e-21
    - 1.149824e-07
    - 1.663321e-08
  - - 3.093542e-15
    - 0.0007343447
    - 0.02105162
  - - 0.001712445
    - 1.607151e-07
    - 2.440725e-16
  - - 1.734619
    - 1.900636e-10
    - 4.176578e-15
  - - 2.443876e-14
    - 0.01697208
    - 0.006404608
  - - 1.081046e-12
    - 1.04872
    - 0.2032597
  - - 1.752882
    - 5.577515e-09
    - 1.958891e-13
  - - 9.899868e-13
    - 0.3609587
    - 1.364113
  - - 1.470201e-09
    - 0.298207
    - 5.464453e-07
  - - 1.185995e-10
    - 0.4802547
    - 0.4387169
  - - 6.883935e-09
    - 0.4638306
    - 0.0006343759
  meff_sum_kg:
  - 10.89622729412921
  - 11.346351176090446
  - 5.607398825922256
  f_last_Hz: 832.4196
  n_modes: 60
  deck: out/work/frame_nx10_o2_A.inp
  solver:
    program: /usr/bin/ccx
    version: '2.21'
    cmd:
    - ccx
    - -i
    - frame_nx10_o2_A
    returncode: 0
    duration_s: 64.867
  first_x:
    mode: 1
    f_Hz: 123.5512
    meff_kg: 3.146067
  first_y:
    mode: 7
    f_Hz: 190.2732
    meff_kg: 1.04872
  first_z:
    mode: 9
    f_Hz: 278.2594
    meff_kg: 1.364113
modal_B:
  f_Hz:
  - 127.4416
  - 127.759
  - 145.8289
  - 151.8509
  - 180.3574
  - 180.4426
  - 192.6377
  - 277.2215
  - 279.6887
  - 282.796
  - 287.4685
  - 307.2013
  meff_first12_kg:
  - - 2.217536
    - 6.726691e-13
    - 3.468562e-21
  - - 2.093179e-21
    - 9.885598e-08
    - 1.694117e-08
  - - 1.359734e-15
    - 0.0006234977
    - 0.02084773
  - - 0.00132428
    - 1.584484e-07
    - 2.656174e-16
  - - 7.144229e-12
    - 0.01006899
    - 0.005014064
  - - 1.384446
    - 9.386185e-11
    - 1.961364e-14
  - - 8.367009e-12
    - 0.8510551
    - 0.2090672
  - - 1.357986
    - 1.531238e-08
    - 2.078936e-15
  - - 1.551335e-11
    - 0.07688668
    - 1.641462
  - - 7.205936e-10
    - 0.2871248
    - 0.002333079
  - - 2.11752e-11
    - 0.3807309
    - 0.1318637
  - - 7.906872e-09
    - 0.1699583
    - 4.450868e-06
  meff_sum_kg:
  - 6.540011163288031
  - 5.032622956018961
  - 10.877032212471708
  f_last_Hz: 944.1811
  n_modes: 60
  deck: out/work/frame_nx10_o2_B.inp
  solver:
    program: /usr/bin/ccx
    version: '2.21'
    cmd:
    - ccx
    - -i
    - frame_nx10_o2_B
    returncode: 0
    duration_s: 63.96
  first_x:
    mode: 1
    f_Hz: 127.4416
    meff_kg: 2.217536
  first_y:
    mode: 7
    f_Hz: 192.6377
    meff_kg: 0.8510551
  first_z:
    mode: 9
    f_Hz: 279.6887
    meff_kg: 1.641462
unitg:
  mass_kg:
  - 12.377998602988788
  - 12.377996563556362
  - 12.37799860298879
  cg_mm:
  - 0.0
  - -5.150256494327636
  - 1.8982878684402775
  reactions:
  - F:
    - -121.38669999999999
    - 0.0
    - 0.0
    M:
    - 0.0
    - -0.23042689999999943
    - -0.6251731800000004
  - F:
    - -9.999999992515995e-07
    - -121.38668
    - 1.9999999967268423e-06
    M:
    - 0.23043006199999905
    - 1.8299999982041015e-07
    - 1.1299999991276621e-07
  - F:
    - 0.0
    - 0.0
    - -121.3867
    M:
    - 0.6251726400000006
    - 0.0
    - 0.0
cg_vs_budget_mm:
- 0.0
- -0.05025649432763724
- 1.4982878684402776
random:
  unit: imager
  q: 10.0
  input_grms: 8.188900853911862
  A:
    x:
      grms: 13.210430632881026
      dominant_mode: 13
      f_dominant_Hz: 307.5328
      peak_H: 9.199863606089675
      f_peak_H_Hz: 307.6309280606072
      miles_at_dominant_grms: 13.90066750352586
    y:
      grms: 10.331668379454516
      dominant_mode: 10
      f_dominant_Hz: 281.1081
      peak_H: 4.016923747409194
      f_peak_H_Hz: 277.0320371848922
      miles_at_dominant_grms: 13.290049976012769
    z:
      grms: 13.369149310992361
      dominant_mode: 21
      f_dominant_Hz: 367.9089
      peak_H: 6.290226350715891
      f_peak_H_Hz: 369.4281589819207
      miles_at_dominant_grms: 15.204077725599156
  B:
    x:
      grms: 13.374840944529277
      dominant_mode: 13
      f_dominant_Hz: 309.1871
      peak_H: 9.300102881569666
      f_peak_H_Hz: 308.8730351108755
      miles_at_dominant_grms: 13.938005036193184
    y:
      grms: 9.740434240823191
      dominant_mode: 10
      f_dominant_Hz: 282.796
      peak_H: 4.494673558204743
      f_peak_H_Hz: 278.63136058906076
      miles_at_dominant_grms: 13.329889992528665
    z:
      grms: 13.984890090910326
      dominant_mode: 21
      f_dominant_Hz: 369.5202
      peak_H: 6.271315687420638
      f_peak_H_Hz: 371.5608910183398
      miles_at_dominant_grms: 15.237335368580892
static:
  support: B
  factors:
    label: ecss test KM 1.2
    standard: ecss
    dll: 1.5
    yield: 1.6500000000000001
    ultimate: 1.875
    test: 1.25
    sources:
    - ecss Table 4-1 / clause 4.1.4.1 (project factor, 1.0 unless the project sets one)
    - ecss Table 4-2 (global flight loads, satellite)
    - ecss Table 4-2 (qualification test KQ x limit)
    - ecss Table 4-3 (metallic parts)
    - ecss clause 4.1.4.2 (typical 1.2 before model correlation)
  parts:
    dm:
      limit_vm_MPa:
        axial: 2.8813980872578977
        lateral: 5.532044369129663
      recovery_factor: 2.9331074678492444
      ribs:
        neutral_axis_m: 0.002305555555555556
        I_strip_m4: 5.731406250000001e-10
        c_m: 0.009694444444444445
        Iw_m3: 1.9104687500000006e-08
        t_eq_m: 0.005889089017624652
        factor: 2.9331074678492444
        D_ribbed_Nm: 1477.1776105375384
      governing_case: lateral
      applied_limit_MPa: 16.226080651567575
      design_yield_MPa: 26.773033075086502
      design_ultimate_MPa: 30.423901221689203
      mos_yield: 8.001594975216358
      mos_ultimate: 8.531979409440725
      material: Al6061-T6 (S1 Ch. 10)
    d0:
      limit_vm_MPa:
        axial: 3.057931946644672
        lateral: 12.859732657274208
      recovery_factor: 1.0
      ribs: null
      governing_case: lateral
      applied_limit_MPa: 12.859732657274208
      design_yield_MPa: 21.218558884502443
      design_ultimate_MPa: 24.111998732389136
      mos_yield: 10.357981534552799
      mos_ultimate: 11.027207002563795
      material: Al6061-T6 (S1 Ch. 10)
compare:
  struct_case: struct_modal_x.yaml
  f_hand_Hz: 122.47807444802157
  meff_hand_kg: 3.130589192296417
  f_fe_Hz: 123.5512
  diff_pct: 0.8761776806295529
  rayleigh_hand_Hz: 139.7832846327005
programs:
  gmsh: 4.15.2
  ccx: '2.21'
workdir: out/work
```
