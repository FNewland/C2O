"""WE15.1 - AOCS commissioning order: the card chain (NEXT: pointers read from
the procedure files), the dependency edges implied by each card's entry state,
and the manual's 12-step sequence (manual/02_aocs.md section 8) mapped onto the
cards. Checks: the NEXT chain is a topological order of the dependency graph;
every manual step is owned by a card. Prints the discrepancies it finds."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT/"sim/configs/eosat1/procedures"

nxt = {}
for f in sorted(list((PROC/"leop").glob("*.md")) + list((PROC/"commissioning").glob("*.md"))):
    txt = f.read_text(encoding="utf-8")
    cid = re.match(r"#\s*([A-Z]+-\d+)", txt).group(1)
    m = re.search(r"NEXT:\**\s*([A-Z]+-\d+)", txt)
    nxt[cid] = m.group(1) if m else None
nxt["LEOP-003"] = nxt.get("LEOP-003") or "COM-001"    # procedure_index.yaml comment
chain = ["LEOP-001"]
while nxt.get(chain[-1]) and len(chain) < 40:
    chain.append(nxt[chain[-1]])
print("card chain:", " -> ".join(chain))

# dependency edges for the AOCS thread: (prerequisite, card, reason from entry state)
deps = [
    ("LEOP-004", "LEOP-007", "wings deployed before suite power-on"),
    ("LEOP-007", "LEOP-005", "DETUMBLE on mag + MTQ commanded by LEOP-007"),
    ("LEOP-005", "LEOP-006", "COARSE_SUN hold before GPS time discipline"),
    ("LEOP-006", "LEOP-003", "SID 12 PVT enabled by LEOP-006"),
    ("LEOP-003", "COM-001", "phase 5 declared"),
    ("COM-001", "COM-002", "power lines verified"),
    ("COM-002", "COM-004", "thermal loops verified before wheel heat load"),
    ("COM-004", "COM-003", "wheels hold rates under the 0.10 deg/s gate (ruling Q16)"),
    ("COM-003", "COM-005", "tracker in the estimator; gyros calibrated"),
    ("COM-005", "COM-013", "mode truth table flown (via COM-006..COM-012)"),
]
nodes = sorted({a for a, b, _ in deps} | {b for a, b, _ in deps})
pos = {c: i for i, c in enumerate(chain)}
bad = [(a, b) for a, b, _ in deps if pos.get(a, 1e9) >= pos.get(b, -1)]
print("dependency edges violated by the chain:", bad if bad else "none")

manual = {1: ("Sensor power-on and health check", "LEOP-007"),
          2: ("Magnetometer calibration", None),
          3: ("CSS verification (all 6 heads)", "LEOP-005"),
          4: ("Star camera commissioning", "COM-003"),
          5: ("Gyro bias calibration", "COM-003"),
          6: ("Attitude determination validation", "COM-003"),
          7: ("Actuator power-on", "COM-004"),
          8: ("Magnetorquer sign check", None),
          9: ("Reaction wheel spin-up test", "COM-004"),
          10: ("Control gain verification", "COM-005"),
          11: ("Rate damping test", "LEOP-005"),
          12: ("Active attitude control", "COM-005")}
print("manual section 8 step -> owning card:")
for k, (name, card) in manual.items():
    print(f"  {k:2d} {name:36s} {card or 'NO CARD'}")
order_cards = [manual[k][1] for k in sorted(manual) if manual[k][1]]
inv = [(manual[k][0], manual[k][1], manual[j][0], manual[j][1])
       for k in sorted(manual) for j in sorted(manual)
       if k < j and manual[k][1] and manual[j][1] and pos[manual[k][1]] > pos[manual[j][1]]]
print(f"manual step pairs whose owning cards fly in the opposite order: {len(inv)}")
for a in inv[:8]:
    print("   ", a)
# documentation statements contradicted by ruling Q16
checks = [
    ("manual/02_aocs.md", "lets COM-003 calibrate before COM-004"),
    ("subsystems/aocs.yaml", "COM-003 flies a\n      # sun-pointing hold"),
    ("procedures/leop/sun_acquisition.md", "brings the trackers up (COM-003)"),
    ("procedures/commissioning/aocs_actuator_checkout.md", "Desaturation may take 5-10 minutes"),
    ("manual/02_aocs.md", "Magnetometer calibration"),
]
for rel, s in checks:
    txt = (ROOT/"sim/configs/eosat1"/rel).read_text(encoding="utf-8")
    print(f"statement found in {rel}: {s.splitlines()[0]!r}: {'YES' if s.split(chr(10))[0] in txt else 'no'}")
