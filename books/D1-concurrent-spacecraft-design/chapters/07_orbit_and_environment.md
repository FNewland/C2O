# Chapter 7 — Orbit Selection and the Space Environment

> **Recommended background.** Rickman, *Introduction to Orbital Mechanics and Spacecraft Attitudes for Thermal Engineers* (NASA, free) and JPL, *Basics of Space Flight*, Ch. 4–5 (free); ECSS-E-ST-10-04C Rev.1 (space environment); ECSS-U-AS-10C Rev.2 (debris mitigation). Further reading (not open access): SMAD4 Ch. 8–10 and Vallado, *Fundamentals of Astrodynamics and Applications*, Ch. 2 and 9. The derivations of Kepler's third law, the J₂ nodal regression and the eclipse fraction are given in Part V (§V.2, §V.4, §V.5); this chapter uses the results.

## Learning objectives

By the end of this chapter, you will be able to:

1. Define the six Keplerian orbital elements and reduce them to the three that matter for circular LEO design
2. Calculate orbital period, velocity, and eclipse fraction for circular orbits, including the dependence on the solar β-angle
3. Compute the Sun-synchronous inclination from the J₂ nodal precession
4. Evaluate orbit trade-offs across altitude, coverage, lifetime, radiation, and debris compliance, and estimate orbital lifetime from first principles
5. Apply the Hohmann transfer ΔV equations for orbit raising and deorbit
6. Score candidate orbits against mission-appropriate criteria and defend the selection

---

## 7.1 Keplerian orbital elements

An unperturbed orbit, and the satellite's place on it, is pinned down by six numbers, the *classical orbital elements*. Two of them give the orbit's size and shape, three fix how the orbit plane and the ellipse within it are turned in space, and the sixth says where along the orbit the satellite is at a given instant.

*[Source: Rickman [17], slide 34 (anatomy of an orbit); JPL, Basics of Space Flight [18], Ch. 5 (orbital elements); Hughes, GMAT Mathematical Specifications [19], §4.1 (Keplerian elements). Further reading: Vallado [1], Curtis [3]]*

| Element | Symbol | Physical meaning | Typical range |
|---------|--------|-----------------|---------------|
| Semi-major axis | $a$ | Size of the orbit | 6578–42 164 km (LEO to GEO) |
| Eccentricity | $e$ | Shape (0 = circle, 0 < e < 1 = ellipse) | 0–0.001 for LEO circular |
| Inclination | $i$ | Tilt of orbit plane from equatorial plane | 0–180° |
| RAAN | $\Omega$ | Orientation of ascending node in equatorial plane | 0–360° |
| Argument of perigee | $\omega$ | Orientation of perigee within orbit plane | 0–360° |
| True anomaly | $\nu$ | Satellite position along the orbit | 0–360° |

