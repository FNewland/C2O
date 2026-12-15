# Chapter 11 — The Payload Data Chain and Compression

> **Recommended background.** Chapter 2 (line rate and strip geometry), Chapter 5 (readout electronics and the ADC), Chapter 6 (noise model) and Chapter 9 (aggregation by product). The downlink side is O1 *Spacecraft Mission Operations*, Chapter 8 (planning and the daily data budget), and the volumes on data handling (S6, S7) and communications (S8). The compression standards are CCSDS 121.0, 122.0 and 123.0 [CCSDS-121], [CCSDS-122], [CCSDS-123]; packets and files follow CCSDS 133.0 and 727.0 [CCSDS-133], [CCSDS-727].

EOSAT-1's focal plane produces 95.9 Mbit/s while it images. Its best downlink rung carries 128 kbit/s, about 750 times less, and only when a ground station sees the spacecraft above 10° of elevation. Every design decision in the payload data chain, from the bit depth of the converter to the definition of an image product, is a decision about how to move information across that gap without losing what the user needs.

This chapter follows the data from the focal plane to the ground. It sizes the raw rate and the frame, explains the three CCSDS compression standards and what each does with a multispectral ocean scene, measures compression ratios on synthetic EOSAT-1 scenes built from the instrument's own noise model, packetises the result, and closes the daily data budget against the contact statistics of O1. It also reconciles the 4 MB image of EOSAT-1's courseware with the 100.66 MB frame its focal plane would produce, and proposes what the 4 MB should mean.

## Learning outcomes

By the end of this chapter you will be able to:

1. Size raw data rate, frame size and daily data volume from the imaging geometry.
2. Explain CCSDS 121, 122 and 123 compression and choose between lossless, near-lossless and lossy coding for a product.
3. Estimate the compression ratio of a scene from its noise and structure, and check it with a working coder.
4. Packetise image products as space packets and CFDP files and size the overheads.
5. Close a data-volume budget against storage and contact capacity, and define products that fit it.

---

## 11.1 From focal plane to mass memory

### 11.1.1 Readout, ADC and formatting

EOSAT-1's focal plane carries four linear arrays of 8192 pixels, one per band (X-03), read once per line period. At the configured line rate of 244 Hz each array delivers 1.999 Mpx s⁻¹ and the four together 7.995 Mpx s⁻¹. Each sample is digitised to 12 bits (`payload.yaml: bits_per_pixel`), so the raw rate is

$$R_{raw} = N_{px}\,N_b\,n_{bit}\,f_{line} = 8192 \times 4 \times 12 \times 244 = 95.9\ \mathrm{Mbit\,s^{-1}}$$

which reproduces the configuration's `data_rate_mbps: 96` (H2). At the velocity-matched line rate of 210.9 Hz for 513 km the rate would be 82.9 Mbit/s. The payload manual gives "~40 Mbps" raw (manual 06 §2), a figure that matches neither; `NUMBERS.md` records the discrepancy, and this chapter uses the value the geometry implies.

A line of all four bands is 49 152 bytes when the 12-bit samples are packed. A capture of 2048 lines, the default of `PAYLOAD_CAPTURE`, takes 8.4 s, covers a strip of 59.1 km along track and produces a raw frame of 100.66 MB (H2), which equals the 100.7 MB in the `payload.yaml` comment.

The formatter adds a line header (line counter, time tag, band identifier) and may pad samples to 16-bit words, which simplifies every later stage at the cost of a third more bits: 127.9 Mbit/s instead of 95.9. Whether to pack is a decision for the interface, considered next.

### 11.1.2 The payload data interface

The interface from the payload to the mass memory must carry the raw rate with margin. SpaceWire, defined for space use in ECSS-E-ST-50-12 [ECSS-E-ST-50-12], is the standard that agency instruments use, and the TriScape100 analogue offers it as an option beside LVDS [SIMERA-TS100]. For catalogue CubeSat cameras it is not the default: the public datasheet of a sister product lists an LVDS link with the vendor's own protocol as standard and SpaceWire as an option [SIMERA-MS100], and the payload computers and transmitters on sale accept different links again. The camera and the unit that takes its data are therefore chosen as a pair (Chapter 1 §1.5.5). This section sizes a SpaceWire link; the same rate argument applies to any other. A SpaceWire data character carries 8 bits of data in 10 bits on the link (a parity bit and a data/control flag are added), so the link rate must be at least 10/8 of the data rate: 119.9 Mbit/s for packed samples or 159.9 Mbit/s for 16-bit words, before packet headers and flow-control characters. A link running at 200 Mbit/s carries either with margin.

