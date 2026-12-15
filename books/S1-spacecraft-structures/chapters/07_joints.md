# Chapter 7 — Joints: bolts, inserts and bonds

> **Recommended background.** Chapters 4 (factors), 5 (load paths) and 6 (the imager deck and the OBC board). Open companions: J. A. Chambers, *Preloaded Joint Analysis Methodology for Space Flight Systems*, NASA TM-106943 [NASA-TM-106943]; R. T. Barrett, *Fastener Design Manual*, NASA RP-1228 [NASA-RP-1228]; NASA-STD-5020B, *Requirements for Threaded Fastening Systems in Spaceflight Hardware* [NASA-STD-5020]; ECSS-E-HB-32-23A Rev.1, *Threaded fasteners handbook* [ECSS-E-HB-32-23].

In a CubeSat the joints are small: M2.5 and M3 screws into aluminium, a few millimetres of grip, a torque of about one newton-metre applied by a technician with a hand driver. A joint that loses preload in vibration lets a unit rattle; one that slips lets an optical payload move off its alignment; one that separates puts the whole load through the bolt and its threads in fatigue. Structural tests find these failures more often than they find a broken beam. This chapter sizes EOSAT-1's joints by the method of NASA-STD-5020B and the ECSS fastener handbook: preload with its scatter, joint stiffness and the share of external load the bolt sees, the separation, slip and strength checks with the ECSS factors, temperature effects, threads in aluminium, and bonded joints and staking.

No C2O tool for bolted joints has been released yet (the series tool map places the method in the planned tool `struct`, T3); the worked examples are computed with `analysis/ch07_joints.py`, which follows the same equations and can serve as a seed for the tool.

## Learning objectives

By the end of this chapter you will be able to:

1. Compute the preload range from torque, nut-factor range and the preload variation of NASA-STD-5020B, including relaxation and temperature.
2. Compute bolt and joint stiffness with a pressure-cone model, the stiffness factor and the share of an external load that the bolt carries.
3. Check separation, slip, bolt tension and shear, thread stripping and bearing with the ECSS-E-ST-32-10 joint factors.
4. Account for a temperature change on preload through the mismatch of expansion coefficients.
5. Design bonded joints and component staking and state the limits of bond inspection.

---

## 7.1 What a joint must do

A bolted joint on a spacecraft must carry the external loads without the parts separating at their interface, because a gap lets the joint hammer under vibration and lets the bolt see the full alternating load. It must carry shear by friction where alignment matters, because once a joint slips the parts settle wherever their clearance holes allow. It must keep its bolts and threads below their strength at the design ultimate load. And it must keep all of this over the temperature range of the mission and after the vibration test, which means it must not lose preload through relaxation or loosening.

The engineering quantity that does most of this work is the preload, the tension put into the bolt at installation. A preloaded joint shares an external tension between the bolt and the clamped parts in proportion to their stiffnesses, so the bolt sees only a fraction of the load until the parts separate; and the clamping force produces the friction that carries shear. The rest of the chapter is about knowing the preload well enough to rely on it.

---

## 7.2 Preload: torque, friction and scatter

### 7.2.1 The torque–preload relation

Almost every CubeSat bolt is tightened by torque. The applied torque $T$ is spent overcoming friction under the head and in the threads and, in a small part, stretching the bolt. The short-form relation is

$$P = \frac{T}{K d}$$

where $d$ is the nominal diameter and $K$ the nut factor, an empirical coefficient that lumps thread geometry and both friction coefficients. For dry stainless steel fasteners $K$ is usually taken near 0.2, and it scatters with surface finish, coating, lubricant and the number of times the fastener has been used. The long-form relation separates the terms: the thread torque is

$$T_{th} = P\left(\frac{p}{2\pi} + \frac{\mu_t d_2}{2\cos 30^\circ}\right)$$

where $p$ is the pitch, $d_2$ the pitch diameter and $\mu_t$ the thread friction coefficient; the head torque is $P\mu_h r_h$ for an effective bearing radius $r_h$. The first term of $T_{th}$ is the work done raising the bolt up the helix; the second is thread friction, with the $\cos 30^\circ$ from the 60° thread flank. For the M3 joint of WE 7.1 at its nominal preload of 2000 N, with $\mu_t = 0.15$, the thread torque is 0.623 N·m, 52 % of the 1.2 N·m applied, and the helix term that actually stretches the bolt is 0.159 N·m, 13 %; the rest goes into friction under the head. NASA RP-1228 and the ECSS fastener handbook develop these relations and their friction data [NASA-RP-1228; ECSS-E-HB-32-23].