For **circular LEO** missions (the most common CubeSat orbit type), the key design parameters reduce to three: **altitude** ($h$), **inclination** ($i$), and **LTAN** (local time of ascending node, for Sun-synchronous orbits). Figure 7.1 sketches the geometry.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 470 330" style="max-width:470px; font-family: Montserrat, sans-serif;">
  <path d="M184.6,49.6 L184.0,49.7 L183.4,49.8 L182.8,49.9 L182.3,50.0 L181.7,50.2 L181.1,50.3 L180.5,50.5 L180.0,50.6 L179.4,50.8 L178.8,50.9 L178.3,51.1 L177.7,51.3 L177.2,51.5 L176.6,51.7 L176.1,51.9 L175.5,52.1 L175.0,52.3 L174.4,52.6 L173.9,52.8 L173.3,53.1 L172.8,53.3 L172.3,53.6 L171.7,53.9 L171.2,54.2 L170.7,54.4 L170.2,54.7 L169.6,55.1 L169.1,55.4 L168.6,55.7 L168.1,56.0 L167.6,56.4 L167.1,56.7 L166.6,57.1 L166.1,57.5 L165.6,57.8 L165.1,58.2 L164.6,58.6 L164.2,59.0 L163.7,59.4 L163.2,59.9 L162.7,60.3 L162.3,60.7 L161.8,61.2 L161.3,61.6 L160.9,62.1 L160.4,62.6 L160.0,63.0 L159.6,63.5 L159.1,64.0 L158.7,64.5 L158.3,65.1 L157.8,65.6 L157.4,66.1 L157.0,66.7 L156.6,67.2 L156.2,67.8 L155.8,68.4 L155.4,68.9 L155.0,69.5 L154.6,70.1 L154.2,70.7 L153.8,71.3 L153.5,72.0 L153.1,72.6 L152.7,73.2 L152.4,73.9 L152.0,74.5 L151.7,75.2 L151.4,75.9 L151.0,76.6 L150.7,77.3 L150.4,78.0 L150.0,78.7 L149.7,79.4 L149.4,80.1 L149.1,80.9 L148.8,81.6 L148.5,82.4 L148.2,83.1 L148.0,83.9 L147.7,84.7 L147.4,85.5 L147.2,86.3 L146.9,87.1 L146.7,87.9 L146.4,88.7 L146.2,89.6 L146.0,90.4 L145.7,91.3 L145.5,92.1 L145.3,93.0 L145.1,93.9 L144.9,94.8 L144.7,95.6 L144.5,96.5 L144.4,97.5 L144.2,98.4 L144.0,99.3 L143.9,100.2 L143.7,101.2 L143.6,102.1 L143.5,103.1 L143.3,104.0 L143.2,105.0 L143.1,106.0 L143.0,107.0 L142.9,108.0 L142.8,109.0 L142.7,110.0 L142.7,111.0 L142.6,112.0 L142.5,113.1 L142.5,114.1 L142.4,115.2 L142.4,116.2 L142.4,117.3 L142.4,118.3 L142.4,119.4 L142.3,120.5 L142.3,121.6 L142.4,122.7 L142.4,123.8 L142.4,124.9 L142.4,126.0 L142.5,127.1 L142.5,128.3 L142.6,129.4 L142.7,130.6 L142.7,131.7 L142.8,132.9 L142.9,134.0 L143.0,135.2 L143.1,136.3 L143.3,137.5 L143.4,138.7 L143.5,139.9 L143.7,141.1 L143.8,142.3 L144.0,143.5 L144.2,144.7 L144.3,145.9 L144.5,147.1 L144.7,148.3 L144.9,149.6 L145.1,150.8 L145.4,152.0 L145.6,153.3 L145.8,154.5 L146.1,155.7 L146.3,157.0 L146.6,158.3 L146.9,159.5 L147.2,160.8 L147.4,162.0 L147.8,163.3 L148.1,164.6 L148.4,165.8 L148.7,167.1 L149.0,168.4 L149.4,169.7 L149.7,170.9 L150.1,172.2 L150.5,173.5 L150.9,174.8 L151.2,176.1 L151.6,177.4 L152.0,178.7 L152.5,180.0 L152.9,181.2 L153.3,182.5 L153.7,183.8 L154.2,185.1 L154.7,186.4 L155.1,187.7 L155.6,189.0 L156.1,190.3 L156.6,191.6 L157.1,192.9 L157.6,194.2 L158.1,195.5 L158.6,196.8 L159.1,198.1 L159.7,199.4 L160.2,200.7 L160.8,201.9 L161.3,203.2 L161.9,204.5 L162.5,205.8 L163.1,207.1 L163.7,208.3 L164.3,209.6 L164.9,210.9 L165.5,212.2 L166.1,213.4 L166.8,214.7 L167.4,215.9 L168.1,217.2 L168.7,218.4 L169.4,219.7 L170.1,220.9 L170.7,222.2 L171.4,223.4 L172.1,224.6 L172.8,225.9 L173.5,227.1 L174.2,228.3 L174.9,229.5 L175.7,230.7 L176.4,231.9 L177.1,233.1 L177.9,234.3 L178.6,235.5 L179.4,236.6 L180.1,237.8 L180.9,239.0 L181.7,240.1 L182.5,241.3 L183.2,242.4 L184.0,243.5 L184.8,244.7 L185.6,245.8 L186.4,246.9 L187.3,248.0 L188.1,249.1 L188.9,250.2 L189.7,251.2 L190.5,252.3 L191.4,253.4 L192.2,254.4 L193.1,255.5 L193.9,256.5 L194.8,257.5 L195.6,258.5 L196.5,259.5 L197.4,260.5 L198.2,261.5 L199.1,262.5 L200.0,263.5 L200.8,264.4 L201.7,265.4 L202.6,266.3 L203.5,267.2 L204.4,268.1 L205.3,269.0 L206.2,269.9 L207.1,270.8 L208.0,271.7 L208.9,272.5 L209.8,273.4 L210.7,274.2 L211.6,275.0 L212.5,275.9 L213.4,276.7 L214.3,277.4 L215.3,278.2 L216.2,279.0 L217.1,279.7 L218.0,280.5 L218.9,281.2 L219.8,281.9 L220.8,282.6 L221.7,283.3 L222.6,284.0 L223.5,284.7 L224.5,285.3 L225.4,286.0 L226.3,286.6 L227.2,287.2 L228.1,287.8 L229.1,288.4 L230.0,289.0 L230.9,289.5 L231.8,290.1 L232.7,290.6 L233.7,291.1 L234.6,291.7 L235.5,292.2 L236.4,292.6 L237.3,293.1 L238.2,293.6 L239.1,294.0 L240.1,294.4 L241.0,294.9 L241.9,295.3 L242.8,295.7 L243.7,296.0 L244.6,296.4 L245.5,296.7 L246.3,297.1 L247.2,297.4 L248.1,297.7 L249.0,298.0 L249.9,298.3 L250.8,298.6 L251.6,298.8 L252.5,299.1 L253.4,299.3 L254.2,299.5 L255.1,299.7 L256.0,299.9 L256.8,300.1 L257.7,300.2 L258.5,300.4 L259.3,300.5 L260.2,300.6 L261.0,300.7 L261.8,300.8 L262.7,300.9 L263.5,301.0 L264.3,301.0 L265.1,301.1 L265.9,301.1 L266.7,301.1 L267.5,301.1 L268.3,301.1 L269.1,301.1 L269.9,301.1 L270.7,301.0 L271.4,300.9 L272.2,300.9 L272.9,300.8 L273.7,300.7 L274.5,300.6 L275.2,300.4 L275.9,300.3 L276.7,300.2 L277.4,300.0 L278.1,299.8 L278.8,299.7 L279.5,299.5 L280.2,299.2 L280.9,299.0 L281.6,298.8 L282.3,298.6 L283.0,298.3 L283.7,298.0 L284.3,297.8 L285.0,297.5 L285.7,297.2 L286.3,296.9 L286.9,296.5 L287.6,296.2 L288.2,295.9 L288.8,295.5 L289.4,295.1 L290.1,294.8 L290.7,294.4 L291.3,294.0 L291.8,293.6 L292.4,293.2 L293.0,292.7 L293.6,292.3 L294.1,291.8 L294.7,291.4 L295.2,290.9 L295.8,290.4 L296.3,290.0 L296.8,289.5 L297.4,289.0" fill="none" stroke="#dc2626" stroke-width="2" stroke-opacity="0.55"/>
  <path d="M69.3,194.1 L72.8,196.2 L76.4,198.3 L80.3,200.4 L84.3,202.4 L88.5,204.4 L92.9,206.3 L97.5,208.1 L102.3,209.9 L107.2,211.6 L112.3,213.2 L117.5,214.8 L122.9,216.3 L128.4,217.8 L134.0,219.2 L139.8,220.5 L145.6,221.7 L151.6,222.8 L157.7,223.9 L163.9,224.9 L170.2,225.8 L176.5,226.6 L182.9,227.3 L189.4,228.0 L196.0,228.5 L202.6,229.0 L209.2,229.4 L215.9,229.7 L222.6,229.9 L229.3,230.1 L236.0,230.1 L242.7,230.1 L249.4,229.9 L256.1,229.7 L262.8,229.4 L269.4,229.0 L276.0,228.5 L282.6,228.0 L289.1,227.3 L295.5,226.6 L301.8,225.8 L308.1,224.9 L314.3,223.9 L320.4,222.8 L326.4,221.7 L332.2,220.5 L338.0,219.2 L343.6,217.8 L349.1,216.3 L354.5,214.8 L359.7,213.2 L364.8,211.6 L369.7,209.9 L374.5,208.1 L379.1,206.3 L383.5,204.4 L387.7,202.4 L391.7,200.4 L395.6,198.3 L399.2,196.2 L402.7,194.1 L406.0,191.9 L409.0,189.6 L411.9,187.3 L414.5,185.0 L416.9,182.7 L419.1,180.3 L421.0,177.9 L422.8,175.4 L424.3,173.0 L425.6,170.5 L426.6,168.0 L427.4,165.5 L428.0,163.0 L428.4,160.5 L428.5,158.0 L428.4,155.5 L428.0,153.0 L427.4,150.5 L426.6,148.0 L425.6,145.5 L424.3,143.0 L422.8,140.6 L421.0,138.1 L419.1,135.7 L416.9,133.3 L414.5,131.0 L411.9,128.7 L409.0,126.4 L406.0,124.1 L402.7,121.9 L399.2,119.8 L395.6,117.7 L391.7,115.6 L387.7,113.6 L383.5,111.6 L379.1,109.7 L374.5,107.9 L369.7,106.1 L364.8,104.4 L359.7,102.8 L354.5,101.2 L349.1,99.7 L343.6,98.2 L338.0,96.8 L332.2,95.5 L326.4,94.3 L320.4,93.2 L314.3,92.1 L308.1,91.1 L301.8,90.2 L295.5,89.4 L289.1,88.7 L282.6,88.0 L276.0,87.5 L269.4,87.0 L262.8,86.6 L256.1,86.3 L249.4,86.1 L242.7,85.9 L236.0,85.9 L229.3,85.9 L222.6,86.1 L215.9,86.3 L209.2,86.6 L202.6,87.0 L196.0,87.5 L189.4,88.0 L182.9,88.7 L176.5,89.4 L170.2,90.2 L163.9,91.1 L157.7,92.1 L151.6,93.2 L145.6,94.3 L139.8,95.5 L134.0,96.8 L128.4,98.2 L122.9,99.7 L117.5,101.2 L112.3,102.8 L107.2,104.4 L102.3,106.1 L97.5,107.9 L92.9,109.7 L88.5,111.6 L84.3,113.6 L80.3,115.6 L76.4,117.7 L72.8,119.8 L69.3,121.9 L66.0,124.1 L63.0,126.4 L60.1,128.7 L57.5,131.0 L55.1,133.3 L52.9,135.7 L51.0,138.1 L49.2,140.6 L47.7,143.0 L46.4,145.5 L45.4,148.0 L44.6,150.5 L44.0,153.0 L43.6,155.5 L43.5,158.0 L43.6,160.5 L44.0,163.0 L44.6,165.5 L45.4,168.0 L46.4,170.5 L47.7,173.0 L49.2,175.4 L51.0,177.9 L52.9,180.3 L55.1,182.7 L57.5,185.0 L60.1,187.3 L63.0,189.6 L66.0,191.9 L69.3,194.1 Z" fill="#e2e8f0" fill-opacity="0.55" stroke="#94a3b8" stroke-width="1" stroke-dasharray="5,4"/>
  <circle cx="236.0" cy="158.0" r="70.0" fill="#bfdbfe" stroke="#2563eb" stroke-width="2"/>
  <path d="M175.4,171.1 L176.6,171.9 L178.0,172.7 L179.4,173.4 L180.8,174.1 L182.4,174.9 L184.0,175.5 L185.6,176.2 L187.4,176.9 L189.2,177.5 L191.0,178.1 L192.9,178.7 L194.9,179.2 L196.9,179.7 L198.9,180.2 L201.0,180.7 L203.1,181.2 L205.3,181.6 L207.5,182.0 L209.8,182.3 L212.1,182.6 L214.4,182.9 L216.7,183.2 L219.1,183.4 L221.4,183.6 L223.8,183.8 L226.3,184.0 L228.7,184.1 L231.1,184.2 L233.6,184.2 L236.0,184.2 L238.4,184.2 L240.9,184.2 L243.3,184.1 L245.7,184.0 L248.2,183.8 L250.6,183.6 L252.9,183.4 L255.3,183.2 L257.6,182.9 L259.9,182.6 L262.2,182.3 L264.5,182.0 L266.7,181.6 L268.9,181.2 L271.0,180.7 L273.1,180.2 L275.1,179.7 L277.1,179.2 L279.1,178.7 L281.0,178.1 L282.8,177.5 L284.6,176.9 L286.4,176.2 L288.0,175.5 L289.6,174.9 L291.2,174.1 L292.6,173.4 L294.0,172.7 L295.4,171.9 L296.6,171.1 L297.8,170.3 L298.9,169.5 L299.9,168.7 L300.9,167.8 L301.8,167.0 L302.6,166.1 L303.3,165.2 L303.9,164.3 L304.5,163.5 L304.9,162.6 L305.3,161.6 L305.6,160.7 L305.8,159.8 L306.0,158.9" fill="none" stroke="#2563eb" stroke-width="1"/>
  <path d="M166.0,158.9 L166.2,159.8 L166.4,160.7 L166.7,161.6 L167.1,162.6 L167.5,163.5 L168.1,164.3 L168.7,165.2 L169.4,166.1 L170.2,167.0 L171.1,167.8 L172.1,168.7 L173.1,169.5 L174.2,170.3 L175.4,171.1" fill="none" stroke="#2563eb" stroke-width="1"/>
  <path d="M306.0,158.0 L306.0,157.1 L305.8,156.2 L305.6,155.3 L305.3,154.4 L304.9,153.4 L304.5,152.5 L303.9,151.7 L303.3,150.8 L302.6,149.9 L301.8,149.0 L300.9,148.2 L299.9,147.3 L298.9,146.5 L297.8,145.7 L296.6,144.9 L295.4,144.1 L294.0,143.3 L292.6,142.6 L291.2,141.9 L289.6,141.1 L288.0,140.5 L286.4,139.8 L284.6,139.1 L282.8,138.5 L281.0,137.9 L279.1,137.3 L277.1,136.8 L275.1,136.3 L273.1,135.8 L271.0,135.3 L268.9,134.8 L266.7,134.4 L264.5,134.0 L262.2,133.7 L259.9,133.4 L257.6,133.1 L255.3,132.8 L252.9,132.6 L250.6,132.4 L248.2,132.2 L245.7,132.0 L243.3,131.9 L240.9,131.8 L238.4,131.8 L236.0,131.8 L233.6,131.8 L231.1,131.8 L228.7,131.9 L226.3,132.0 L223.8,132.2 L221.4,132.4 L219.1,132.6 L216.7,132.8 L214.4,133.1 L212.1,133.4 L209.8,133.7 L207.5,134.0 L205.3,134.4 L203.1,134.8 L201.0,135.3 L198.9,135.8 L196.9,136.3 L194.9,136.8 L192.9,137.3 L191.0,137.9 L189.2,138.5 L187.4,139.1 L185.6,139.8 L184.0,140.5 L182.4,141.1 L180.8,141.9 L179.4,142.6 L178.0,143.3 L176.6,144.1 L175.4,144.9 L174.2,145.7 L173.1,146.5 L172.1,147.3 L171.1,148.2 L170.2,149.0 L169.4,149.9 L168.7,150.8 L168.1,151.7 L167.5,152.5 L167.1,153.4 L166.7,154.4 L166.4,155.3 L166.2,156.2 L166.0,157.1 L166.0,158.0" fill="none" stroke="#2563eb" stroke-width="1" stroke-dasharray="2,3"/>
  <path d="M236.0,93.1 L236.0,70.4" stroke="#334155" stroke-width="1.3"/>
  <path d="M236.0,65.8 L238.7,72.3 L233.3,72.3 Z" fill="#334155"/>
  <text x="242.0" y="67.9" font-size="12" fill="#334155">Z (north)</text>
  <path d="M175.4,171.1 L57.2,196.7" stroke="#334155" stroke-width="1.5"/>
  <path d="M51.1,198.0 L58.5,192.8 L59.9,199.7 Z" fill="#334155"/>
  <text x="21.1" y="215.0" font-size="12" fill="#334155">γ (vernal equinox)</text>
  <path d="M142.4,116.2 L143.5,116.7 L144.5,117.1 L145.5,117.6 L146.6,118.1 L147.6,118.5 L148.7,119.0 L149.7,119.5 L150.7,119.9 L151.8,120.4 L152.8,120.9 L153.9,121.3 L154.9,121.8 L156.0,122.3 L157.0,122.7 L158.0,123.2 L159.1,123.7 L160.1,124.1 L161.2,124.6 L162.2,125.1 L163.2,125.5 L164.3,126.0 L165.3,126.4 L166.4,126.9 L167.4,127.4 L168.5,127.8 L169.5,128.3 L170.5,128.8 L171.6,129.2" fill="none" stroke="#7c3aed" stroke-width="1.2" stroke-dasharray="5,3"/>
  <path d="M282.0,178.5 L283.0,179.0 L284.1,179.5 L285.1,179.9 L286.2,180.4 L287.2,180.9 L288.2,181.3 L289.3,181.8 L290.3,182.3 L291.4,182.7 L292.4,183.2 L293.4,183.6 L294.5,184.1 L295.5,184.6 L296.6,185.0 L297.6,185.5 L298.7,186.0 L299.7,186.4 L300.7,186.9 L301.8,187.4 L302.8,187.8 L303.9,188.3 L304.9,188.8 L305.9,189.2 L307.0,189.7 L308.0,190.2 L309.1,190.6 L310.1,191.1 L311.2,191.6 L312.2,192.0 L313.2,192.5 L314.3,192.9 L315.3,193.4 L316.4,193.9 L317.4,194.3 L318.4,194.8 L319.5,195.3 L320.5,195.7 L321.6,196.2 L322.6,196.7 L323.7,197.1 L324.7,197.6 L325.7,198.1 L326.8,198.5 L327.8,199.0 L328.9,199.5 L329.9,199.9 L330.9,200.4 L332.0,200.9 L333.0,201.3 L334.1,201.8 L335.1,202.2 L336.2,202.7 L337.2,203.2 L338.2,203.6 L339.3,204.1 L340.3,204.6 L341.4,205.0 L342.4,205.5 L343.4,206.0 L344.5,206.4 L345.5,206.9 L346.6,207.4 L347.6,207.8 L348.7,208.3 L349.7,208.8 L350.7,209.2" fill="none" stroke="#7c3aed" stroke-width="1.2" stroke-dasharray="5,3"/>
  <path d="M93.5,188.8 L96.0,190.4 L98.6,191.9 L101.2,193.3 L104.1,194.8 L107.0,196.2 L110.0,197.6 L113.1,199.0 L116.3,200.3 L119.7,201.6 L123.1,202.8 L126.6,204.0 L130.3,205.2 L134.0,206.3 L137.8,207.4 L141.6,208.5 L145.6,209.5 L149.6,210.4 L153.8,211.4 L157.9,212.2 L162.2,213.1 L166.5,213.8 L170.8,214.6 L175.3,215.3 L179.7,215.9 L184.3,216.5 L188.8,217.0 L193.4,217.5 L198.1,218.0 L202.7,218.3 L207.4,218.7 L212.2,219.0 L216.9,219.2 L221.7,219.4 L226.4,219.5 L231.2,219.6 L236.0,219.6 L240.8,219.6 L245.6,219.5 L250.3,219.4 L255.1,219.2 L259.8,219.0 L264.6,218.7 L269.3,218.3 L273.9,218.0 L278.6,217.5 L283.2,217.0 L287.7,216.5 L292.3,215.9 L296.7,215.3 L301.2,214.6 L305.5,213.8 L309.8,213.1 L314.1,212.2 L318.2,211.4 L322.4,210.4 L326.4,209.5 L330.4,208.5 L334.2,207.4 L338.0,206.3 L341.7,205.2" fill="none" stroke="#7c3aed" stroke-width="2"/>
  <path d="M341.7,205.2 L335.5,210.2 L333.8,204.2 Z" fill="#7c3aed"/>
  <text x="209.1" y="237.5" font-size="15" font-weight="bold" fill="#7c3aed">Ω</text>
  <path d="M294.5,184.1 L294.3,182.7 L294.1,181.3 L293.9,179.8 L293.7,178.4 L293.5,177.0 L293.2,175.5 L293.0,174.1 L292.7,172.6 L292.4,171.1 L292.0,169.7 L291.7,168.2 L291.3,166.7 L291.0,165.3 L290.6,163.8 L290.2,162.3 L289.8,160.8 L289.3,159.3 L288.9,157.9 L288.4,156.4 L287.9,154.9 L287.4,153.4 L286.9,151.9 L286.3,150.4 L285.8,149.0 L285.2,147.5 L284.6,146.0 L284.0,144.6 L283.4,143.1 L282.8,141.6 L282.2,140.2 L281.5,138.7 L280.8,137.3 L280.2,135.9 L279.5,134.4 L278.8,133.0 L278.0,131.6 L277.3,130.2 L276.6,128.8 L275.8,127.4 L275.0,126.0 L274.3,124.7 L273.5,123.3 L272.7,122.0 L271.8,120.6 L271.0,119.3 L270.2,118.0 L269.3,116.7 L268.5,115.4 L267.6,114.1 L266.7,112.9 L265.8,111.6 L264.9,110.4 L264.0,109.1 L263.1,107.9 L262.2,106.8 L261.3,105.6 L260.3,104.4 L259.4,103.3 L258.4,102.1 L257.5,101.0" fill="none" stroke="#c2410c" stroke-width="2"/>
  <path d="M257.5,101.0 L264.6,104.7 L259.9,108.7 Z" fill="#c2410c"/>
  <text x="261.2" y="144.5" font-size="15" font-weight="bold" font-style="italic" fill="#c2410c">ω</text>
  <path d="M252.5,114.2 L252.7,113.6 L253.0,113.0 L253.2,112.3 L253.4,111.7 L253.7,111.1 L253.9,110.5 L254.1,109.9 L254.4,109.3 L254.6,108.7 L254.8,108.1 L255.1,107.4 L255.3,106.8 L255.5,106.2 L255.8,105.6 L256.0,105.0 L256.2,104.4 L256.4,103.8 L256.7,103.1 L256.9,102.5 L257.1,101.9 L257.4,101.3 L257.6,100.7 L257.8,100.1 L258.1,99.5 L258.3,98.8 L258.5,98.2 L258.8,97.6 L259.0,97.0 L259.2,96.4 L259.5,95.8 L259.7,95.2 L259.9,94.6 L260.1,93.9 L260.4,93.3 L260.6,92.7 L260.8,92.1 L261.1,91.5 L261.3,90.9 L261.5,90.3 L261.8,89.6" fill="none" stroke="#c2410c" stroke-width="1.2" stroke-dasharray="4,3"/>
  <path d="M312.6,192.2 L312.4,191.2 L312.1,190.2 L311.9,189.3 L311.7,188.3 L311.5,187.3 L311.2,186.4 L311.0,185.4 L310.8,184.4 L310.5,183.5 L310.3,182.5 L310.0,181.5 L309.7,180.6 L309.5,179.6 L309.2,178.6 L308.9,177.7 L308.7,176.7 L308.4,175.8 L308.1,174.8 L307.8,173.9 L307.5,172.9 L307.2,171.9 L306.9,171.0 L306.6,170.0 L306.3,169.1 L306.0,168.1 L305.7,167.2 L305.3,166.3 L305.0,165.3 L304.7,164.4 L304.3,163.4 L304.0,162.5 L303.7,161.5 L303.3,160.6 L303.0,159.7 L302.6,158.7 L302.3,157.8 L301.9,156.9 L301.5,156.0 L301.2,155.0 L300.8,154.1 L300.4,153.2 L300.0,152.3 L299.7,151.4 L299.3,150.4 L298.9,149.5 L298.5,148.6 L298.1,147.7 L297.7,146.8 L297.3,145.9 L296.9,145.0 L296.5,144.1 L296.1,143.2 L295.7,142.3 L295.2,141.4 L294.8,140.5 L294.4,139.7 L294.0,138.8 L293.5,137.9 L293.1,137.0 L292.7,136.1 L292.2,135.3 L291.8,134.4 L291.3,133.5 L290.9,132.7 L290.4,131.8 L290.0,130.9 L289.5,130.1 L289.1,129.2 L288.6,128.4 L288.1,127.5 L287.7,126.7 L287.2,125.9 L286.7,125.0 L286.2,124.2 L285.8,123.4 L285.3,122.5 L284.8,121.7 L284.3,120.9 L283.8,120.1 L283.3,119.3 L282.8,118.4 L282.3,117.6 L281.8,116.8 L281.3,116.0 L280.8,115.2 L280.3,114.4 L279.8,113.6 L279.3,112.9 L278.8,112.1 L278.3,111.3 L277.7,110.5 L277.2,109.7 L276.7,109.0 L276.2,108.2 L275.6,107.4 L275.1,106.7 L274.6,105.9 L274.0,105.2 L273.5,104.4 L273.0,103.7 L272.4,102.9 L271.9,102.2 L271.3,101.5 L270.8,100.7 L270.2,100.0 L269.7,99.3 L269.1,98.6 L268.6,97.9 L268.0,97.2 L267.5,96.5 L266.9,95.8 L266.3,95.1 L265.8,94.4 L265.2,93.7 L264.6,93.0 L264.1,92.3 L263.5,91.6 L262.9,91.0 L262.3,90.3 L261.8,89.6 L261.2,89.0 L260.6,88.3 L260.0,87.7 L259.4,87.0 L258.9,86.4 L258.3,85.8 L257.7,85.1 L257.1,84.5 L256.5,83.9 L255.9,83.3 L255.3,82.7 L254.7,82.0 L254.1,81.4 L253.5,80.8 L252.9,80.2 L252.3,79.7 L251.7,79.1 L251.1,78.5 L250.5,77.9 L249.9,77.3 L249.3,76.8 L248.7,76.2 L248.1,75.7 L247.5,75.1 L246.9,74.6 L246.3,74.0 L245.6,73.5 L245.0,73.0 L244.4,72.4 L243.8,71.9 L243.2,71.4 L242.6,70.9 L242.0,70.4 L241.3,69.9 L240.7,69.4 L240.1,68.9 L239.5,68.4 L238.8,67.9 L238.2,67.5 L237.6,67.0 L237.0,66.5 L236.3,66.1 L235.7,65.6 L235.1,65.2 L234.5,64.7 L233.8,64.3 L233.2,63.9 L232.6,63.4 L231.9,63.0 L231.3,62.6 L230.7,62.2 L230.0,61.8 L229.4,61.4 L228.8,61.0 L228.2,60.6 L227.5,60.2 L226.9,59.9 L226.2,59.5 L225.6,59.1 L225.0,58.8 L224.3,58.4 L223.7,58.1 L223.1,57.7 L222.4,57.4 L221.8,57.1 L221.2,56.8 L220.5,56.4 L219.9,56.1 L219.3,55.8 L218.6,55.5 L218.0,55.2 L217.4,55.0 L216.7,54.7 L216.1,54.4 L215.4,54.1 L214.8,53.9 L214.2,53.6 L213.5,53.4 L212.9,53.1 L212.3,52.9 L211.6,52.7 L211.0,52.5 L210.4,52.3 L209.7,52.1 L209.1,51.9 L208.5,51.7 L207.8,51.5 L207.2,51.3 L206.6,51.1 L206.0,51.0 L205.3,50.8 L204.7,50.6 L204.1,50.5 L203.4,50.4 L202.8,50.2 L202.2,50.1 L201.6,50.0 L201.0,49.9 L200.3,49.8 L199.7,49.7 L199.1,49.6 L198.5,49.5 L197.8,49.4 L197.2,49.3 L196.6,49.3 L196.0,49.2 L195.4,49.2 L194.8,49.1 L194.2,49.1 L193.6,49.1 L192.9,49.1 L192.3,49.1 L191.7,49.1 L191.1,49.1 L190.5,49.1 L189.9,49.1 L189.3,49.1 L188.7,49.2 L188.1,49.2 L187.5,49.2 L186.9,49.3 L186.3,49.4 L185.8,49.4 L185.2,49.5" fill="none" stroke="#dc2626" stroke-width="2.4"/>
  <path d="M297.9,288.4 L298.4,287.9 L298.9,287.4 L299.4,286.8 L299.9,286.3 L300.3,285.7 L300.8,285.2 L301.3,284.6 L301.7,284.0 L302.2,283.4 L302.6,282.8 L303.1,282.2 L303.5,281.6 L303.9,281.0 L304.3,280.3 L304.7,279.7 L305.2,279.0 L305.5,278.4 L305.9,277.7 L306.3,277.0 L306.7,276.4 L307.1,275.7 L307.4,275.0 L307.8,274.3 L308.1,273.6 L308.5,272.9 L308.8,272.1 L309.1,271.4 L309.4,270.7 L309.7,269.9 L310.0,269.2 L310.3,268.4 L310.6,267.7 L310.9,266.9 L311.2,266.1 L311.5,265.4 L311.7,264.6 L312.0,263.8 L312.2,263.0 L312.5,262.2 L312.7,261.4 L312.9,260.6 L313.1,259.8 L313.4,259.0 L313.6,258.1 L313.8,257.3 L314.0,256.5 L314.2,255.6 L314.3,254.8 L314.5,253.9 L314.7,253.1 L314.8,252.2 L315.0,251.4 L315.1,250.5 L315.3,249.6 L315.4,248.8 L315.5,247.9 L315.7,247.0 L315.8,246.1 L315.9,245.3 L316.0,244.4 L316.1,243.5 L316.2,242.6 L316.3,241.7 L316.3,240.8 L316.4,239.9 L316.5,238.9 L316.5,238.0 L316.6,237.1 L316.6,236.2 L316.7,235.3 L316.7,234.4 L316.7,233.4 L316.7,232.5 L316.8,231.6 L316.8,230.6 L316.8,229.7 L316.8,228.8 L316.8,227.8 L316.7,226.9 L316.7,225.9 L316.7,225.0 L316.7,224.0 L316.6,223.1 L316.6,222.1 L316.5,221.2 L316.5,220.2 L316.4,219.3 L316.4,218.3 L316.3,217.4 L316.2,216.4 L316.1,215.4 L316.0,214.5 L315.9,213.5 L315.8,212.5 L315.7,211.6 L315.6,210.6 L315.5,209.7 L315.4,208.7 L315.3,207.7 L315.1,206.7 L315.0,205.8 L314.9,204.8 L314.7,203.8 L314.6,202.9 L314.4,201.9 L314.2,200.9 L314.1,200.0 L313.9,199.0 L313.7,198.0 L313.6,197.0 L313.4,196.1 L313.2,195.1 L313.0,194.1 L312.8,193.2 L312.6,192.2" fill="none" stroke="#dc2626" stroke-width="2.4"/>
  <circle cx="261.8" cy="89.6" r="4" fill="#c2410c"/>
  <text x="269.8" y="85.6" font-size="12" fill="#c2410c">perigee</text>
  <path d="M151.2,176.1 L145.0,168.3 L152.5,166.2 Z" fill="#dc2626"/>
  <path d="M312.6,192.2 L358.2,177.9" stroke="#64748b" stroke-width="1.3"/>
  <path d="M345.8,181.7 L345.8,180.6 L345.8,179.5 L345.7,178.4 L345.6,177.3 L345.5,176.2 L345.3,175.1 L345.2,174.0 L345.0,173.0 L344.7,171.9 L344.5,170.9 L344.2,169.9 L343.9,168.9 L343.6,167.9 L343.2,167.0 L342.9,166.1 L342.5,165.2 L342.0,164.3 L341.6,163.4 L341.1,162.6 L340.6,161.8 L340.1,161.0 L339.6,160.2 L339.0,159.5 L338.4,158.8 L337.8,158.1 L337.2,157.4 L336.6,156.8 L335.9,156.2 L335.2,155.6 L334.5,155.1 L333.8,154.5 L333.1,154.1 L332.3,153.6 L331.6,153.2 L330.8,152.8 L330.0,152.4 L329.2,152.1 L328.3,151.8 L327.5,151.5 L326.7,151.3 L325.8,151.1 L324.9,150.9 L324.1,150.8 L323.2,150.7 L322.3,150.6 L321.4,150.6 L320.4,150.6 L319.5,150.6 L318.6,150.7 L317.7,150.8 L316.7,151.0 L315.8,151.1 L314.9,151.3 L313.9,151.6 L313.0,151.8 L312.0,152.1 L311.1,152.4 L310.2,152.8 L309.2,153.2 L308.3,153.6" fill="none" stroke="#16a34a" stroke-width="2"/>
  <path d="M308.3,153.6 L313.9,147.9 L316.3,153.6 Z" fill="#16a34a"/>
  <text x="342.0" y="147.8" font-size="15" font-weight="bold" font-style="italic" fill="#16a34a">i</text>
  <text x="364.8" y="189.0" font-size="11.5" fill="#64748b">east</text>
  <circle cx="312.6" cy="192.2" r="4.5" fill="#dc2626"/>
  <text x="303.6" y="210.2" font-size="13" font-weight="bold" fill="#dc2626" text-anchor="end">AN</text>
  <circle cx="142.4" cy="116.2" r="3.5" fill="#dc2626" fill-opacity="0.6"/>
  <text x="135.4" y="120.2" font-size="12" fill="#dc2626" text-anchor="end">DN</text>
  <rect x="150.6" y="63.2" width="12" height="8" fill="#f59e0b" stroke="#92400e"/>
  <text x="166.6" y="71.2" font-size="12" fill="#92400e">satellite</text>
  <text x="222.0" y="120.0" text-anchor="middle" font-size="13" fill="#1e3a5f">Earth</text>
  <text x="12" y="79.2" font-size="12" fill="#64748b">equatorial</text>
  <text x="12" y="94.2" font-size="12" fill="#64748b">plane</text>
  <text x="297.7" y="301.2" font-size="12.5" font-weight="bold" fill="#dc2626">orbit plane</text>
  <text x="464" y="322" font-size="11.5" fill="#64748b" font-style="italic" text-anchor="end">not to scale; i = 97.4°</text>