*[Source: ECSS-E-ST-50-12 (SpaceWire links and data characters); SIMERA-TS100 (LVDS or SpaceWire interface); analysis/ch11_data_chain.py section A]*

The interface has to carry the rate only while imaging, during the 8.4 s of a default capture. The rate sizes the interface and the memory write speed; the volume sizes the memory capacity and the downlink.

Figure 11.1 summarises the chain and the rate at each stage.

![Figure 11.1](figures/out/fig_P1_11_1_data_chain.png)

**Figure 11.1** — EOSAT-1's payload data chain. The rate falls by a factor of about 750 between the focal plane and the HIGH downlink rung; compression, storage and product definition bridge the gap.

*[Source: analysis/ch11_data_chain.py section A; payload.yaml; ttc.yaml]*

### 11.1.3 Time tags and ancillary data

An image without its time and attitude cannot be geolocated, and an image without its instrument state cannot be calibrated. Each line, or each block of lines, therefore needs a time tag from the on-board clock, and each product needs the ancillary data that the ground processor will use: the spacecraft position and attitude during the capture, the detector and lens temperatures, the integration time and gain per band, the compression algorithm and error limit, and the calibration-mode flags. EOSAT-1's clock drifts by 12 ppm (about 1.04 s a day) between corrections (series baseline), and at a ground speed of 7.04 km s⁻¹ a timing error of 1 ms moves the image 7.0 m along track, a fifth of a pixel. Time tags must therefore come from the disciplined on-board time and must record which correction was in force; S6 and S7 own the clock and the time-correlation chain, and Chapter 14 uses the result to check geolocation.

The ancillary data are small (a few kilobytes per product) but they are the part of the product that is hardest to recover if lost, so they belong in the product file itself, protected by the same CRC, and not only in separate housekeeping that may be dumped on another pass. A product format that keeps the ancillary data, the calibration state and the image together is also what an outside user needs (Section 11.6).

---

## 11.2 Data rate and volume

### 11.2.1 EOSAT-1's 4 MB image and the 100.66 MB frame

The simulator and the courseware treat one image as 4 MB (`payload.yaml: image_size_mb: 4.0`, treated as 4 MiB by the TT&C model and by O1). The `payload.yaml` comment explains the choice: at the earlier 800 MB size no downlink plan containing a single image could close, and at 4 MB one image costs about one good pass of contact, which is the arithmetic the pass-planning lesson rests on. The same comment records that the focal-plane geometry implies a raw frame 24 times larger, and calls the 4 MB a courseware abstraction.

The two numbers can be reconciled by asking what a 4 MiB product could be. Table 11.1 lists four candidates.

**Table 11.1** — What fits in 4 MiB (4 194 304 bytes) from EOSAT-1's focal plane.

| Product | Sampling | Bits per sample | Size on the ground |
|---|---|---|---|
| Full-resolution strip, full swath | 33.4 m × 28.9 m, 8192 px | 12 | 85.3 lines, a strip 2.46 km long |
| Full-resolution square crop | 33.4 m, 836 × 836 px | 12 | 27.9 km × 27.9 km |
| 300 m aggregate, full swath | 9 × 9 binning, 910 px | 16 | 576 lines of 260 m, 150 km × 273 km |
| 1 km aggregate, full swath | 30 × 30 binning, 273 px | 16 | 1920 lines of 866 m, 1663 km × 273 km |

*[Source: analysis/ch11_data_chain.py section D]*

Aggregated samples are stored at 16 bits because averaging 81 samples increases the useful precision: the noise of the aggregate is nine times smaller than the noise of one sample, and a 12-bit word would quantise it coarsely. A binned line spans 260 m along track, shorter than its 300 m width, because the 244 Hz line rate oversamples along track by 1.157 (H2).

The table suggests a resolution of open question Q6. Defined as a 300 m, four-band aggregate of 150 km by 273 km, the 4 MiB image becomes a physical product that the instrument produces and an ocean-colour user wants: it is close to the IOCCG coastal resolution target, and Chapter 9 showed that at 300 m EOSAT-1 reaches SNR 933, 1183, 791 and 355 in its four bands. The pass-planning lesson of O1 is unchanged, because the product is still 4 MiB. What changes is that the simulator's image becomes a description of a product a user could order.

