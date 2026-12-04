# Appendix F — Open Data: Where to Get It and How to Cite It

Every environment number in this volume can be reproduced from data and software a reader can obtain free. This appendix lists the sources the analysis scripts use, what each provides, the access conditions and the citation to use. Keys refer to SOURCES.md. Several services need a free registration or a usage agreement; none needs payment. Files the scripts cache are stored under `analysis/data/` with the date of download, so a reader can rerun the book's numbers before refreshing the data.

**Table F.1** — Open environment data and software used by the volume.

| Source | What it provides | Access | Cite as | Used in |
|---|---|---|---|---|
| NOAA SWPC solar-cycle progression | Observed and predicted monthly sunspot number and F10.7 for Cycle 25, with quartile bands, as JSON | Open, no registration | [SWPC-CYCLE] | Ch. 1, 10, 14 |
| NOAA SWPC space-weather scales | Definitions of G, S, R levels and their effects | Open | [SWPC-SCALES] | Ch. 1, 13, 16 |
| Natural Resources Canada | Daily observed and adjusted F10.7 from Penticton (fluxtable) | Open | [NRCAN-F107] | Ch. 1, 16 |
| GFZ Potsdam Kp service | Kp, ap, Ap, sunspot number and F10.7 since 1932 in one file, CC BY 4.0 | Open | [GFZ-KP] and Matzka et al. (2021) | Ch. 1, 13, 14, 16 |
| CelesTrak space-weather files | Combined F10.7 and Ap files formatted for drag software | Open | [CELESTRAK-SW] | Ch. 14 |
| NOAA NCEI IGRF | IGRF-14 coefficient file and calculators | Open | [NOAA-IGRF]; [ALKEN2021] for the formulation | Ch. 2, 4, 13 |
| NOAA NCEI WMM | WMM2025 coefficients and technical report | Open | [WMM2025] | Ch. 13 |
| IRBEM library | Magnetic coordinates, field models, AE-8/AP-8 fluxes (LGPL) | Open source | [IRBEM] | Ch. 2, 3, 6, 9 |
| SpacePy | Python access to IRBEM and coordinate tools | Open source | [SPACEPY] | Ch. 2, 3 |
| AFRL IRENE (AE9/AP9/SPM) | Statistical trapped-particle and plasma model | Free account; distribution unlimited | [IRENE]; [GINET2013] as further reading | Ch. 3, 6 |
| SPENVIS | Web runs of trapped, solar, GCR, dose, SEE, charging and MMOD models; ECSS text online | Free registration | [SPENVIS] | Ch. 6, 15, App. C |
| OMERE | Desktop freeware for dose–depth, SEE rates, solar-cell degradation, AO | Free download | [OMERE] | Ch. 6, 7, 8 |
| CRÈME | GCR and SEP LET spectra and SEE rates | Free account and EULA | [CREME] | Ch. 4, 7 |
| NIST ESTAR/PSTAR/ASTAR | Stopping powers and CSDA ranges | Open | [NIST-STAR] | Ch. 5, 6, 7, 9 |
| NRLMSIS 2.x via pymsis | Neutral density and composition (MSIS2 code under NRL's non-commercial licence) | Open source wrapper | [EMMERT2021], [PYMSIS] | Ch. 10, 13, 14 |
| IRI | Ionospheric electron density and temperature | Open | [BILITZA2022] | Ch. 9 |
| NASA GSFC outgassing database | ASTM E595 TML, CVCM, WVR for space materials | Open | [GSFC-OUTGAS] | Ch. 11 |
| NASA GSFC Radiation Effects and Analysis Group | Radiation test reports and database | Open | [GSFC-REAG] | Ch. 7, 8 |
| NASA ORDEM 3.x | Debris flux model, 10 µm to 1 m | Free software usage agreement | [ORDEM] | Ch. 15 |
| ESA Space Debris User Portal | MASTER-8, DRAMA | Free registration and licence | [ESA-SDUP] | Ch. 14, 15 |
| ESA Space Environment Report | Annual statistics of the orbital population | Open | [ESA-SER2025] | Ch. 15 |

## F.1 Notes on use

**Solar and geomagnetic indices.** Use observed F10.7 for NRLMSIS and adjusted F10.7 for comparing solar output across seasons. When a prediction is needed, take the SWPC JSON product and record its download date, because the prediction is revised monthly. For historical analogues, the GFZ file gives Kp, ap and F10.7 together and is the most convenient single source; quote the GFZ licence (CC BY 4.0) with the data.

**IGRF.** Use the coefficient file rather than a calculator for anything computed along an orbit, and record the generation (IGRF-14) and the epoch. Check an implementation against a second one before trusting it; Chapter 13 compares the book's synthesis with `ppigrf`.

**Trapped particles.** AE-8 and AP-8 are redistributable through IRBEM and are the models this volume's scripts run. AE9/AP9 must be run by each user after obtaining an AFRL account, and their outputs can be quoted with the model version and the percentile but the software cannot be redistributed. State the model, its solar-cycle variant or percentile, and the orbit sampling for every fluence quoted.

**Web tools.** SPENVIS, CRÈME and the ESA portal keep project files on their servers. Export the input deck with the results and keep both with the analysis; Appendix C's validation cases are defined that way.

**Debris models.** ORDEM and MASTER results depend on the epoch and population version. Record both, the orbit or orbit band entered and the size threshold, and say whether the flux is directional or for a randomly tumbling plate.

**Citation format.** Cite a dataset by its producer, title, version or access date and URL, as in SOURCES.md; cite the model paper as well when one exists (for example GFZ Kp with Matzka et al. 2021, NRLMSIS 2.0 with Emmert et al. 2021). For software, cite the version used; the NUMBERS files record the versions of numpy, sgp4 and pymsis the scripts ran with.
