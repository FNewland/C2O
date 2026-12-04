# EOSAT-1 extension values proposed in Chapter 4 (for the editor)

**X-ch04-1 (proposed; editor to assign an X number) — interior radiative properties for the enclosure model.** Inner faces of body panels and internal hardware ε = 0.85 (black-anodised / solder-masked interiors); inner face of the −Z radiator ε = 0.05 (vapour-deposited aluminium, as `tcs.yaml` describes it); internal hardware lumped as a box 10 mm inside each wall (sensitivity 5 and 20 mm). [ASSUMPTION in all three; no EOSAT-1 source defines them.]

Consistency with the configuration: the configured panel-to-structure couplings (0.03/0.015/0.01 m²) are 55–78 % of the enclosure values, i.e. they correspond to an interior emittance of 0.57–0.71, which the book accepts as engineering estimates. The configured −Z coupling (0.003 m²) corresponds to an inner emittance of 0.20, four times the coupling a VDA back gives (0.0008 m²): finding S2-DR-04 (provisional). No configured value is changed.

Geometry assumption for the wing–body exchange (Chapter 4, WE4.3): wing root at the centre of the ±Y face with no hinge stand-off (`geometry.yaml` gives panel size and drive axis only).
