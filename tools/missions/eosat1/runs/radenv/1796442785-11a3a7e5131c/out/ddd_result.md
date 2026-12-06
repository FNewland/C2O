# EOSAT-1 solar-cell displacement damage and imager DDEF (books/D3 Ch. 8)

| case | item | DDD or TNID (MeV/g) | 1 MeV electron fluence (cm^-2) | remaining power factor | configured factor |
|---|---|---|---|---|---|
| 3yr_0.95 | GaAs | 1.26e+08 | 5.25e+12 | 0.9962 | 0.9175 |
| 3yr_0.95 | Si, 2.5 mm Al | 4.45e+07 | - | - | - |
| 3yr_0.95 | Si, 5 mm Al | 2.34e+07 | - | - | - |
| 3yr_0.95 | Si, 10 mm Al | 1.25e+07 | - | - | - |
| 2yr_0.95 | GaAs | 1.05e+08 | 4.39e+12 | 0.9968 | 0.9450 |
| 2yr_0.95 | Si, 2.5 mm Al | 3.6e+07 | - | - | - |
| 2yr_0.95 | Si, 5 mm Al | 1.87e+07 | - | - | - |
| 2yr_0.95 | Si, 10 mm Al | 9.72e+06 | - | - | - |

## Methods and validation status

- `ddd`: **engineering estimate** (NIEL tables reproduced; OMERE solar-cell case (D3 R15) open)
- `range_energy`: **validated** (NIST PSTAR/ESTAR published tables (benchmarks nist_*))
- `trapped_spectra`: **engineering estimate** (AP-8/AE-8 model output through IRBEM; SPENVIS comparison (D3 Appendix C R2) open)
- `esp`: **validated** (ECSS-E-ST-10-04C Rev.1 Table I-4)

Rows from a method marked 'engineering estimate' have no passing published benchmark yet and may not close a verification item (TOOL_MAP principle 6).

## Result

```yaml
datasheet_fit:
  C: 0.3081090263524037
  phi_x: 677312107352788.8
  max_residual: 0.02710134467693248
3yr_0.95:
  cell:
    components_MeV_g:
      p:
        front: 15247828.128866099
        rear: 3201159.8296433426
      s:
        front: 90481164.42164592
        rear: 8066861.845129687
      e:
        front: 8637716.701845776
        rear: 467427.91232057475
    DDD_MeV_g: 126102158.8394514
    phi_1MeV_eq_cm2: 5254256618310.475
    share:
      p: 0.14630192003293147
      s: 0.7814935697670593
      e: 0.07220451020000922
    remaining_factor: 0.996150545980964
    remaining_factor_logfit: 0.9989659725421637
    configured_factor: 0.9175
  detector:
    2.5 mm Al:
      TNID_MeV_g: 44519837.275189936
      DDEF_10MeV_p_cm2: 4627841712.597707
      DDEF_50MeV_p_cm2: 11474184864.739676
    5 mm Al:
      TNID_MeV_g: 23423755.96594545
      DDEF_10MeV_p_cm2: 2434901867.5618973
      DDEF_50MeV_p_cm2: 6037050506.686972
    10 mm Al:
      TNID_MeV_g: 12512849.37585723
      DDEF_10MeV_p_cm2: 1300711993.3323526
      DDEF_50MeV_p_cm2: 3224961179.3446474
2yr_0.95:
  cell:
    components_MeV_g:
      p:
        front: 10165218.752577353
        rear: 2134106.5530955624
      s:
        front: 80072287.19503914
        rear: 6842930.861708634
      e:
        front: 5758477.801230519
        rear: 311618.6082137166
    DDD_MeV_g: 105284639.77186492
    phi_1MeV_eq_cm2: 4386859990494.371
    share:
      p: 0.11681975008247736
      s: 0.8255260999617725
      e: 0.05765414995575014
    remaining_factor: 0.9967860313935738
    remaining_factor_logfit: 0.9991361247832077
    configured_factor: 0.945
  detector:
    2.5 mm Al:
      TNID_MeV_g: 35981321.77194147
      DDEF_10MeV_p_cm2: 3740262138.455455
      DDEF_50MeV_p_cm2: 9273536539.160173
    5 mm Al:
      TNID_MeV_g: 18676972.623075955
      DDEF_10MeV_p_cm2: 1941473245.6419914
      DDEF_50MeV_p_cm2: 4813652737.906174
    10 mm Al:
      TNID_MeV_g: 9720234.715619078
      DDEF_10MeV_p_cm2: 1010419409.1080124
      DDEF_50MeV_p_cm2: 2505215132.8915153
```