The thread geometry follows from the ISO basic profile. For a metric thread of pitch $p$, the pitch diameter is $d_2 = d - 0.6495p$, the minor diameter of the external thread is $d_3 = d - 1.2269p$, and the tensile stress area uses the mean of the two:

$$A_s = \frac{\pi}{4}\left(\frac{d_2 + d_3}{2}\right)^2$$

For an M3 × 0.5 thread this gives $d_2 = 2.675$ mm, $d_3 = 2.387$ mm and $A_s = 5.03$ mm²; for M2.5 × 0.45, $A_s = 3.39$ mm².

### 7.2.2 Preload variation and relaxation

The preload of a torqued bolt is uncertain. NASA-STD-5020B handles this with a preload variation $\Gamma$ about the nominal: for torque control on a joint that is not separation-critical, without a statistical basis or test data for the specific fastener, $\Gamma$ is the greater of 25 % for lubricated fasteners and 35 % for non-lubricated or as-received fasteners, or the measured variation (Table 3) [NASA-STD-5020]. The maximum and minimum initial preloads are

$$P_{max} = (1+\Gamma)P_{nom} + \Delta P_{T,max}$$

$$P_{min} = (1-\Gamma)P_{nom} - P_{relax} - \Delta P_{T,min}$$

where $P_{relax}$ is the loss to embedding and relaxation after installation, taken as 5 % of the minimum initial preload for all-metal clamped parts (Table 1), and $\Delta P_T$ the thermal changes of §7.5. For checks that depend on the average behaviour of a group of $n_f$ fasteners, such as slip of a multi-bolt joint, the standard allows the variation to be reduced to $\Gamma/\sqrt{n_f}$, because the scatter of the total clamping force of independent bolts falls with their number.

A wide nut-factor range has the same effect expressed differently. With $K$ between 0.15 and 0.25 at 1.0 N·m, an M3 bolt's preload lies between 1333 N and 2222 N, a ratio of 1.67 (Problem 7.1). Figure 7.1 shows both ways of describing the band.

![Figure 7.1](figures/out/fig_s1_07_1_preload.png)

**Figure 7.1** — Preload of an M3 bolt against installation torque: the band for a nut factor between 0.15 and 0.25, the band for K = 0.20 with the 35 % variation of NASA-STD-5020B, and the typical yield load of an A286 bolt (5.03 mm² stress area, 880 MPa typical yield).

ECSS-E-ST-32-10 Table 4-4 states that bolt preload is not covered by its joint factors and refers to ECSS-E-HB-32-23 [ECSS-E-ST-32-10]. In practice that means the preload scatter is handled by using $P_{min}$ and $P_{max}$, while the factors of safety multiply the external loads.

---

## 7.3 Joint stiffness and load sharing

### 7.3.1 Bolt and member stiffness

The bolt is a spring of stiffness

$$k_b = \frac{E_b A}{L_{eff}}$$

The effective length is longer than the grip because the head and the engaged thread also stretch. This chapter uses the simple allowance $L_{eff} = L_{grip} + 0.8d$ (0.4$d$ for the head and 0.4$d$ for the engaged thread) with the stress area over the whole length, which suits short, fully threaded CubeSat screws [ASSUMPTION: a simplified version of the handbook methods, which split the bolt into shank and thread segments].

The clamped parts are a spring of stiffness $k_c$. The compression spreads out from under the head in a roughly conical zone. Integrating the axial compliance of a hollow cone frustum with half-angle $\alpha$, starting at the head bearing diameter $D_w$ around a hole of diameter $d_h$ and extending through the clamped thickness $L$, gives

$$k_c = \frac{\pi E_c d_h\tan\alpha}{\ln\left[\dfrac{(2L\tan\alpha + D_w - d_h)(D_w + d_h)}{(2L\tan\alpha + D_w + d_h)(D_w - d_h)}\right]}$$

for a single frustum, which suits a screw into a tapped hole where only the part under the head is clamped. A through-bolt with a nut has two frusta meeting at mid-grip. The half-angle is commonly taken as 30°. The fastener handbooks give more refined models and limits on when the cone is truncated by the edge of the part [ECSS-E-HB-32-23; NASA-TM-106943].

### 7.3.2 The stiffness factor and the load-introduction factor

When an external tension $P_t$ is applied to a preloaded joint, the bolt and the members act in parallel until the members separate. If the external load were applied under the bolt head and under the nut, the bolt would carry the fraction

$$\phi = \frac{k_b}{k_b + k_c}$$

of it. In real joints the load enters the members somewhere inside the clamped stack, which puts part of the member in series with the bolt and lowers the bolt's share. NASA-STD-5020B writes the bolt load as

$$P_{tb} = P_p + n\,\phi\,P_t$$