### 11.2.2 Storage

The 20 000 MB store (`payload.yaml: total_storage_mb`) holds 5000 courseware images but only 199 raw frames. One raw frame per orbit, 15.24 a day, would generate 1534 MB a day and fill the store in 13.0 days. The configuration comment notes that the store was deliberately left at 20 000 MB when the image shrank, so that the downlink binds before the storage does. For the physical frame that remains true, by a margin Section 11.5 quantifies.

---

## 11.3 Compression

### 11.3.1 Entropy, prediction and transforms

Lossless compression removes redundancy and leaves the information intact. The information in an image sample, in the sense of the shortest code that can represent it, is bounded below by the entropy of whatever part of the sample cannot be predicted from the samples already coded. Image compressors therefore work in two stages: a decorrelator that removes the predictable part (by prediction from neighbours or by a transform), and an entropy coder that codes what is left in close to its entropy.

For a noisy instrument the unpredictable part has a floor: the noise. No predictor can anticipate photon shot noise or read noise, so a sample whose noise is $\sigma$ DN carries at least the entropy of that noise. For Gaussian noise quantised at 1 DN, the entropy of a prediction residual with standard deviation $\sigma_r$ is close to

$$H \approx \log_2\left(\sigma_r\sqrt{2\pi e}\right)$$

bits per sample. Over a uniform ocean, EOSAT-1's noise at Ltyp is 11.2, 14.0, 9.7 and 5.3 DN in the four bands (Chapter 6's model at 9.77 e⁻ per DN). Even a perfect predictor leaves residuals at least that large, and a predictor built from noisy neighbours leaves more: a unit-delay predictor, which predicts each sample by the previous one, leaves $\sigma_r = \sqrt{2}\,\sigma$. The compression ratio of an ocean-colour instrument therefore depends far more on its SNR than on the scene.

### 11.3.2 CCSDS 121: adaptive Rice coding

CCSDS 121.0-B-3 specifies a lossless coder built from a preprocessor and an adaptive entropy coder [CCSDS-121]. The preprocessor predicts each sample (the unit-delay predictor is the default) and maps the signed residual to a non-negative integer. The coder takes blocks of $J$ mapped residuals and, for each block, selects the option that codes it in the fewest bits: a split-sample option that sends the $k$ least significant bits of each residual uncoded and the rest as a unary code (Rice coding, with $k$ chosen per block), a zero-block option for runs of zeros, a second-extension option for very small residuals, or no compression. A short identifier in front of each block names the option. The coder is simple enough to run in hardware at the focal-plane rate, and it adapts block by block to changes in the scene.

*[Source: CCSDS-121 (adaptive entropy coder, preprocessor, block options); LIBAEC (open implementation)]*

The open library libaec implements the standard and is the natural tool for exercises [LIBAEC]. This chapter's analysis uses a simplified coder written for the purpose (split-sample options with $k$ from 0 to 10 and the no-compression option, blocks of 16 samples and a 4-bit identifier), which produces real code lengths and so gives a second estimate beside the entropy.

### 11.3.3 CCSDS 122: wavelet image coding

CCSDS 122.0-B-2 compresses one image band by a three-level two-dimensional discrete wavelet transform followed by a bit-plane encoder [CCSDS-122]. The 9/7 wavelet is available in an integer form, which allows lossless coding, and a floating-point form, which does not. The bit-plane encoder codes the transform coefficients from the most significant bit plane down, so the output stream is embedded: cutting it at any point gives a lower-quality image, which makes rate control simple and lets a product be sent at a chosen size.

*[Source: CCSDS-122 (three-level 9/7 DWT, integer and float; bit-plane encoder; embedded output)]*

CCSDS 122 is designed for single-band images with spatial structure. Over a noise-limited ocean scene its transform concentrates little energy, because there is little structure to concentrate, and its lossy modes discard high-frequency content that, in an ocean-colour band, is mostly noise but partly the sharp edge of a front. For EOSAT-1 it is the right choice for quick-look images of land and cloud and the wrong one for science data over water.

### 11.3.4 CCSDS 123: multispectral prediction and near-lossless coding

