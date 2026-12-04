# D4 — EOSAT-1 extensions, Chapter 10 pass

No new EOSAT-1 configuration values. Analysis assumptions (A10-1 to A10-5) are logged in NUMBERS_ch10.md: θ junction-to-unit 20 K/W and Tjmax 150 °C for the GR712RC (replace from the data sheet and the S2 board model); heaters resistive at 28.8 V; a reference bus-voltage telemetry divider (340 kΩ / 25.5 kΩ, 12-bit ADC, 2.500 V reference) with a stated tolerance budget. The divider is a teaching design; S3 owns the real EPS telemetry chain, and finding D4-DR-91 asks S3 to write the measurement accuracy into the EPS requirements.
