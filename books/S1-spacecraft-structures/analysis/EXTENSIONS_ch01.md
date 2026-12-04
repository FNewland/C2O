# S1 — Extension amendments proposed by Chapter 1 (for the editor)

## E-10 amendment: stowed wing position (finding S1-DR-01)

**Current E-10 text.** Wings (stowed) 1.07 kg each at (0, ±0.123, 0) m, "10 mm stowed stack on ±Y".

**Proposed.** Each stowed wing stack (two 209 × 342 mm panels, 10 mm stack per ENDUROSAT-6UDSA) lies flat on a ±X face
(226 × 366 mm), centroid (±0.055, 0, 0) m, hinged at the edge shared with the ±Y face so that on deployment the
panels swing out to extend along ±Y as `geometry.yaml` describes.

**Reasoning.** The ±Y faces are 100 mm wide (`geometry.yaml` bus 0.100 × 0.226 × 0.366 m), narrower than the 209 mm
panel, so the E-10 placement is geometrically impossible. The ±X faces are the only faces wide enough; the commercial
array the configs cite stows this way on a 6U.

**Consistency.** CG unchanged (both placements symmetric; ch01 N1.27). Stowed inertia changes slightly (Ch. 12 already
uses ±X stacks). Consequences flagged to other volumes: body cells on ±X (0.060 m² each) are covered until deployment
(S3, O1 LEOP); the 10 mm stack must fit the EXOpod Nova protrusion envelope (Ch. 11, V2). No config value changes.
