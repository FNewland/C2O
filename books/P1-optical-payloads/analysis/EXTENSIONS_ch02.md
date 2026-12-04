# P1 Chapter 2 — EOSAT-1 values introduced (for the editor)

No new hardware extension. Two analysis assumptions used in the geolocation budget (WE 2.5), proposed as
interface values for the owning volumes; they stay ASSUMPTIONS inside P1 until those volumes confirm them.

| ID (provisional) | Item | Value | Basis | Owner |
|---|---|---|---|---|
| A-03 | Orbit position knowledge used for geolocation | 10 m (1σ) | GPS-class on-board navigation; `aocs.yaml`/`obdh.yaml` give no position accuracy | S5 |
| A-04 | Line time-tag error | 1 ms (1σ), GPS-disciplined clock | a free-running 12 ppm clock (`obdh.yaml clock_drift_ppm_nominal`) reaches one GSD of along-track error 395 s after a correction | S6, S7 |

Consistency: neither changes a config value. The star-tracker terms are taken from `aocs.yaml` as configured.
