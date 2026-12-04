"""Rail and power-tree budget: current per net, dissipation per element, input power.

A tree starts at one source net (a battery bus with min/nom/max voltages) and is built from
elements, each fed from one net:

  load        constant_power (P), constant_current (I) or resistive (P rated at v_rated);
              optional ``on_above`` (the load-shed level: the load is off below it) and
              ``trip`` (overcurrent trip of its line)
  series      a series resistance between two nets (pass MOSFET R_DS(on), eFuse R_ON, shunt,
              connector, trace): drop I R, loss I^2 R
  buck        switching converter: P_in = P_out / efficiency, V_out fixed
  ldo         linear regulator: I_in = I_out + I_q, loss (V_in - V_out) I_out + V_in I_q

Voltages are solved by fixed-point iteration (constant-power loads draw more current when a
series drop lowers their voltage). Two current sets come out:

* per corner (min, nom, max source voltage) with every load on: what the source sees
  (D4 Ch. 9 "all nine lines on at 24.0 V");
* the *design current* of each net: the larger of (a) every load at its own worst case
  (constant power at the lowest voltage at which it is still on, its shed level or the
  source minimum; resistive at the source maximum), summed downstream (D4 Ch. 10 Table 10.2),
  and (b) the all-on current at the minimum and maximum source voltage (shedding failed or not
  yet acted). This is the current a trace or a fuse must carry and the input to the
  trace-width case.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Element:
    name: str
    type: str                       # load | series | buck | ldo
    src: str                        # feeding net
    dst: str = ""                   # output net (series, buck, ldo)
    power: float = 0.0              # load P (W)
    current: float = 0.0            # load I (A)
    model: str = "constant_power"   # constant_power | constant_current | resistive
    v_rated: float = 0.0            # resistive: P is rated at this voltage
    on_above: float | None = None   # load shed level (V)
    trip: float | None = None       # line overcurrent trip (A)
    r: float = 0.0                  # series resistance (ohm)
    v_out: float = 0.0              # converter output (V)
    efficiency: float = 1.0
    iq: float = 0.0                 # LDO quiescent current (A)
    i_rating: float | None = None   # element current rating (A)
    note: str = ""


@dataclass
class CornerResult:
    v_source: float
    net_v: dict[str, float]
    net_i: dict[str, float]          # current drawn from each net by its children
    loss: dict[str, float]           # element dissipation (W)
    load_p: dict[str, float]         # power delivered to loads (W)
    p_in: float

    @property
    def efficiency(self) -> float:
        return sum(self.load_p.values()) / self.p_in if self.p_in else 0.0


@dataclass
class Tree:
    source: str
    v: dict[str, float]              # min, nom, max (V)
    elements: list[Element]
    notes: list[str] = field(default_factory=list)

    def children(self, net: str) -> list[Element]:
        return [e for e in self.elements if e.src == net]

    def nets(self) -> list[str]:
        out = [self.source]
        for e in self.elements:
            if e.type != "load" and e.dst and e.dst not in out:
                out.append(e.dst)
        return out

    def check(self) -> list[str]:
        """Structural problems: unknown feeding nets, loops, a net fed twice."""
        issues = []
        fed = {self.source: "source"}
        for e in self.elements:
            if e.type != "load":
                if not e.dst:
                    issues.append(f"{e.name}: no output net")
                elif e.dst in fed:
                    issues.append(f"net {e.dst} is fed by both {fed[e.dst]} and {e.name}")
                else:
                    fed[e.dst] = e.name
        for e in self.elements:
            if e.src not in fed:
                issues.append(f"{e.name}: feeding net {e.src} has no source")
        names = [e.name for e in self.elements]
        dup = {n for n in names if names.count(n) > 1}
        issues += [f"element name {n} used twice" for n in sorted(dup)]
        return issues

    # ------------------------------------------------------------------ one operating point
    def _load_current(self, e: Element, v: float) -> float:
        if e.model == "constant_power":
            return e.power / v
        if e.model == "constant_current":
            return e.current
        if e.model == "resistive":
            return v * e.power / e.v_rated ** 2
        raise ValueError(f"{e.name}: unknown load model {e.model!r}")

    def solve(self, v_source: float, all_on: bool = True, max_iter: int = 200) -> CornerResult:
        issues = self.check()
        if issues:
            raise ValueError("; ".join(issues))
        net_v = {n: v_source for n in self.nets()}
        for e in self.elements:
            if e.type in ("buck", "ldo"):
                net_v[e.dst] = e.v_out
        for _ in range(max_iter):
            net_i, loss, load_p = {}, {}, {}

            def draw(net: str) -> float:
                total = 0.0
                for e in self.children(net):
                    vin = net_v[net]
                    if e.type == "load":
                        on = all_on or e.on_above is None or vin >= e.on_above
                        i = self._load_current(e, vin) if on else 0.0
                        load_p[e.name] = i * vin
                        total += i
                    elif e.type == "series":
                        i = draw(e.dst)
                        loss[e.name] = i * i * e.r
                        total += i
                    elif e.type == "buck":
                        i_out = draw(e.dst)
                        p_out = i_out * e.v_out
                        p_in = p_out / e.efficiency
                        loss[e.name] = p_in - p_out
                        total += p_in / vin
                    elif e.type == "ldo":
                        i_out = draw(e.dst)
                        loss[e.name] = (vin - e.v_out) * i_out + vin * e.iq
                        if vin < e.v_out:
                            raise ValueError(f"{e.name}: input {vin:.3f} V below output {e.v_out} V")
                        total += i_out + e.iq
                    else:
                        raise ValueError(f"{e.name}: unknown element type {e.type!r}")
                net_i[net] = total
                return total
            draw(self.source)
            new_v = dict(net_v)

            def push(net: str) -> None:
                for e in self.children(net):
                    if e.type == "series":
                        new_v[e.dst] = new_v[net] - net_i[e.dst] * e.r
                        push(e.dst)
                    elif e.type in ("buck", "ldo"):
                        push(e.dst)
            push(self.source)
            if max(abs(new_v[k] - net_v[k]) for k in net_v) < 1e-12:
                net_v = new_v
                break
            net_v = new_v
        p_in = v_source * net_i[self.source]
        return CornerResult(v_source, net_v, net_i, loss, load_p, p_in)

    # ------------------------------------------------------------------ design currents
    def worst_load_current(self, e: Element, net_v_min: float, net_v_max: float) -> tuple[float, float]:
        """(current, voltage at which it occurs) for a load over the source range."""
        if e.model == "constant_power":
            v = max(net_v_min, e.on_above) if e.on_above is not None else net_v_min
            return e.power / v, v
        if e.model == "resistive":
            return net_v_max * e.power / e.v_rated ** 2, net_v_max
        return e.current, net_v_max

    def design_currents(self) -> tuple[dict[str, float], dict[str, dict]]:
        """Worst-case current per net (each load at its own worst) and per load.

        Net voltages for each load come from the solved min and max corners, so series drops
        are included; a converter's input current is evaluated at its own worst input voltage
        (lowest for a buck, highest is irrelevant for an LDO whose input current is I_out + I_q).
        """
        lo, hi = self.solve(self.v["min"]), self.solve(self.v["max"])
        loads: dict[str, dict] = {}
        net_i: dict[str, float] = {}

        def draw(net: str) -> float:
            total = 0.0
            for e in self.children(net):
                if e.type == "load":
                    drop = self.v["min"] - lo.net_v[net]       # series drops above this net
                    on = None if e.on_above is None else e.on_above - drop
                    i, v = self.worst_load_current(
                        Element(**{**e.__dict__, "on_above": on}), lo.net_v[net], hi.net_v[net])
                    d = {"current_a": i, "at_v": v, "model": e.model, "net": net}
                    if e.trip is not None:
                        d["trip_a"] = e.trip
                        d["trip_ratio"] = e.trip / i if i else float("inf")
                    loads[e.name] = d
                    total += i
                elif e.type == "series":
                    total += draw(e.dst)
                elif e.type == "buck":
                    i_out = draw(e.dst)
                    total += i_out * e.v_out / e.efficiency / lo.net_v[net]
                elif e.type == "ldo":
                    total += draw(e.dst) + e.iq
            net_i[net] = total
            return total
        draw(self.source)
        # a net must also carry the all-on current at either end of the source range (load
        # shedding may fail or not yet have acted; D4 Ch. 9 power-function check)
        for corner in (lo, hi):
            for n, i in corner.net_i.items():
                if i > net_i.get(n, 0.0):
                    net_i[n] = i
        return net_i, loads

    def series_stress(self) -> dict[str, dict]:
        """Design current, drop and loss of every series element and converter (for derating
        and the thermal case)."""
        net_i, _ = self.design_currents()
        lo = self.solve(self.v["min"])
        out = {}
        for e in self.elements:
            if e.type == "series":
                i = net_i[e.dst]
                d = {"current_a": i, "drop_v": i * e.r, "loss_w": i * i * e.r, "r_ohm": e.r}
            elif e.type in ("buck", "ldo"):
                d = {"current_out_a": net_i[e.dst], "loss_w_at_min": lo.loss.get(e.name, 0.0),
                     "v_out": e.v_out}
            else:
                continue
            if e.i_rating is not None:
                cur = d.get("current_a", d.get("current_out_a"))
                d["i_rating_a"] = e.i_rating
                d["i_ratio"] = cur / e.i_rating
            out[e.name] = d
        return out
