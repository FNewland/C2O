"""Connector families, contact layouts, contact derating and pin allocation.

Layouts
  ``d_type`` (Micro-D, D-sub): two staggered rows; pins 1..a on the wide row, a+1..n on
  the narrow row, a = ceil(n/2). Contact p of the wide row touches p-1, p+1 and the two
  narrow-row contacts below it.
  ``coax``: one centre contact; the shell is the shield.
  ``dual_row`` (PC/104 stack header, dual-row wire-to-board): two aligned rows, odd pins on
  one row and even pins on the other; pin p touches the pin opposite and p-2, p+2.
  ``single_row``: pins in a line; pin p touches p-1 and p+1.

A connector may carry a fixed pin table (case key ``pins``) for a real unit whose pin-out is
set by its maker. The allocator is then skipped for that connector and the table is checked
against rules 2 and 3 as it stands (:func:`fixed_allocation`).

Allocation rules (in this order)
  1. Power contacts first, largest current first. Each line gets m supply and m return
     contacts, m = ceil(I_worst / I_contact) with I_contact the derated contact current
     (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of the rating; MSFC-STD-3012A: the lesser of
     the wire derating and the contact rating).
  2. ECSS-Q-ST-30-11C Rev.2 6.11.3a: power and return separated by at least one unassigned
     contact. No supply contact touches a return contact, and a contact that touches both
     stays unassigned (a keep-out).
  3. Twisted pairs (CAN, RS-422, sensor pairs) on touching contacts.
  4. Spare contacts: at least ``spare_fraction`` of the connector unassigned (project rule).
  The return of a line is put on the nearest legal contact to its supply, to keep the loop
  small (books/S3 §10.3.3, §10.5.3).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import data

_P = data.load("parts.yaml")
_E = data.load("derating.yaml")


@dataclass
class Family:
    name: str
    layout: str
    sizes: list[int]
    contact_rating_A: float
    dwv_V: float
    dwv_form: str
    ir_min_ohm: float
    contact_r_ohm: float
    working_V: float | None
    max_wire_awg: int | None
    mass_kg: dict[int, float]
    insertion_loss_db: float | None
    statuses: dict[str, str]

    def mass(self, size: int) -> float:
        if size in self.mass_kg:
            return self.mass_kg[size]
        k = sorted(self.mass_kg)
        bigger = [s for s in k if s >= size]
        return self.mass_kg[bigger[0] if bigger else k[-1]]


class FamilyIncomplete(KeyError):
    """A family row exists as data but its electrical values have not been read yet."""

    def __str__(self) -> str:                 # KeyError would quote the message
        return self.args[0] if self.args else ""


def families() -> dict[str, dict]:
    """Every family row of data/parts.yaml: usable or not, layout, sizes, document to read."""
    out = {}
    for name, f in _P["connectors"].items():
        missing = [k for k in ("contact_rating_A", "dwv", "ir_min_ohm", "contact_resistance_ohm")
                   if not isinstance(f.get(k), dict) or f[k].get("value") is None]
        out[name] = {"layout": f["layout"], "sizes": list(f["sizes"]), "usable": not missing,
                     "missing": missing, "document_to_read": f.get("document_to_read", ""),
                     "standard": f.get("standard", "")}
    return out


def family(name: str) -> Family:
    fams = _P["connectors"]
    if name not in fams:
        raise KeyError(f"unknown connector family {name!r}; known: {sorted(fams)}")
    f = fams[name]
    info = families()[name]
    if not info["usable"]:
        raise FamilyIncomplete(
            f"connector family {name!r} has no value for {', '.join(info['missing'])} "
            f"(data/parts.yaml, status C). Read and enter them from: {info['document_to_read']}")

    def v(key, default=None):
        e = f.get(key)
        return e.get("value", default) if isinstance(e, dict) else default

    st = {k: data.status_of(f.get(k)) for k in ("contact_rating_A", "dwv", "ir_min_ohm",
                                                  "contact_resistance_ohm", "max_wire_awg")}
    il = f.get("insertion_loss_db")
    return Family(name, f["layout"], list(f["sizes"]), float(v("contact_rating_A")),
                  float(v("dwv")), f["dwv"].get("form", "ac_rms"), float(v("ir_min_ohm")),
                  float(v("contact_resistance_ohm")), v("working_voltage_V"), v("max_wire_awg"),
                  {int(k): float(x) for k, x in f["mass_kg_by_size"]["values"].items()},
                  float(il["value"]) if il else None, st)


def contact_current_A(fam: Family, standard: str, wire_derated_A: float | None = None) -> tuple[float, str]:
    """Derated current of one contact."""
    if standard == "ecss":
        f = float(_E["ecss_q_st_30_11c_rev2"]["connector"]["current_factor"])
        return f * fam.contact_rating_A, f"ECSS-Q-ST-30-11C Rev.2 Table 6-10: {f:.0%} of {fam.contact_rating_A:g} A"
    lim = fam.contact_rating_A if wire_derated_A is None else min(fam.contact_rating_A, wire_derated_A)
    return lim, "MSFC-STD-3012A App. A p. 110: lesser of wire derating and contact rating"


def contact_voltage_limit_V(fam: Family, standard: str) -> tuple[float, str]:
    """Working-voltage limit of a contact: the lesser of 25 % of DWV and 75 % of the rated
    working voltage (both ECSS Table 6-10 and MSFC App. A use these factors)."""
    c = _E["ecss_q_st_30_11c_rev2"]["connector"] if standard == "ecss" else _E["msfc_std_3012a"]["connector"]
    lim = float(c["dwv_factor"]) * fam.dwv_V
    if fam.working_V:
        lim = min(lim, float(c["working_voltage_factor"]) * float(fam.working_V))
    return lim, f"{float(c['dwv_factor']):.0%} of DWV {fam.dwv_V:g} V" + (
        "" if not fam.working_V else f", {float(c['working_voltage_factor']):.0%} of working voltage")


# ------------------------------------------------------------------ layouts
def d_rows(n: int) -> tuple[int, int]:
    a = (n + 1) // 2
    return a, n - a


def neighbours(layout: str, n: int, p: int) -> set[int]:
    """Contacts touching contact ``p`` (1-based) in the layout (index arithmetic)."""
    if layout == "coax" or n <= 1:
        return set()
    if layout == "single_row":
        return {q for q in (p - 1, p + 1) if 1 <= q <= n}
    if layout == "dual_row":
        opposite = p + 1 if p % 2 else p - 1
        return {q for q in (opposite, p - 2, p + 2) if 1 <= q <= n}
    a, b = d_rows(n)
    out: set[int] = set()
    if p <= a:
        i = p - 1
        for q in (i - 1, i + 1):
            if 0 <= q < a:
                out.add(q + 1)
        for j in (i - 1, i):
            if 0 <= j < b:
                out.add(a + j + 1)
    else:
        j = p - a - 1
        for q in (j - 1, j + 1):
            if 0 <= q < b:
                out.add(a + q + 1)
        for i in (j, j + 1):
            if 0 <= i < a:
                out.add(i + 1)
    return out


def coordinates(layout: str, n: int) -> dict[int, tuple[float, float]]:
    """Contact centres in units of the pitch (wide row y = 1, narrow row y = 0)."""
    if layout == "coax" or n <= 1:
        return {1: (0.0, 0.0)}
    if layout == "single_row":
        return {p: (float(p - 1), 0.0) for p in range(1, n + 1)}
    if layout == "dual_row":
        return {p: (float((p - 1) // 2), float(p % 2)) for p in range(1, n + 1)}
    a, b = d_rows(n)
    pts = {i + 1: (float(i), 1.0) for i in range(a)}
    pts.update({a + j + 1: (j + 0.5, 0.0) for j in range(b)})
    return pts


def _dist(c, p, q) -> float:
    (x1, y1), (x2, y2) = c[p], c[q]
    return math.hypot(x1 - x2, y1 - y2)


# ------------------------------------------------------------------ allocation
@dataclass
class Request:
    """Contacts one net needs on one connector."""
    net: str
    roles: list[str]                 # e.g. ["supply", "return"], ["H", "L"], ["core"]
    power: dict[str, str] = field(default_factory=dict)   # role -> "supply" / "return"
    pair: bool = False               # roles on touching contacts
    multiplicity: int = 1            # contacts per role (paralleled power contacts)
    current_A: float = 0.0
    suffix: str = ""                 # "in" / "out" for a daisy-chained bus


@dataclass
class Allocation:
    size: int
    layout: str
    pins: dict[int, tuple[str, str]]          # pin -> (net, role[+suffix])
    keepout: set[int]
    ok: bool
    problems: list[tuple[str, dict]]          # (i18n key, arguments)

    @property
    def spare(self) -> int:
        return self.size - len(self.pins)

    def kind(self, pin: int, power_of: dict[tuple[str, str], str]) -> str | None:
        return power_of.get(self.pins[pin]) if pin in self.pins else None


def _role_key(r: Request, role: str) -> str:
    return f"{role}{'_' + r.suffix if r.suffix else ''}"


def allocate(requests: list[Request], size: int, layout: str,
             spare_fraction: float = 0.0) -> Allocation:
    pins: dict[int, tuple[str, str]] = {}
    kind: dict[int, str] = {}                 # pin -> "supply" / "return"
    keepout: set[int] = set()
    coords = coordinates(layout, size)
    nb = {p: neighbours(layout, size, p) for p in range(1, size + 1)}
    problems: list[tuple[str, dict]] = []

    def free(p):
        return p not in pins and p not in keepout

    def legal(p, k):
        if not free(p):
            return False
        if k is None:
            # a non-power contact may not sit between a supply and a return
            ks = {kind.get(q) for q in nb[p]}
            return not ({"supply", "return"} <= ks)
        other = "return" if k == "supply" else "supply"
        return all(kind.get(q) != other for q in nb[p])

    def put(p, net, role, k):
        pins[p] = (net, role)
        if k:
            kind[p] = k
            other = "return" if k == "supply" else "supply"
            for q in nb[p]:
                if q not in pins and any(kind.get(s) == other for s in nb[q]):
                    keepout.add(q)

    if layout == "coax":
        need = sum(len(r.roles) * r.multiplicity for r in requests)
        if need > 1:
            problems.append(("coax_many", {"n": need}))
        for r in requests[:1]:
            put(1, r.net, _role_key(r, r.roles[0]), None)
        return Allocation(size, layout, pins, keepout, not problems, problems)

    power = sorted([r for r in requests if r.power], key=lambda r: -r.current_A)
    pairs = [r for r in requests if not r.power and r.pair]
    singles = [r for r in requests if not r.power and not r.pair]
    order = list(range(1, size + 1))

    def new_keepouts(p, k):
        """Free contacts that placing a ``k`` contact at ``p`` would turn into keep-outs."""
        other = "return" if k == "supply" else "supply"
        return sum(1 for q in nb[p] if free(q) and any(kind.get(s) == other for s in nb[q]))

    for r in power:
        for role in r.roles:
            k = r.power.get(role)
            placed: list[int] = []
            anchor = [p for p, (n_, rl) in pins.items() if n_ == r.net]
            for _ in range(r.multiplicity):
                cands = [p for p in order if legal(p, k)]
                if placed:          # paralleled contacts of one role sit together
                    near = [p for p in cands if p in set().union(*(nb[x] for x in placed))]
                    cands = near or cands
                if not cands:
                    break
                # fewest new keep-outs first (supplies cluster with supplies, returns with
                # returns), then nearest to the line's other contacts (small loop), then pin number
                ref = anchor + placed
                p = min(cands, key=lambda p: (new_keepouts(p, k),
                                              min((_dist(coords, p, a) for a in ref), default=0.0), p))
                put(p, r.net, _role_key(r, role), k)
                placed.append(p)
            if len(placed) < r.multiplicity:
                problems.append(("no_legal", {"net": r.net, "role": role}))
    for r in pairs:
        if len(r.roles) != 2:
            problems.append(("pair_roles", {"net": r.net}))
            continue
        done = False
        for p in order:
            if not legal(p, None):
                continue
            for q in sorted(nb[p]):
                if legal(q, None):
                    put(p, r.net, _role_key(r, r.roles[0]), None)
                    put(q, r.net, _role_key(r, r.roles[1]), None)
                    done = True
                    break
            if done:
                break
        if not done:
            problems.append(("no_pair", {"net": r.net}))
    for r in singles:
        for role in r.roles:
            p = next((p for p in order if legal(p, None)), None)
            if p is None:
                problems.append(("no_contact", {"net": r.net, "role": role}))
            else:
                put(p, r.net, _role_key(r, role), None)
    spare_needed = math.ceil(spare_fraction * size - 1e-9)
    if size - len(pins) < spare_needed:
        problems.append(("spare", {"have": size - len(pins), "need": spare_needed}))
    return Allocation(size, layout, pins, keepout, not problems, problems)


def fixed_allocation(requests: list[Request], table: dict, size: int, layout: str) -> Allocation:
    """An allocation taken from a given pin table instead of computed.

    ``table`` maps a pin number to ``{net, role}`` (a pin left out, or mapped to ``nc``, is not
    connected). ``role`` is the conductor role of the net's signal type; on a daisy-chained bus
    it carries the direction, ``H_in`` or ``H_out``. Problems are reported for a pin outside
    the connector, a role the net does not have, and a contact a net of this connector needs
    and the table does not give. The power and return separation rule is not applied here:
    the analysis checks the table as it stands."""
    pins: dict[int, tuple[str, str]] = {}
    problems: list[tuple[str, dict]] = []
    want: dict[tuple[str, str], int] = {}
    for r in requests:
        for role in r.roles:
            want[(r.net, _role_key(r, role))] = r.multiplicity
    for raw_pin, entry in table.items():
        if entry in (None, "nc", "NC"):
            continue
        try:
            pin = int(raw_pin)
        except (TypeError, ValueError):
            problems.append(("fixed_pin_name", {"pin": raw_pin}))
            continue
        if not 1 <= pin <= size:
            problems.append(("fixed_pin_range", {"pin": pin, "size": size}))
            continue
        key = (str(entry.get("net")), str(entry.get("role")))
        if key not in want:
            problems.append(("fixed_unknown", {"pin": pin, "net": key[0], "role": key[1]}))
            continue
        pins[pin] = key
    have: dict[tuple[str, str], int] = {}
    for key in pins.values():
        have[key] = have.get(key, 0) + 1
    for key, n in want.items():
        if have.get(key, 0) < n:
            problems.append(("fixed_missing", {"net": key[0], "role": key[1], "have": have.get(key, 0), "need": n}))
    return Allocation(size, layout, pins, set(), not problems, problems)


def allocate_auto(requests: list[Request], fam: Family, spare_fraction: float,
                  size: int | None = None) -> Allocation:
    """Allocate on ``size`` contacts, or on the smallest size of the family that works."""
    sizes = [size] if size else fam.sizes
    last = None
    for s in sizes:
        last = allocate(requests, s, fam.layout, spare_fraction)
        if last.ok:
            return last
    return last


def rule_violations(alloc: Allocation, power_kind: dict[int, str],
                    pair_pins: list[tuple[int, int]]) -> list[tuple[str, dict]]:
    """Check an allocation against rules 2 and 3 (used by the tool's own check)."""
    out = []
    for p, k in power_kind.items():
        for q in neighbours(alloc.layout, alloc.size, p):
            if power_kind.get(q) and power_kind[q] != k:
                out.append(("touch", {"p": p, "q": q}))
    for p, q in pair_pins:
        if q not in neighbours(alloc.layout, alloc.size, p):
            out.append(("pair_apart", {"p": p, "q": q}))
    return out
