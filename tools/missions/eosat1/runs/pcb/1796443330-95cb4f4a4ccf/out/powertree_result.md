# EOSAT-1 PDM-A power tree, nine lines, with the 82 W iodine thruster line

| corner | source V | input A | input W | losses W | efficiency |
|---|---|---|---|---|---|
| min | 24.00 | 5.9484 | 142.7617 | 1.5383 | 0.9892 |
| nom | 28.80 | 5.0687 | 145.9800 | 1.0953 | 0.9925 |
| max | 34.00 | 4.4241 | 150.4183 | 0.8161 | 0.9946 |

| load | net | model | worst at V | worst current A | trip A | trip / worst |
|---|---|---|---|---|---|---|
| obc | L_OBC | constant_power | 23.85 | 0.2516 | 2 | 7.95 |
| ttc_rx | L_TTC_RX | constant_power | 23.85 | 0.0629 | 0.3 | 4.77 |
| ttc_tx | L_TTC_TX | constant_power | 27.03 | 0.4070 | 1 | 2.46 |
| payload | L_PAYLOAD | constant_power | 28.24 | 0.1948 | 2.5 | 12.84 |
| fpa_cooler | L_FPA_COOLER | constant_power | 27.62 | 0.5431 | 1 | 1.84 |
| htr_bat | L_HTR_BAT | resistive | 33.87 | 0.3267 | 0.5 | 1.53 |
| htr_obc | L_HTR_OBC | resistive | 33.88 | 0.1634 | 0.3 | 1.84 |
| aocs_wheels | L_AOCS_WHEELS | constant_power | 26.33 | 0.4558 | 0.8 | 1.76 |
| prop | L_PROP | constant_power | 25.78 | 3.1811 | 4 | 1.26 |

| net | design current A |
|---|---|
| L_OBC | 0.2516 |
| L_TTC_RX | 0.0629 |
| L_TTC_TX | 0.4616 |
| F_TTC_TX | 0.4616 |
| L_PAYLOAD | 0.2307 |
| F_PAYLOAD | 0.2307 |
| L_FPA_COOLER | 0.6297 |
| F_FPA_COOLER | 0.6297 |
| L_HTR_BAT | 0.3267 |
| F_HTR_BAT | 0.3267 |
| L_HTR_OBC | 0.1634 |
| F_HTR_OBC | 0.1634 |
| L_AOCS_WHEELS | 0.5037 |
| F_AOCS_WHEELS | 0.5037 |
| L_PROP | 3.4632 |
| F_PROP | 3.4632 |
| VBUS_PDM | 5.9484 |
| VBUS_IN | 5.9484 |
| VBUS | 5.9484 |

## Methods

- `power_tree`: benchmarked (see VALIDATION.md)

## Checks

- **pass** every line trip at least 1.25 x its worst steady current: smallest: prop 1.26
- **FAIL** J1 within its current rating: 1.190 / 0.75
- **pass** Q1 within its current rating: 0.119 / 0.75

## Result

