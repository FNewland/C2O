# Numbers — Chapter 6 (Procurement and contracts)

Script: `analysis/ch06_procurement.py` (run 2026-12-03, rerun 2026-12-15 on the 12.378 kg wet mass; output `ch06_results.json`; Monte Carlo seed 20261201, N = 200 000).

Assumptions: **A6-1** 6UXL slot price triangular 200k/300k/400k USD (no open source; replace with quotation).
**A6-2** payment fractions 10/20/30/30/10 % at L-15, L-12, L-6, L-2, L-0 months. **A6-3** readiness planned at L-4 M;
35 % on time, else lateness lognormal median 2.0 months, σ_ln 0.8. **A6-4** rideshare cadence 4 months. **A6-5** LV slip:
50 % none, else exponential mean 1.5 months. Problem data (15k USD/month standing cost, 10 % rebooking fee, P = 0.3)
are illustrative.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Price per kg, SOA26 point | 7000 | USD/kg | C | 350k / 50 kg [SOA26] | hand division |
| Pro-rata 12.378 kg / 16.0 kg | 86 600 / 112 000 | USD | C | 7000 × m | hand (86 646 before rounding to hundreds) |
| Slot price mean | 300 000 | USD | A | A6-1 | (200+300+400)/3 |
| Slot / pro-rata (mode) | 3.5 | × | C | 300k / 86.6k | hand 3.46 |
| Payments | 30k, 60k, 90k, 90k, 30k (cum. 30k, 90k, 180k, 270k, 300k) | USD | C | A6-1, A6-2 | sums to 300k (assert) |
| Paid before shipment (L-2 M) | 180 000 | USD | C | first three payments | 60 % × 300k |
| Margin readiness → delivery | 2.03 | months | C | 4.0 − 60/30.44 | hand |
| P(meet delivery), L-4 M plan | 0.679 | – | C (MC) | A6-3 | closed form 0.68; MC standard error 0.001 |
| P(rebooked) | 0.321 | – | C (MC) | A6-3, A6-4 | = 1 − 0.679 |
| Delay P50 / mean / P80 / P95 | 0.9 / 2.34 / 4.1 / 8.0 | months | C (MC) | A6-3 to A6-5 | limiting case: no lateness → LV slip only |
| P(meet), L-6 M plan / P80 delay | 0.876 / 2.6 | – / months | C (MC) | margin 4.03 months | closed form not run; monotonic with margin |
| P(launch on booked date) | 0.341 | – | C (MC) | — | product 0.679 × 0.5 = 0.34 (independence) |
| P6.1 impact / exposure | 120 000 / 36 000 | USD | C | 6 × 15k + 10 % × 300k; × 0.3 | hand |
| P6.2 sponsored launch from today | 23–47 | months | C | AoPO in 3 months + P6.5 | hand |
| P6.3 payments / paid by L-6 M | 150k, 75k, 75k / 225k | USD | C | 50/25/25 % | hand |
| P6.5 AoPO→launch / →delivery | 20–44 / 14–43 | months | C | 3+5+12..36; −6..−1 | hand |
| P6.6 pro-rata 3U 4 kg / 12U 24 kg | 28 000 / 168 000 | USD | C | 7000 USD/kg | hand |