</svg>

**Figure 7.1** — Classical orbital elements, drawn for a Sun-synchronous orbit at $i = 97.4°$ (retrograde): the orbit plane, the equatorial plane, the ascending and descending nodes (AN, DN) and the line of nodes. The inclination $i$ is the angle between the two planes at the ascending node, measured from the local east direction in the equatorial plane to the direction of motion; because $i > 90°$ the satellite crosses the equator northbound heading slightly west of north. The right ascension of the ascending node $\Omega$ is measured in the equatorial plane, eastward from the vernal-equinox direction γ to the ascending node. The argument of perigee $\omega$ is measured in the orbit plane, in the direction of motion, from the ascending node to perigee. Not to scale; the eccentricity is exaggerated so that perigee is visible (a real SSO is near-circular).

### 7.1.1 Key equations

Throughout this book the Earth constants are $R_E = 6378.137$ km (WGS-84 equatorial radius), $\mu = 398\,600.44$ km³/s² $= 3.986\,00 \times 10^{14}$ m³/s² and $J_2 = 1.0826 \times 10^{-3}$ (Part V §V.1).

> **Key equations — orbital mechanics fundamentals**
>
> **Orbital period** (circular orbit; Part V §V.2):
> $$T = 2\pi \sqrt{\frac{a^3}{\mu}}$$
> where $a = R_E + h$ is the semi-major axis.
>
> **Orbital velocity** (circular):
> $$v = \sqrt{\frac{\mu}{a}}$$
>
> **Sun-synchronous inclination** ($J_2$-driven RAAN precession of 360° per year; Part V §V.4):
> $$\cos i = -\frac{2 \dot{\Omega}_{\text{req}} \, a^{7/2}}{3 R_E^2 \, J_2 \, \sqrt{\mu}}$$
> where $\dot{\Omega}_{\text{req}} = \dfrac{2\pi}{365.25 \times 86\,400} = 1.991 \times 10^{-7}$ rad/s.

