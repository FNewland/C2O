# EOSAT-1 extension proposal from Chapter 7 (for the editor)

## X8 (proposed) — Battery exterior emittance and radiative coupling

**Proposed value.** BPX exterior hemispherical emittance 0.80 [ASSUMPTION: typical of anodised/painted aluminium and
PCB surfaces; the BPX datasheet gives no finish], area 0.0307 m² from the datasheet envelope 93 × 86 × 41 mm, giving a
battery–structure radiative coupling (εA)_eff ≈ 0.0245 m² (enclosure much larger than the battery).

**Reasoning.** `tcs.yaml network.radiative` has no battery coupling, so the model's battery loses heat by conduction only
(0.30 W/K). The physical radiative path is 0.123 W/K at the battery's temperature (41 % of the conduction). With it, the
cold-season load-shed heater duty rises from 53.6 % to 68.9 % in the book's network (finding S2-DR-51, provisional).

**Consistency.** Not added to the configuration by this volume. If the recommended low-emittance finish (ε ≈ 0.05) is
adopted, the coupling becomes ≈ 0.0015 m² and the duty returns to ≈ 53 %.