with the load-introduction factor $n$, between 0 and 1, depending on where the load enters [NASA-STD-5020]. Separation occurs when the members' share of the external load has removed the clamping force:

$$P_{t,sep} = \frac{P_p}{1 - n\phi}$$

After separation the bolt carries the full external load. Figure 7.2 shows the classic joint diagram: the bolt's load–elongation line, the members' load–compression line, the preload at their intersection and the bolt's share of an external load.

![Figure 7.2](figures/out/fig_s1_07_2_joint_diagram.png)

**Figure 7.2** — Joint diagram of one imager-interface bolt of WE 7.1 (§7.9): bolt and member stiffness lines through the nominal preload, the maximum and minimum preload, and the bolt's share of the design separation load in the lateral case.

Because $\phi$ is usually between 0.1 and 0.3 for a steel bolt clamping aluminium, a preloaded bolt sees only a small part of the alternating external load, which is the reason preloaded joints survive vibration that would fatigue an unpreloaded one.

---

## 7.4 Failure modes and margins

A bolted joint on EOSAT-1 is checked for the following, each with the factor chain of Chapter 4 applied to the external limit load (Phase B: design limit load = 1.5 × limit load).

**Separation (gapping).** Table 4-4 of ECSS-E-ST-32-10 gives factors for gapping and sliding of satellite joints that are not safety-critical; this volume uses 1.1 on the design limit load, and in series with $K_{LD} = 1.2$ (clause 4.1.5.2) that makes a separation factor of $1.5 \times 1.1 \times 1.2 = 1.98$ on limit load [ECSS-E-ST-32-10]. The margin is

$$MoS_{sep} = \frac{P_{min}}{1.98\,(1-n\phi)\,P_t} - 1$$

The text extraction of Table 4-4 available when this chapter was drafted is ambiguous in some cells; the 1.1 value should be confirmed against the published table before a margin is reported for flight. NASA-STD-5020B's simplified separation margin has the same form, with a fitting factor and a separation factor in the denominator [NASA-STD-5020].

**Slip.** Friction may carry shear at limit and yield load, and NASA-STD-5020B caps the friction coefficient for slip analysis at 0.20 for uncoated, non-lubricated, cleaned metal surfaces and 0.10 for all other surfaces unless test data justify more [NASA-STD-5020]. EOSAT-1's 6061 brackets and decks carry a conversion coating for corrosion protection and electrical bonding, so $\mu = 0.10$ applies. With the clamping force reduced by the members' share of any coexisting tension,

$$MoS_{slip} = \frac{\mu\left[P_{min} - (1-n\phi)\,1.98\,P_t\right]}{1.98\,V} - 1$$

where $V$ is the shear per bolt and $P_{min}$ may use the group variation $\Gamma/\sqrt{n_f}$.

**Bolt tension at ultimate.** The ultimate factor is $1.5 \times 1.25 \times 1.2 = 2.25$ on limit load. If the joint has not separated at ultimate load, the bolt carries $P_{max} + n\phi \cdot 2.25 P_t$; if it has, it carries $2.25 P_t$. The margin is against $A_s\sigma_u$. A yield check uses 1.98 and $A_s\sigma_y$.

**Combined tension and shear at ultimate.** NASA-STD-5020B does not permit friction at ultimate load, so the bolt carries the shear in bearing. This chapter uses the interaction $R_t^2 + R_s^2 \leq 1$, with $R_t$ the ratio of tension to tensile capacity and $R_s$ the ratio of shear to the shear capacity of the bolt's minor section ($0.6\sigma_u A_{minor}$, a typical shear-to-tensile strength ratio for steel fasteners [ASSUMPTION]); NASA-STD-5020B and ECSS-E-HB-32-23 give the interaction equations that apply to particular fastener types.

**Tightening stress.** During tightening the bolt carries the preload and the thread torque together. The von Mises stress $\sqrt{\sigma^2 + 3\tau^2}$, with $\sigma = P/A_s$ and $\tau = 16T_{th}/(\pi d_s^3)$, should stay below yield at the maximum preload.

**Thread stripping.** The internal thread in an aluminium part is weaker than the steel bolt, so it needs enough engaged length. The shear area along the cylinder at the major diameter, through the internal thread teeth, is

$$A_{ts} = \pi d L_e\left[\frac{1}{2} + \frac{d - d_2}{\sqrt3\,p}\right]$$

where the bracket term is the fraction of each pitch occupied by the internal tooth at diameter $d$. Design practice asks that the thread strip at a higher load than the bolt breaks, so that an overload breaks the bolt, which shows at inspection; a stripped hole can hold a loose bolt in place and hide the failure. A stainless helical-coil insert moves the shear surface out to the insert's outer diameter and replaces the soft first threads with hard wire.