*[Source: Rickman [17], slides 102–108 (J₂ nodal precession and the Sun-synchronous condition); derivations in Part V]*

### 7.1.2 Eclipse fraction and the β-angle

Whether, and for how long, a circular orbit passes through Earth's shadow depends on the **solar β-angle**: the angle between the Sun vector and the orbit plane. It is obtained from the orbit orientation and the Sun's position (right ascension $\alpha_\odot$, declination $\delta_\odot$):

$$\sin\beta = \cos\delta_\odot \sin i \sin(\Omega - \alpha_\odot) + \sin\delta_\odot \cos i$$

Because $\Omega$ precesses and the Sun moves along the ecliptic, β varies through the year. For a Sun-synchronous orbit the precession tracks the Sun, so β stays within a narrow band fixed by the LTAN (a dawn–dusk orbit has $|\beta|$ near 90° and is almost never eclipsed; a 10:30 LTAN orbit has $|\beta|$ of order 20–30°). For an ISS-like orbit β sweeps a wide range and can reach the fully sunlit condition for a few days at a time.

*[Source: Rickman [17], slides 124–128 (definition, formula and seasonal variation of β; written there with the Sun's ecliptic longitude, which is equivalent to the right-ascension–declination form above) and slides 134–139 (eclipse entry and exit angles and the eclipse fraction of a circular orbit)]*

> **Key equation — eclipse fraction (circular orbit, cylindrical shadow; Part V §V.5)**
>
> Define the shadow half-angle seen from the orbit, $\beta^* = \arcsin\!\left(\dfrac{R_E}{R_E + h}\right)$. For $|\beta| < \beta^*$,
> $$f_{\text{ecl}} = \frac{1}{\pi} \arccos\left(\frac{\sqrt{h^2 + 2 R_E h}}{(R_E + h)\cos\beta}\right)$$
> and for $|\beta| \geq \beta^*$ the orbit is fully sunlit ($f_{\text{ecl}} = 0$).
>
> **Corollary: worst case, β = 0** (Sun in the orbit plane). Since $\sqrt{h^2 + 2R_E h}/(R_E + h) = \sqrt{1 - (R_E/(R_E+h))^2} = \cos\beta^*$, the maximum eclipse fraction is simply
> $$f_{\text{ecl,max}} = \frac{\beta^*}{\pi} = \frac{1}{\pi}\arcsin\!\left(\frac{R_E}{R_E + h}\right)$$
> This is the value used for power sizing in Chapter 9 unless the mission's β-angle history is known to exclude β = 0.

Figure 7.2 shows both halves of this behaviour: the annual β-angle envelope for an ISS-like orbit and a 10:30 LTAN Sun-synchronous orbit (top), and the eclipse fraction as a function of β, with its plateau near β = 0 and its sharp fall to zero at $\beta^*$ (bottom).

![β-angle envelope over a year and eclipse fraction versus β.](../assets/figures/fig_beta_eclipse.png)

**Figure 7.2** — Top: annual β-angle envelope for an ISS-like orbit (51.6°, 400 km) and a 10:30 LTAN Sun-synchronous orbit (98°, 600 km). Bottom: eclipse fraction versus β for the same two orbits; the plateau at low |β| is the worst-case value used for power sizing, and the orbit is fully sunlit beyond $\beta^*$ (≈ 70° at 400 km, ≈ 66° at 600 km).

---

## 7.2 Worked examples: orbital computations

> **Worked example — 500 km circular LEO**
>
> **Given:** $h = 500$ km, circular orbit.
>
> **Step 1: Semi-major axis**
> $a = 6378.137 + 500 = 6878.137$ km $= 6.878 \times 10^6$ m
>
> **Step 2: Orbital period**
> $a^3 = 6878.137^3 = 3.254 \times 10^{11}$ km³; $\quad a^3/\mu = 3.254 \times 10^{11} / 398\,600.44 = 8.163 \times 10^{5}$ s²
>
> $T = 2\pi \sqrt{8.163 \times 10^{5}} = 2\pi \times 903.5 = 5677$ s $\approx$ **94.6 min**
>
> **Step 3: Orbital velocity**
> $v = \sqrt{\dfrac{398\,600.44}{6878.137}} = \sqrt{57.95} =$ **7.613 km/s**
>
> **Step 4: Shadow half-angle and maximum eclipse fraction (β = 0)**
> $\beta^* = \arcsin\!\left(\dfrac{6378.137}{6878.137}\right) = \arcsin(0.9273) = 68.0°$
>
> Check via the general form: $\sqrt{h^2 + 2R_E h} = \sqrt{500^2 + 2 \times 6378.137 \times 500} = \sqrt{6\,628\,137} = 2574.5$ km; $\;2574.5/6878.137 = 0.3743$; $\;\arccos(0.3743) = 68.0°$ ✓
>
> $f_{\text{ecl,max}} = 68.0/180 =$ **0.378** (37.8 %)
>
> **Step 5: Eclipse and sunlight duration**
> $t_{\text{ecl}} = 94.6 \times 0.378 =$ **35.8 min**; $\quad t_{\text{sun}} = 94.6 - 35.8 =$ **58.8 min**
>
> **Step 6: Sun-synchronous inclination**
> $a^{7/2} = a^3 \sqrt{a} = 3.254 \times 10^{20} \times 2622.6 = 8.534 \times 10^{23}$ (SI units)
>
> Numerator: $2 \times 1.991 \times 10^{-7} \times 8.534 \times 10^{23} = 3.398 \times 10^{17}$
>
> Denominator: $3 \times (6.378137 \times 10^6)^2 \times 1.0826 \times 10^{-3} \times \sqrt{3.986 \times 10^{14}} = 3 \times 4.068 \times 10^{13} \times 1.0826 \times 10^{-3} \times 1.9965 \times 10^{7} = 2.638 \times 10^{18}$
>
> $\cos i = -\dfrac{3.398 \times 10^{17}}{2.638 \times 10^{18}} = -0.1288 \Rightarrow i \approx$ **97.4°**

> **Check: 450 km Sun-synchronous orbit** (the altitude used for the Part V §V.2 verification):
> $a = 6828.137$ km; $a^3/\mu = 3.1835 \times 10^{11}/398\,600.44 = 7.987 \times 10^{5}$ s²; $\sqrt{\cdot} = 893.7$ s; $T = 2\pi \times 893.7 = 5615$ s $\approx$ **93.6 min**. Using the older $R_E = 6371$ km value gives 93.5 min; the difference is below 0.2 % but every number in this book uses 6378.137 km so that the chapters agree.

---

## 7.3 Orbit selection trade-offs

Few early choices reach as far as the orbit. Once the altitude and inclination are set, the image resolution, the link budget, the eclipse and hence the battery, the radiation dose, the natural lifetime and the disposal plan all follow from them. The table shows which way each quantity moves as the altitude changes.

*[Source: each row is worked in this book — coverage and resolution §7.4, debris rules and lifetime §7.3.2–§7.3.3, dose §7.6.1, eclipse §7.1.2, link budget Chapter 11; ESA, "Types of orbits" [20] (LEO, its drag-set lower limit, and the sun-synchronous orbit). Further reading: SMAD4 Ch. 10 and Ch. 13 [2]]*

| Parameter | Lower altitude (300–400 km) | Higher altitude (600–800 km) |
|-----------|------------------------------|-------------------------------|
| **GSD** | Better (shorter range to target) | Worse (longer range) |
| **Orbital lifetime** | Short (months to a few years, natural decay) | Long (25–100+ years) |
| **Debris compliance** | Easy (FCC 5-year rule met naturally) | May require active deorbit propulsion |
| **Radiation (TID)** | Lower (of order 1–3 krad/yr behind 2–3 mm Al; §7.6.1) | Higher (≈ 3.5–5.6 krad/yr at 800 km behind 2.5 mm Al) |
| **Launch cost** | Lower ΔV to orbit | Slightly higher |
| **Link budget** | Better (shorter slant range) | Worse (longer path loss) |
| **Coverage/swath** | Narrower per pass | Wider per pass |
| **Atmospheric drag** | Significant (limits lifetime) | Negligible above ~700 km |
| **Eclipse fraction (β = 0)** | ~38–39 % | ~35–37 % |

### 7.3.1 Orbit types and applications

| Orbit | Altitude | Inclination | Best for | Real example |
|-------|----------|-------------|----------|-------------|
| **LEO (non-SSO)** | 300–600 km | Any | Technology demos, ISS deployment | Many CubeSats |
| **SSO** | 400–800 km | 97–99° | EO (consistent solar illumination) | Planet SuperDove (475–525 km) |
| **ISS orbit** | ~410 km | 51.6° | ISS-deployed CubeSats | NanoRacks deployments |
| **MEO** | 2000–20 200 km | Various | Navigation | GPS (20 200 km) |
| **GEO** | 35 786 km | 0° | Comms, weather | Anik F2 (Telesat) |
| **HEO (Molniya)** | 500–40 000 km | 63.4° | High-latitude coverage | Meridian (Russia) |
| **Lunar NRHO** | 1500–70 000 km | Lunar | Cislunar operations | CAPSTONE (NASA/Advanced Space) |

*[Source: ESA, "Types of orbits" [20] (LEO, MEO, GEO, sun-synchronous and highly eccentric orbits and their uses); Rickman [17], slides 102 and 109–110 (the 63.4° inclination at which the perigee stops drifting, and the Molniya orbit); SuperDove altitudes [12, 13]]*

### 7.3.2 Debris compliance rules

| Rule | Requirement | Applies to |
|------|------------|-----------|
| **IADC guideline** (Rev 4, 2025) | Post-mission disposal within 25 years at most, and as short as practicable | International (voluntary but expected) |
| **FCC rule** (2024+) | Post-mission disposal within **5 years** | All FCC-licensed LEO satellites |
| **ECSS-U-AS-10C Rev.2** (2024) | Adoption of ISO 24113:2023 with ECSS modifications | ESA and other ECSS-applying projects |
| **ISED (Canada)** (SMSE-009-26, 2026) | De-orbit within **5 years** of end of operational life | Canadian-licensed LEO satellites (launched from two years after the decision) |

**Critical altitude boundaries for FCC 5-year compliance** (typical CubeSat ballistic coefficients, mean solar activity):

| Altitude | Natural lifetime | FCC compliant? | Action needed |
|----------|-----------------|---------------|---------------|
| < 450 km | < 5 years | Yes | None (natural decay) |
| 450–550 km | 5–20 years | Marginal | Drag augmentation may suffice |
| 550–650 km | 20–50 years | **No** | Active deorbit (propulsion or drag sail) |
| > 700 km | > 100 years | **No** | Propulsion mandatory |

*[Source: IADC-02-01 Rev 4, Sec. 5.3.2; FCC 22-74; ECSS-U-AS-10C Rev.2; ISED SMSE-009-26. The natural-lifetime bands come from the drag-decay estimate of §7.3.3 and Figure 3.2 and agree with NASA's small-spacecraft survey [21], §13.1 and §13.2.1: spacecraft released near 400 km decay within five years, while above 500 km decay within five years is not assured and some will not re-enter within 25 years]*

### 7.3.3 Orbital lifetime from first principles

Chapter 3 §3.6.4 introduced the ballistic coefficient $B = m/(C_D A)$, the lifetime-versus-altitude chart (Figure 3.2) and a quick rule of thumb. The rule of thumb is a curve fit for mid-altitude, moderate-$B$ spacecraft and badly overestimates lifetime below about 500 km (it returns ~18 years at 400 km for a 4 kg, 0.03 m² 3U CubeSat, which is wrong by more than an order of magnitude). The physically based estimate is short and worth doing properly.

For a circular orbit, drag removes semi-major axis at the rate

$$\frac{da}{dt} = -\sqrt{\mu a}\,\frac{\rho}{B}, \qquad B = \frac{m}{C_D A}$$

(this follows from the per-orbit decrement $\Delta a = -2\pi\,\rho\,a^2/B$ divided by the period). Because atmospheric density falls roughly exponentially with altitude, $\rho \propto e^{-h/H}$ with scale height $H$, almost all of the remaining lifetime is spent within the first scale height below the initial altitude, so

$$\tau \approx \frac{H}{|da/dt|_{h_0}} = \frac{H\,B}{\rho(h_0)\sqrt{\mu a}}$$

> **Worked example — 3U CubeSat lifetime at 400 km and 500 km**
>
> **Given:** $m = 4$ kg, tumbling-average area $A = 0.03$ m², $C_D = 2.2$, so $B = 4/(2.2 \times 0.03) = 60.6$ kg/m².
>
> **400 km, mean solar activity:** $\rho \approx 2.8 \times 10^{-12}$ kg/m³, $H \approx 58$ km.
> $\sqrt{\mu a} = \sqrt{3.986 \times 10^{14} \times 6.778 \times 10^{6}} = 5.20 \times 10^{10}$ m²/s
> $|da/dt| = 5.20 \times 10^{10} \times 2.8 \times 10^{-12} / 60.6 = 2.4 \times 10^{-3}$ m/s $= 207$ m/day $= 76$ km/yr
> $\tau \approx 58 / 76 \approx 0.76$ yr $\approx$ **9 months**
>
> Across the solar cycle the density at 400 km varies by roughly a factor of 8 ($\sim 1 \times 10^{-12}$ at solar minimum to $\sim 8 \times 10^{-12}$ at solar maximum), so the lifetime ranges from about **3 months (solar maximum) to about 2 years (solar minimum)**.
>
> **500 km, mean solar activity:** $\rho \approx 5 \times 10^{-13}$ kg/m³, $H \approx 65$ km, $\sqrt{\mu a} = 5.24 \times 10^{10}$ m²/s.
> $|da/dt| = 5.24 \times 10^{10} \times 5 \times 10^{-13} / 60.6 = 4.3 \times 10^{-4}$ m/s $= 13.6$ km/yr; $\quad \tau \approx 65/13.6 \approx$ **5 years** (roughly 2–12 years across the cycle).
>
> **Reading the result.** At 400 km a 3U CubeSat re-enters naturally in about a year and needs no deorbit device; at 500 km the design sits on the FCC 5-year boundary and the answer depends on the launch date within the solar cycle. For a precise figure use a density model (NRLMSISE-00 or JB2008) and numerical propagation; the estimate above is accurate to within a factor of two, which is enough to decide whether a deorbit subsystem is required.

### 7.3.4 Perturbation effects

| Perturbation | Cause | Effect on orbit | Design impact |
|-------------|-------|----------------|---------------|
| **$J_2$ (Earth oblateness)** | Equatorial bulge | RAAN precession, argument of perigee drift | Enables Sun-synchronous; frozen orbits at $\omega = 90°$ |
| **Atmospheric drag** | Residual atmosphere | Semi-major axis decay, eventual re-entry | Limits lifetime below ~600 km; drives propulsion need |
| **Solar radiation pressure** | Photon momentum | Eccentricity oscillations, orbit perturbation | Significant for large A/m ratio (drag sails, large SA) |
| **Third-body (Moon/Sun)** | Gravitational pull | Long-period oscillations in $e$, $i$ | Significant for GEO and HEO; negligible for LEO |
| **Magnetic field** | Lorentz force on charged S/C | Very small drag-like effect | Negligible for most missions |

*[Source: Hughes, GMAT Mathematical Specifications [19], §5.2.1–§5.2.4 (non-spherical gravity, Sun and Moon point-mass gravity, drag and solar radiation pressure as force models); Rickman [17], slides 101–110 (J₂ precession of the node and of the perigee). The magnetic-field row is the authors' order-of-magnitude note]*

---

## 7.4 Ground coverage and revisit

> **Key equations — ground coverage**
>
> **Swath width** (nadir-pointing sensor with half-cone angle $\theta$):
> $$W_{\text{swath}} = 2h \tan\theta$$
>
> **Ground-track spacing** (single satellite in LEO). Earth rotates beneath the orbit by $\omega_E T$ per revolution; for $T = 94.6$ min,
> $$\Delta_{\text{lon}} = \frac{360°}{86\,164 \text{ s}} \times 5677 \text{ s} \approx 23.7° \approx 2640 \text{ km at the equator}$$
> (for a Sun-synchronous orbit the nodal precession adds about 0.07° per orbit in the opposite sense, which is negligible here).
>
> **Revisit time** (approximate, single satellite, swath narrower than the track spacing):
> $$t_{\text{revisit}} \approx \frac{\Delta_{\text{lon}}}{W_{\text{swath}}} \times T_{\text{orbit}}$$
>
> **Constellation revisit** ($N$ identical satellites, evenly phased):
> $$t_{\text{revisit,constellation}} \approx \frac{t_{\text{revisit,single}}}{N}$$

**Example (SuperDove constellation):** Planet operates a constellation of more than a hundred Dove and SuperDove satellites (over 360 Doves had been launched by 2021). With a ~32.5 km SuperDove frame width the single-satellite revisit at the equator would be $(2640/32.5) \times 94.6$ min $\approx 81$ orbits $\approx 5$ days; with many satellites spread along the orbit planes the constellation achieves near-daily global revisit.

Figure 7.3 shows one and a half revolutions of a 600 km Sun-synchronous ground track. Each successive ascending-node crossing is displaced westward by $\Delta_{\text{lon}}$, the track reaches latitude $\pm(180° - i) \approx \pm 82°$, and a mid-latitude site such as Ottawa is overflown on only a fraction of the daily passes, so the revisit is set by the swath as well as by the orbit.

![Ground track of a 600 km Sun-synchronous orbit.](../assets/figures/fig_ground_track.png)

**Figure 7.3** — Ground track of a 600 km Sun-synchronous orbit ($i = 97.79°$) over one and a half revolutions. Successive tracks shift westward by the Earth rotation during one orbit (≈ 24°); the maximum latitude reached is $180° - i$.

### 7.4.1 Ground-station contact geometry

The length of a pass depends on the minimum elevation angle $\varepsilon_{\min}$ at which the station can track (typically 5–10°). The Earth central angle from the station to the satellite at that elevation is

$$\lambda_{\max} = \arccos\!\left(\frac{R_E}{R_E + h}\cos\varepsilon_{\min}\right) - \varepsilon_{\min}$$

and the longest (overhead) pass lasts approximately

$$t_{\text{contact,max}} \approx \frac{T}{\pi}\,\lambda_{\max} \quad (\lambda_{\max} \text{ in radians})$$

> **Example (500 km, $\varepsilon_{\min} = 10°$):** $\dfrac{R_E}{R_E+h}\cos 10° = 0.9273 \times 0.9848 = 0.9132$; $\arccos(0.9132) = 24.0°$; $\lambda_{\max} = 24.0° - 10° = 14.0° = 0.245$ rad; $t_{\text{contact,max}} = (5677/\pi) \times 0.245 \approx 442$ s $\approx$ **7.4 min**. With a 5° mask the same orbit gives $\lambda_{\max} = 17.5°$ and about 9.2 min.

**Planning values.** At 500 km with a 10° mask the geometry above limits an overhead pass to about 7–8 min. Most passes do not go overhead and are shorter, about 5 min on average, and a station at mid-latitude can expect 4–6 usable passes a day. Treat these as planning figures only: once the station is chosen, a pass prediction for its actual location replaces them. Chapter 17 develops the full pass geometry (slant range, Doppler and elevation profile) for the ground-segment design.

---

## 7.5 Hohmann transfer and deorbit

> **Key equations — Hohmann transfer** (Part V §V.3 gives the LEO → GEO sanity check)
>
> For two coplanar circular orbits of radii $r_1$ and $r_2$, the cheapest transfer that uses two impulsive burns follows a half-ellipse that touches the inner circle at one end and the outer circle at the other; the two burns are
>
> $$\Delta V_1 = \sqrt{\frac{\mu}{r_1}} \left(\sqrt{\frac{2r_2}{r_1 + r_2}} - 1\right)$$
>
> $$\Delta V_2 = \sqrt{\frac{\mu}{r_2}} \left(1 - \sqrt{\frac{2r_1}{r_1 + r_2}}\right)$$
>
> $$\Delta V_{\text{total}} = |\Delta V_1| + |\Delta V_2|$$

*[Source: derived from the vis-viva equation in Part V §V.3; JPL, Basics of Space Flight [18], Ch. 4 (Hohmann transfer orbits)]*

Figure 7.4 illustrates the geometry for the classic LEO-to-GEO case: a burn at perigee raises apogee to the target radius, and a second burn at apogee circularises. The same equations, with $r_2 < r_1$, describe a deorbit burn.

![Hohmann transfer from 400 km LEO to GEO.](../assets/figures/fig_hohmann.png)

**Figure 7.4** — Hohmann transfer from a 400 km circular orbit to GEO: $\Delta V_1 \approx 2.40$ km/s at perigee, $\Delta V_2 \approx 1.46$ km/s at apogee, total ≈ 3.85 km/s, transfer time ≈ 5.3 h. Part V §V.3 reproduces these numbers.

> **Worked example — deorbit from 600 km to a 200 km re-entry perigee**
>
> $r_1 = 6378.137 + 600 = 6978.137$ km, $\quad r_2 = 6378.137 + 200 = 6578.137$ km
>
> $\sqrt{\mu/r_1} = \sqrt{398\,600.44/6978.137} = \sqrt{57.12} = 7.558$ km/s
>
> $\sqrt{\dfrac{2r_2}{r_1 + r_2}} = \sqrt{\dfrac{13\,156.27}{13\,556.27}} = \sqrt{0.9705} = 0.9851$
>
> $\Delta V_1 = 7.558 \times (0.9851 - 1) = 7.558 \times (-0.0149) = -0.112$ km/s
>
> $\Delta V_{\text{deorbit}} \approx$ **112 m/s** (only the first burn is needed: once perigee is inside the dense atmosphere, drag completes the job)

This deorbit ΔV is a critical input to the propulsion sizing in Chapter 12 and to the debris-compliance decision of §7.3.2.

---

## 7.6 Radiation environment

*[Source: published dose values from References 14–16 (two NASA technical memoranda and an open-access Small Satellite Conference paper); ECSS-E-ST-10-04C Rev.1 for the environment models. Further reading: SMAD4 Ch. 7 [2]]*

### 7.6.1 Total ionising dose (TID) by orbit

The dose a spacecraft accumulates in LEO comes mainly from trapped particles: the protons of the inner Van Allen belt, which it crosses in the South Atlantic Anomaly (§7.6.2), and, behind thin shielding and at high inclination, outer-belt electrons and solar protons. The dose rises with altitude and inclination and falls steeply with shielding thickness. A published value depends as much on its assumptions (AP-8/AE-8 or AP9/AE9 models, confidence level, phase of the solar cycle, shielding geometry) as on the orbit, so the table below gives each value with its assumptions instead of a single band per orbit. Figure 7.5 plots the LEO values.

![Published annual total ionising dose for LEO orbits at 500, 550 and 800 km, by aluminium shielding thickness and environment model.](../assets/figures/fig_tid_altitude.png)

**Figure 7.5** — Published annual total ionising dose for LEO orbits (values from the table below [14–16]); colour gives the aluminium shielding and the marker the environment model. The two points at 500 km × 51° come from the same model behind 1 mm and 5 mm of aluminium and differ by a factor of about 16. The AP9/AE9 values are 95 % confidence-level design environments and lie above the AP-8 value for a similar orbit (5.6 against 3.5 krad/yr at 800 km).

| Orbit | Environment model and assumptions | Al shielding | TID (krad(Si)/yr) | Source |
|-------|-----------------------------------|--------------|-------------------|--------|
| 500 km, 51° (ISS-like) | AP-8/AE-8 + solar protons + GCR; SPENVIS, SHIELDOSE-2 | 1 mm | 6.7 | [14], Table 1 |
| 500 km, 51° (ISS-like) | as above | 5 mm | 0.43 | [14], Table 3 |
| 500 km, 89° (polar) | as above | 5 mm | 0.33 | [14], Table 3 |
| 550 km, 6° | AP9/AE9 (IRENE), 95 % confidence, solar maximum; solid sphere | 2.54 mm | 2.5 | [15] |
| 800 km, 98° | as above | 2.54 mm | 5.6 | [15] |
| 800 km, dawn–dusk SSO | AP-8 (solar minimum) / AE-8 (solar maximum), solar protons at 80 %; SHIELDOSE-2 | 2.5 mm | ≈ 3.5 | [16], Table 3 (17.6 krad over 5 years, derived from the sector values) |
| 300 × 30 000 km, 20° | AP9/AE9 (IRENE), 95 %, solar maximum | 2.54 mm | ≈ 1200 | [15] |
| GEO | AP9/AE9 (IRENE), 95 %, solar maximum | 2.54 mm | ≈ 260 | [15] |
| GEO | AP-8/AE-8 + solar protons + GCR; SPENVIS | 5 mm | 5.9 | [14], Table 3 |

Shielding matters most in the first few millimetres: from 1 mm to 5 mm the LEO dose falls by a factor of about 16 because electrons and low-energy protons are stopped, and beyond about 5 mm the gain is small. The model and confidence level change the answer by a factor of about two, so a dose figure is of little use without its assumptions. For the book's examples (EOSat-3U at 500 km SSO, UniSat-1 at 400 km and 51.6°) the published LEO values imply a dose of the order of 1–3 krad per year behind 2–3 mm of aluminium; a mission-specific SPENVIS or IRENE run with the real shielding is still required by PDR.

**Rule of thumb:** Below about 600 km, a few krad per year behind 2–3 mm of aluminium lets screened commercial parts serve multi-year missions. At 800 km the published design values are higher and more model-dependent, and radiation becomes a design driver; in the belts and at GEO, rad-hard parts and deliberate shielding are required.

### 7.6.2 South Atlantic Anomaly (SAA)

Over South America and the South Atlantic the geomagnetic field is unusually weak, and particles trapped in the inner radiation belt reach down to the 200–600 km band in which LEO spacecraft fly; a low-inclination orbit meets most of its trapped protons there. Each crossing raises the rate of three effects:

- single-event upsets (SEU): bit flips in memory and registers that can make a unit misbehave until it is reset;
- single-event latch-up (SEL) in CMOS parts: a high-current state that persists, and can destroy the device, until its power is cycled;
- spurious counts and noise in optical and particle detectors.

The usual defences are memory with error detection and correction (EDAC), watchdog timers that restart a hung processor, current-limited power switches that clear a latch-up and, as many operators do, switching non-essential equipment off or flagging detector data during SAA passes.

*[Source: NASA, "NASA Researchers Track Slowly Splitting 'Dent' in Earth's Magnetic Field" [22] (location, weak field, SEUs, detector 'blips', switching off non-essential components); Alena [14], p. 7 (SEU, SEL and their mitigation by error-correcting memory and watchdog timers) and pp. 9–10 (trapped-proton flux peaks in the SAA)]*

---

## 7.7 Worked example: UniSat-1 orbit selection

Returning to UniSat-1, the 1U demonstrator of Chapter 1 §1.7: its orbit is the ISS orbit (400 km, 51.6°), chosen for **access** rather than by optimisation. Deployment from the ISS via a commercial deployer is the cheapest and most accessible launch opportunity for a university 1U CubeSat.

> **Worked example — orbital parameters at 400 km, 51.6°**
>
> **Step 1: Semi-major axis**
> $a = 6378.137 + 400 = 6778.137$ km $= 6.778 \times 10^6$ m
>
> **Step 2: Orbital period**
> $a^3/\mu = 3.114 \times 10^{11}/398\,600.44 = 7.813 \times 10^{5}$ s²; $\quad T = 2\pi \times 883.9 = 5554$ s $\approx$ **92.6 min**
>
> **Step 3: Orbital velocity**
> $v = \sqrt{398\,600.44/6778.137} = \sqrt{58.81} =$ **7.669 km/s**
>
> **Step 4: Maximum eclipse fraction (β = 0)**
> $\beta^* = \arcsin(6378.137/6778.137) = \arcsin(0.9410) = 70.2°$; $\quad f_{\text{ecl,max}} = 70.2/180 \approx$ **0.390** (39.0 %)
>
> **Step 5: Eclipse and sunlight duration**
> $t_{\text{ecl}} = 92.6 \times 0.390 \approx$ **36 min**; $\quad t_{\text{sun}} = 92.6 - 36 \approx$ **56.5 min**
>
> **Step 6: Lifetime** (§7.3.3): $m = 1.3$ kg, $A = 0.01$ m², $B = 1.3/(2.2 \times 0.01) = 59$ kg/m², almost the same ballistic coefficient as the 3U case, so the answer is the same: **about 9 months at mean solar activity, 3 months to 2 years across the cycle.**

**Why this orbit works for UniSat-1:**

| Factor | 400 km / 51.6° | Impact on UniSat-1 |
|--------|-------------------|-------------------|
| Launch cost | Lowest (ISS resupply rideshare) | Fits university budget |
| Orbital lifetime | ~9 months at mean activity (natural decay) | Covers the 6-month mission at mean or low solar activity; compliant with FCC 5-year rule without propulsion |
| Radiation | Low (of order 1 krad/yr behind 2–3 mm Al; §7.6.1) | Screened COTS electronics adequate for a 6-month mission |
| Inclination | 51.6° | Adequate latitude coverage for space-weather science |
| Eclipse | ~36 min (~39 % of orbit) | Manageable with the ≈ 19 Wh battery |
| Ground contacts | Mid-latitude stations: ~4–6 passes/day | Sufficient for 9600 bps UHF downlink |

**What this orbit does NOT provide:**

- Sun-synchronous lighting (not needed, because the magnetometer is not an optical instrument)
- Polar coverage (acceptable, since 51.6° covers the majority of magnetic-field variation)
- Long lifetime (acceptable: the 6-month design life is within the natural lifetime at mean solar activity, but see below)

**No propulsion trade:** At 400 km, atmospheric drag causes natural re-entry within roughly a year. UniSat-1 therefore needs no propulsion system for either orbit maintenance or debris compliance. Removing an entire subsystem is a major simplification for a 1U mission. The one risk the lifetime estimate exposes is **launch timing**: deployed at solar maximum, a 1U at 400 km may re-enter in about three months, shorter than the 6-month mission. The mission plan should either accept a shortened mission in that case or ask for a slightly higher deployment altitude.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| Keplerian elements | Six parameters define the orbit; for LEO: altitude + inclination + LTAN |
| Key formulae | $T = 2\pi\sqrt{a^3/\mu}$; $v = \sqrt{\mu/a}$; eclipse fraction from geometry and β-angle |
| Eclipse | $f_{\text{ecl}}$ depends on β; worst case at β = 0 is $\beta^*/\pi$ (≈ 38 % at 500 km, 39 % at 400 km) |
| Sun-synchronous | Requires specific inclination (~97.4° at 500 km) using $J_2$ precession |
| Perturbations | $J_2$ enables SSO; drag limits lifetime; SRP affects high-A/m satellites |
| Trade-offs | Lower altitude = better GSD and link but shorter lifetime and more drag |
| Lifetime | $\tau \approx H B/(\rho \sqrt{\mu a})$: ~9 months at 400 km, ~5 years at 500 km for a CubeSat; strongly solar-cycle dependent |
| Debris rules | FCC 5-year, IADC 25-year; above ~550 km requires active deorbit |
| Hohmann transfer | $\Delta V_{\text{deorbit}} \approx 110$ m/s from 600 km; critical propulsion input |
| Radiation | Below 600 km: COTS OK; above: rad-tolerant/hard needed; SAA causes SEU |
| Cascade | Orbit choice affects every subsystem; it is the design decision with the widest consequences |

## Problems

1. **Orbit basics.** For circular orbits at 350, 550 and 700 km, compute the period, velocity, shadow half-angle $\beta^*$ and worst-case eclipse fraction. Tabulate the results and comment on how weakly the eclipse fraction depends on altitude compared with the lifetime.

2. **β-angle and power.** A 3U Earth-observation CubeSat is in a 550 km Sun-synchronous orbit with 10:30 LTAN; assume its β-angle stays between 15° and 35° through the year. Compute the eclipse fraction at β = 15°, 25° and 35° and compare with the β = 0 corollary. By what percentage would the battery sized in Chapter 9 be oversized if the β = 0 value were used?

3. **Sun-synchronous inclination.** Compute the Sun-synchronous inclination at 400, 600 and 800 km. Plot (or tabulate) $i$ against altitude and explain, using the $a^{7/2}$ dependence, why higher orbits need a more retrograde inclination.

4. **Lifetime and the solar cycle.** A 6U CubeSat ($m = 10$ kg, tumbling-average area 0.06 m², $C_D = 2.2$) is to be deployed at 500 km. Using the method of §7.3.3 with densities of $2 \times 10^{-13}$, $5 \times 10^{-13}$ and $2 \times 10^{-12}$ kg/m³ (solar minimum, mean, maximum), estimate the lifetime in each case. Does the mission comply with the FCC 5-year rule without a deorbit device? What would you recommend?

5. **Rule of thumb versus physics.** Apply the Chapter 3 §3.6.4 rule of thumb to the 400 km, 4 kg, 0.03 m² case and compare with the §7.3.3 result. Over what altitude range do the two agree to within a factor of two, and why does the rule fail at low altitude?

6. **Deorbit ΔV.** Compute the single-burn deorbit ΔV from 500 km and from 700 km to a 200 km perigee. If the spacecraft instead carries a drag sail that raises its area from 0.03 m² to 1.0 m², estimate the new lifetime at 700 km (take $\rho \approx 2 \times 10^{-14}$ kg/m³ and $H \approx 90$ km) and compare the two deorbit strategies in terms of mass and risk.

7. **Coverage.** A single satellite at 500 km carries an imager with a 3° half-cone angle. Compute the swath, the ground-track spacing, and the approximate equatorial revisit time. How many evenly phased satellites would be needed for a two-day revisit?

8. **Contact time.** For a 400 km orbit and a station with a 5° elevation mask, compute the maximum pass duration. If the average pass is about 60 % of the maximum and the station sees five passes per day, how many minutes of contact are available daily, and (anticipating Chapter 11) what data rate would be needed to downlink 500 MB per day?

9. **Orbit scoring.** Define a weighted scoring scheme (weights summing to 1) over GSD, revisit, lifetime/debris compliance, radiation and launch cost, and score three candidate orbits (400 km ISS, 500 km SSO, 700 km SSO) for (a) an optical Earth-observation mission and (b) a magnetometer science mission like UniSat-1. Explain why the winning orbit differs, and what happens to the ranking if the lifetime weight is doubled.

## References

1. Vallado, D. A., *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm Press, 2013, Ch. 2–6, 9 (5th ed., 2022, now current); further reading, not open access. [https://celestrak.org/software/vallado-sw.php](https://celestrak.org/software/vallado-sw.php)
2. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, Ch. 7–10 and 13; further reading, not open access. [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
3. Curtis, H. D., *Orbital Mechanics for Engineering Students*, 4th ed., Butterworth-Heinemann (Elsevier), 2020, Ch. 2–4; further reading, not open access. [https://shop.elsevier.com/books/orbital-mechanics-for-engineering-students/curtis/978-0-08-102133-0](https://shop.elsevier.com/books/orbital-mechanics-for-engineering-students/curtis/978-0-08-102133-0)
4. NASA, *Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §4.4 (Design Solution Definition). [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
5. ECSS, *Space Environment* (ECSS-E-ST-10-04C Rev.1), ESA-ESTEC, 2020. [https://ecss.nl/standard/ecss-e-st-10-04c-rev-1-space-environment-15-june-2020/](https://ecss.nl/standard/ecss-e-st-10-04c-rev-1-space-environment-15-june-2020/)
6. ECSS, *Adoption Notice of ISO 24113: Space Systems – Space Debris Mitigation Requirements* (ECSS-U-AS-10C Rev.2), ESA-ESTEC, 2024. [https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/](https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/)
7. IADC, *IADC Space Debris Mitigation Guidelines* (IADC-02-01 Rev 4), reproduced in UN COPUOS document A/AC.105/C.1/2025/CRP.9, 2025. [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
8. FCC, *Space Innovation; Mitigation of Orbital Debris in the New Space Age, Second Report and Order* (FCC 22-74, IB Docket Nos. 22-271 and 18-313), Federal Communications Commission, 2022. [https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf](https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf)
9. Wertz, J. R., *Mission Geometry: Orbit and Constellation Design and Management*, Microcosm Press and Kluwer Academic, 2001; further reading, not open access. [https://openlibrary.org/books/OL12144748M](https://openlibrary.org/books/OL12144748M)
10. Picone, J. M., Hedin, A. E., Drob, D. P. & Aikin, A. C., "NRLMSISE-00 empirical model of the atmosphere: Statistical comparisons and scientific issues," *J. Geophys. Res.: Space Physics* 107(A12), 1468, 2002. [https://doi.org/10.1029/2002JA009430](https://doi.org/10.1029/2002JA009430)
11. ISED Canada, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation* (SMSE-009-26), Innovation, Science and Economic Development Canada, 2026. [https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486)
12. Planet, *PlanetScope* (product documentation), Planet Labs PBC. [https://docs.planet.com/data/imagery/planetscope/](https://docs.planet.com/data/imagery/planetscope/)
13. USGS, *System Characterization Report on Planet's SuperDove* (Open-File Report 2021-1030-F), U.S. Geological Survey, 2021. [https://doi.org/10.3133/ofr20211030F](https://doi.org/10.3133/ofr20211030F)
14. Alena, R. L., *Mission Radiation Environment Modeling and Analysis: Avionics Trade Study for GCD Rad-Neuro Project* (NASA/TM-20220011775), NASA Ames Research Center, 2022. [https://ntrs.nasa.gov/citations/20220011775](https://ntrs.nasa.gov/citations/20220011775)
15. Steiner, T. R., Caffrey, J. A. & Barth, J. D., *Coalescence of Designed and Natural Space Radiological Environments* (NASA/TM-20250006822), NASA Glenn Research Center, 2025. [https://ntrs.nasa.gov/citations/20250006822](https://ntrs.nasa.gov/citations/20250006822)
16. Sinclair, D. & Dyer, J., "Radiation Effects and COTS Parts in SmallSats" (SSC13-IV-3), *27th Annual AIAA/USU Conference on Small Satellites*, 2013. [https://digitalcommons.usu.edu/smallsat/2013/all2013/69/](https://digitalcommons.usu.edu/smallsat/2013/all2013/69/)
17. Rickman, S. L., *Introduction to Orbital Mechanics and Spacecraft Attitudes for Thermal Engineers* (presentation charts, NTRS 20205003902), NASA Langley Research Center, Thermal and Fluids Analysis Workshop, 2020. [https://ntrs.nasa.gov/citations/20205003902](https://ntrs.nasa.gov/citations/20205003902)
18. JPL, *Basics of Space Flight*, Ch. 4 "Trajectories" and Ch. 5 "Planetary Orbits", NASA Science (online text). [https://science.nasa.gov/learn/basics-of-space-flight/](https://science.nasa.gov/learn/basics-of-space-flight/)
19. Hughes, S., *General Mission Analysis Tool (GMAT) Mathematical Specifications* (NTRS 20080031744), NASA Goddard Space Flight Center, 2007, §4.1 and §5.2. [https://ntrs.nasa.gov/citations/20080031744](https://ntrs.nasa.gov/citations/20080031744)
20. ESA, "Types of orbits", European Space Agency, 2020. [https://www.esa.int/Enabling_Support/Space_Transportation/Types_of_orbits](https://www.esa.int/Enabling_Support/Space_Transportation/Types_of_orbits)
21. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 13 "Deorbit Systems", NASA Ames Research Center, 2026 edition. [https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/](https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/)
22. Evans, J., "NASA Researchers Track Slowly Splitting 'Dent' in Earth's Magnetic Field", NASA, 17 August 2020. [https://www.nasa.gov/science-research/heliophysics/nasa-researchers-track-slowly-splitting-dent-in-earths-magnetic-field/](https://www.nasa.gov/science-research/heliophysics/nasa-researchers-track-slowly-splitting-dent-in-earths-magnetic-field/)
