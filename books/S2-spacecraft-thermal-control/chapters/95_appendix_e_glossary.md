# Appendix E — Glossary

Terms are given in the ECSS form used in this book, with the NASA (GEVS) equivalent where it differs. Symbols are SI.

**Absorbed-flux heater (skin heater).** A test heater on an external face that delivers, as electrical power, the heat the face would absorb in orbit (Chapter 13).

**Acceptance temperature range.** ECSS: the design range extended by the acceptance margin (5 K in this book, X2); flight hardware is tested to it. GEVS: AFT range ± 5 °C.

**Albedo (a).** Fraction of incident sunlight the Earth reflects; orbit-average 0.30 in the EOSAT-1 configuration (Chapter 2).

**Allowable flight temperature (AFT).** GEVS term for the temperature range a unit may reach in flight. In ECSS usage the nearest equivalent is the design temperature range of the unit. X1 takes the datasheet ranges; Chapter 13 shows the consequences (S2-DR-13).

**Authority (of a heater).** P/G, the largest steady temperature rise a heater of power P can produce on a node coupled to its surroundings by G (Chapter 9).

**Bakeout.** Heating hardware in vacuum to drive off volatile material before flight or before a contamination-sensitive test (Chapter 13).

**β angle.** Angle between the Sun direction and the orbit plane; −31.2° to −20.8° over EOSAT-1's year (Chapter 2).

**Capacitance, thermal (C).** Heat needed to raise a node by 1 K, J/K; mass times specific heat.

**Condition number.** Ratio of the largest to the smallest singular value of a fit's Jacobian; large values mean some parameter combinations are poorly determined (Chapter 14).

**Conductance (G).** Heat flow per kelvin of temperature difference across a conductive link, W/K.

**Correlation (thermal model).** Adjusting a model's uncertain parameters to match test data within stated criteria (Chapter 14). NASA usage is the same.

**CVCM.** Collected volatile condensable material, a screening outgassing measure; at most 0.1 % for CubeSat materials (CDS).

**Design temperature range.** ECSS: the range within which a unit is designed to operate; predictions plus uncertainty must lie inside it.

**Duty cycle (heater).** Fraction of time a thermostat-controlled heater is on; below 70 % in the worst cold case (GEVS §2.6.4.1).

**Effective emittance (ε_eff).** The emittance an equivalent single surface would need to pass the same radiative heat as a blanket or cavity (Chapter 7, Appendix B.4).

**Emittance, infrared (ε).** Ratio of a surface's thermal emission to a black body's at the same temperature; equal to its infrared absorptance for a grey diffuse surface (Kirchhoff).

**Equivalent sink temperature.** Temperature of a black environment that would deliver to a face the same absorbed heat as the orbit, $(\bar Q/\varepsilon A\sigma)^{1/4}$ (Chapter 13).

**FPA.** Focal-plane assembly; the imager's detector, cooled to −15 °C on EOSAT-1.

**Gebhart factor.** Fraction of the emission of one surface absorbed by another after all reflections in an enclosure (Chapter 4).

**GMM / TMM.** Geometrical mathematical model (surfaces, view factors) and thermal mathematical model (nodes, conductors, capacitances) in industrial thermal analysis (Chapter 6).

**Housekeeping (HK).** Routine telemetry; EOSAT-1's TCS structure SID 3 is sent every 60 s.

**Identifiability.** Whether test data determine a parameter on its own, rather than only in combination with others (Chapter 14).

**MLI.** Multilayer insulation: reflective shields separated by low-conductance spacers (Chapter 7).

**Node.** A region of the spacecraft treated as one temperature in a lumped-parameter model.

**OLR (q_IR).** Outgoing longwave radiation from the Earth; 237 W/m² orbit-average in the EOSAT-1 configuration.

**Predicted temperature range.** ECSS: calculated temperatures plus the model uncertainty (10 K before correlation, 5 K after in this book).

**Protoflight.** A model that is tested to levels between acceptance and qualification and then flown; GEVS protoflight thermal margin 10 °C beyond the AFT. EOSAT-1's model philosophy (series baseline).

**Qualification temperature range.** ECSS: acceptance range extended by the qualification margin (5 K, X2). GEVS: AFT ± 15 °C.

**Radiative coupling ((εA)_eff, R_ij).** Coefficient of σ(T_j⁴ − T_i⁴) in the heat flow between two nodes, m².

**Red / yellow limit.** Monitoring thresholds: yellow asks for attention, red for protective action (Chapter 15).

**Shroud.** The cold, black inner wall of a thermal-vacuum chamber, usually cooled by liquid nitrogen.

**Solar absorptance (α).** Fraction of incident sunlight a surface absorbs, weighted over the solar spectrum.

**Stabilisation criterion.** Rate below which a thermal-balance case is considered steady; GEVS 0.1 °C/h for 4 h (Chapter 13).

**Thermal balance (TB) test.** A test that measures steady temperatures under known heat inputs to correlate the model.

**Thermal vacuum (TV, TVAC) test.** A test that cycles powered hardware beyond its expected temperatures in vacuum.

**Thermostat.** A switch, mechanical or in software, that turns a heater on below one temperature and off above another; the difference is the hysteresis.

**Time constant (τ).** C/G for a node coupled by G; the e-folding time of its response.

**TML.** Total mass loss in the standard outgassing test; at most 1.0 % for CubeSat materials (CDS).

**TQCM.** Temperature-controlled quartz crystal microbalance, used to measure contamination accretion in a chamber.

**View factor (configuration factor, F).** Fraction of the radiation leaving one surface that reaches another directly (Chapter 4).

**Zero-Q guard heater.** A test heater on a harness or support controlled to zero temperature gradient, so that no heat leaks along it (Chapter 13).