**Bearing** of the clamped part against the bolt shank at ultimate shear.

---

## 7.5 Temperature and preload

When a joint is heated or cooled from the temperature at which it was tightened, the clamped parts and the bolt try to change length by different amounts if their expansion coefficients differ. Over a grip $L$, the free mismatch is $\delta = (\alpha_c - \alpha_b)\Delta T L$. The bolt and the members are springs in series against that mismatch, so the preload changes by

$$\Delta P = (\alpha_c - \alpha_b)\,\Delta T\,L\,\frac{k_b k_c}{k_b + k_c}$$

For a steel bolt in aluminium ($\alpha_c > \alpha_b$), cooling reduces the preload and heating increases it. The minimum preload is therefore checked at the cold extreme and the maximum preload at the hot extreme. ECSS-E-ST-32-10 applies its factors of safety to thermally induced loads that add to the mechanical ones (clause 4.3.2.1) [ECSS-E-ST-32-10]; NASA-STD-5020B includes the thermal decrease in $P_{min}$ and the increase in $P_{max}$ [NASA-STD-5020].

---

## 7.6 Locking, inserts and threaded holes in aluminium

A preloaded bolt that keeps its preload does not loosen; loosening in vibration starts when the joint slips sideways, which lets the threads rotate a little with each cycle. Joints designed against slip with enough preload are therefore the first defence. Locking features are the second: prevailing-torque (self-locking) threads or inserts, thread-locking adhesive, lock wire and safety cable. NASA RP-1228 reviews locking methods and their trade-offs [NASA-RP-1228]. The second defence is a requirement. NASA-STD-5020B asks for at least one locking feature that does not depend on preload on every threaded fastening system in flight hardware, and where the feature is a liquid locking compound it asks for a validated process, verified by torque on witness specimens prepared with the flight joints [NASA-STD-5020]. In CubeSats, prevailing-torque helical-coil inserts in aluminium parts and a staking compound on the head are common. A prevailing-torque element adds a running torque that must be measured on each fastener and added to the specified torque, otherwise part of the installation torque is spent overcoming the locking element and the preload is lower than intended.

The rods of a board stack (§12.5.2) are the case where no mechanical locking feature is available. A plain threaded rod with a nut at each end has no prevailing-torque element, so the only feature that satisfies the rule is an adhesive on the nut threads, and the witness-specimen process comes with it. One vendor's 6U structure manual states the practice openly: a locking feature on every screw, screw-lock helical-coil inserts in the frame, and a thread-locking compound on the stack rods, which have no locking feature of their own [GOMSPACE-6U-MK2]. The same manual tightens M3 without an insert to 1.22 N·m (0.98 to 1.47 N·m), close to the 1.2 N·m of WE 7.1.

Threads cut directly in aluminium wear with repeated assembly and gall against stainless screws. A stainless helical-coil insert solves both problems and strengthens the thread (§7.4). E-09 specifies stainless helical-coil inserts in all aluminium threaded holes on EOSAT-1.

The torque specification for integration (Problem 7.7, with V1, *Assembly, Integration and Test*) states for each joint the fastener part number, the insert, the lubricant state, the running torque to be measured, the final torque with its tolerance, the tightening sequence for multi-bolt patterns and the locking method. NASA-STD-5020B requires the analysis to use the preload variation that corresponds to how the joint is actually tightened, so the specification and the analysis must agree.

---

## 7.7 Bonded joints and staking

Adhesives join parts that cannot be bolted (solar cells to their substrates, honeycomb to its faces, inserts in their potting), and they stake components that bolts cannot reach (tall capacitors, connectors and wire bundles on boards). ECSS-E-HB-32-21 covers adhesive selection, joint design and process control [ECSS-E-HB-32-21]. Bonds differ from bolted joints in structural design in several ways.

First, adhesives carry shear well and peel badly. A lap joint transfers load through shear concentrated at the ends of the overlap, and any eccentricity produces peel stresses there; designs that keep the bond in shear and avoid peel last. Second, a bond's strength depends on the process (surface preparation, mixing, cure, humidity), and that cannot be checked by inspecting the finished joint. Visual inspection shows fillets and voids at the edge and says nothing about adhesion. Strength is therefore demonstrated on witness coupons made with the flight bond, and the design uses factors that cover the process scatter; ECSS-E-ST-32-10 clause 4.1.5.2 includes bonding among the features that take a local design factor [ECSS-E-ST-32-10]. Third, adhesives outgas, so they must pass the screening of Chapter 3.

