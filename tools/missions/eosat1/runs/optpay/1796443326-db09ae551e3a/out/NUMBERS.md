| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| IFOV p/f | 65.0888 | urad | calculated | c2o_optpay | 0.1.0 | f33138c7ad51 | 2026-12-05 | p/f |
| GSD at nadir h p/f | 33.3905 | m | calculated | c2o_optpay | 0.1.0 | f33138c7ad51 | 2026-12-05 | N x GSD = 273.535 km = flat swath |
| Full FOV 2 atan(Np/2f) | 29.8561 | deg | calculated | c2o_optpay | 0.1.0 | f33138c7ad51 | 2026-12-05 | 2 atan(Np/2f) |
| Swath, flat Earth 2 h tan(FOV/2) | 273.535 | km | calculated | c2o_optpay | 0.1.0 | f33138c7ad51 | 2026-12-05 | spherical 274.3 km (+0.30 %) |
| Swath, spherical Earth | 274.344 | km | calculated | c2o_optpay | 0.1.0 | f33138c7ad51 | 2026-12-05 | slant range at edge 532.4 km by law of sines |
| Cross-track sample at the swath edge | 36.0823 | m | calculated | c2o_optpay | 0.1.0 | f33138c7ad51 | 2026-12-05 | flat Earth 35.8 m |
| Along-track sample at the swath edge | 34.6563 | m | calculated | c2o_optpay | 0.1.0 | f33138c7ad51 | 2026-12-05 | flat Earth 34.6 m |
| Sub-satellite ground speed (non-rotating Earth) | 7.04231 | km/s | calculated | c2o_optpay | 0.1.0 | f33138c7ad51 | 2026-12-05 | 2 pi R / v_g = 5684.2 s = orbit period |
| Velocity-matched line rate | 210.907 | Hz | calculated | c2o_optpay | 0.1.0 | 40abfc0a9a73 | 2026-12-05 | dwell 4.741 ms |
| Along-track oversampling (line rate / matched rate) | 1.15691 | - | calculated | c2o_optpay | 0.1.0 | 40abfc0a9a73 | 2026-12-05 | along-track spacing 28.86 m vs GSD 33.39 m |
| Along-track smear in one integration time | 0.864375 | px | calculated | c2o_optpay | 0.1.0 | 40abfc0a9a73 | 2026-12-05 | t_int 4.098 ms x matched rate 210.9 Hz |
| Strip length of one frame | 59.1092 | km | calculated | c2o_optpay | 0.1.0 | 40abfc0a9a73 | 2026-12-05 | 2048 lines / 244 Hz x v_g |
| Geolocation error at nadir from the pointing error | 62.6748 | m | calculated | c2o_optpay | 0.1.0 | 694ec60326f9 | 2026-12-05 | small angle 62.7 m; 1.88 GSD = 1.88 IFOV |
| Signal electrons, band 443, typ | 11374.4 | e- | calculated | c2o_optpay | 0.1.0 | ddc6d7809830 | 2026-12-05 | spectral integral 11374; exact cone 11023 (x0.9691) |
| SNR full resolution, band 443, typ | 103.798 | - | calculated | c2o_optpay | 0.1.0 | 38b325073160 | 2026-12-05 | shot limit sqrt(S) = 106.7 |
| SNR aggregated to 300 m, band 443, typ | 932.585 | - | calculated | c2o_optpay | 0.1.0 | ce32069462f7 | 2026-12-05 | SNR x sqrt((300 m / 33.39 m)^2) [uncorrelated noise] |
| SNR aggregated to 1000 m, band 443, typ | 3108.62 | - | calculated | c2o_optpay | 0.1.0 | 32f47b435f05 | 2026-12-05 | SNR x sqrt((1000 m / 33.39 m)^2) [uncorrelated noise] |
| Signal electrons, band 560, typ | 17946.2 | e- | calculated | c2o_optpay | 0.1.0 | 6c41d8b16795 | 2026-12-05 | spectral integral 17946; exact cone 17392 (x0.9691) |
| SNR full resolution, band 560, typ | 131.659 | - | calculated | c2o_optpay | 0.1.0 | 2f6b020fd1a0 | 2026-12-05 | shot limit sqrt(S) = 134.0 |
| SNR aggregated to 300 m, band 560, typ | 1182.9 | - | calculated | c2o_optpay | 0.1.0 | 423542a79639 | 2026-12-05 | SNR x sqrt((300 m / 33.39 m)^2) [uncorrelated noise] |
| SNR aggregated to 1000 m, band 560, typ | 3943 | - | calculated | c2o_optpay | 0.1.0 | af39919ad3ba | 2026-12-05 | SNR x sqrt((1000 m / 33.39 m)^2) [uncorrelated noise] |
| Signal electrons, band 665, typ | 8334.05 | e- | calculated | c2o_optpay | 0.1.0 | 9afda18a519d | 2026-12-05 | spectral integral 8334; exact cone 8077 (x0.9691) |
| SNR full resolution, band 665, typ | 88.0061 | - | calculated | c2o_optpay | 0.1.0 | 5fb5df7c345d | 2026-12-05 | shot limit sqrt(S) = 91.3 |
| SNR aggregated to 300 m, band 665, typ | 790.698 | - | calculated | c2o_optpay | 0.1.0 | 158942d39335 | 2026-12-05 | SNR x sqrt((300 m / 33.39 m)^2) [uncorrelated noise] |
| SNR aggregated to 1000 m, band 665, typ | 2635.66 | - | calculated | c2o_optpay | 0.1.0 | f7ab6b43f976 | 2026-12-05 | SNR x sqrt((1000 m / 33.39 m)^2) [uncorrelated noise] |
| Signal electrons, band 865, typ | 2044.28 | e- | calculated | c2o_optpay | 0.1.0 | e1553863803a | 2026-12-05 | spectral integral 2044; exact cone 1981 (x0.9691) |
| SNR full resolution, band 865, typ | 39.5031 | - | calculated | c2o_optpay | 0.1.0 | 62636690a215 | 2026-12-05 | shot limit sqrt(S) = 45.2 |
| SNR aggregated to 300 m, band 865, typ | 354.919 | - | calculated | c2o_optpay | 0.1.0 | 3c004c6787a8 | 2026-12-05 | SNR x sqrt((300 m / 33.39 m)^2) [uncorrelated noise] |
| SNR aggregated to 1000 m, band 865, typ | 1183.06 | - | calculated | c2o_optpay | 0.1.0 | 3f94d025deeb | 2026-12-05 | SNR x sqrt((1000 m / 33.39 m)^2) [uncorrelated noise] |
| Diffraction MTF at Nyquist, band 443 | 0.85673 | - | calculated | c2o_optpay | 0.1.0 | fc5d42df8967 | 2026-12-05 | numerical pupil autocorrelation 0.8568 |
| System MTF at Nyquist across track, band 443 | 0.389362 | - | estimated | c2o_optpay | 0.1.0 | fc5d42df8967 | 2026-12-05 | product of component MTFs (engineering estimate: method mtf.system has no passing published or closed-form benchmark, or rests on an allocation) |
| System MTF at Nyquist along track, band 443 | 0.280286 | - | estimated | c2o_optpay | 0.1.0 | fc5d42df8967 | 2026-12-05 | across x smear sinc(0.864 x 0.5) (engineering estimate: method mtf.system has no passing published or closed-form benchmark, or rests on an allocation) |
| Diffraction MTF at Nyquist, band 560 | 0.819122 | - | calculated | c2o_optpay | 0.1.0 | 0d978528482c | 2026-12-05 | numerical pupil autocorrelation 0.8192 |
| System MTF at Nyquist across track, band 560 | 0.37227 | - | estimated | c2o_optpay | 0.1.0 | 0d978528482c | 2026-12-05 | product of component MTFs (engineering estimate: method mtf.system has no passing published or closed-form benchmark, or rests on an allocation) |
| System MTF at Nyquist along track, band 560 | 0.267982 | - | estimated | c2o_optpay | 0.1.0 | 0d978528482c | 2026-12-05 | across x smear sinc(0.864 x 0.5) (engineering estimate: method mtf.system has no passing published or closed-form benchmark, or rests on an allocation) |
| Diffraction MTF at Nyquist, band 665 | 0.785509 | - | calculated | c2o_optpay | 0.1.0 | b04a47a12b2f | 2026-12-05 | numerical pupil autocorrelation 0.7855 |
| System MTF at Nyquist across track, band 665 | 0.356994 | - | estimated | c2o_optpay | 0.1.0 | b04a47a12b2f | 2026-12-05 | product of component MTFs (engineering estimate: method mtf.system has no passing published or closed-form benchmark, or rests on an allocation) |
| System MTF at Nyquist along track, band 665 | 0.256985 | - | estimated | c2o_optpay | 0.1.0 | b04a47a12b2f | 2026-12-05 | across x smear sinc(0.864 x 0.5) (engineering estimate: method mtf.system has no passing published or closed-form benchmark, or rests on an allocation) |
| Diffraction MTF at Nyquist, band 865 | 0.721938 | - | calculated | c2o_optpay | 0.1.0 | 94105fbd0bfc | 2026-12-05 | numerical pupil autocorrelation 0.7220 |
| System MTF at Nyquist across track, band 865 | 0.328103 | - | estimated | c2o_optpay | 0.1.0 | 94105fbd0bfc | 2026-12-05 | product of component MTFs (engineering estimate: method mtf.system has no passing published or closed-form benchmark, or rests on an allocation) |
| System MTF at Nyquist along track, band 865 | 0.236187 | - | estimated | c2o_optpay | 0.1.0 | 94105fbd0bfc | 2026-12-05 | across x smear sinc(0.864 x 0.5) (engineering estimate: method mtf.system has no passing published or closed-form benchmark, or rests on an allocation) |
| Raw data rate at the configured line rate | 95.9447 | Mbit/s | calculated | c2o_optpay | 0.1.0 | 851d0acbd21b | 2026-12-05 | 8192 x 4 x 12 bit x 244 Hz |
| Raw data rate at the matched line rate | 82.9322 | Mbit/s | calculated | c2o_optpay | 0.1.0 | cfac5f7f4263 | 2026-12-05 | at 210.9 Hz |
| Raw frame size | 100.663 | MB | calculated | c2o_optpay | 0.1.0 | 15f1330a1642 | 2026-12-05 | 1 MB = 1e6 bytes |
| Downlink time of one raw frame | 7864.32 | s | calculated | c2o_optpay | 0.1.0 | 7a540662c98c | 2026-12-05 | 2.18 h |
| Downlink time of one stored image | 327.68 | s | calculated | c2o_optpay | 0.1.0 | cd93991cd8e3 | 2026-12-05 | 4194304 bytes / (128000 bit/s x 0.8 / 8) |
| Daily downlink capacity | 258.048 | MB/day | calculated | c2o_optpay | 0.1.0 | f8873e26936b | 2026-12-05 | 5.6 h x 128000 bit/s x 0.8 |
| Data stored per day | 93.6403 | MB/day | estimated | c2o_optpay | 0.1.0 | 0e90e2a18800 | 2026-12-05 | raw 201.3 MB/day / ratio 2.15 (engineering estimate: method datavol.compressed has no passing published or closed-form benchmark, or rests on an allocation) |
