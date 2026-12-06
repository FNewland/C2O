# EOSAT-1 data rate and volume against the store and the S-band downlink (P1 H2, Ch. 11)

Instrument: EOSAT-1 four-band ocean-colour pushbroom (P1 Optical Payloads baseline)

## Data rate and volume

| Quantity | Value |
|---|---|
| Bytes per line (all bands) | 49152 |
| Bands | 4 |
| Raw rate at the configured line rate (Mbit/s) | 95.9447 |
| Raw rate at the matched line rate (Mbit/s) | 82.9322 |
| Raw frame (MB) | 100.663 |
| Lines per frame | 2048 |
| Frame read-out time (s) | 8.39344 |
| Stored image size (MB) | 4.1943 |
| Lines in one stored image | 85.3333 |
| Strip length of one stored image (km) | 2.46288 |
| Stored-image read-out time (s) | 0.349727 |
| Raw frame / stored image | 24 |
| Downlink rate (bit/s) | 128000 |
| Downlink efficiency | 0.8 |
| Downlink time of a raw frame (s) | 7864.32 |
| Downlink time of a stored image (s) | 327.68 |
| Store (MB) | 20000 |
| Raw frames in the store | 198.682 |
| Stored images in the store | 4768.37 |
| Compression ratio (input) | 2.15 |
| Compressed frame (MB) | 46.8201 |
| Downlink time of a compressed frame (s) | 3657.82 |
| Compressed frames in the store | 427.167 |
| Daily downlink capacity (MB/day) | 258.048 |
| Raw data generated per day (MB/day) | 201.327 |
| Data stored per day (MB/day) | 93.6403 |
| Days to fill the store, no downlink | 213.583 |
| Days to fill the store, with downlink | inf |
| Downlink margin (%) | 175.574 |

## Checks

- **pass** Daily downlink capacity carries the data stored per day: 93.6 MB/day generated vs 258.0 MB/day downlink

## Methods and validation status

| Method | Status |
|---|---|
| compressed volumes from an input compression ratio (`datavol.compressed`) | engineering estimate |
| raw data rate, frame size, downlink time and daily capacity (`datavol.raw`) | validated (closed form) |

Numbers from a method marked engineering estimate are written as estimated NUMBERS rows and may not close a verification item (TOOL_MAP principle 6).

## Result

```yaml
bytes_per_line: 49152.0
n_bands: 4
raw_rate_mbps: 95.944704
raw_rate_matched_mbps: 82.9321712506794
frame_MB: 100.663296
lines_per_frame: 2048
frame_readout_s: 8.39344262295082
image_MB: 4.194304
image_lines: 85.33333333333333
image_strip_km: 2.4628847221526695
image_readout_s: 0.34972677595628415
frame_to_image: 24.0
downlink_rate_bps: 128000.0
downlink_efficiency: 0.8
frame_downlink_s: 7864.32
image_downlink_s: 327.68
storage_MB: 20000.0
raw_frames_in_store: 198.6821492513021
images_in_store: 4768.37158203125
compression_ratio: 2.15
frame_compressed_MB: 46.8201376744186
frame_compressed_downlink_s: 3657.8232558139534
compressed_frames_in_store: 427.16662089029944
capacity_MB_per_day: 258.048
generated_raw_MB_per_day: 201.326592
generated_stored_MB_per_day: 93.6402753488372
days_to_fill_no_downlink: 213.58331044514972
days_to_fill_with_downlink: .inf
downlink_margin_pct: 175.57373046875
```
