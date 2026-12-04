# P1 — EOSAT-1 extension changes from Chapter 6 (pass 1, for the editor)

## X-08 Dynamic-range policy — correction of the saturation multiple

**Current text (EOSAT1_EXTENSIONS.md X-08).** "saturation accepted above about 2.7 × Ltyp(443) on clouds and
bright land"; "radiances above about 2.7 × Ltyp at 443 nm (and lower multiples in the other bands) saturate";
"Ltyp-class ocean radiances use 20–45 % of full well".

**Finding.** 2.69 is the IOCCG Lmax signal expressed in full wells at 443 nm (`NUMBERS.md` H3 "Lmax / full
well"), not a multiple of Ltyp. Computed in `ch06_radiometry.py` block R4, the saturation radiance at the
4.098 ms dwell is 246.9 / 75.6 / 76.8 / 88.1 W m⁻² µm⁻¹ sr⁻¹, i.e. **3.52 / 2.23 / 4.80 / 19.57 × Ltyp** at
443/560/665/865 nm, and 2.44 / 1.45 / 2.02 / 5.50 × IOCCG-13 Lhigh. Well fill at Ltyp is 28.4 / 44.9 / 20.8 /
5.1 %, so "20–45 %" holds for the visible bands only.

**Proposed replacement text.** "Linear to full well at Ltyp-class radiances (well fill 21–45 % in the visible,
5 % at 865 nm). Saturation at the nominal dwell occurs above 3.5 / 2.2 / 4.8 / 19.6 × Ltyp (443/560/665/865 nm);
no band saturates below IOCCG-13 Lhigh (margin ≥ 1.45), all bands saturate at Lmax (2.7–8.5 full wells)."

**Consistency.** No config value changes; open question Q3 stands.