Staking on a circuit board has a different purpose. A tall component on two leads is a mass on two thin cantilevers; under board vibration its inertia bends the leads at the board, and the leads or their solder joints fail in fatigue. A staking compound bonded to the board and the component body carries the component's inertia load in shear and takes the bending out of the leads. WE 7.4 puts numbers on this.

---

## 7.8 Fastener procurement and traceability

Fasteners are flight parts. ECSS-Q-ST-70-46 sets requirements for the manufacturing and procurement of threaded fasteners for space use, including traceability [ECSS-Q-ST-70-46], and NASA-STD-5020B sets requirements on the fastening system as a whole [NASA-STD-5020]. For a university CubeSat team this means buying A286 or titanium fasteners with material certificates from a traceable source, keeping lot identification with the parts through integration, and not mixing flight fasteners with commercial hardware-store screws whose material and strength are unknown. The protection against out-of-specification parts is paperwork that ties each fastener to its lot and test data. The declared materials list of Chapter 3 includes the fasteners and inserts.

---

## 7.9 EOSAT-1's imager joint

### 7.9.1 Worked example 7.1: four M3 bolts at the imager interface

**Inputs.**

- Joint (E-13 and Chapter 6; Figure 7.3): imager bracket foot, 6061-T6, 4.0 mm thick, with a 0.5 mm washer, on the 12 mm ribbed −Z deck; four M3 A286 bolts into stainless helical-coil inserts in the deck; bolts on a 70 mm square [EXTENSION S1-X7-01].
- Bolt: A286 strength class 1100 MPa (typical yield taken as 880 MPa) [ASSUMPTION: typical values; flight analysis uses the procurement specification's minimum properties]; $E_b = 201$ GPa.
- Tightening: 1.2 N·m, nut factor 0.20 for dry A286 in a stainless insert [ASSUMPTION], preload variation 35 % (NASA-STD-5020B Table 3, non-lubricated), relaxation 5 %.
- Stiffness: head bearing diameter 5.5 mm, hole 3.4 mm, cone half-angle 30°, $L_{grip} = 4.5$ mm; load-introduction factor $n = 0.5$ [ASSUMPTION: load introduced at mid-thickness of the foot].
- Temperatures: assembly at +20 °C, range −20 °C to +60 °C (WE 7.2).
- Load: the 3σ equivalent interface force of the imager in random vibration, 444 N (NUMBERS H5.4), as a limit load in each axis in turn. Axial case: 444 N along Z shared equally, 111.1 N tension per bolt. Lateral case: 444 N at the imager CG, 88 mm above the interface (half the imager's 176 mm length): shear 111.1 N per bolt and an overturning moment of 39.1 N·m, which puts a tension of $M/(2s) = 279.3$ N on each of the two bolts on the tension side ($s = 70$ mm).
- Factors (§7.4): separation and yield 1.98, ultimate 2.25; friction 0.10.

![Figure 7.3](figures/out/fig_s1_07_3_imager_mount.png)

**Figure 7.3** — EOSAT-1 imager mount (schematic): the bolt pattern on the −Z deck and the side view with the CG height and the lateral 3σ load.

**Preload and stiffness.** $P_{nom} = 1.2/(0.20 \times 0.003) = 2000$ N. The maximum initial preload is 2700 N, the minimum for separation $0.65 \times 2000 \times 0.95 = 1235$ N, and the minimum for slip with the group variation ($\Gamma/\sqrt4 = 17.5$ %) 1567.5 N. The thermal change from WE 7.2 is −131.0 N at −20 °C and +131.0 N at +60 °C, so the working values are $P_{min,sep} = 1104$ N, $P_{min,slip} = 1436.5$ N and $P_{max} = 2831$ N.

With $L_{eff} = 6.9$ mm, $k_b = 146.6$ kN/mm; the single cone gives $k_c = 540.9$ kN/mm; so $\phi = 0.213$ and $n\phi = 0.107$. The bolt sees about one tenth of an external tension until separation, which for this joint would need 1236 N of limit tension per bolt.

**Results.** Table 7.1 collects the margins for the two load cases.

**Table 7.1** — Margins of the imager joint (Phase B; limit load 444 N, 3σ).

| Check | Axial case | Lateral case |
|---|---|---|
| Limit tension / shear per bolt (N) | 111.1 / 0 | 279.3 / 111.1 |
| Separation, factor 1.98 | +4.62 | +1.23 |
| Slip, μ = 0.10, factor 1.98 | — | **−0.57** |
| Bolt tension at ultimate, factor 2.25 (bolt load, N) | +0.94 (2858) | +0.91 (2898) |
| Bolt yield, factor 1.98 | +0.55 | +0.53 |
| Tension–shear interaction at ultimate | +0.94 | +0.89 |

*[Source: `analysis/ch07_joints.py`, WE 7.1; NUMBERS_ch07 N7.10–N7.25.]*

Other checks: the von Mises stress at the maximum preload during tightening (thread torque 0.881 N·m at 2831 N, taken with the hot-case preload as a conservative bound) is 739 MPa, 84 % of the typical yield; the internal thread strips at 6902 N in the parent 6061 with a 4.5 mm engagement and at 8398 N with the helical-coil insert, 1.25 and 1.52 times the bolt's 5534 N breaking load; the bearing stress in the foot at ultimate shear is 20.8 MPa.

**Interpretation.** The bolts are strong enough and the joint stays closed, yet it slips. The available friction at the minimum preload, reduced by the lateral case's tension, is 94 N per bolt against a factored shear of 220 N. The bolt-tension margins of about +0.9 are set mostly by the high maximum preload (2831 N against a 5534 N breaking load); the bolt's share of the ultimate external tension is only 67 N.

Slip at the imager interface is a functional failure because the imager's pointing is referenced to its mount (P1, *Optical Payloads*). Three remedies are open:

1. *Raise the friction coefficient.* Masking the faying surfaces from conversion coating, so that bare cleaned aluminium meets aluminium, allows $\mu = 0.20$ under NASA-STD-5020B. The margin becomes −0.14: still negative.
2. *Raise the preload.* The tightening check already uses 84 % of yield at the maximum preload, so a higher torque with the same 35 % variation would yield bolts at the top of the band. A torque–tension calibration of the flight lot, which lets the analysis use a smaller measured variation, would allow a higher nominal preload, at the cost of a test programme.
3. *Take the shear out of the bolts.* Two dowel pins, 3 mm diameter, through the bracket foot into the deck, carry the lateral load in bearing and fix the imager's position. At ultimate each pin carries 500 N, a shear stress of 70.7 MPa and a bearing stress in the 4 mm foot of 41.7 MPa. With the pins in place the bolts carry tension only and the slip check no longer applies.

**Design decision.** Remedy 3. EOSAT-1's imager bracket is located by two 3 mm dowel pins and clamped by four M3 bolts [EXTENSION S1-X7-01]. The pins also make the imager's position repeatable if it is removed during integration, which the optical alignment procedure needs.

**Sanity check.** The bolt share $n\phi = 0.107$ can be checked against the joint diagram (Figure 7.2): the bolt line is 3.7 times less steep than the member line, so $\phi = 1/(1+3.7) = 0.213$. The separation load of 1236 N per bolt is about four times the largest limit tension (279.3 N), consistent with the separation margin of +1.23 after the factor 1.98 and the $(1-n\phi)$ term. Figure 7.4 shows how the separation margin falls with external tension and how weakly it depends on $n$ for a joint with $\phi = 0.213$. Problem 7.4 shows that removing one bolt (three on the same circle) cuts the separation margin to +0.19 and makes slip much worse (−0.83).

![Figure 7.4](figures/out/fig_s1_07_4_separation.png)

**Figure 7.4** — Separation margin of an imager-interface bolt against limit external tension per bolt, for load-introduction factors 0.25, 0.5 and 1.0, with the two WE 7.1 load cases.

**Verification.** The joint is verified by analysis (this example), by inspection of the installation records against the torque specification, and by test: the frequency of the imager mode in the low-level sweeps before and after the random run must not shift beyond the test's acceptance criterion, which would indicate a change in joint stiffness (Chapter 13).

### 7.9.2 Worked example 7.2: preload change over temperature

**Inputs.** The WE 7.1 joint; clamped stack 4.0 mm of 6061 ($\alpha = 23.6 \times 10^{-6}$/K) and a 0.5 mm A286 washer ($16.5 \times 10^{-6}$/K), so the stack's mean coefficient is $22.81 \times 10^{-6}$/K; bolt A286 ($16.5 \times 10^{-6}$/K) [ASSUMPTION: typical coefficients]. Assembly at +20 °C; range −20 °C to +60 °C, an illustrative survival range pending the thermal analysis of S2, *Spacecraft Thermal Control*.

**Method.** §7.5, with the series stiffness $k_b k_c/(k_b + k_c) = 115.3$ kN/mm.

**Results.** $\Delta P = (22.81 - 16.5) \times 10^{-6} \times (\mp 40) \times 4.5\ \mathrm{mm} \times 115.3\ \mathrm{kN/mm} = \mp 131.0$ N: −131.0 N at −20 °C and +131.0 N at +60 °C, about 6.5 % of the nominal preload. WE 7.1 already includes both. A titanium washer ($8.6 \times 10^{-6}$/K, typical) instead of the A286 one lowers the stack's mean coefficient to $21.93 \times 10^{-6}$/K and gives ±112.8 N, because the washer's low expansion partly compensates the aluminium's high expansion. Problem 7.5 asks for the reasoning.

**Sanity check.** The fully restrained thermal stress of the mismatch, $E\Delta\alpha\Delta T$, would be large in a long bolt, but the grip is only 4.5 mm and the free mismatch only 1.1 µm; the joint stiffness turns that into about 130 N. A grip three times longer would roughly triple the change, which is one reason long through-bolts in aluminium structures lose more preload in the cold than short screws do.

### 7.9.3 Worked example 7.3: wing hinge-bracket bolts at 17 g

**Inputs.** Stowed wing 1.07 kg (`tcs.yaml`) on two hinge brackets, each with two M2.5 A286 bolts tightened to 0.50 N·m with $K = 0.20$ [ASSUMPTION; EXTENSION S1-X7-02]. Lateral 17 g limit (E-02). In-plane load: the whole wing's inertia on the four hinge-bracket bolts in shear, 178.4 N in total and 44.6 N per bolt. Out-of-plane load: half the wing on the two hinge brackets, the other half on the hold-down points of Chapter 6, which gives a tension of 22.3 N per bolt [ASSUMPTION: split].

**Results.** $P_{nom} = 1000$ N; $P_{min,sep} = 617.5$ N; $P_{min,slip} = 783.75$ N. Separation margin +13.0; bolt shear margin at ultimate +18.6 (shear capacity 1967 N); bearing stress at ultimate in a 2 mm bracket 20.1 MPa. The slip margin is −0.11 with $\mu = 0.10$ (coated surfaces) and +0.78 with $\mu = 0.20$ (bare faying surfaces).

**A second data point for the torque.** The vendor manual cited in §7.6 specifies 0.97 N·m (0.83 to 1.11 N·m) for M2.5 into a screw-lock helical-coil insert, a figure that includes the insert's prevailing torque [GOMSPACE-6U-MK2, §7.1; to be confirmed against the manual]. Preload is proportional to the torque left after the running torque is subtracted, so at that level the preload of this joint would be up to 0.97/0.50 = 1.9 times the value used here, and the slip margin on coated faces might close without masking. The example keeps 0.50 N·m until the manual has been read and the running torque of the chosen insert measured.

**Interpretation.** Small brackets on small screws are slip-limited: the friction of two M2.5 screws at their minimum preload barely exceeds the inertia of a one-kilogram wing at 17 g once the factors are applied. Masking the faying surfaces of the hinge brackets so that they meet bare (the conversion coating stays on the rest of the part) closes the margin. Electrical bonding across the joint, which the coating exists partly to provide, then goes through the bare faying surfaces and is checked by a bonding-resistance measurement at integration.

### 7.9.4 Worked example 7.4: staking a tall capacitor on the OBC board

**Inputs.** A radial-leaded capacitor of 2.0 g, CG 6 mm above its seat, on two 0.6 mm leads standing 3 mm off the board, 3.5 mm apart, at the centre of the OBC board of WE 6.1 [ASSUMPTION: component data]. 3σ board acceleration at the centre 39.3 g at 139.8 Hz (WE 6.1). Staking: two fillets, each 8 mm long with a 2 mm bonded width on the board, 8 mm apart; adhesive design allowable in shear and tension 5 MPa [ASSUMPTION: a conservative value for a staking compound; ECSS-E-HB-32-21 and coupon tests give the real value]. Factor on limit load 2.25 (Phase B ultimate with $K_{LD}$ 1.2 for the bond).

**Results.** The component's 3σ inertia force is $0.002 \times 39.3 \times 9.80665 = 0.771$ N. Unstaked, each lead carries half of it as a cantilever with a lever arm of 9 mm (stand-off plus CG height), a bending stress of 164 MPa at the 3σ peak in a copper-alloy lead. Staked, the bond carries the load in shear at 0.024 MPa and the overturning couple as a tension of 0.036 MPa in the fillets: margin +60 against the assumed allowable.

**Interpretation.** The adhesive has strength to spare. What staking buys is the removal of 164 MPa peaks of alternating bending from the leads, which in one minute per axis at 139.8 Hz see 8391 cycles at the board's first mode, plus higher-mode cycles. That stress level in a tinned copper lead is in the range where fatigue damage accumulates over a qualification-plus-flight exposure, so components of this kind are staked as a rule, and Chapter 9 shows how to count the damage with Miner's rule.

---

## Summary

A bolted joint works through its preload, and the preload of a torqued bolt is uncertain by ±25–35 % unless measured. NASA-STD-5020B and the ECSS fastener handbook treat the scatter explicitly with $P_{min}$ and $P_{max}$, add relaxation and temperature, and apply the factors of safety to the external loads. The stiffness factor $\phi$ and the load-introduction factor $n$ decide how much of an external tension reaches the bolt; for steel screws in aluminium it is about a tenth. On EOSAT-1 the imager's four M3 bolts do not separate (margin +1.23) and are strong enough (+0.91 on tension at ultimate), but the joint slips under the lateral 3σ load (−0.57), so two dowel pins take the shear and fix the imager's position. The preload changes by ±131.0 N between −20 °C and +60 °C. The wing hinge-bracket bolts close their slip margin only with bare faying surfaces. Staking a tall capacitor removes 160 MPa bending peaks from its leads.

---

## Problems

**7.1** Compute the preload range of an M3 A286 bolt tightened to 1.0 N·m with a nut factor between 0.15 and 0.25.
*Answer:* 1333–2222 N, ratio 1.67.

**7.2** A joint has $\phi = 0.2$ and $n = 0.5$. At what external tension does it separate, as a multiple of the preload?
*Answer:* $P_{t,sep} = P_p/(1 - 0.1) = 1.11\,P_p$.

**7.3** Check the thread stripping strength of an M3 thread in 6061-T6 with a 4.5 mm engagement, with and without a helical-coil insert (insert outer thread diameter 3.65 mm), against the breaking load of an A286 M3 bolt.
*Answer:* parent thread 6902 N (1.25 × bolt), with insert 8398 N (1.52 × bolt); bolt 5534 N.

**7.4** Recompute WE 7.1 with three bolts on the same 49.5 mm radius instead of four. Take the worst bolt as the one opposite a line through the other two. Is the joint acceptable?
*Answer:* tension 527 N and shear 148 N per bolt at limit; separation margin +0.19, slip margin −0.83. Not acceptable without pins, and marginal on separation.

**7.5** A titanium washer replaces the A286 washer in WE 7.2. How does the thermal preload change, and why?
*Answer:* ±112.8 N instead of ±131.0 N. The titanium washer expands less than the A286 bolt, which offsets part of the aluminium's larger expansion over the same grip.

**7.6** Explain why a joint that must not slip needs a separate check from one that carries shear in bearing, and why NASA-STD-5020B does not allow friction at ultimate load.
*Answer:* slip is a functional limit (alignment, loosening) at limit or yield load, while bearing is a strength limit at ultimate. Friction depends on a preload that may be lost at ultimate conditions, so strength must not rely on it.

**7.7** Write the bolt torque and locking specification for the imager joint for the integration procedure (with V1).
*Answer (outline):* fastener and insert part numbers and lots; dry assembly; measure running torque of each prevailing-torque insert and add it to the specified torque; final torque 1.2 N·m with the wrench tolerance used in the analysis; cross-pattern tightening in two passes; dowel pins installed before bolts; staking compound on heads after torque witness; record torque values and wrench identification.

**7.8** What torque would bring the nominal preload of the M3 A286 bolt to 65 % of its typical yield load with $K = 0.20$, and what would the maximum preload then be with $\Gamma = 35$ %?
*Answer:* 1.73 N·m for 2878 N nominal; maximum 3885 N, 88 % of the typical yield load before thread torsion is added. Too high without a calibrated, smaller variation.

---

## References

Sources are listed in full in `SOURCES.md`; keys used in this chapter:

- [ECSS-E-HB-32-21] ECSS, *Adhesive bonding handbook*, ECSS-E-HB-32-21A, 2011.
- [ECSS-E-HB-32-23] ECSS, *Threaded fasteners handbook*, ECSS-E-HB-32-23A Rev.1, 2023.
- [ECSS-E-ST-32-10] ECSS, *Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 2019.
- [ECSS-Q-ST-70-46] ECSS, *Requirements for manufacturing and procurement of threaded fasteners*, ECSS-Q-ST-70-46C Rev.1, 2009.
- [GOMSPACE-6U-MK2] GomSpace, *NanoStructure 6U Mk2* manual, §7.1 (torque values, locking).
- [NASA-RP-1228] R. T. Barrett, *Fastener Design Manual*, NASA RP-1228, 1990.
- [NASA-STD-5020] NASA, *Requirements for Threaded Fastening Systems in Spaceflight Hardware*, NASA-STD-5020B, 2021.
- [NASA-TM-106943] J. A. Chambers, *Preloaded Joint Analysis Methodology for Space Flight Systems*, NASA TM-106943, 1995.
