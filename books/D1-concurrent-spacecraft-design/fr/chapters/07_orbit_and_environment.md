# Chapitre 7 — Choix de l'orbite et environnement spatial

> **Lectures préalables conseillées.** Rickman, *Introduction to Orbital Mechanics and Spacecraft Attitudes for Thermal Engineers* (NASA, gratuit) et JPL, *Basics of Space Flight*, chap. 4–5 (gratuit) ; ECSS-E-ST-10-04C Rev.1 (environnement spatial) ; ECSS-U-AS-10C Rev.2 (atténuation des débris). Lectures complémentaires (non libres d'accès) : SMAD4 chap. 8–10 et Vallado, *Fundamentals of Astrodynamics and Applications*, chap. 2 et 9. Les démonstrations de la troisième loi de Kepler, de la régression nodale due au J₂ et de la fraction d'éclipse figurent dans la partie V (§V.2, §V.4, §V.5) ; ce chapitre en utilise les résultats.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez en mesure de :

1. définir les six éléments orbitaux képlériens et les réduire aux trois qui comptent pour la conception d'une orbite LEO circulaire ;
2. calculer la période orbitale, la vitesse et la fraction d'éclipse d'orbites circulaires, y compris leur dépendance à l'angle bêta solaire ;
3. calculer l'inclinaison héliosynchrone à partir de la précession nodale due au J₂ ;
4. évaluer les compromis d'orbite en fonction de l'altitude, de la couverture, de la durée de vie, des rayonnements et de la conformité aux règles sur les débris, et estimer la durée de vie orbitale à partir des premiers principes ;
5. appliquer les équations de ΔV du transfert de Hohmann au relèvement d'orbite et à la désorbitation ;
6. noter des orbites candidates selon des critères adaptés à la mission et justifier le choix retenu.

---

## 7.1 Éléments orbitaux képlériens

Une orbite non perturbée, et la place qu'y occupe le satellite, sont fixées par six nombres, les *éléments orbitaux classiques*. Deux d'entre eux donnent la taille et la forme de l'orbite, trois indiquent comment le plan de l'orbite et l'ellipse qu'il contient sont orientés dans l'espace, et le sixième situe le satellite sur l'orbite à un instant donné.

*[Source : Rickman [17], planche 34 (anatomie d'une orbite) ; JPL, Basics of Space Flight [18], chap. 5 (éléments orbitaux) ; Hughes, GMAT Mathematical Specifications [19], §4.1 (éléments képlériens). Lectures complémentaires : Vallado [1], Curtis [3]]*

| Élément | Symbole | Signification physique | Plage typique |
|---------|--------|-----------------|---------------|
| Demi-grand axe | $a$ | Taille de l'orbite | 6578–42 164 km (de LEO à GEO) |
| Excentricité | $e$ | Forme (0 = cercle, 0 < e < 1 = ellipse) | 0–0,001 pour une orbite LEO circulaire |
| Inclinaison | $i$ | Inclinaison du plan orbital par rapport au plan équatorial | 0–180° |
| RAAN | $\Omega$ | Orientation du nœud ascendant dans le plan équatorial | 0–360° |
| Argument du périgée | $\omega$ | Orientation du périgée dans le plan orbital | 0–360° |
| Anomalie vraie | $\nu$ | Position du satellite sur l'orbite | 0–360° |

Pour les missions en **orbite LEO circulaire** (le type d'orbite le plus courant pour les CubeSats), les principaux paramètres de conception se réduisent à trois : l'**altitude** ($h$), l'**inclinaison** ($i$) et la **LTAN** (heure locale du nœud ascendant, pour les orbites héliosynchrones). La figure 7.1 en esquisse la géométrie.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 470 330" style="max-width:470px; font-family: Montserrat, sans-serif;">
  <path d="M184.6,49.6 L184.0,49.7 L183.4,49.8 L182.8,49.9 L182.3,50.0 L181.7,50.2 L181.1,50.3 L180.5,50.5 L180.0,50.6 L179.4,50.8 L178.8,50.9 L178.3,51.1 L177.7,51.3 L177.2,51.5 L176.6,51.7 L176.1,51.9 L175.5,52.1 L175.0,52.3 L174.4,52.6 L173.9,52.8 L173.3,53.1 L172.8,53.3 L172.3,53.6 L171.7,53.9 L171.2,54.2 L170.7,54.4 L170.2,54.7 L169.6,55.1 L169.1,55.4 L168.6,55.7 L168.1,56.0 L167.6,56.4 L167.1,56.7 L166.6,57.1 L166.1,57.5 L165.6,57.8 L165.1,58.2 L164.6,58.6 L164.2,59.0 L163.7,59.4 L163.2,59.9 L162.7,60.3 L162.3,60.7 L161.8,61.2 L161.3,61.6 L160.9,62.1 L160.4,62.6 L160.0,63.0 L159.6,63.5 L159.1,64.0 L158.7,64.5 L158.3,65.1 L157.8,65.6 L157.4,66.1 L157.0,66.7 L156.6,67.2 L156.2,67.8 L155.8,68.4 L155.4,68.9 L155.0,69.5 L154.6,70.1 L154.2,70.7 L153.8,71.3 L153.5,72.0 L153.1,72.6 L152.7,73.2 L152.4,73.9 L152.0,74.5 L151.7,75.2 L151.4,75.9 L151.0,76.6 L150.7,77.3 L150.4,78.0 L150.0,78.7 L149.7,79.4 L149.4,80.1 L149.1,80.9 L148.8,81.6 L148.5,82.4 L148.2,83.1 L148.0,83.9 L147.7,84.7 L147.4,85.5 L147.2,86.3 L146.9,87.1 L146.7,87.9 L146.4,88.7 L146.2,89.6 L146.0,90.4 L145.7,91.3 L145.5,92.1 L145.3,93.0 L145.1,93.9 L144.9,94.8 L144.7,95.6 L144.5,96.5 L144.4,97.5 L144.2,98.4 L144.0,99.3 L143.9,100.2 L143.7,101.2 L143.6,102.1 L143.5,103.1 L143.3,104.0 L143.2,105.0 L143.1,106.0 L143.0,107.0 L142.9,108.0 L142.8,109.0 L142.7,110.0 L142.7,111.0 L142.6,112.0 L142.5,113.1 L142.5,114.1 L142.4,115.2 L142.4,116.2 L142.4,117.3 L142.4,118.3 L142.4,119.4 L142.3,120.5 L142.3,121.6 L142.4,122.7 L142.4,123.8 L142.4,124.9 L142.4,126.0 L142.5,127.1 L142.5,128.3 L142.6,129.4 L142.7,130.6 L142.7,131.7 L142.8,132.9 L142.9,134.0 L143.0,135.2 L143.1,136.3 L143.3,137.5 L143.4,138.7 L143.5,139.9 L143.7,141.1 L143.8,142.3 L144.0,143.5 L144.2,144.7 L144.3,145.9 L144.5,147.1 L144.7,148.3 L144.9,149.6 L145.1,150.8 L145.4,152.0 L145.6,153.3 L145.8,154.5 L146.1,155.7 L146.3,157.0 L146.6,158.3 L146.9,159.5 L147.2,160.8 L147.4,162.0 L147.8,163.3 L148.1,164.6 L148.4,165.8 L148.7,167.1 L149.0,168.4 L149.4,169.7 L149.7,170.9 L150.1,172.2 L150.5,173.5 L150.9,174.8 L151.2,176.1 L151.6,177.4 L152.0,178.7 L152.5,180.0 L152.9,181.2 L153.3,182.5 L153.7,183.8 L154.2,185.1 L154.7,186.4 L155.1,187.7 L155.6,189.0 L156.1,190.3 L156.6,191.6 L157.1,192.9 L157.6,194.2 L158.1,195.5 L158.6,196.8 L159.1,198.1 L159.7,199.4 L160.2,200.7 L160.8,201.9 L161.3,203.2 L161.9,204.5 L162.5,205.8 L163.1,207.1 L163.7,208.3 L164.3,209.6 L164.9,210.9 L165.5,212.2 L166.1,213.4 L166.8,214.7 L167.4,215.9 L168.1,217.2 L168.7,218.4 L169.4,219.7 L170.1,220.9 L170.7,222.2 L171.4,223.4 L172.1,224.6 L172.8,225.9 L173.5,227.1 L174.2,228.3 L174.9,229.5 L175.7,230.7 L176.4,231.9 L177.1,233.1 L177.9,234.3 L178.6,235.5 L179.4,236.6 L180.1,237.8 L180.9,239.0 L181.7,240.1 L182.5,241.3 L183.2,242.4 L184.0,243.5 L184.8,244.7 L185.6,245.8 L186.4,246.9 L187.3,248.0 L188.1,249.1 L188.9,250.2 L189.7,251.2 L190.5,252.3 L191.4,253.4 L192.2,254.4 L193.1,255.5 L193.9,256.5 L194.8,257.5 L195.6,258.5 L196.5,259.5 L197.4,260.5 L198.2,261.5 L199.1,262.5 L200.0,263.5 L200.8,264.4 L201.7,265.4 L202.6,266.3 L203.5,267.2 L204.4,268.1 L205.3,269.0 L206.2,269.9 L207.1,270.8 L208.0,271.7 L208.9,272.5 L209.8,273.4 L210.7,274.2 L211.6,275.0 L212.5,275.9 L213.4,276.7 L214.3,277.4 L215.3,278.2 L216.2,279.0 L217.1,279.7 L218.0,280.5 L218.9,281.2 L219.8,281.9 L220.8,282.6 L221.7,283.3 L222.6,284.0 L223.5,284.7 L224.5,285.3 L225.4,286.0 L226.3,286.6 L227.2,287.2 L228.1,287.8 L229.1,288.4 L230.0,289.0 L230.9,289.5 L231.8,290.1 L232.7,290.6 L233.7,291.1 L234.6,291.7 L235.5,292.2 L236.4,292.6 L237.3,293.1 L238.2,293.6 L239.1,294.0 L240.1,294.4 L241.0,294.9 L241.9,295.3 L242.8,295.7 L243.7,296.0 L244.6,296.4 L245.5,296.7 L246.3,297.1 L247.2,297.4 L248.1,297.7 L249.0,298.0 L249.9,298.3 L250.8,298.6 L251.6,298.8 L252.5,299.1 L253.4,299.3 L254.2,299.5 L255.1,299.7 L256.0,299.9 L256.8,300.1 L257.7,300.2 L258.5,300.4 L259.3,300.5 L260.2,300.6 L261.0,300.7 L261.8,300.8 L262.7,300.9 L263.5,301.0 L264.3,301.0 L265.1,301.1 L265.9,301.1 L266.7,301.1 L267.5,301.1 L268.3,301.1 L269.1,301.1 L269.9,301.1 L270.7,301.0 L271.4,300.9 L272.2,300.9 L272.9,300.8 L273.7,300.7 L274.5,300.6 L275.2,300.4 L275.9,300.3 L276.7,300.2 L277.4,300.0 L278.1,299.8 L278.8,299.7 L279.5,299.5 L280.2,299.2 L280.9,299.0 L281.6,298.8 L282.3,298.6 L283.0,298.3 L283.7,298.0 L284.3,297.8 L285.0,297.5 L285.7,297.2 L286.3,296.9 L286.9,296.5 L287.6,296.2 L288.2,295.9 L288.8,295.5 L289.4,295.1 L290.1,294.8 L290.7,294.4 L291.3,294.0 L291.8,293.6 L292.4,293.2 L293.0,292.7 L293.6,292.3 L294.1,291.8 L294.7,291.4 L295.2,290.9 L295.8,290.4 L296.3,290.0 L296.8,289.5 L297.4,289.0" fill="none" stroke="#dc2626" stroke-width="2" stroke-opacity="0.55"/>
  <path d="M69.3,194.1 L72.8,196.2 L76.4,198.3 L80.3,200.4 L84.3,202.4 L88.5,204.4 L92.9,206.3 L97.5,208.1 L102.3,209.9 L107.2,211.6 L112.3,213.2 L117.5,214.8 L122.9,216.3 L128.4,217.8 L134.0,219.2 L139.8,220.5 L145.6,221.7 L151.6,222.8 L157.7,223.9 L163.9,224.9 L170.2,225.8 L176.5,226.6 L182.9,227.3 L189.4,228.0 L196.0,228.5 L202.6,229.0 L209.2,229.4 L215.9,229.7 L222.6,229.9 L229.3,230.1 L236.0,230.1 L242.7,230.1 L249.4,229.9 L256.1,229.7 L262.8,229.4 L269.4,229.0 L276.0,228.5 L282.6,228.0 L289.1,227.3 L295.5,226.6 L301.8,225.8 L308.1,224.9 L314.3,223.9 L320.4,222.8 L326.4,221.7 L332.2,220.5 L338.0,219.2 L343.6,217.8 L349.1,216.3 L354.5,214.8 L359.7,213.2 L364.8,211.6 L369.7,209.9 L374.5,208.1 L379.1,206.3 L383.5,204.4 L387.7,202.4 L391.7,200.4 L395.6,198.3 L399.2,196.2 L402.7,194.1 L406.0,191.9 L409.0,189.6 L411.9,187.3 L414.5,185.0 L416.9,182.7 L419.1,180.3 L421.0,177.9 L422.8,175.4 L424.3,173.0 L425.6,170.5 L426.6,168.0 L427.4,165.5 L428.0,163.0 L428.4,160.5 L428.5,158.0 L428.4,155.5 L428.0,153.0 L427.4,150.5 L426.6,148.0 L425.6,145.5 L424.3,143.0 L422.8,140.6 L421.0,138.1 L419.1,135.7 L416.9,133.3 L414.5,131.0 L411.9,128.7 L409.0,126.4 L406.0,124.1 L402.7,121.9 L399.2,119.8 L395.6,117.7 L391.7,115.6 L387.7,113.6 L383.5,111.6 L379.1,109.7 L374.5,107.9 L369.7,106.1 L364.8,104.4 L359.7,102.8 L354.5,101.2 L349.1,99.7 L343.6,98.2 L338.0,96.8 L332.2,95.5 L326.4,94.3 L320.4,93.2 L314.3,92.1 L308.1,91.1 L301.8,90.2 L295.5,89.4 L289.1,88.7 L282.6,88.0 L276.0,87.5 L269.4,87.0 L262.8,86.6 L256.1,86.3 L249.4,86.1 L242.7,85.9 L236.0,85.9 L229.3,85.9 L222.6,86.1 L215.9,86.3 L209.2,86.6 L202.6,87.0 L196.0,87.5 L189.4,88.0 L182.9,88.7 L176.5,89.4 L170.2,90.2 L163.9,91.1 L157.7,92.1 L151.6,93.2 L145.6,94.3 L139.8,95.5 L134.0,96.8 L128.4,98.2 L122.9,99.7 L117.5,101.2 L112.3,102.8 L107.2,104.4 L102.3,106.1 L97.5,107.9 L92.9,109.7 L88.5,111.6 L84.3,113.6 L80.3,115.6 L76.4,117.7 L72.8,119.8 L69.3,121.9 L66.0,124.1 L63.0,126.4 L60.1,128.7 L57.5,131.0 L55.1,133.3 L52.9,135.7 L51.0,138.1 L49.2,140.6 L47.7,143.0 L46.4,145.5 L45.4,148.0 L44.6,150.5 L44.0,153.0 L43.6,155.5 L43.5,158.0 L43.6,160.5 L44.0,163.0 L44.6,165.5 L45.4,168.0 L46.4,170.5 L47.7,173.0 L49.2,175.4 L51.0,177.9 L52.9,180.3 L55.1,182.7 L57.5,185.0 L60.1,187.3 L63.0,189.6 L66.0,191.9 L69.3,194.1 Z" fill="#e2e8f0" fill-opacity="0.55" stroke="#94a3b8" stroke-width="1" stroke-dasharray="5,4"/>
  <circle cx="236.0" cy="158.0" r="70.0" fill="#bfdbfe" stroke="#2563eb" stroke-width="2"/>
  <path d="M175.4,171.1 L176.6,171.9 L178.0,172.7 L179.4,173.4 L180.8,174.1 L182.4,174.9 L184.0,175.5 L185.6,176.2 L187.4,176.9 L189.2,177.5 L191.0,178.1 L192.9,178.7 L194.9,179.2 L196.9,179.7 L198.9,180.2 L201.0,180.7 L203.1,181.2 L205.3,181.6 L207.5,182.0 L209.8,182.3 L212.1,182.6 L214.4,182.9 L216.7,183.2 L219.1,183.4 L221.4,183.6 L223.8,183.8 L226.3,184.0 L228.7,184.1 L231.1,184.2 L233.6,184.2 L236.0,184.2 L238.4,184.2 L240.9,184.2 L243.3,184.1 L245.7,184.0 L248.2,183.8 L250.6,183.6 L252.9,183.4 L255.3,183.2 L257.6,182.9 L259.9,182.6 L262.2,182.3 L264.5,182.0 L266.7,181.6 L268.9,181.2 L271.0,180.7 L273.1,180.2 L275.1,179.7 L277.1,179.2 L279.1,178.7 L281.0,178.1 L282.8,177.5 L284.6,176.9 L286.4,176.2 L288.0,175.5 L289.6,174.9 L291.2,174.1 L292.6,173.4 L294.0,172.7 L295.4,171.9 L296.6,171.1 L297.8,170.3 L298.9,169.5 L299.9,168.7 L300.9,167.8 L301.8,167.0 L302.6,166.1 L303.3,165.2 L303.9,164.3 L304.5,163.5 L304.9,162.6 L305.3,161.6 L305.6,160.7 L305.8,159.8 L306.0,158.9" fill="none" stroke="#2563eb" stroke-width="1"/>
  <path d="M166.0,158.9 L166.2,159.8 L166.4,160.7 L166.7,161.6 L167.1,162.6 L167.5,163.5 L168.1,164.3 L168.7,165.2 L169.4,166.1 L170.2,167.0 L171.1,167.8 L172.1,168.7 L173.1,169.5 L174.2,170.3 L175.4,171.1" fill="none" stroke="#2563eb" stroke-width="1"/>
  <path d="M306.0,158.0 L306.0,157.1 L305.8,156.2 L305.6,155.3 L305.3,154.4 L304.9,153.4 L304.5,152.5 L303.9,151.7 L303.3,150.8 L302.6,149.9 L301.8,149.0 L300.9,148.2 L299.9,147.3 L298.9,146.5 L297.8,145.7 L296.6,144.9 L295.4,144.1 L294.0,143.3 L292.6,142.6 L291.2,141.9 L289.6,141.1 L288.0,140.5 L286.4,139.8 L284.6,139.1 L282.8,138.5 L281.0,137.9 L279.1,137.3 L277.1,136.8 L275.1,136.3 L273.1,135.8 L271.0,135.3 L268.9,134.8 L266.7,134.4 L264.5,134.0 L262.2,133.7 L259.9,133.4 L257.6,133.1 L255.3,132.8 L252.9,132.6 L250.6,132.4 L248.2,132.2 L245.7,132.0 L243.3,131.9 L240.9,131.8 L238.4,131.8 L236.0,131.8 L233.6,131.8 L231.1,131.8 L228.7,131.9 L226.3,132.0 L223.8,132.2 L221.4,132.4 L219.1,132.6 L216.7,132.8 L214.4,133.1 L212.1,133.4 L209.8,133.7 L207.5,134.0 L205.3,134.4 L203.1,134.8 L201.0,135.3 L198.9,135.8 L196.9,136.3 L194.9,136.8 L192.9,137.3 L191.0,137.9 L189.2,138.5 L187.4,139.1 L185.6,139.8 L184.0,140.5 L182.4,141.1 L180.8,141.9 L179.4,142.6 L178.0,143.3 L176.6,144.1 L175.4,144.9 L174.2,145.7 L173.1,146.5 L172.1,147.3 L171.1,148.2 L170.2,149.0 L169.4,149.9 L168.7,150.8 L168.1,151.7 L167.5,152.5 L167.1,153.4 L166.7,154.4 L166.4,155.3 L166.2,156.2 L166.0,157.1 L166.0,158.0" fill="none" stroke="#2563eb" stroke-width="1" stroke-dasharray="2,3"/>
  <path d="M236.0,93.1 L236.0,70.4" stroke="#334155" stroke-width="1.3"/>
  <path d="M236.0,65.8 L238.7,72.3 L233.3,72.3 Z" fill="#334155"/>
  <text x="242.0" y="67.9" font-size="12" fill="#334155">Z (nord)</text>
  <path d="M175.4,171.1 L57.2,196.7" stroke="#334155" stroke-width="1.5"/>
  <path d="M51.1,198.0 L58.5,192.8 L59.9,199.7 Z" fill="#334155"/>
  <text x="21.1" y="215.0" font-size="12" fill="#334155">γ (point vernal)</text>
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
  <text x="269.8" y="85.6" font-size="12" fill="#c2410c">périgée</text>
  <path d="M151.2,176.1 L145.0,168.3 L152.5,166.2 Z" fill="#dc2626"/>
  <path d="M312.6,192.2 L358.2,177.9" stroke="#64748b" stroke-width="1.3"/>
  <path d="M345.8,181.7 L345.8,180.6 L345.8,179.5 L345.7,178.4 L345.6,177.3 L345.5,176.2 L345.3,175.1 L345.2,174.0 L345.0,173.0 L344.7,171.9 L344.5,170.9 L344.2,169.9 L343.9,168.9 L343.6,167.9 L343.2,167.0 L342.9,166.1 L342.5,165.2 L342.0,164.3 L341.6,163.4 L341.1,162.6 L340.6,161.8 L340.1,161.0 L339.6,160.2 L339.0,159.5 L338.4,158.8 L337.8,158.1 L337.2,157.4 L336.6,156.8 L335.9,156.2 L335.2,155.6 L334.5,155.1 L333.8,154.5 L333.1,154.1 L332.3,153.6 L331.6,153.2 L330.8,152.8 L330.0,152.4 L329.2,152.1 L328.3,151.8 L327.5,151.5 L326.7,151.3 L325.8,151.1 L324.9,150.9 L324.1,150.8 L323.2,150.7 L322.3,150.6 L321.4,150.6 L320.4,150.6 L319.5,150.6 L318.6,150.7 L317.7,150.8 L316.7,151.0 L315.8,151.1 L314.9,151.3 L313.9,151.6 L313.0,151.8 L312.0,152.1 L311.1,152.4 L310.2,152.8 L309.2,153.2 L308.3,153.6" fill="none" stroke="#16a34a" stroke-width="2"/>
  <path d="M308.3,153.6 L313.9,147.9 L316.3,153.6 Z" fill="#16a34a"/>
  <text x="342.0" y="147.8" font-size="15" font-weight="bold" font-style="italic" fill="#16a34a">i</text>
  <text x="364.8" y="189.0" font-size="11.5" fill="#64748b">est</text>
  <circle cx="312.6" cy="192.2" r="4.5" fill="#dc2626"/>
  <text x="303.6" y="210.2" font-size="13" font-weight="bold" fill="#dc2626" text-anchor="end">AN</text>
  <circle cx="142.4" cy="116.2" r="3.5" fill="#dc2626" fill-opacity="0.6"/>
  <text x="135.4" y="120.2" font-size="12" fill="#dc2626" text-anchor="end">DN</text>
  <rect x="150.6" y="63.2" width="12" height="8" fill="#f59e0b" stroke="#92400e"/>
  <text x="166.6" y="71.2" font-size="12" fill="#92400e">satellite</text>
  <text x="222.0" y="120.0" text-anchor="middle" font-size="13" fill="#1e3a5f">Terre</text>
  <text x="12" y="79.2" font-size="12" fill="#64748b">plan</text>
  <text x="12" y="94.2" font-size="12" fill="#64748b">équatorial</text>
  <text x="297.7" y="301.2" font-size="12.5" font-weight="bold" fill="#dc2626">plan orbital</text>
  <text x="464" y="322" font-size="11.5" fill="#64748b" font-style="italic" text-anchor="end">échelle non respectée ; i = 97,4°</text>
</svg>

**Figure 7.1** — Éléments orbitaux classiques, tracés pour une orbite héliosynchrone à $i = 97.4°$ (rétrograde) : le plan orbital, le plan équatorial, les nœuds ascendant et descendant (AN, DN) et la ligne des nœuds. L'inclinaison $i$ est l'angle entre les deux plans au nœud ascendant, mesuré depuis la direction de l'est local, dans le plan équatorial, jusqu'à la direction du mouvement ; comme $i > 90°$, le satellite franchit l'équateur vers le nord en se dirigeant légèrement à l'ouest du nord. L'ascension droite du nœud ascendant $\Omega$ se mesure dans le plan équatorial, vers l'est, depuis la direction du point vernal γ jusqu'au nœud ascendant. L'argument du périgée $\omega$ se mesure dans le plan orbital, dans le sens du mouvement, du nœud ascendant au périgée. Échelle non respectée ; l'excentricité est exagérée pour rendre le périgée visible (une orbite héliosynchrone réelle est quasi circulaire).

### 7.1.1 Équations clés

Dans tout ce manuel, les constantes terrestres sont $R_E = 6378.137$ km (rayon équatorial WGS-84), $\mu = 398\,600.44$ km³/s² $= 3.986\,00 \times 10^{14}$ m³/s² et $J_2 = 1.0826 \times 10^{-3}$ (partie V, §V.1).

> **Équations clés — fondamentaux de mécanique spatiale**
>
> **Période orbitale** (orbite circulaire ; partie V, §V.2) :
> $$T = 2\pi \sqrt{\frac{a^3}{\mu}}$$
> où $a = R_E + h$ est le demi-grand axe.
>
> **Vitesse orbitale** (orbite circulaire) :
> $$v = \sqrt{\frac{\mu}{a}}$$
>
> **Inclinaison héliosynchrone** (précession de la RAAN due au $J_2$ de 360° par an ; partie V, §V.4) :
> $$\cos i = -\frac{2 \dot{\Omega}_{\text{req}} \, a^{7/2}}{3 R_E^2 \, J_2 \, \sqrt{\mu}}$$
> où $\dot{\Omega}_{\text{req}} = \dfrac{2\pi}{365.25 \times 86\,400} = 1.991 \times 10^{-7}$ rad/s.

*[Source : Rickman [17], planches 102–108 (précession nodale due au J₂ et condition d'héliosynchronisme) ; démonstrations dans la partie V]*

### 7.1.2 Fraction d'éclipse et angle bêta

Qu'une orbite circulaire traverse l'ombre de la Terre, et pendant combien de temps, dépend de l'**angle bêta solaire** : l'angle entre la direction du Soleil et le plan orbital. On l'obtient à partir de l'orientation de l'orbite et de la position du Soleil (ascension droite $\alpha_\odot$, déclinaison $\delta_\odot$) :

$$\sin\beta = \cos\delta_\odot \sin i \sin(\Omega - \alpha_\odot) + \sin\delta_\odot \cos i$$

Comme $\Omega$ précesse et que le Soleil se déplace le long de l'écliptique, β varie au cours de l'année. Sur une orbite héliosynchrone, la précession suit le Soleil, si bien que β reste dans une bande étroite fixée par la LTAN (une orbite aube-crépuscule a un $|\beta|$ voisin de 90° et n'est presque jamais éclipsée ; une orbite à LTAN 10 h 30 a un $|\beta|$ de l'ordre de 20 à 30°). Sur une orbite de type ISS, β balaie une large plage et peut atteindre la condition d'éclairement permanent pendant quelques jours d'affilée.

*[Source : Rickman [17], planches 124–128 (définition, formule et variation saisonnière de β, exprimées avec la longitude écliptique du Soleil, ce qui équivaut à la forme en ascension droite et déclinaison ci-dessus) et planches 134–139 (angles d'entrée et de sortie d'éclipse et fraction d'éclipse d'une orbite circulaire)]*

> **Équation clé — fraction d'éclipse (orbite circulaire, ombre cylindrique ; partie V, §V.5)**
>
> On définit le demi-angle de l'ombre vu depuis l'orbite, $\beta^* = \arcsin\!\left(\dfrac{R_E}{R_E + h}\right)$. Pour $|\beta| < \beta^*$,
> $$f_{\text{ecl}} = \frac{1}{\pi} \arccos\left(\frac{\sqrt{h^2 + 2 R_E h}}{(R_E + h)\cos\beta}\right)$$
> et pour $|\beta| \geq \beta^*$, l'orbite est entièrement éclairée ($f_{\text{ecl}} = 0$).
>
> **Corollaire : cas le plus défavorable, β = 0** (Soleil dans le plan orbital). Comme $\sqrt{h^2 + 2R_E h}/(R_E + h) = \sqrt{1 - (R_E/(R_E+h))^2} = \cos\beta^*$, la fraction d'éclipse maximale vaut simplement
> $$f_{\text{ecl,max}} = \frac{\beta^*}{\pi} = \frac{1}{\pi}\arcsin\!\left(\frac{R_E}{R_E + h}\right)$$
> C'est la valeur retenue pour le dimensionnement de la puissance au chapitre 9, sauf si l'on sait que l'historique de l'angle bêta de la mission exclut β = 0.

La figure 7.2 montre les deux volets de ce comportement : l'enveloppe annuelle de l'angle bêta pour une orbite de type ISS et pour une orbite héliosynchrone à LTAN 10 h 30 (en haut), et la fraction d'éclipse en fonction de β, avec son plateau autour de β = 0 et sa chute brutale à zéro en $\beta^*$ (en bas).

![Enveloppe de l'angle β sur une année et fraction d'éclipse en fonction de β.](../assets/figures/fig_beta_eclipse.png)

**Figure 7.2** — En haut : enveloppe annuelle de l'angle β pour une orbite de type ISS (51,6°, 400 km) et une orbite héliosynchrone à LTAN 10 h 30 (98°, 600 km). En bas : fraction d'éclipse en fonction de β pour ces deux mêmes orbites ; le plateau aux faibles |β| correspond à la valeur la plus défavorable retenue pour le dimensionnement de la puissance, et l'orbite est entièrement éclairée au-delà de $\beta^*$ (≈ 70° à 400 km, ≈ 66° à 600 km).

---

## 7.2 Exemples résolus : calculs orbitaux

> **Exemple résolu — orbite LEO circulaire à 500 km**
>
> **Données :** $h = 500$ km, orbite circulaire.
>
> **Étape 1 : demi-grand axe**
> $a = 6378.137 + 500 = 6878.137$ km $= 6.878 \times 10^6$ m
>
> **Étape 2 : période orbitale**
> $a^3 = 6878.137^3 = 3.254 \times 10^{11}$ km³ ; $\quad a^3/\mu = 3.254 \times 10^{11} / 398\,600.44 = 8.163 \times 10^{5}$ s²
>
> $T = 2\pi \sqrt{8.163 \times 10^{5}} = 2\pi \times 903.5 = 5677$ s $\approx$ **94,6 min**
>
> **Étape 3 : vitesse orbitale**
> $v = \sqrt{\dfrac{398\,600.44}{6878.137}} = \sqrt{57.95} =$ **7,613 km/s**
>
> **Étape 4 : demi-angle de l'ombre et fraction d'éclipse maximale (β = 0)**
> $\beta^* = \arcsin\!\left(\dfrac{6378.137}{6878.137}\right) = \arcsin(0.9273) = 68.0°$
>
> Vérification par la forme générale : $\sqrt{h^2 + 2R_E h} = \sqrt{500^2 + 2 \times 6378.137 \times 500} = \sqrt{6\,628\,137} = 2574.5$ km ; $\;2574.5/6878.137 = 0.3743$ ; $\;\arccos(0.3743) = 68.0°$ ✓
>
> $f_{\text{ecl,max}} = 68.0/180 =$ **0,378** (37,8 %)
>
> **Étape 5 : durées d'éclipse et d'ensoleillement**
> $t_{\text{ecl}} = 94.6 \times 0.378 =$ **35,8 min** ; $\quad t_{\text{sun}} = 94.6 - 35.8 =$ **58,8 min**
>
> **Étape 6 : inclinaison héliosynchrone**
> $a^{7/2} = a^3 \sqrt{a} = 3.254 \times 10^{20} \times 2622.6 = 8.534 \times 10^{23}$ (unités SI)
>
> Numérateur : $2 \times 1.991 \times 10^{-7} \times 8.534 \times 10^{23} = 3.398 \times 10^{17}$
>
> Dénominateur : $3 \times (6.378137 \times 10^6)^2 \times 1.0826 \times 10^{-3} \times \sqrt{3.986 \times 10^{14}} = 3 \times 4.068 \times 10^{13} \times 1.0826 \times 10^{-3} \times 1.9965 \times 10^{7} = 2.638 \times 10^{18}$
>
> $\cos i = -\dfrac{3.398 \times 10^{17}}{2.638 \times 10^{18}} = -0.1288 \Rightarrow i \approx$ **97,4°**

> **Vérification : orbite héliosynchrone à 450 km** (l'altitude retenue pour la vérification de la partie V, §V.2) :
> $a = 6828.137$ km ; $a^3/\mu = 3.1835 \times 10^{11}/398\,600.44 = 7.987 \times 10^{5}$ s² ; $\sqrt{\cdot} = 893.7$ s ; $T = 2\pi \times 893.7 = 5615$ s $\approx$ **93,6 min**. L'ancienne valeur $R_E = 6371$ km donne 93,5 min ; l'écart est inférieur à 0,2 %, mais tous les nombres de ce manuel utilisent 6378,137 km afin que les chapitres concordent.

---

## 7.3 Compromis pour le choix de l'orbite

Rares sont les choix précoces dont les effets portent aussi loin que celui de l'orbite. Une fois l'altitude et l'inclinaison fixées, la résolution des images, le bilan de liaison, l'éclipse et donc la batterie, la dose de rayonnement, la durée de vie naturelle et le plan de fin de vie en découlent. Le tableau indique dans quel sens chaque grandeur évolue quand l'altitude change.

*[Source : chaque ligne est établie dans ce livre — couverture et résolution §7.4, règles sur les débris et durée de vie §7.3.2–§7.3.3, dose §7.6.1, éclipse §7.1.2, bilan de liaison chapitre 11 ; ESA, « Types of orbits » [20] (orbite basse, limite inférieure fixée par la traînée, orbite héliosynchrone). Lecture complémentaire : SMAD4, chap. 10 et 13 [2]]*

| Paramètre | Altitude basse (300–400 km) | Altitude haute (600–800 km) |
|-----------|------------------------------|-------------------------------|
| **GSD** | Meilleure (distance à la cible plus courte) | Moins bonne (distance plus longue) |
| **Durée de vie orbitale** | Courte (de quelques mois à quelques années, déclin naturel) | Longue (25–100+ ans) |
| **Conformité débris** | Facile (règle des 5 ans de la FCC respectée naturellement) | Peut exiger une propulsion de désorbitation active |
| **Rayonnements (TID)** | Plus faibles (de l'ordre de 1 à 3 krad/an derrière 2 à 3 mm d'Al ; §7.6.1) | Plus élevés (≈ 3,5 à 5,6 krad/an à 800 km derrière 2,5 mm d'Al) |
| **Coût de lancement** | ΔV de mise en orbite plus faible | Légèrement plus élevé |
| **Bilan de liaison** | Meilleur (distance oblique plus courte) | Moins bon (affaiblissement de propagation plus grand) |
| **Couverture/fauchée** | Plus étroite par passage | Plus large par passage |
| **Traînée atmosphérique** | Importante (limite la durée de vie) | Négligeable au-dessus de ~700 km |
| **Fraction d'éclipse (β = 0)** | ~38–39 % | ~35–37 % |

### 7.3.1 Types d'orbites et applications

| Orbite | Altitude | Inclinaison | Adaptée à | Exemple réel |
|-------|----------|-------------|----------|-------------|
| **LEO (hors SSO)** | 300–600 km | Quelconque | Démonstrateurs technologiques, déploiement depuis l'ISS | De nombreux CubeSats |
| **SSO** | 400–800 km | 97–99° | Observation de la Terre (éclairement solaire constant) | Planet SuperDove (475–525 km) |
| **Orbite de l'ISS** | ~410 km | 51,6° | CubeSats déployés depuis l'ISS | Déploiements NanoRacks |
| **MEO** | 2000–20 200 km | Variable | Navigation | GPS (20 200 km) |
| **GEO** | 35 786 km | 0° | Télécommunications, météorologie | Anik F2 (Telesat) |
| **HEO (Molniya)** | 500–40 000 km | 63,4° | Couverture des hautes latitudes | Meridian (Russie) |
| **NRHO lunaire** | 1500–70 000 km | Lunaire | Opérations cislunaires | CAPSTONE (NASA/Advanced Space) |

*[Source : ESA, « Types of orbits » [20] (orbites LEO, MEO, GEO, héliosynchrones et très excentriques, et leurs usages) ; Rickman [17], planches 102 et 109–110 (inclinaison de 63,4° pour laquelle le périgée cesse de dériver, et orbite Molniya) ; altitudes des SuperDove [12, 13]]*

### 7.3.2 Règles relatives aux débris

| Règle | Exigence | S'applique à |
|------|------------|-----------|
| **Ligne directrice de l'IADC** (rév. 4, 2025) | Retrait de service dans un délai de 25 ans au plus, et aussi court que possible | International (volontaire mais attendu) |
| **Règle de la FCC** (2024+) | Retrait de service dans les **5 ans** | Tous les satellites LEO sous licence de la FCC |
| **ECSS-U-AS-10C Rev.2** (2024) | Adoption de l'ISO 24113:2023 avec modifications ECSS | ESA et autres projets appliquant l'ECSS |
| **ISDE (Canada)** (SMSE-009-26, 2026) | Désorbitation dans les **5 ans** suivant la fin de vie opérationnelle | Satellites LEO sous licence canadienne (lancés à partir de deux ans après la décision) |

**Altitudes charnières pour la conformité à la règle des 5 ans de la FCC** (coefficients balistiques typiques des CubeSats, activité solaire moyenne) :

| Altitude | Durée de vie naturelle | Conforme FCC ? | Action requise |
|----------|-----------------|---------------|---------------|
| < 450 km | < 5 ans | Oui | Aucune (déclin naturel) |
| 450–550 km | 5–20 ans | Limite | Une augmentation de traînée peut suffire |
| 550–650 km | 20–50 ans | **Non** | Désorbitation active (propulsion ou voile de traînée) |
| > 700 km | > 100 ans | **Non** | Propulsion obligatoire |

*[Source : IADC-02-01 Rev 4, sect. 5.3.2 ; FCC 22-74 ; ECSS-U-AS-10C Rev.2 ; ISDE SMSE-009-26. Les plages de durée de vie naturelle proviennent de l'estimation par décroissance due à la traînée du §7.3.3 et de la figure 3.2, et concordent avec l'état de l'art de la NASA sur les petits engins spatiaux [21], §13.1 et §13.2.1 : un engin largué vers 400 km retombe en moins de cinq ans, tandis qu'au-dessus de 500 km une rentrée en cinq ans n'est pas garantie et certains engins ne rentrent pas avant 25 ans]*

### 7.3.3 Durée de vie orbitale à partir des premiers principes

Le chapitre 3, §3.6.4, a présenté le coefficient balistique $B = m/(C_D A)$, l'abaque durée de vie/altitude (figure 3.2) et une règle empirique rapide. Cette règle empirique est un ajustement de courbe valable pour des engins spatiaux d'altitude moyenne et de $B$ modéré, et elle surestime fortement la durée de vie au-dessous d'environ 500 km (elle donne ~18 ans à 400 km pour un CubeSat 3U de 4 kg et 0,03 m², ce qui est faux de plus d'un ordre de grandeur). L'estimation fondée sur la physique est courte et mérite d'être faite correctement.

Pour une orbite circulaire, la traînée fait décroître le demi-grand axe au rythme

$$\frac{da}{dt} = -\sqrt{\mu a}\,\frac{\rho}{B}, \qquad B = \frac{m}{C_D A}$$

(ce résultat découle de la décroissance par orbite $\Delta a = -2\pi\,\rho\,a^2/B$ divisée par la période). Comme la masse volumique atmosphérique décroît à peu près exponentiellement avec l'altitude, $\rho \propto e^{-h/H}$ avec une hauteur d'échelle $H$, la quasi-totalité de la durée de vie restante s'écoule dans la première hauteur d'échelle sous l'altitude initiale, d'où

$$\tau \approx \frac{H}{|da/dt|_{h_0}} = \frac{H\,B}{\rho(h_0)\sqrt{\mu a}}$$

> **Exemple résolu — durée de vie d'un CubeSat 3U à 400 km et à 500 km**
>
> **Données :** $m = 4$ kg, surface moyenne en culbutage $A = 0.03$ m², $C_D = 2.2$, d'où $B = 4/(2.2 \times 0.03) = 60.6$ kg/m².
>
> **400 km, activité solaire moyenne :** $\rho \approx 2.8 \times 10^{-12}$ kg/m³, $H \approx 58$ km.
> $\sqrt{\mu a} = \sqrt{3.986 \times 10^{14} \times 6.778 \times 10^{6}} = 5.20 \times 10^{10}$ m²/s
> $|da/dt| = 5.20 \times 10^{10} \times 2.8 \times 10^{-12} / 60.6 = 2.4 \times 10^{-3}$ m/s $= 207$ m/jour $= 76$ km/an
> $\tau \approx 58 / 76 \approx 0.76$ an $\approx$ **9 mois**
>
> Sur le cycle solaire, la masse volumique à 400 km varie d'un facteur 8 environ ($\sim 1 \times 10^{-12}$ au minimum solaire à $\sim 8 \times 10^{-12}$ au maximum solaire), si bien que la durée de vie va d'environ **3 mois (maximum solaire) à environ 2 ans (minimum solaire)**.
>
> **500 km, activité solaire moyenne :** $\rho \approx 5 \times 10^{-13}$ kg/m³, $H \approx 65$ km, $\sqrt{\mu a} = 5.24 \times 10^{10}$ m²/s.
> $|da/dt| = 5.24 \times 10^{10} \times 5 \times 10^{-13} / 60.6 = 4.3 \times 10^{-4}$ m/s $= 13.6$ km/an ; $\quad \tau \approx 65/13.6 \approx$ **5 ans** (environ 2 à 12 ans sur le cycle).
>
> **Lecture du résultat.** À 400 km, un CubeSat 3U rentre naturellement dans l'atmosphère en un an environ et n'a besoin d'aucun dispositif de désorbitation ; à 500 km, la conception se situe à la limite des 5 ans de la FCC et la réponse dépend de la date de lancement dans le cycle solaire. Pour obtenir une valeur précise, utilisez un modèle de masse volumique (NRLMSISE-00 ou JB2008) et une propagation numérique ; l'estimation ci-dessus est exacte à un facteur deux près, ce qui suffit pour décider si un sous-système de désorbitation est nécessaire.

### 7.3.4 Effets des perturbations

| Perturbation | Cause | Effet sur l'orbite | Incidence sur la conception |
|-------------|-------|----------------|---------------|
| **$J_2$ (aplatissement terrestre)** | Renflement équatorial | Précession de la RAAN, dérive de l'argument du périgée | Rend possible l'orbite héliosynchrone ; orbites gelées à $\omega = 90°$ |
| **Traînée atmosphérique** | Atmosphère résiduelle | Déclin du demi-grand axe, rentrée à terme | Limite la durée de vie sous ~600 km ; impose un besoin de propulsion |
| **Pression de radiation solaire** | Quantité de mouvement des photons | Oscillations de l'excentricité, perturbation de l'orbite | Importante pour un rapport A/m élevé (voiles de traînée, grands générateurs solaires) |
| **Troisième corps (Lune/Soleil)** | Attraction gravitationnelle | Oscillations à longue période de $e$, $i$ | Importante en GEO et HEO ; négligeable en LEO |
| **Champ magnétique** | Force de Lorentz sur l'engin spatial chargé | Effet très faible, analogue à une traînée | Négligeable pour la plupart des missions |

*[Source : Hughes, GMAT Mathematical Specifications [19], §5.2.1–§5.2.4 (gravité non sphérique, attraction ponctuelle du Soleil et de la Lune, traînée et pression de radiation solaire comme modèles de forces) ; Rickman [17], planches 101–110 (précession du nœud et du périgée due au J₂). La ligne « champ magnétique » est une indication d'ordre de grandeur des auteurs]*

---

## 7.4 Couverture au sol et revisite

> **Équations clés — couverture au sol**
>
> **Largeur de fauchée** (capteur pointé au nadir, de demi-angle au sommet $\theta$) :
> $$W_{\text{swath}} = 2h \tan\theta$$
>
> **Écart entre traces au sol** (satellite unique en LEO). La Terre tourne sous l'orbite de $\omega_E T$ à chaque révolution ; pour $T = 94.6$ min,
> $$\Delta_{\text{lon}} = \frac{360°}{86\,164 \text{ s}} \times 5677 \text{ s} \approx 23.7° \approx 2640 \text{ km à l'équateur}$$
> (pour une orbite héliosynchrone, la précession nodale ajoute environ 0,07° par orbite en sens inverse, ce qui est négligeable ici).
>
> **Temps de revisite** (approximatif, satellite unique, fauchée plus étroite que l'écart entre traces) :
> $$t_{\text{revisit}} \approx \frac{\Delta_{\text{lon}}}{W_{\text{swath}}} \times T_{\text{orbit}}$$
>
> **Revisite d'une constellation** ($N$ satellites identiques, régulièrement phasés) :
> $$t_{\text{revisit,constellation}} \approx \frac{t_{\text{revisit,single}}}{N}$$

**Exemple (constellation SuperDove) :** Planet exploite une constellation de plus d'une centaine de satellites Dove et SuperDove (plus de 360 Dove avaient été lancés en 2021). Avec une largeur de trame SuperDove d'environ 32,5 km, la revisite d'un satellite unique à l'équateur serait de $(2640/32.5) \times 94.6$ min $\approx 81$ orbites $\approx 5$ jours ; grâce à de nombreux satellites répartis le long des plans orbitaux, la constellation assure une revisite quasi quotidienne de l'ensemble du globe.

La figure 7.3 montre une révolution et demie de la trace au sol d'une orbite héliosynchrone à 600 km. Chaque passage successif au nœud ascendant est décalé vers l'ouest de $\Delta_{\text{lon}}$, la trace atteint la latitude $\pm(180° - i) \approx \pm 82°$, et un site de latitude moyenne comme Ottawa n'est survolé que lors d'une fraction des passages quotidiens ; la revisite dépend donc de la fauchée autant que de l'orbite.

![Trace au sol d'une orbite héliosynchrone à 600 km.](../assets/figures/fig_ground_track.png)

**Figure 7.3** — Trace au sol d'une orbite héliosynchrone à 600 km ($i = 97.79°$) sur une révolution et demie. Les traces successives se décalent vers l'ouest de la rotation de la Terre pendant une orbite (≈ 24°) ; la latitude maximale atteinte est $180° - i$.

### 7.4.1 Géométrie des contacts avec la station sol

La durée d'un passage dépend de l'élévation minimale $\varepsilon_{\min}$ à laquelle la station peut assurer la poursuite (typiquement 5 à 10°). L'angle au centre de la Terre entre la station et le satellite à cette élévation vaut

$$\lambda_{\max} = \arccos\!\left(\frac{R_E}{R_E + h}\cos\varepsilon_{\min}\right) - \varepsilon_{\min}$$

et le passage le plus long (au zénith) dure environ

$$t_{\text{contact,max}} \approx \frac{T}{\pi}\,\lambda_{\max} \quad (\lambda_{\max} \text{ en radians})$$

> **Exemple (500 km, $\varepsilon_{\min} = 10°$) :** $\dfrac{R_E}{R_E+h}\cos 10° = 0.9273 \times 0.9848 = 0.9132$ ; $\arccos(0.9132) = 24.0°$ ; $\lambda_{\max} = 24.0° - 10° = 14.0° = 0.245$ rad ; $t_{\text{contact,max}} = (5677/\pi) \times 0.245 \approx 442$ s $\approx$ **7,4 min**. Avec un masque de 5°, la même orbite donne $\lambda_{\max} = 17.5°$ et environ 9,2 min.

**Valeurs de planification.** À 500 km avec un masque de 10°, la géométrie ci-dessus limite un passage au zénith à 7 à 8 min environ. La plupart des passages ne passent pas au zénith et sont plus courts, environ 5 min en moyenne, et une station de latitude moyenne peut compter sur 4 à 6 passages exploitables par jour. Ce ne sont que des chiffres de planification : une fois la station choisie, une prévision de passages pour son emplacement réel les remplace. Le chapitre 17 développe la géométrie complète des passages (distance oblique, Doppler et profil d'élévation) pour la conception du segment sol.

---

## 7.5 Transfert de Hohmann et désorbitation

> **Équations clés — transfert de Hohmann** (la partie V, §V.3, donne la vérification de vraisemblance LEO → GEO)
>
> Entre deux orbites circulaires coplanaires de rayons $r_1$ et $r_2$, le transfert le moins coûteux en deux poussées impulsionnelles suit une demi-ellipse tangente au cercle intérieur à une extrémité et au cercle extérieur à l'autre ; les deux impulsions valent
>
> $$\Delta V_1 = \sqrt{\frac{\mu}{r_1}} \left(\sqrt{\frac{2r_2}{r_1 + r_2}} - 1\right)$$
>
> $$\Delta V_2 = \sqrt{\frac{\mu}{r_2}} \left(1 - \sqrt{\frac{2r_1}{r_1 + r_2}}\right)$$
>
> $$\Delta V_{\text{total}} = |\Delta V_1| + |\Delta V_2|$$

*[Source : établi à partir de l'équation de la force vive dans la partie V, §V.3 ; JPL, Basics of Space Flight [18], chap. 4 (orbites de transfert de Hohmann)]*

La figure 7.4 illustre la géométrie dans le cas classique LEO-GEO : une poussée au périgée élève l'apogée jusqu'au rayon visé, et une seconde poussée à l'apogée circularise l'orbite. Les mêmes équations, avec $r_2 < r_1$, décrivent une poussée de désorbitation.

![Transfert de Hohmann d'une orbite LEO à 400 km vers l'orbite GEO.](../assets/figures/fig_hohmann.png)

**Figure 7.4** — Transfert de Hohmann d'une orbite circulaire à 400 km vers l'orbite GEO : $\Delta V_1 \approx 2.40$ km/s au périgée, $\Delta V_2 \approx 1.46$ km/s à l'apogée, total ≈ 3,85 km/s, durée du transfert ≈ 5,3 h. La partie V, §V.3, retrouve ces valeurs.

> **Exemple résolu — désorbitation de 600 km vers un périgée de rentrée à 200 km**
>
> $r_1 = 6378.137 + 600 = 6978.137$ km, $\quad r_2 = 6378.137 + 200 = 6578.137$ km
>
> $\sqrt{\mu/r_1} = \sqrt{398\,600.44/6978.137} = \sqrt{57.12} = 7.558$ km/s
>
> $\sqrt{\dfrac{2r_2}{r_1 + r_2}} = \sqrt{\dfrac{13\,156.27}{13\,556.27}} = \sqrt{0.9705} = 0.9851$
>
> $\Delta V_1 = 7.558 \times (0.9851 - 1) = 7.558 \times (-0.0149) = -0.112$ km/s
>
> $\Delta V_{\text{deorbit}} \approx$ **112 m/s** (seule la première poussée est nécessaire : une fois le périgée situé dans l'atmosphère dense, la traînée achève le travail)

Ce ΔV de désorbitation est une donnée d'entrée directe du dimensionnement de la propulsion au chapitre 12 et de la décision de conformité aux règles sur les débris du §7.3.2.

---

## 7.6 Environnement radiatif

*[Source : valeurs de dose publiées, références 14–16 (deux mémorandums techniques de la NASA et une communication en libre accès de la Small Satellite Conference) ; ECSS-E-ST-10-04C Rev.1 pour les modèles d'environnement. Lecture complémentaire : SMAD4, chap. 7 [2]]*

### 7.6.1 Dose ionisante totale (TID) selon l'orbite

La dose qu'accumule un engin spatial en LEO provient principalement des particules piégées : les protons de la ceinture de Van Allen intérieure, qu'il traverse dans l'anomalie de l'Atlantique Sud (§7.6.2), et, derrière un blindage mince et à forte inclinaison, les électrons de la ceinture extérieure et les protons solaires. La dose croît avec l'altitude et l'inclinaison et décroît fortement avec l'épaisseur du blindage. Une valeur publiée dépend autant de ses hypothèses (modèles AP-8/AE-8 ou AP9/AE9, niveau de confiance, phase du cycle solaire, géométrie du blindage) que de l'orbite ; le tableau ci-dessous donne donc chaque valeur avec ses hypothèses plutôt qu'une plage unique par orbite. La figure 7.5 reporte les valeurs en LEO.

![Dose ionisante totale annuelle publiée pour des orbites LEO à 500, 550 et 800 km, selon l'épaisseur du blindage en aluminium et le modèle d'environnement.](../assets/figures/fig_tid_altitude.png)

**Figure 7.5** — Dose ionisante totale annuelle publiée pour des orbites LEO (valeurs du tableau ci-dessous [14–16]) ; la couleur indique le blindage en aluminium et le symbole le modèle d'environnement. Les deux points à 500 km × 51° proviennent du même modèle derrière 1 mm et 5 mm d'aluminium et diffèrent d'un facteur d'environ 16. Les valeurs AP9/AE9 sont des environnements de conception à un niveau de confiance de 95 % et se situent au-dessus de la valeur AP-8 pour une orbite comparable (5,6 contre 3,5 krad/an à 800 km).

| Orbite | Modèle d'environnement et hypothèses | Blindage Al | TID (krad(Si)/an) | Source |
|-------|-----------------------------------|--------------|-------------------|--------|
| 500 km, 51° (type ISS) | AP-8/AE-8 + protons solaires + GCR ; SPENVIS, SHIELDOSE-2 | 1 mm | 6,7 | [14], tableau 1 |
| 500 km, 51° (type ISS) | idem | 5 mm | 0,43 | [14], tableau 3 |
| 500 km, 89° (polaire) | idem | 5 mm | 0,33 | [14], tableau 3 |
| 550 km, 6° | AP9/AE9 (IRENE), confiance 95 %, maximum solaire ; sphère pleine | 2,54 mm | 2,5 | [15] |
| 800 km, 98° | idem | 2,54 mm | 5,6 | [15] |
| 800 km, héliosynchrone aube-crépuscule | AP-8 (minimum solaire) / AE-8 (maximum solaire), protons solaires à 80 % ; SHIELDOSE-2 | 2,5 mm | ≈ 3,5 | [16], tableau 3 (17,6 krad sur 5 ans, déduits des valeurs par secteur) |
| 300 × 30 000 km, 20° | AP9/AE9 (IRENE), 95 %, maximum solaire | 2,54 mm | ≈ 1200 | [15] |
| GEO | AP9/AE9 (IRENE), 95 %, maximum solaire | 2,54 mm | ≈ 260 | [15] |
| GEO | AP-8/AE-8 + protons solaires + GCR ; SPENVIS | 5 mm | 5,9 | [14], tableau 3 |

Le blindage compte surtout dans ses premiers millimètres : de 1 mm à 5 mm, la dose en LEO est divisée par environ 16, car les électrons et les protons de basse énergie sont arrêtés ; au-delà d'environ 5 mm, le gain est faible. Le modèle et le niveau de confiance modifient le résultat d'un facteur deux environ, si bien qu'une dose donnée sans ses hypothèses est de peu d'utilité. Pour les exemples du livre (EOSat-3U à 500 km en orbite héliosynchrone, UniSat-1 à 400 km et 51,6°), les valeurs publiées en LEO impliquent une dose de l'ordre de 1 à 3 krad par an derrière 2 à 3 mm d'aluminium ; une analyse SPENVIS ou IRENE propre à la mission, avec le blindage réel, reste exigée pour la PDR.

**Règle empirique :** sous environ 600 km, quelques krad par an derrière 2 à 3 mm d'aluminium permettent d'employer des composants commerciaux triés pour des missions de plusieurs années. À 800 km, les valeurs de conception publiées sont plus élevées et plus dépendantes du modèle, et les rayonnements deviennent un facteur dimensionnant ; dans les ceintures et en GEO, des composants durcis et un blindage délibéré sont indispensables.

### 7.6.2 Anomalie de l'Atlantique Sud (SAA)

Au-dessus de l'Amérique du Sud et de l'Atlantique Sud, le champ géomagnétique est anormalement faible et les particules piégées dans la ceinture de rayonnement intérieure descendent jusque dans la tranche de 200 à 600 km où évoluent les engins en LEO ; une orbite peu inclinée y rencontre l'essentiel de ses protons piégés. Chaque traversée augmente la fréquence de trois effets :

- les aléas logiques (SEU), basculements de bits dans les mémoires et les registres, qui peuvent dérégler un équipement jusqu'à sa réinitialisation ;
- le verrouillage (*latch-up*, SEL) des composants CMOS, état de fort courant qui persiste, et peut détruire le composant, tant que son alimentation n'est pas coupée puis rétablie ;
- des comptages parasites et du bruit dans les détecteurs optiques et de particules.

Les parades habituelles sont la mémoire à détection et correction d'erreurs (EDAC), des temporisateurs chien de garde qui relancent un processeur bloqué, des interrupteurs d'alimentation à limitation de courant qui suppriment un verrouillage et, comme le font de nombreux opérateurs, la mise hors tension des équipements non essentiels ou le marquage des données des détecteurs pendant les traversées de la SAA.

*[Source : NASA, « NASA Researchers Track Slowly Splitting 'Dent' in Earth's Magnetic Field » [22] (localisation, champ faible, SEU, « blips » des détecteurs, mise hors tension des composants non essentiels) ; Alena [14], p. 7 (SEU, SEL et leur atténuation par mémoire à correction d'erreurs et chiens de garde) et p. 9–10 (pics de flux de protons piégés dans la SAA)]*

---

## 7.7 Exemple résolu : choix de l'orbite d'UniSat-1

Retour sur UniSat-1, le démonstrateur 1U du chapitre 1, §1.7 : son orbite est celle de l'ISS (400 km, 51,6°), choisie pour l'**accès** qu'elle offre plutôt que par optimisation. Le déploiement depuis l'ISS au moyen d'un déployeur commercial constitue l'occasion de lancement la moins chère et la plus accessible pour un CubeSat 1U universitaire.

> **Exemple résolu — paramètres orbitaux à 400 km, 51,6°**
>
> **Étape 1 : demi-grand axe**
> $a = 6378.137 + 400 = 6778.137$ km $= 6.778 \times 10^6$ m
>
> **Étape 2 : période orbitale**
> $a^3/\mu = 3.114 \times 10^{11}/398\,600.44 = 7.813 \times 10^{5}$ s² ; $\quad T = 2\pi \times 883.9 = 5554$ s $\approx$ **92,6 min**
>
> **Étape 3 : vitesse orbitale**
> $v = \sqrt{398\,600.44/6778.137} = \sqrt{58.81} =$ **7,669 km/s**
>
> **Étape 4 : fraction d'éclipse maximale (β = 0)**
> $\beta^* = \arcsin(6378.137/6778.137) = \arcsin(0.9410) = 70.2°$ ; $\quad f_{\text{ecl,max}} = 70.2/180 \approx$ **0,390** (39,0 %)
>
> **Étape 5 : durées d'éclipse et d'ensoleillement**
> $t_{\text{ecl}} = 92.6 \times 0.390 \approx$ **36 min** ; $\quad t_{\text{sun}} = 92.6 - 36 \approx$ **56,5 min**
>
> **Étape 6 : durée de vie** (§7.3.3) : $m = 1.3$ kg, $A = 0.01$ m², $B = 1.3/(2.2 \times 0.01) = 59$ kg/m², presque le même coefficient balistique que dans le cas 3U, donc la réponse est la même : **environ 9 mois en activité solaire moyenne, de 3 mois à 2 ans sur le cycle.**

**Pourquoi cette orbite convient à UniSat-1 :**

| Critère | 400 km / 51,6° | Incidence pour UniSat-1 |
|--------|-------------------|-------------------|
| Coût de lancement | Le plus bas (lancement partagé avec le ravitaillement de l'ISS) | Compatible avec un budget universitaire |
| Durée de vie orbitale | ~9 mois en activité moyenne (déclin naturel) | Couvre la mission de 6 mois en activité solaire moyenne ou faible ; conforme à la règle des 5 ans de la FCC sans propulsion |
| Rayonnements | Faibles (de l'ordre de 1 krad/an derrière 2 à 3 mm d'Al ; §7.6.1) | Électronique COTS triée suffisante pour une mission de 6 mois |
| Inclinaison | 51,6° | Couverture en latitude suffisante pour la science de la météorologie de l'espace |
| Éclipse | ~36 min (~39 % de l'orbite) | Gérable avec la batterie d'environ 19 Wh |
| Contacts sol | Stations aux latitudes moyennes : ~4–6 passages/jour | Suffisant pour une liaison descendante UHF à 9600 bit/s |

**Ce que cette orbite N'offre PAS :**

- un éclairement héliosynchrone (inutile, car le magnétomètre n'est pas un instrument optique) ;
- une couverture polaire (acceptable, puisque 51,6° couvrent l'essentiel des variations du champ magnétique) ;
- une longue durée de vie (acceptable : la durée de vie nominale de 6 mois reste inférieure à la durée de vie naturelle en activité solaire moyenne, mais voir ci-dessous).

**Pas de compromis sur la propulsion :** à 400 km, la traînée atmosphérique provoque une rentrée naturelle en un an environ. UniSat-1 n'a donc besoin d'aucun système propulsif, ni pour le maintien d'orbite ni pour la conformité aux règles sur les débris. Supprimer un sous-système entier simplifie considérablement une mission 1U. Le seul risque que révèle l'estimation de la durée de vie tient à la **date de lancement** : déployé au maximum solaire, un 1U à 400 km peut rentrer dans l'atmosphère en trois mois environ, soit moins que la mission de 6 mois. Le plan de mission doit alors soit accepter une mission écourtée, soit demander une altitude de déploiement un peu plus élevée.

---

## Synthèse

| Thème | Point clé |
|-------|-------------|
| Éléments képlériens | Six paramètres définissent l'orbite ; en LEO : altitude + inclinaison + LTAN |
| Formules clés | $T = 2\pi\sqrt{a^3/\mu}$ ; $v = \sqrt{\mu/a}$ ; fraction d'éclipse déduite de la géométrie et de l'angle bêta |
| Éclipse | $f_{\text{ecl}}$ dépend de β ; le cas le plus défavorable, β = 0, donne $\beta^*/\pi$ (≈ 38 % à 500 km, 39 % à 400 km) |
| Héliosynchrone | Exige une inclinaison précise (~97,4° à 500 km) grâce à la précession due au $J_2$ |
| Perturbations | Le $J_2$ rend possible l'orbite SSO ; la traînée limite la durée de vie ; la pression de radiation solaire affecte les satellites à rapport A/m élevé |
| Compromis | Altitude plus basse = meilleure GSD et meilleure liaison, mais durée de vie plus courte et traînée plus forte |
| Durée de vie | $\tau \approx H B/(\rho \sqrt{\mu a})$ : ~9 mois à 400 km, ~5 ans à 500 km pour un CubeSat ; forte dépendance au cycle solaire |
| Règles sur les débris | FCC : 5 ans ; IADC : 25 ans ; au-dessus de ~550 km, désorbitation active requise |
| Transfert de Hohmann | $\Delta V_{\text{deorbit}} \approx 110$ m/s depuis 600 km ; donnée d'entrée du dimensionnement de la propulsion |
| Rayonnements | Sous 600 km : COTS acceptables ; au-dessus : composants tolérants/durcis nécessaires ; la SAA provoque des SEU |
| Effet en cascade | Le choix de l'orbite affecte tous les sous-systèmes ; c'est la décision de conception aux conséquences les plus étendues |

## Exercices

1. **Bases de l'orbite.** Pour des orbites circulaires à 350, 550 et 700 km, calculez la période, la vitesse, le demi-angle de l'ombre $\beta^*$ et la fraction d'éclipse la plus défavorable. Présentez les résultats sous forme de tableau et commentez la faible dépendance de la fraction d'éclipse à l'altitude, comparée à celle de la durée de vie.

2. **Angle bêta et puissance.** Un CubeSat 3U d'observation de la Terre évolue sur une orbite héliosynchrone à 550 km de LTAN 10 h 30 ; on suppose que son angle bêta reste compris entre 15° et 35° au cours de l'année. Calculez la fraction d'éclipse pour β = 15°, 25° et 35° et comparez-la au corollaire β = 0. De quel pourcentage la batterie dimensionnée au chapitre 9 serait-elle surdimensionnée si l'on utilisait la valeur β = 0 ?

3. **Inclinaison héliosynchrone.** Calculez l'inclinaison héliosynchrone à 400, 600 et 800 km. Tracez (ou présentez sous forme de tableau) $i$ en fonction de l'altitude et expliquez, à l'aide de la dépendance en $a^{7/2}$, pourquoi les orbites plus hautes exigent une inclinaison plus rétrograde.

4. **Durée de vie et cycle solaire.** Un CubeSat 6U ($m = 10$ kg, surface moyenne en culbutage 0,06 m², $C_D = 2.2$) doit être déployé à 500 km. En appliquant la méthode du §7.3.3 avec des masses volumiques de $2 \times 10^{-13}$, $5 \times 10^{-13}$ et $2 \times 10^{-12}$ kg/m³ (minimum, moyenne et maximum solaires), estimez la durée de vie dans chaque cas. La mission respecte-t-elle la règle des 5 ans de la FCC sans dispositif de désorbitation ? Que recommanderiez-vous ?

5. **Règle empirique contre physique.** Appliquez la règle empirique du chapitre 3, §3.6.4, au cas à 400 km, 4 kg et 0,03 m², et comparez le résultat à celui du §7.3.3. Sur quelle plage d'altitudes les deux concordent-ils à un facteur deux près, et pourquoi la règle échoue-t-elle à basse altitude ?

6. **ΔV de désorbitation.** Calculez le ΔV de désorbitation en une seule poussée depuis 500 km et depuis 700 km vers un périgée de 200 km. Si l'engin spatial emporte plutôt une voile de traînée qui fait passer sa surface de 0,03 m² à 1,0 m², estimez la nouvelle durée de vie à 700 km (prenez $\rho \approx 2 \times 10^{-14}$ kg/m³ et $H \approx 90$ km) et comparez les deux stratégies de désorbitation en termes de masse et de risque.

7. **Couverture.** Un satellite unique à 500 km emporte un imageur de demi-angle au sommet 3°. Calculez la fauchée, l'écart entre traces au sol et le temps de revisite approximatif à l'équateur. Combien de satellites régulièrement phasés faudrait-il pour une revisite de deux jours ?

8. **Durée de contact.** Pour une orbite à 400 km et une station dotée d'un masque d'élévation de 5°, calculez la durée maximale d'un passage. Si le passage moyen dure environ 60 % du maximum et que la station voit cinq passages par jour, de combien de minutes de contact dispose-t-on chaque jour, et (en anticipant le chapitre 11) quel débit faudrait-il pour transmettre au sol 500 Mo par jour ?

9. **Notation des orbites.** Définissez un barème de notation pondéré (pondérations de somme 1) portant sur la GSD, la revisite, la durée de vie/conformité aux règles sur les débris, les rayonnements et le coût de lancement, et notez trois orbites candidates (400 km ISS, 500 km SSO, 700 km SSO) pour (a) une mission optique d'observation de la Terre et (b) une mission scientifique magnétométrique comme UniSat-1. Expliquez pourquoi l'orbite gagnante diffère, et ce que devient le classement si l'on double la pondération de la durée de vie.

## Références

1. Vallado, D. A., *Fundamentals of Astrodynamics and Applications*, 4e éd., Microcosm Press, 2013, chap. 2–6, 9 (5e éd., 2022, désormais en vigueur) ; lecture complémentaire, non libre d'accès. [https://celestrak.org/software/vallado-sw.php](https://celestrak.org/software/vallado-sw.php)
2. Wertz, J. R., Everett, D. F. & Puschell, J. J. (dir.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, chap. 7–10 et 13 ; lecture complémentaire, non libre d'accès. [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
3. Curtis, H. D., *Orbital Mechanics for Engineering Students*, 4e éd., Butterworth-Heinemann (Elsevier), 2020, chap. 2–4 ; lecture complémentaire, non libre d'accès. [https://shop.elsevier.com/books/orbital-mechanics-for-engineering-students/curtis/978-0-08-102133-0](https://shop.elsevier.com/books/orbital-mechanics-for-engineering-students/curtis/978-0-08-102133-0)
4. NASA, *Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §4.4 (Design Solution Definition). [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
5. ECSS, *Space Environment* (ECSS-E-ST-10-04C Rev.1), ESA-ESTEC, 2020. [https://ecss.nl/standard/ecss-e-st-10-04c-rev-1-space-environment-15-june-2020/](https://ecss.nl/standard/ecss-e-st-10-04c-rev-1-space-environment-15-june-2020/)
6. ECSS, *Adoption Notice of ISO 24113: Space Systems – Space Debris Mitigation Requirements* (ECSS-U-AS-10C Rev.2), ESA-ESTEC, 2024. [https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/](https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/)
7. IADC, *IADC Space Debris Mitigation Guidelines* (IADC-02-01 Rev 4), reproduit dans le document du COPUOS de l'ONU A/AC.105/C.1/2025/CRP.9, 2025. [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
8. FCC, *Space Innovation; Mitigation of Orbital Debris in the New Space Age, Second Report and Order* (FCC 22-74, IB Docket Nos. 22-271 and 18-313), Federal Communications Commission, 2022. [https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf](https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf)
9. Wertz, J. R., *Mission Geometry: Orbit and Constellation Design and Management*, Microcosm Press and Kluwer Academic, 2001 ; lecture complémentaire, non libre d'accès. [https://openlibrary.org/books/OL12144748M](https://openlibrary.org/books/OL12144748M)
10. Picone, J. M., Hedin, A. E., Drob, D. P. & Aikin, A. C., « NRLMSISE-00 empirical model of the atmosphere: Statistical comparisons and scientific issues », *J. Geophys. Res.: Space Physics* 107(A12), 1468, 2002. [https://doi.org/10.1029/2002JA009430](https://doi.org/10.1029/2002JA009430)
11. ISDE Canada, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation* (SMSE-009-26), Innovation, Sciences et Développement économique Canada, 2026. [https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486)
12. Planet, *PlanetScope* (documentation produit), Planet Labs PBC. [https://docs.planet.com/data/imagery/planetscope/](https://docs.planet.com/data/imagery/planetscope/)
13. USGS, *System Characterization Report on Planet's SuperDove* (Open-File Report 2021-1030-F), U.S. Geological Survey, 2021. [https://doi.org/10.3133/ofr20211030F](https://doi.org/10.3133/ofr20211030F)
14. Alena, R. L., *Mission Radiation Environment Modeling and Analysis: Avionics Trade Study for GCD Rad-Neuro Project* (NASA/TM-20220011775), NASA Ames Research Center, 2022. [https://ntrs.nasa.gov/citations/20220011775](https://ntrs.nasa.gov/citations/20220011775)
15. Steiner, T. R., Caffrey, J. A. & Barth, J. D., *Coalescence of Designed and Natural Space Radiological Environments* (NASA/TM-20250006822), NASA Glenn Research Center, 2025. [https://ntrs.nasa.gov/citations/20250006822](https://ntrs.nasa.gov/citations/20250006822)
16. Sinclair, D. & Dyer, J., « Radiation Effects and COTS Parts in SmallSats » (SSC13-IV-3), *27th Annual AIAA/USU Conference on Small Satellites*, 2013. [https://digitalcommons.usu.edu/smallsat/2013/all2013/69/](https://digitalcommons.usu.edu/smallsat/2013/all2013/69/)
17. Rickman, S. L., *Introduction to Orbital Mechanics and Spacecraft Attitudes for Thermal Engineers* (planches de présentation, NTRS 20205003902), NASA Langley Research Center, Thermal and Fluids Analysis Workshop, 2020. [https://ntrs.nasa.gov/citations/20205003902](https://ntrs.nasa.gov/citations/20205003902)
18. JPL, *Basics of Space Flight*, chap. 4 « Trajectories » et chap. 5 « Planetary Orbits », NASA Science (texte en ligne). [https://science.nasa.gov/learn/basics-of-space-flight/](https://science.nasa.gov/learn/basics-of-space-flight/)
19. Hughes, S., *General Mission Analysis Tool (GMAT) Mathematical Specifications* (NTRS 20080031744), NASA Goddard Space Flight Center, 2007, §4.1 et §5.2. [https://ntrs.nasa.gov/citations/20080031744](https://ntrs.nasa.gov/citations/20080031744)
20. ESA, « Types of orbits », Agence spatiale européenne, 2020. [https://www.esa.int/Enabling_Support/Space_Transportation/Types_of_orbits](https://www.esa.int/Enabling_Support/Space_Transportation/Types_of_orbits)
21. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, chapitre 13 « Deorbit Systems », NASA Ames Research Center, édition 2026. [https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/](https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/)
22. Evans, J., « NASA Researchers Track Slowly Splitting 'Dent' in Earth's Magnetic Field », NASA, 17 août 2020. [https://www.nasa.gov/science-research/heliophysics/nasa-researchers-track-slowly-splitting-dent-in-earths-magnetic-field/](https://www.nasa.gov/science-research/heliophysics/nasa-researchers-track-slowly-splitting-dent-in-earths-magnetic-field/)
