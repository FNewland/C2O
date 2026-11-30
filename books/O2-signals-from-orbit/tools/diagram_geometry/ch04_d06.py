import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W, sub
F = 15; t0 = sub("t", "0"); foff = sub("f", "off"); fc = sub("f", "c")
svg = f'''<svg viewBox="0 0 640 290" role="img" aria-label="Straight-line flyby model. The satellite moves at constant speed v along a straight line that passes the station at minimum distance d at time t0. Range r of t equals the square root of d squared plus v squared times t minus t0 squared. The model frequency is f_off minus A times u over the square root of 1 plus u squared, with u equal to B times t minus t0.">
<defs><marker id="c04d" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
<line x1="10" y1="50" x2="632" y2="50" stroke="currentColor" stroke-dasharray="5 4"/>
<circle cx="200" cy="176" r="6" class="fig-acc"/>
<line x1="200" y1="176" x2="200" y2="50" stroke="currentColor"/>
<line x1="200" y1="176" x2="440" y2="50" class="fig-sig" stroke-width="1.8"/>
<rect x="432" y="44" width="16" height="12" class="fig-sig"/>
<line x1="448" y1="50" x2="520" y2="50" stroke="currentColor" stroke-width="1.8" marker-end="url(#c04d)"/>
<text x="184" y="120" font-size="{F}" fill="currentColor" text-anchor="end">d</text>
<text x="270" y="40" font-size="{F}" fill="currentColor">v · (t − {t0})</text>
<text x="338" y="140" font-size="{F}" fill="currentColor">r(t) = √(d² + v²(t − {t0})²)</text>
<text x="528" y="40" font-size="{F}" fill="currentColor">v</text>
<text x="174" y="202" font-size="{F}" fill="currentColor">station</text>
<text x="160" y="40" font-size="{F}" fill="currentColor">at {t0}</text>
<text x="14" y="236" font-size="{F}" fill="currentColor" xml:space="preserve">f(t) = {foff} − A · u / √(1 + u²),   u = B · (t − {t0})</text>
<text x="14" y="257" font-size="{F}" fill="currentColor" xml:space="preserve">A = {fc} · v / c (half the swing);  B = v / d (how fast it swings)</text>
<text x="14" y="278" font-size="{F}" fill="currentColor">slope at {t0} = −A·B</text>
</svg>'''
open('tools/diagram_geometry/out/ch04_d06.svg', 'w').write(svg)