CCSDS 123.0-B-2 is designed for multispectral and hyperspectral images [CCSDS-123]. Its predictor estimates each sample from neighbouring samples in the same band and in previous bands, with weights that adapt as the image is coded, and it supports three entropy coders: a sample-adaptive coder, a hybrid coder, and the block-adaptive coder of CCSDS 121. Issue 2 added near-lossless coding: the user sets an absolute or relative error limit, the prediction residual is quantised so that no reconstructed sample differs from the original by more than that limit, and the predictor works from the reconstructed values so that the errors do not accumulate [CCSDS-123], [KIELY2018]. The Green Book explains the parameter choices [CCSDS-120.2G], and Blanes and co-authors show how strongly the result depends on them [BLANES2019].

*[Source: CCSDS-123 (adaptive predictor, error limits, three coders); KIELY2018 (near-lossless rationale); CCSDS-120.2G; BLANES2019 (parameter tuning)]*

EOSAT-1's simulator defaults to CCSDS 123 (`compression_algorithm = 3`, `PAYLOAD_SET_COMPRESSION`) and lets the operator override the ratio between 1.0 and 4.0. The question for the payload engineer is what ratio the physics allows.

### 11.3.5 What ratio to expect over ocean, coast and cloud

#### Worked Example 11.1 — Compression ratios of synthetic EOSAT-1 scenes

**Inputs.** The instrument model of Chapters 5 and 6: signal per unit radiance per band (X-02, X-04, X-05, X-06), read noise 25 e⁻, dark 200 e⁻ s⁻¹, full well 40 000 e⁻, 9.77 e⁻ per DN, 12-bit samples, 4.098 ms dwell (X-07). Four synthetic scenes of 256 lines by 1024 pixels in four bands, generated with a fixed random seed:

- *open ocean*: Ltyp in every band with a smooth 0.5 % mesoscale structure;
- *ocean front*: the same, with a 1 % step at 443 nm across a meandering front (the Chapter 9 case);
- *coast and land*: half of the scene textured land with reflectance 0.03–0.5, a vegetation-like spectral shape and fine texture;
- *broken cloud*: 60 % cloud at 0.8–1.0 of Lmax, which saturates (X-08), over the ocean scene.

