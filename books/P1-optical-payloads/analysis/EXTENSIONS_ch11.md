# EXTENSIONS proposed in Chapter 11 (for the editor to merge into EOSAT1_EXTENSIONS.md)

Pass 1, 2026-12-01.

| ID (provisional) | Item | Proposed value | Status | Basis |
|---|---|---|---|---|
| X-10 | Definition of the 4 MiB courseware image (open question Q6) | A four-band 300 m aggregate (9 x 9 binning, 910 px across, 16-bit samples) of 576 binned lines, 150 km x 273 km; alternative definition a 836 x 836 px full-resolution crop (27.9 km square). `image_size_mb` unchanged | EXTENSION (proposal for Q6) | Ch. 11 Table 11.1 |
| X-11 | Default compression mode | CCSDS 123 near-lossless with absolute error limit 1 DN (about 0.4 x read noise): ratio about 2.8 over ocean, 1.9 over land, 4.6 over saturated cloud; SNR loss 0.26 % at 443 nm, 1.17 % at 865 nm. Larger limits for quick-look products only | EXTENSION, proposed change to manual 06 §2.3 and the simulator's scene ratio model (P1-DR-38) | Ch. 11 WE 11.1 |
| X-12 | Payload data interface | SpaceWire at >= 120 Mbit/s for packed 12-bit samples (200 Mbit/s link suggested) | EXTENSION | Ch. 11 §11.1.2; ECSS-E-ST-50-12; SIMERA-TS100 offers SpaceWire |
| A-11 | Image-product packetisation (analysis assumption, S7 owns) | 1024-octet packet data field, 10-octet secondary header, CFDP 2-octet entity IDs and sequence number, 32-bit offsets: 3.00 % overhead | ASSUMPTION | Ch. 11 WE 11.2 |