```yaml
corners:
  min:
    v_source: 24.0
    p_in_W: 142.76165399031575
    i_in_A: 5.94840224959649
    p_loads_W: 141.22336131004607
    efficiency: 0.9892247488224392
    net_v:
      VBUS: 24.0
      VBUS_IN: 23.940515977504035
      VBUS_PDM: 23.850695103535127
      L_OBC: 23.845662741830644
      L_TTC_RX: 23.84943721221748
      F_TTC_TX: 23.83684562541133
      L_TTC_TX: 23.82761263999546
      F_PAYLOAD: 23.843773718565007
      L_PAYLOAD: 23.83915946191826
      F_FPA_COOLER: 23.831802787649018
      L_FPA_COOLER: 23.81920791039161
      F_HTR_BAT: 23.84379718728037
      L_HTR_BAT: 23.839198576443863
      F_HTR_OBC: 23.847245313972877
      L_HTR_OBC: 23.84494545426471
      F_AOCS_WHEELS: 23.835585249871247
      L_AOCS_WHEELS: 23.825512014095327
      F_PROP: 23.74679915404134
      L_PROP: 23.67753518771215
    net_i_A:
      L_OBC: 0.2516180852241347
      L_TTC_RX: 0.06289456588231634
      L_TTC_TX: 0.46164927079332996
      F_TTC_TX: 0.46164927079332996
      L_PAYLOAD: 0.23071283233730897
      F_PAYLOAD: 0.23071283233730897
      L_FPA_COOLER: 0.6297438628702559
      F_FPA_COOLER: 0.6297438628702559
      L_HTR_BAT: 0.22993054182527178
      F_HTR_BAT: 0.22993054182527178
      L_HTR_OBC: 0.11499298540829972
      F_HTR_OBC: 0.11499298540829972
      L_AOCS_WHEELS: 0.5036617887959991
      F_AOCS_WHEELS: 0.5036617887959991
      L_PROP: 3.4631983164595734
      F_PROP: 3.4631983164595734
      VBUS_PDM: 5.94840224959649
      VBUS_IN: 5.94840224959649
      VBUS: 5.94840224959649
    loss_W:
      RS1: 0.0012662332162371984
      RS2: 7.911452835050061e-05
      RS3: 0.004262400984480266
      U4: 0.006393601476720398
      RS4: 0.001064568220102065
      U5: 0.001596852330153097
      RS5: 0.007931546656455032
      U6: 0.011897319984682547
      RS6: 0.0010573610812812612
      U7: 0.0015860416219218916
      RS7: 0.00026446773386226864
      U8: 0.00039670160079340294
      RS8: 0.005073503949863713
      U9: 0.007610255924795568
      RS9: 0.2398748515825685
      U10: 0.35981227737385274
      Q1: 0.5342906887773692
      J1: 0.35383489323004585
  nom:
    v_source: 28.8
    p_in_W: 145.97999904148438
    i_in_A: 5.068749966718207
    p_loads_W: 144.88465900964528
    efficiency: 0.9924966431084314
    net_v:
      VBUS: 28.8
      VBUS_IN: 28.74931250033282
      VBUS_PDM: 28.672774375835374
      L_OBC: 28.668588609956466
      L_TTC_RX: 28.671728048946783
      F_TTC_TX: 28.66125749016196
      L_TTC_TX: 28.653579566379687
      F_PAYLOAD: 28.66701786176642
      L_PAYLOAD: 28.663180185720453
      F_FPA_COOLER: 28.65706570164719
      L_FPA_COOLER: 28.646593252188403
      F_HTR_BAT: 28.66448185456597
      L_HTR_BAT: 28.658953507053035
      F_HTR_OBC: 28.668627115668194
      L_HTR_OBC: 28.66586227555674
      F_AOCS_WHEELS: 28.660209734817933
      L_AOCS_WHEELS: 28.65183330747297
      F_PROP: 28.586546512369647
      L_PROP: 28.529061270059163
    net_i_A:
      L_OBC: 0.2092882939453888
      L_TTC_RX: 0.052316344429581704
      L_TTC_TX: 0.38389618911372236
      F_TTC_TX: 0.38389618911372236
      L_PAYLOAD: 0.19188380229839286
      F_PAYLOAD: 0.19188380229839286
      L_FPA_COOLER: 0.5236224729393987
      F_FPA_COOLER: 0.5236224729393987
      L_HTR_BAT: 0.2764173756467309
      F_HTR_BAT: 0.2764173756467309
      L_HTR_OBC: 0.13824200557270816
      F_HTR_OBC: 0.13824200557270816
      L_AOCS_WHEELS: 0.4188213672480828
      F_AOCS_WHEELS: 0.4188213672480828
      L_PROP: 2.8742621155242007
      F_PROP: 2.8742621155242007
      VBUS_PDM: 5.068749966718207
      VBUS_IN: 5.068749966718207
      VBUS: 5.068749966718207
    loss_W:
      RS1: 0.0008760317996514295
      RS2: 5.473999788949249e-05
      RS3: 0.002947525680320778
      U4: 0.004421288520481167
      RS4: 0.0007363878716897743
      U5: 0.0011045818075346614
      RS5: 0.005483609883343426
      U6: 0.008225414825015138
      RS6: 0.001528131311188519
      U7: 0.002292196966782778
      RS7: 0.00038221704209529347
      U8: 0.0005733255631429402
      RS8: 0.003508226753271069
      U9: 0.005262340129906603
      RS9: 0.1652276541747531
      U10: 0.24784148126212963
      Q1: 0.387952615999098
      J1: 0.2569222622510583
  max:
    v_source: 34.0
    p_in_W: 150.41825216787194
    i_in_A: 4.424066240231528
    p_loads_W: 149.60212461544532
    efficiency: 0.9945742784491619
    net_v:
      VBUS: 34.0
      VBUS_IN: 33.955759337597684
      VBUS_PDM: 33.888955937370184
      L_OBC: 33.885414590703796
      L_TTC_RX: 33.88807067009451
      F_TTC_TX: 33.87921358385251
      L_TTC_TX: 33.87271868150739
      F_PAYLOAD: 33.88408592813704
      L_PAYLOAD: 33.880839255314946
      F_FPA_COOLER: 33.875668592173234
      L_FPA_COOLER: 33.86681036204194
      F_HTR_BAT: 33.87915483182578
      L_HTR_BAT: 33.87262076146284
      F_HTR_OBC: 33.88405420322949
      L_HTR_OBC: 33.880786380469026
      F_AOCS_WHEELS: 33.87832745193764
      L_AOCS_WHEELS: 33.871241794982616
      F_PROP: 33.81610490414174
      L_PROP: 33.76753754865611
    net_i_A:
      L_OBC: 0.17706733331945282
      L_TTC_RX: 0.04426336378375525
      L_TTC_TX: 0.324745117255834
      F_TTC_TX: 0.324745117255834
      L_PAYLOAD: 0.16233364110474932
      F_PAYLOAD: 0.16233364110474932
      L_FPA_COOLER: 0.44291150656490696
      F_FPA_COOLER: 0.44291150656490696
      L_HTR_BAT: 0.3267035181468253
      F_HTR_BAT: 0.3267035181468253
      L_HTR_OBC: 0.16339113802309524
      F_HTR_OBC: 0.16339113802309524
      L_AOCS_WHEELS: 0.35428284775132074
      F_AOCS_WHEELS: 0.35428284775132074
      L_PROP: 2.428367774281588
      F_PROP: 2.428367774281588
      VBUS_PDM: 4.424066240231528
      VBUS_IN: 4.424066240231528
      VBUS: 4.424066240231528
    loss_W:
      RS1: 0.0006270568105772441
      RS2: 3.918490746906112e-05
      RS3: 0.0021091878236301075
      U4: 0.003163781735445161
      RS4: 0.0005270442206865111
      U5: 0.0007905663310297667
      RS5: 0.003923412052951912
      U6: 0.005885118079427868
      RS6: 0.00213470377539026
      U7: 0.00320205566308539
      RS7: 0.0005339332796896432
      U8: 0.0008008999195344647
      RS8: 0.00251032672421571
      U9: 0.003765490086323565
      RS9: 0.11793940094338627
      U10: 0.1769091014150794
      Q1: 0.2955426676791405
      J1: 0.19572362097956325
topology:
  source: VBUS
  elements:
  - name: J1
    type: series
    from: VBUS
    to: VBUS_IN
  - name: Q1
    type: series
    from: VBUS_IN
    to: VBUS_PDM
  - name: RS1
    type: series
    from: VBUS_PDM
    to: L_OBC
  - name: obc
    type: load
    from: L_OBC
    to: null
  - name: RS2
    type: series
    from: VBUS_PDM
    to: L_TTC_RX
  - name: ttc_rx
    type: load
    from: L_TTC_RX
    to: null
  - name: U4
    type: series
    from: VBUS_PDM
    to: F_TTC_TX
  - name: RS3
    type: series
    from: F_TTC_TX
    to: L_TTC_TX
  - name: ttc_tx
    type: load
    from: L_TTC_TX
    to: null
  - name: U5
    type: series
    from: VBUS_PDM
    to: F_PAYLOAD
  - name: RS4
    type: series
    from: F_PAYLOAD
    to: L_PAYLOAD
  - name: payload
    type: load
    from: L_PAYLOAD
    to: null
  - name: U6
    type: series
    from: VBUS_PDM
    to: F_FPA_COOLER
  - name: RS5
    type: series
    from: F_FPA_COOLER
    to: L_FPA_COOLER
  - name: fpa_cooler
    type: load
    from: L_FPA_COOLER
    to: null
  - name: U7
    type: series
    from: VBUS_PDM
    to: F_HTR_BAT
  - name: RS6
    type: series
    from: F_HTR_BAT
    to: L_HTR_BAT
  - name: htr_bat
    type: load
    from: L_HTR_BAT
    to: null
  - name: U8
    type: series
    from: VBUS_PDM
    to: F_HTR_OBC
  - name: RS7
    type: series
    from: F_HTR_OBC
    to: L_HTR_OBC
  - name: htr_obc
    type: load
    from: L_HTR_OBC
    to: null
  - name: U9
    type: series
    from: VBUS_PDM
    to: F_AOCS_WHEELS
  - name: RS8
    type: series
    from: F_AOCS_WHEELS
    to: L_AOCS_WHEELS
  - name: aocs_wheels
    type: load
    from: L_AOCS_WHEELS
    to: null
  - name: U10
    type: series
    from: VBUS_PDM
    to: F_PROP
  - name: RS9
    type: series
    from: F_PROP
    to: L_PROP
  - name: prop
    type: load
    from: L_PROP
    to: null
design_current_A:
  L_OBC: 0.2516180852241382
  L_TTC_RX: 0.0628945658823172
  L_TTC_TX: 0.46164927079332996
  F_TTC_TX: 0.46164927079332996
  L_PAYLOAD: 0.23071283233730897
  F_PAYLOAD: 0.23071283233730897
  L_FPA_COOLER: 0.6297438628702559
  F_FPA_COOLER: 0.6297438628702559
  L_HTR_BAT: 0.3267035181468253
  F_HTR_BAT: 0.3267035181468253
  L_HTR_OBC: 0.16339113802309524
  F_HTR_OBC: 0.16339113802309524
  L_AOCS_WHEELS: 0.5036617887959991
  F_AOCS_WHEELS: 0.5036617887959991
  L_PROP: 3.4631983164595734
  F_PROP: 3.4631983164595734
  VBUS_PDM: 5.94840224959649
  VBUS_IN: 5.94840224959649
  VBUS: 5.94840224959649
loads:
  obc:
    current_a: 0.2516180852241382
    at_v: 23.845662741830644
    model: constant_power
    net: L_OBC
    trip_a: 2.0
    trip_ratio: 7.948554247276881
  ttc_rx:
    current_a: 0.0628945658823172
    at_v: 23.84943721221748
    model: constant_power
    net: L_TTC_RX
    trip_a: 0.3
    trip_ratio: 4.769887442443496
  ttc_tx:
    current_a: 0.406991181445386
    at_v: 27.02761263999546
    model: constant_power
    net: L_TTC_TX
    trip_a: 1.0
    trip_ratio: 2.457055694545042
  payload:
    current_a: 0.1947650038032113
    at_v: 28.23915946191826
    model: constant_power
    net: L_PAYLOAD
    trip_a: 2.5
    trip_ratio: 12.83598157359921
  fpa_cooler:
    current_a: 0.5431002963106814
    at_v: 27.619207910391612
    model: constant_power
    net: L_FPA_COOLER
    trip_a: 1.0
    trip_ratio: 1.841280527359441
  htr_bat:
    current_a: 0.32670351814682524
    at_v: 33.87262076146284
    model: resistive
    net: L_HTR_BAT
    trip_a: 0.5
    trip_ratio: 1.5304395950070326
  htr_obc:
    current_a: 0.1633911380230952
    at_v: 33.880786380469026
    model: resistive
    net: L_HTR_OBC
    trip_a: 0.3
    trip_ratio: 1.8360848919333386
  aocs_wheels:
    current_a: 0.4558315900399166
    at_v: 26.325512014095327
    model: constant_power
    net: L_AOCS_WHEELS
    trip_a: 0.8
    trip_ratio: 1.755034134273022
  prop:
    current_a: 3.181064419188086
    at_v: 25.77753518771215
    model: constant_power
    net: L_PROP
    trip_a: 4.0
    trip_ratio: 1.2574407408640074
elements:
  J1:
    current_a: 5.94840224959649
    drop_v: 0.0594840224959649
    loss_w: 0.35383489323004585
    r_ohm: 0.01
    i_rating_a: 5.0
    i_ratio: 1.1896804499192979
  Q1:
    current_a: 5.94840224959649
    drop_v: 0.089820873968907
    loss_w: 0.5342906887773692
    r_ohm: 0.0151
    i_rating_a: 50.0
    i_ratio: 0.1189680449919298
  RS1:
    current_a: 0.2516180852241382
    drop_v: 0.005032361704482764
    loss_w: 0.0012662332162372337
    r_ohm: 0.02
  RS2:
    current_a: 0.0628945658823172
    drop_v: 0.001257891317646344
    loss_w: 7.911452835050278e-05
    r_ohm: 0.02
  U4:
    current_a: 0.46164927079332996
    drop_v: 0.013849478123799898
    loss_w: 0.006393601476720398
    r_ohm: 0.03
  RS3:
    current_a: 0.46164927079332996
    drop_v: 0.009232985415866599
    loss_w: 0.004262400984480266
    r_ohm: 0.02
  U5:
    current_a: 0.23071283233730897
    drop_v: 0.006921384970119269
    loss_w: 0.001596852330153097
    r_ohm: 0.03
  RS4:
    current_a: 0.23071283233730897
    drop_v: 0.00461425664674618
    loss_w: 0.001064568220102065
    r_ohm: 0.02
  U6:
    current_a: 0.6297438628702559
    drop_v: 0.018892315886107677
    loss_w: 0.011897319984682547
    r_ohm: 0.03
  RS5:
    current_a: 0.6297438628702559
    drop_v: 0.012594877257405117
    loss_w: 0.007931546656455032
    r_ohm: 0.02
  U7:
    current_a: 0.3267035181468253
    drop_v: 0.009801105544404758
    loss_w: 0.00320205566308539
    r_ohm: 0.03
  RS6:
    current_a: 0.3267035181468253
    drop_v: 0.006534070362936506
    loss_w: 0.00213470377539026
    r_ohm: 0.02
  U8:
    current_a: 0.16339113802309524
    drop_v: 0.004901734140692857
    loss_w: 0.0008008999195344647
    r_ohm: 0.03
  RS7:
    current_a: 0.16339113802309524
    drop_v: 0.003267822760461905
    loss_w: 0.0005339332796896432
    r_ohm: 0.02
  U9:
    current_a: 0.5036617887959991
    drop_v: 0.015109853663879973
    loss_w: 0.007610255924795568
    r_ohm: 0.03
  RS8:
    current_a: 0.5036617887959991
    drop_v: 0.010073235775919983
    loss_w: 0.005073503949863713
    r_ohm: 0.02
  U10:
    current_a: 3.4631983164595734
    drop_v: 0.10389594949378719
    loss_w: 0.35981227737385274
    r_ohm: 0.03
  RS9:
    current_a: 3.4631983164595734
    drop_v: 0.06926396632919148
    loss_w: 0.2398748515825685
    r_ohm: 0.02
provenance:
  source.min: subsystems/eps.yaml:battery.soc_0_v (blob 406c9d57ef)
  source.nom: subsystems/eps.yaml:battery.voltage_nom (blob 406c9d57ef)
  source.max: simulation.yaml:eps.bus_protection.ov_v (blob 8e4c5b8304)
  elements[3].power: subsystems/eps.yaml:obc_power_w (blob 406c9d57ef)
  elements[3].trip: simulation.yaml:eps.overcurrent.thresholds_a.obc (blob 8e4c5b8304)
  elements[5].power: subsystems/eps.yaml:transponder_rx_power_w (blob 406c9d57ef)
  elements[5].trip: simulation.yaml:eps.overcurrent.thresholds_a.ttc_rx (blob 8e4c5b8304)
  elements[8].power: subsystems/eps.yaml:transponder_hi_power_w (blob 406c9d57ef)
  elements[8].on_above: simulation.yaml:eps.load_shed.levels_v.ttc_tx (blob 8e4c5b8304)
  elements[8].trip: simulation.yaml:eps.overcurrent.thresholds_a.ttc_tx (blob 8e4c5b8304)
  elements[11].power: subsystems/eps.yaml:payload_power_w (blob 406c9d57ef)
  elements[11].on_above: simulation.yaml:eps.load_shed.levels_v.payload (blob 8e4c5b8304)
  elements[11].trip: simulation.yaml:eps.overcurrent.thresholds_a.payload (blob 8e4c5b8304)
  elements[14].power: subsystems/eps.yaml:fpa_cooler_power_w (blob 406c9d57ef)
  elements[14].on_above: simulation.yaml:eps.load_shed.levels_v.fpa_cooler (blob 8e4c5b8304)
  elements[14].trip: simulation.yaml:eps.overcurrent.thresholds_a.fpa_cooler (blob
    8e4c5b8304)
  elements[17].power: simulation.yaml:eps.line_power_w.htr_bat (blob 8e4c5b8304)
  elements[17].v_rated: subsystems/eps.yaml:battery.voltage_nom (blob 406c9d57ef)
  elements[17].trip: simulation.yaml:eps.overcurrent.thresholds_a.htr_bat (blob 8e4c5b8304)
  elements[20].power: simulation.yaml:eps.line_power_w.htr_obc (blob 8e4c5b8304)
  elements[20].v_rated: subsystems/eps.yaml:battery.voltage_nom (blob 406c9d57ef)
  elements[20].trip: simulation.yaml:eps.overcurrent.thresholds_a.htr_obc (blob 8e4c5b8304)
  elements[23].power: simulation.yaml:eps.line_power_w.aocs_wheels (blob 8e4c5b8304)
  elements[23].on_above: simulation.yaml:eps.load_shed.levels_v.aocs_wheels (blob
    8e4c5b8304)
  elements[23].trip: simulation.yaml:eps.overcurrent.thresholds_a.aocs_wheels (blob
    8e4c5b8304)
  elements[26].power: simulation.yaml:eps.line_power_w.prop (blob 8e4c5b8304)
  elements[26].on_above: simulation.yaml:eps.load_shed.levels_v.prop (blob 8e4c5b8304)
  elements[26].trip: simulation.yaml:eps.overcurrent.thresholds_a.prop (blob 8e4c5b8304)
```