**Method.** Code each scene four ways: (i) the zeroth-order entropy of unit-delay residuals; (ii) the bits produced by the simplified CCSDS 121 coder on the same residuals; (iii) the entropy of residuals from a 3-D predictor (mean of the west and north neighbours, with the previous band's prediction error subtracted where that lowers the residual variance), a crude stand-in for CCSDS 123's adaptive predictor; (iv) closed-loop near-lossless coding with a north-neighbour predictor and error limits $m$ = 0, 1, 2, 4, 8 DN. Ratio = 12 bits / bits per sample.

**Result.** Table 11.2.

**Table 11.2** — Lossless compression of synthetic EOSAT-1 scenes (bits per sample and ratio for 12-bit samples, mean of four bands).

| Scene | Unit-delay entropy (bits) | CCSDS 121-type coder (bits) | 3-D predictor entropy (bits) | Ratio, 121-type | Ratio, 3-D |
|---|---|---|---|---|---|
| Open ocean | 5.79 | 6.10 | 5.58 | 1.97 | 2.15 |
| Ocean front | 5.79 | 6.10 | 5.58 | 1.97 | 2.15 |
| Coast and land | 7.68 | 7.69 | 7.22 | 1.56 | 1.66 |
| Broken cloud | 3.29 | 4.19 | 3.50 | 2.87 | 3.43 |

*[Source: analysis/ch11_data_chain.py section C]*

**Sanity check.** For the open-ocean scene the unit-delay entropy per band (6.04, 6.35, 5.82 and 4.95 bits) equals the Gaussian closed form for $\sigma_r = \sqrt{2}\,\sigma$ to the second decimal in every band. The simplified Rice coder costs 0.31 bits per sample more than the entropy over the ocean, the expected overhead of a block code with a per-block identifier; over cloud its overhead is larger (0.90 bits) because the identifier and the unary bit are a larger share of very short codes, and the zero-block and second-extension options that the full standard provides for exactly this case are omitted from the simplified coder.

The ocean front compresses exactly as the open ocean does: a 1 % step in one band is invisible to a compressor working against 11 DN of noise. Land compresses worst of the four, because its texture is real structure that no predictor anticipates and because its larger signal brings larger shot noise. Cloud compresses best, because 60 % of its samples are saturated at 4095 DN and therefore perfectly predictable; in an ocean-colour instrument with an accepted saturation policy (X-08), cloud is cheap to store and of no science value.

![Figure 11.2](figures/out/fig_P1_11_2_rate_distortion.png)

**Figure 11.2** — Bits per sample against the near-lossless error limit $m$ for the four synthetic scenes, closed-loop prediction from the north neighbour. The right axis gives the equivalent compression ratio. The dotted line marks the read noise, 2.56 DN.

*[Source: analysis/ch11_data_chain.py section C]*

Near-lossless coding changes the picture (Figure 11.2). Allowing each sample to differ from the original by at most $m$ DN quantises the residual in steps of $2m+1$, which removes about $\log_2(2m+1)$ bits per sample when the residual is much larger than the step. Over the open ocean the north-predictor ratio rises from 2.03 (lossless) to 2.76 at $m = 1$, 3.32 at $m = 2$, 4.29 at $m = 4$ and 6.06 at $m = 8$.

What the error costs is set against the noise already present. The near-lossless error is close to uniform in $[-m, m]$, with root-mean-square values of 0.82, 1.41, 2.58 and 4.88 DN for $m$ = 1, 2, 4 and 8. Added in quadrature to the 443 nm noise of 11.2 DN, $m = 1$ lowers the SNR by 0.26 % and $m = 2$ by 0.79 %; in the weaker 865 nm band (5.3 DN) the losses are 1.17 % and 3.39 %. At $m = 8$ the 865 nm SNR falls by 26.5 %. An error limit of about half the read noise, 1.28 DN, rounds to $m = 1$ and gives a ratio 1.36 times the lossless value for a quarter-per-cent SNR loss in the blue.

*[Source: analysis/ch11_data_chain.py sections C and P]*

> **Design-review finding P1-DR-14 — stated compression ratios exceed what lossless coding allows.**
> *Observation.* The payload manual (06 §2.3) quotes 6:1 to 8:1 over open ocean and 2:1 to 8:1 overall; the simulator's scene model gives 3.5 over the ocean ($4.0 - 2.5 \times 0.2$ in `payload_basic.py`); the `payload.yaml` comment quotes 1.5 to 4.0 for CCSDS 123. The analysis above gives about 2.0 to 2.2 for lossless coding of an ocean scene, 1.6 to 1.7 for coast and land, and up to 3.4 for saturated cloud. 3.5 over the ocean corresponds to a near-lossless error limit between 2 and 4 DN; 6 to 8 needs about 8 DN, which costs a quarter of the 865 nm SNR.
> *Options.* (a) Keep the simulator's numbers and relabel the default mode as near-lossless with a stated error limit. (b) Set the default to near-lossless with $m = 1$ (ratio about 2.8 over ocean, 0.26 % SNR loss at 443 nm) and correct the manual's scene table to the analysed values. (c) Use lossless coding for the science bands and allow larger error limits only for quick-look products.
> *Recommendation.* (b), with (c) for quick-looks. The manual table and the simulator's scene model belong to the owner; P1 supplies Table 11.2 as the basis.

---

## 11.4 Packets and files

### 11.4.1 Space packets

On board and on the ground, image products move as CCSDS space packets [CCSDS-133]. A packet has a 6-octet primary header (version, type, secondary-header flag, application process identifier, sequence flags and count, and data length) followed by a packet data field of up to 65 536 octets, which may begin with a secondary header. EOSAT-1's housekeeping uses the PUS services of ECSS-E-ST-70-41C [ECSS-E-ST-70-41], whose telemetry packets carry a secondary header with service type, subtype and time (O1 Chapter 3). The packet length used for image data is a trade between header overhead (favouring long packets) and the cost of a lost packet (favouring short ones); S7 owns the decision.

*[Source: CCSDS-133 (primary header and packet data field)]*

### 11.4.2 CFDP and large-data transfer

An image product is a file, and the CCSDS File Delivery Protocol transfers files between the spacecraft and the ground [CCSDS-727]. A CFDP transaction opens with a metadata PDU (file name and size), carries the file in file-data PDUs, each with a header and the offset of its segment in the file, and closes with an end-of-file PDU carrying a checksum. In acknowledged mode the receiver reports missing segments and the sender retransmits only those, which is what makes the transfer of a large file over several passes practical. EOSAT-1's large-data transfer, started by `PAYLOAD_INITIATE_TRANSFER` and flown in COM-012 (O1 Chapter 15), plays this role in the simulator; each product also carries a CRC-32 over its contents (manual 06 §4).

*[Source: CCSDS-727 (metadata, file-data and EOF PDUs; acknowledged mode); manual 06 §4 (CRC-32)]*

#### Worked Example 11.2 — Packet and CFDP overhead for a 25 MB product

**Inputs.** Product size 25 MB; space-packet primary header 6 octets [CCSDS-133]; packet data field 1024 octets (assumption); secondary header 10 octets (assumption, a PUS-C-style header); CFDP fixed PDU header 4 octets plus source entity identifier, transaction sequence number and destination entity identifier of 2 octets each (assumption on field lengths) [CCSDS-727]; file-data segment offset 4 octets.

**Method.** File data per packet = 1024 − 10 − 4 − 6 − 4 octets; number of packets = product size / file data per packet, rounded up; total = packets × (6 + 1024).

**Result.** Each packet carries 1000 octets of file data, so the product needs 25 000 packets and 25.75 MB on the link: an overhead of 3.00 %. At the HIGH rung the packets take 1609 s of channel time; the mission planner's 20 % protocol allowance (O1 Chapter 8) budgets 1953 s for the same product.

**Sanity check.** Thirty octets of headers in every 1030 are 2.9 % of the packet and 3.0 % of the file data; the metadata and end-of-file PDUs add three packets out of 25 000. Without any headers the product would take 1562.5 s, so the planner's allowance provides 390.6 s of extra channel time, and the packet layer uses 12 % of it (46.5 s). The rest is left for transfer frames, coding, retransmission and link set-up, which S7 and S8 own.

Figure 11.3 shows the nesting.

![Figure 11.3](figures/out/fig_P1_11_3_packets.png)

**Figure 11.3** — Nesting of an image product in CFDP file-data PDUs and space packets, with the field lengths assumed in Worked Example 11.2.

*[Source: analysis/ch11_data_chain.py section F; CCSDS-133; CCSDS-727]*

---

## 11.5 Closing the data budget

The data budget compares what the payload generates with what the downlink returns. O1 Chapter 8 gives the contact side for EOSAT-1's five stations: 51.5 passes a day, of which 42.5 reach 10° and can use the HIGH rung, about 5.6 hours of contact a day with overlaps counted once, and a standard routine day with two images and eight dumps of one 4 MiB product each.

#### Worked Example 11.3 — How many strips a day can EOSAT-1 return?

**Inputs.** Raw frame 100.66 MB (H2); HIGH rung 128 kbit/s with the planner's 0.8 allowance (`ttc.yaml`, O1 Chapter 8); three capacity cases: the O1 standard day (8 × 4 MiB), one 4 MiB dump on every pass reaching 10° (42.5 a day, O1 NUMBER_LOG), and an upper bound with all 5.6 hours of daily contact at HIGH; compression ratios from Worked Example 11.1 for open ocean (lossless 3-D, 2.15; near-lossless $m = 1$, 2.76).

**Method.** Daily capacity in bytes divided by the frame size, then multiplied by the compression ratio.

**Result.** Table 11.3. The standard day returns a third of one raw frame. Using every 10° pass gives 1.77 raw frames a day, 3.6 with lossless and 4.9 with near-lossless compression. Even the upper bound returns only 2.56 raw frames a day (5.3 lossless, 7.1 near-lossless). One raw frame takes 2.18 h of effective contact. A payload capturing one frame per orbit would generate 5.9 times the upper-bound capacity.

**Table 11.3** — Daily data budget for 2048-line, 59.1 km strips (100.66 MB raw).

| Capacity case | MB per day | Raw strips | Strips, lossless (2.15) | Strips, near-lossless $m=1$ (2.76) |
|---|---|---|---|---|
| O1 standard day (8 × 4 MiB) | 33.6 | 0.33 | 0.68 | 0.92 |
| One 4 MiB dump on every ≥ 10° pass | 178.3 | 1.77 | 3.63 | 4.90 |
| All 5.6 h of contact at HIGH (bound) | 258.0 | 2.56 | 5.25 | 7.09 |

*[Source: analysis/ch11_data_chain.py section E; contact statistics from O1 Chapter 8 and NUMBER_LOG]*

**Sanity check.** 5.6 h × 3600 s × 128 000 bit/s × 0.8 / 8 = 258.0 MB; dividing by 100.66 MB gives 2.56. The O1 standard day's 8 × 4 MiB is 33.6 MB.

Figure 11.4 sets the three capacity cases against the volume a one-frame-per-orbit payload would generate.

![Figure 11.4](figures/out/fig_P1_11_4_data_budget.png)

**Figure 11.4** — EOSAT-1's daily data budget: downlink capacity in three cases against the volume generated by one raw frame per orbit, on a logarithmic scale. The dashed line is one raw 2048-line frame.

*[Source: analysis/ch11_data_chain.py section E]*

The budget makes EOSAT-1 a downlink-limited mission by a wide margin, which is the lesson the courseware's 4 MB image was chosen to teach. It also shows where the payload engineer can act. Compression gives a factor of 2 to 3 within the noise limits of Section 11.3. Product definition gives far more: a 300 m aggregate of the full swath (Table 11.1) is 4 MiB for 150 km of track, so the HIGH capacity of every 10° pass, 178.3 MB a day, returns about 42 such scenes, against 1.77 raw strips of 59 km. The choice between them is a user decision. The front product of Chapter 9 needs about 140 m, the coastal product 300 m and the land–sea mask 33 m, and each costs a different share of the downlink.

### 11.5.1 Choosing products

#### Worked Example 11.4 — A product set that closes the budget

**Inputs.** Capacity of one 4 MiB dump on every 10° pass, 178.3 MB a day (Table 11.3); product sizes from Table 11.1; ratios from Table 11.2.

**Method.** Allocate the daily capacity to a mix of products and check the total.

**Result.** One mix that closes: a 4 MiB 300 m full-swath scene on each of 20 dumps (83.9 MB, about 3000 km of ocean track), a full-resolution 27.9 km square crop over a coastal front on 10 dumps (41.9 MB), and the remaining 12.5 dumps (52.4 MB) for one raw 59 km strip compressed near-losslessly at $m = 1$ (36.4 MB) plus calibration products (dark and lamp lines, Chapter 10). The plan uses every pass that reaches 10°; the O1 standard day of eight dumps would carry about a fifth of it.

**Sanity check.** 20 + 10 + 12.5 = 42.5 dumps; 83.9 + 41.9 + 52.4 = 178.2 MB, equal to the capacity within rounding. A raw strip at $m = 1$ is 100.66/2.76 = 36.4 MB, which fits in the 52.4 MB left.

*[Source: analysis/ch11_data_chain.py sections D and E]*

On-board aggregation needs processing on board, which the configuration does not describe: the simulator stores the raw frame and compresses it. Whether EOSAT-1 aggregates on board (and the data handling of S6 and S7 supports it) or downlinks crops and lets the ground aggregate is an architecture decision that the product mix above makes visible. The payload team should state the product set it needs as an interface requirement on S7.

---

## 11.6 Data policy and licensing constraints

An Earth-observation satellite operated from Canada is a remote sensing space system under the *Remote Sensing Space Systems Act* [RSSSA]. The Act requires a licence to operate such a system, and a licence can carry conditions on the system's operation and on the protection, distribution and disposal of its data. For the payload data chain this has practical consequences: the products the satellite generates, the way they are stored and transmitted, and who may receive them are matters the licence application must describe, and the ground system must be able to show that it respects the conditions. Encryption of the downlink and control of the archive are examples of requirements that can arise this way. L1 (the volume on space law and licensing) treats the Act in full; Chapter 1 of this book lists the instrument facts an application needs.

*[Source: RSSSA (licence to operate a remote sensing space system; licence conditions on data)]*

Data policy also shapes the product set. A mission that intends to distribute open data should define its products, formats and metadata from the start so that users can process them, as NASA does for HawkEye through Earthdata and SeaDAS (Chapter 9). The product choices of Section 11.5 are then also publication choices: a 300 m aggregate with a documented calibration is more useful to an outside user than a raw strip in an internal format.

---

## Summary

- EOSAT-1's focal plane produces 95.9 Mbit/s (7.995 Mpx s⁻¹ × 12 bits); a 2048-line capture is a 100.66 MB frame of a 59.1 km strip. A SpaceWire link of at least 119.9 Mbit/s (packed) carries it.
- The 4 MiB courseware image can be defined as a physical product: a 300 m, four-band aggregate of 150 km × 273 km, or a 27.9 km full-resolution crop (proposal for Q6).
- Lossless compression of an ocean scene is limited by the instrument's noise to a ratio of about 2.0 to 2.2; land gives 1.6 to 1.7 and saturated cloud up to 3.4. A front does not change the ratio.
- Near-lossless coding at $m = 1$ DN raises the ocean ratio to 2.76 for a 0.26 % SNR loss at 443 nm; the manual's 6:1 to 8:1 over ocean needs about 8 DN, which costs 26.5 % of the 865 nm SNR (P1-DR-14).
- Space-packet and CFDP headers add 3.00 % for 1024-octet packets, using 12 % of the extra channel time the planner's 0.8 allowance provides.
- The downlink returns at most 2.56 raw strips a day, 1.77 if every 10° pass carries one dump. Compression gains a factor of 2 to 3; product definition gains far more.
- A Canadian imaging satellite needs a licence under the RSSSA, whose conditions can reach into the data chain.

---

## Problems

**11.1** **Aggregated frame.** What is the size of a 1000-line capture at 300 m aggregation (9 × 9 binning, 910 pixels per band, four bands), with samples stored at 16 bits? At 12 bits?

**11.2** **121 versus 123.** For the open-ocean scene, compare the CCSDS 121-type coder's bits per sample with the 3-D predictor's entropy. Explain why spectral prediction helps so little over a noise-limited ocean, and why it would help more for a high-SNR hyperspectral instrument.

**11.3** **Half the read noise.** Set a near-lossless error limit equal to half the read noise in DN, rounded to an integer. What is the ratio gain over lossless coding with the same predictor, and what is the SNR loss at 443 nm and at 865 nm?

**11.4** **Strips at HIGH.** How many 59 km strips per day can EOSAT-1 return if every pass reaching 10° carries one 4 MiB-equivalent dump, raw and with lossless compression?

**11.5** **Overhead.** Compute the packet and CFDP overhead for a 25 MB product with 1024-octet packet data fields and the header lengths of Worked Example 11.2. How many packets is that, and how does the overhead compare with the planner's allowance?

**11.6** **The 4 MB question.** Recommend whether EOSAT-1's `image_size_mb` should change. Argue from the payload (what product the number describes) and from the downlink lesson (what the number teaches).

**11.7** **Filling the store.** How long does a payload that captures one raw frame per orbit take to fill the 20 000 MB store?

**11.8** **The interface.** What SpaceWire link rate is needed to carry the raw data with packed 12-bit samples, and with 16-bit words?

### Answers

**11.1** 7.28 MB at 16 bits; 5.46 MB at 12 bits.

**11.2** 6.10 against 5.58 bits (ratios 1.97 and 2.15). Noise is independent between bands, so the previous band cannot predict it; a high-SNR hyperspectral cube has strong band-to-band correlation of real signal.

**11.3** 1.28 DN rounds to $m = 1$; gain 1.36 (2.76 against 2.03); SNR loss 0.26 % at 443 nm and 1.17 % at 865 nm.

**11.4** 1.77 raw; 3.63 lossless.

**11.5** 3.00 %; 25 000 packets; 1609 s of channel against 1953 s planned, so the headers use 12 % of the allowance.

**11.6** Open; a defensible answer keeps 4 MiB and redefines it as a 300 m aggregate or a 27.9 km crop (Table 11.1), which keeps the downlink lesson and makes the product physical.

**11.7** 13.0 days.

**11.8** 119.9 Mbit/s packed; 159.9 Mbit/s with 16-bit words.

*[Source: analysis/ch11_data_chain.py sections A–F and P]*

---

## Sources cited in this chapter

CCSDS-121, CCSDS-122, CCSDS-123, CCSDS-133, CCSDS-727, ECSS-E-ST-50-12, SIMERA-TS100, SIMERA-MS100, LIBAEC, KIELY2018, CCSDS-120.2G, BLANES2019, ECSS-E-ST-70-41, RSSSA (full entries, with URLs and the dates they were checked, in `SOURCES.md`). Volumes of this series cited by number: O1, *Spacecraft Mission Operations*; S6, *Onboard Computers and FPGAs*; S7, *Flight Software*; S8, *Spacecraft Communications*; L1, *Space Law, Licensing and Export*. EOSAT-1 configuration: `payload.yaml`, `ttc.yaml`, `payload_basic.py`, manual 06; extensions X-02 to X-08 (`EOSAT1_EXTENSIONS.md`).
