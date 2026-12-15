"""Bridge to the GenCube common core (``gencube.core``): part records, backbone
profiles and mission files, read as C2O values with provenance.

GenCube is optional. It is imported the first time a function here needs it;
when it is not installed every function raises :class:`PartsUnavailable` with
the install line, and the tools behave as they did before this module existed.
Nothing is copied into C2O: the catalogue root comes from ``$GENCUBE_CATALOGUE``
(or GenCube's own ``$GENCUBE_ROOT`` and search) and the private store from
``$GENCUBE_PRIVATE``.

    cat = load_catalogue()
    mission = load_mission("mission_3u.yaml")
    mission.parts["eps"].get("power.outputs[0].current_limit")   # -> PartValue
    resolve({"part": "eps#thermal.operating.max"}, mission)
    resolve({"profile": "electrical.rails.VBAT"}, mission)
    resolve({"mission": "orbit.altitude_km"}, mission)

Case files use the same three forms beside ``{eosat1: ...}`` and its general
spelling ``{config: ...}`` (:mod:`c2o_core.casefile`).

What the bridge carries through:

* **Provenance.** Every value is a :class:`PartValue`, a
  :class:`c2o_core.eosat1.Value` with the SI value from :mod:`c2o_core.units`,
  the raw value and unit as recorded, ``Provenance(file, key, blob_sha)`` of
  the record file (the SHA-1 is the git blob hash of that file), and a tag
  ``[CATALOGUE confirmed]``, ``[CATALOGUE extracted]``, ``[CATALOGUE assumed]``
  ... or ``[PRIVATE <confidence>]`` for a value from the private store.
* **Confidence.** :attr:`PartValue.status` maps it to the tools' status
  letters: ``confirmed`` gives ``V``; every other known value gives ``C``
  (output flagged ``[TO CONFIRM]``); a value the record does not hold raises
  :class:`PartValueMissing`, whose text names what to upload. A check that
  rests on a missing value is open, never passed.
* **Tier.** A private value is used in a calculation and is not to be written
  to a result file as a table: :attr:`PartValue.private` is true for it and
  :func:`describe` gives the text a result may print (field, tier, confidence)
  without the value.
* **Completeness.** :meth:`PartView.completeness` lists what a record lacks,
  with the document that holds it.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from . import units as _u
from .eosat1 import Provenance, Value, git_blob_sha

INSTALL_HINT = ("GenCube is not installed, so part records, profiles and mission files cannot be "
                "read. Install the pinned core with: pip install -e <path to the gencube checkout> "
                "(it needs pydantic, pyyaml and jsonschema). Cases that use only {eosat1: ...} or "
                "{config: ...} references run without it.")

#: reference forms resolved by this module in a case file
REF_FORMS = ("part", "profile", "mission")

#: GenCube unit strings that c2o_core.units spells differently ("g" is refused
#: there because it is also the acceleration; a recorded mass in "g" is grams)
_UNIT_ALIASES = {"g": "gram", "weeks": "week", "wk": "week", "C": "degC", "°C": "degC", "Ohm": "ohm"}

#: confidence -> status letter of the tools ("" = open: nothing to judge)
STATUS = {"confirmed": "V", "extracted": "C", "second_hand": "C", "derived": "C", "assumed": "C",
          "unknown": ""}


class PartsUnavailable(ImportError):
    """``gencube.core`` cannot be imported. The message says how to install it."""


class PartsError(ValueError):
    """A reference, path or record that cannot be read; the message names it."""


class PartValueMissing(PartsError):
    """The record holds no value at the path. ``needs`` lists what to upload."""

    def __init__(self, message: str, needs: list[dict] | None = None):
        super().__init__(message)
        self.needs = list(needs or [])


@dataclass(frozen=True)
class PartValue(Value):
    """A :class:`c2o_core.eosat1.Value` read from a GenCube record."""
    confidence: str = "unknown"
    tier: str = "public"
    document: str = ""            # title and revision of the source document, when recorded

    @property
    def status(self) -> str:
        """``V`` (confirmed), ``C`` (to confirm) or ``""`` (unknown: an open row)."""
        return STATUS.get(self.confidence, "C")

    @property
    def private(self) -> bool:
        return self.tier == "private"

    @property
    def to_confirm(self) -> bool:
        return self.status != "V"


def describe(value: Value) -> str:
    """Text a result file may print for a value: field, tag and status, and the value
    itself only when it is public."""
    if isinstance(value, PartValue) and value.private:
        return f"{value.source.file}:{value.source.key} {value.tag} (value withheld: private tier)"
    flag = " [TO CONFIRM]" if isinstance(value, PartValue) and value.to_confirm else ""
    unit = f" {value.unit}" if value.unit else ""
    return f"{value.v}{unit} {value.tag} {value.source}{flag}"


# ---------------------------------------------------------------------------
# optional import
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _core():
    if os.environ.get("C2O_NO_GENCUBE"):       # lets a test or a user run as if it were absent
        raise PartsUnavailable(INSTALL_HINT)
    try:
        import gencube.core as core
    except ImportError as exc:
        raise PartsUnavailable(f"{INSTALL_HINT} ({exc})") from exc
    return core


def available() -> bool:
    """True when ``gencube.core`` can be imported."""
    try:
        _core()
        return True
    except PartsUnavailable:
        return False


def _reset() -> None:
    """Forget the cached import (tests switch ``C2O_NO_GENCUBE``)."""
    _core.cache_clear()


# ---------------------------------------------------------------------------
# value conversion
# ---------------------------------------------------------------------------
def _si(raw: Any, unit: str | None) -> tuple[Any, str]:
    """(SI value, SI unit) through c2o_core.units; a unit it does not know is kept as written."""
    if unit is None or raw is None or isinstance(raw, (bool, str)):
        return raw, unit or ""
    name = _UNIT_ALIASES.get(unit, unit)
    try:
        dim = _u.dimension_of(name)
        si = _u.si_unit(dim)
        if isinstance(raw, list):
            return [_u.convert(float(x), name) if isinstance(x, (int, float)) and not isinstance(x, bool)
                    else x for x in raw], si
        return _u.convert(float(raw), name), si
    except _u.UnitError:
        return raw, unit


_TOK = re.compile(r"([^.\[\]]+)|\[(\d+)\]")


def _steps(path: str) -> list[str | int]:
    out: list[str | int] = []
    pos = 0
    for m in _TOK.finditer(path):
        if path[pos:m.start()].strip("."):
            raise PartsError(f"cannot read path {path!r}")
        out.append(int(m.group(2)) if m.group(2) is not None else m.group(1))
        pos = m.end()
    if path[pos:].strip(".") or not out:
        raise PartsError(f"cannot read path {path!r}")
    return out


def _walk(model: Any, path: str, where: str):
    """Follow ``a.b[0].c`` through pydantic models, mappings and lists.

    Returns ``(node, leaf_steps)``: the walk stops at a GenCube Value or Range, and
    ``leaf_steps`` holds what is left (``min``/``max`` of a range, an index of a list value).
    """
    core = _core()
    node = model
    steps = _steps(path)
    for i, step in enumerate(steps):
        if isinstance(node, (core.Value, core.Range)):
            return node, steps[i:]
        if node is None:                       # an optional block the record does not hold
            return None, []
        try:
            if isinstance(step, int):
                if not isinstance(node, (list, tuple)):
                    raise KeyError(step)
                if step >= len(node):          # an entry the record does not hold
                    return None, []
                node = node[step]
            elif isinstance(node, dict):
                node = node[step] if step in node else node[next(k for k in node if str(k) == step)]
            elif isinstance(node, (list, tuple)):
                if not step.isdigit():
                    # a list of named entries (supplies, outputs): pick by name
                    node = next(x for x in node if getattr(x, "name", None) == step)
                else:
                    node = node[int(step)]
            else:
                node = getattr(node, {"schema": "schema_", "from": "from_"}.get(step, step))
        except (AttributeError, KeyError, IndexError, StopIteration, TypeError):
            raise PartsError(f"{where}: no {step!r} in path {path!r}") from None
    return node, []


class _Record:
    """A loaded GenCube record with its file and what is needed to stamp provenance."""

    def __init__(self, model: Any, file: Path | None, ident: str, private_paths=None,
                 all_private: bool = False):
        self.model = model
        self.file = Path(file) if file else None
        self.ident = ident
        self._private_paths = private_paths
        self._all_private = all_private
        self._sha: str | None = None

    @property
    def sha(self) -> str:
        if self._sha is None:
            self._sha = git_blob_sha(self.file.read_bytes()) if self.file and self.file.is_file() else ""
        return self._sha

    def value(self, path: str) -> PartValue:
        core = _core()
        where = self.ident
        node, rest = _walk(self.model, path, where)
        default = getattr(self.model, "provenance", None)
        unit: str | None = None
        prov = None
        if isinstance(node, core.Range):
            prov = node.merged_with(default)
            unit = node.unit
            if rest:
                if rest not in (["min"], ["max"]):
                    raise PartsError(f"{where}: a range has min and max, not {rest!r} ({path!r})")
                raw = getattr(node, rest[0])
            else:
                raw = None if node.min is None and node.max is None else [node.min, node.max]
        elif isinstance(node, core.Value):
            prov = node.merged_with(default)
            unit = node.unit
            raw = node.value
            for step in rest:
                if not isinstance(step, int) or not isinstance(raw, list) or step >= len(raw):
                    raise PartsError(f"{where}: cannot take {step!r} of the value at {path!r}")
                raw = raw[step]
        elif isinstance(node, core.Provenance):
            # a record object that carries its own provenance (pin, inhibit, export status)
            prov = node.merged_with(default)
            raw = node.model_dump(mode="json", exclude_none=True,
                                  exclude={"source", "confidence", "tier", "note"})
        elif hasattr(node, "model_dump"):
            raise PartsError(f"{where}: {path!r} is a block, not a value; name a field inside it")
        else:
            prov = core.Provenance().merged_with(default)
            raw = _plain(node)
        if raw is None or (isinstance(raw, list) and any(x is None for x in raw)):
            raise PartValueMissing(
                f"{where}: no value recorded at {path!r}. A check that needs it stays open. "
                + self._needs_text(), self.needs())
        conf = str(getattr(prov.confidence, "value", prov.confidence) or "unknown")
        tier = str(getattr(prov.tier, "value", prov.tier) or "public")
        if self._all_private or (self._private_paths is not None and self._private_paths(path)):
            tier = "private"
        v, si_unit = _si(raw, unit)
        tag = f"[PRIVATE {conf}]" if tier == "private" else f"[CATALOGUE {conf}]"
        doc = ""
        if prov.source is not None:
            doc = prov.source.title + (f", {prov.source.rev}" if prov.source.rev else "")
        return PartValue(v=v, unit=si_unit, raw=raw, raw_unit=unit,
                         source=Provenance(str(self.file) if self.file else self.ident, path, self.sha),
                         tag=tag, confidence=conf, tier=tier, document=doc)

    # completeness is a part matter; other records have nothing to upload
    def needs(self, groups=None) -> list[dict]:
        return []

    def _needs_text(self) -> str:
        needs = self.needs()
        if not needs:
            return "The record lists no document for it."
        return "To upload: " + "; ".join(
            f"{n['item']}" + (f" ({n['vendor_document']})" if n.get("vendor_document") else "")
            for n in needs[:6])


def _plain(node: Any) -> Any:
    if hasattr(node, "value") and node.__class__.__module__.endswith("vocab"):
        return node.value                      # StrEnum member
    if isinstance(node, (list, tuple)):
        return [_plain(x) for x in node]
    if isinstance(node, dict):
        return {str(k): _plain(v) for k, v in node.items()}
    return node


# ---------------------------------------------------------------------------
# catalogue, parts, profile, mission
# ---------------------------------------------------------------------------
def load_catalogue(root: str | Path | None = None, private: str | Path | None = None):
    """The GenCube catalogue (both tiers overlaid). ``root`` defaults to
    ``$GENCUBE_CATALOGUE`` and then to GenCube's own search; ``private`` to
    ``$GENCUBE_PRIVATE`` and then GenCube's default. Nothing is copied into C2O."""
    core = _core()
    root = root or os.environ.get("GENCUBE_CATALOGUE") or None
    private = private or os.environ.get("GENCUBE_PRIVATE") or None
    try:
        return core.Catalogue(root=root, private=private)
    except core.GencubeError as exc:
        raise PartsError(f"GenCube catalogue: {exc}") from exc


class PartView(_Record):
    """One catalogue part as ordered (option choices applied)."""

    def __init__(self, cat, part_id: str, options: dict[str, str] | None = None,
                 designator: str | None = None):
        core = _core()
        try:
            loaded = cat.load("part", part_id)
            record = core.apply_options(loaded.model, options or {})
        except core.GencubeError as exc:
            raise PartsError(f"part {part_id!r}: {exc}") from exc
        pub = cat.public_path("part", part_id)
        file = pub if pub.is_file() else (cat.private.path("part", part_id) if cat.private else None)
        super().__init__(record, file, f"part {designator or part_id}", loaded.is_private,
                         loaded.has_private and not loaded.has_public)
        self.id = record.id
        self.designator = designator or record.id
        self.options = dict(options or {})
        self.record = record

    def get(self, path: str) -> PartValue:
        """Value at ``path`` of the record (``mechanical.mass``, ``thermal.operating.max``,
        ``power.outputs[0].current_limit``, ``power.supplies.VIN.voltage.min``)."""
        return self.value(path)

    def find(self, path: str) -> PartValue | None:
        """As :meth:`get`; ``None`` where the record holds no value (the row stays open)."""
        try:
            return self.value(path)
        except PartValueMissing:
            return None

    # -- shorthands ----------------------------------------------------------
    @property
    def mass(self) -> PartValue:
        return self.value("mechanical.mass")

    @property
    def size(self) -> PartValue:
        return self.value("mechanical.size_mm")

    def supply(self, name: str | None = None):
        """The supply record named ``name`` (the only one when ``name`` is None)."""
        sup = self.record.power.supplies
        if name is None and len(sup) == 1:
            return sup[0]
        for s in sup:
            if s.name == name:
                return s
        raise PartsError(f"part {self.designator}: no supply {name!r}; supplies: {[s.name for s in sup]}")

    @property
    def supplies(self) -> list:
        return list(self.record.power.supplies)

    def supply_range(self, index: int = 0) -> tuple[PartValue, PartValue]:
        """(min, max) input voltage of supply ``index`` as values with provenance."""
        return (self.value(f"power.supplies[{index}].voltage.min"),
                self.value(f"power.supplies[{index}].voltage.max"))

    @property
    def loads(self) -> dict[str, PartValue]:
        return {m: self.value(f"power.loads.{m}") for m in self.record.power.loads}

    @property
    def ports(self) -> dict:
        return dict(self.record.ports)

    @property
    def connectors(self) -> dict:
        return dict(self.record.connectors)

    def connector(self, key: str):
        """A connector record by its key, or the stack connector for ``"stack"``."""
        if key == "stack":
            return self.record.stack
        if key not in self.record.connectors:
            raise PartsError(f"part {self.designator}: no connector {key!r}; "
                             f"connectors: {sorted(self.record.connectors)}")
        return self.record.connectors[key]

    def pins(self, key: str) -> dict[str, dict]:
        """Pin table of a connector as plain data: pin -> {function, vendor_name, direction,
        level, confidence, tier}. Empty when the record holds no table for it."""
        default = self.record.provenance
        out = {}
        for pin, a in self.connector(key).pins.items():
            prov = a.merged_with(default)
            base = f"stack.pins.{pin}" if key == "stack" else f"connectors.{key}.pins.{pin}"
            private = self._all_private or (self._private_paths is not None and self._private_paths(base))
            out[pin] = {"function": a.function.value, "vendor_name": a.vendor_name,
                        "direction": a.direction.value, "level": a.level,
                        "confidence": str(getattr(prov.confidence, "value", prov.confidence)),
                        "tier": "private" if private or str(getattr(prov.tier, "value", prov.tier)) == "private"
                        else "public"}
        return out

    @property
    def buses(self) -> list:
        return list(self.record.buses)

    @property
    def thermal_class(self) -> str:
        return self.record.thermal.thermal_class.value

    @property
    def grounding_class(self) -> str:
        return self.record.grounding.grounding_class.value

    @property
    def export_status(self) -> str:
        return self.record.export_control.status.value

    def needs(self, groups=None) -> list[dict]:
        return self.completeness(groups)

    def completeness(self, groups=None) -> list[dict]:
        """What the record lacks: one entry per data group that is not complete, with the
        items to upload and the document that holds each. ``groups`` limits the groups
        (names such as ``pins``, ``electrical_limits``, ``grounding``, ``thermal_limits``)."""
        comp = self.record.completeness
        names = [str(g) for g in groups] if groups else list(type(comp).model_fields)
        out = []
        for g in names:
            if g not in type(comp).model_fields:
                raise PartsError(f"unknown data group {g!r}; groups: {sorted(type(comp).model_fields)}")
            st = getattr(comp, g)
            state = st.status.value
            if state in ("complete", "not_applicable"):
                continue
            if not st.needs_upload:
                out.append({"part": self.id, "group": g, "status": state, "item": g,
                            "vendor_document": None, "how_to_obtain": "unknown"})
            for item in st.needs_upload:
                out.append({"part": self.id, "group": g, "status": state, "item": item.item,
                            "vendor_document": item.vendor_document,
                            "how_to_obtain": item.how_to_obtain.value})
        return out


class ProfileView(_Record):
    """A backbone profile (``GC-A``, ``GC-B``)."""

    def __init__(self, cat, profile_id: str):
        core = _core()
        try:
            model = cat.profile(profile_id)
        except core.GencubeError as exc:
            raise PartsError(f"profile {profile_id!r}: {exc}") from exc
        super().__init__(model, cat.public_path("profile", profile_id), f"profile {model.id}")
        self.id = model.id
        self.record = model

    def get(self, path: str) -> PartValue:
        return self.value(path)

    def rail(self, name: str) -> tuple[PartValue, PartValue]:
        """(min, max) voltage of a backbone rail (``VBAT``, ``P5V``, ``P3V3``)."""
        return (self.value(f"electrical.rails.{name}.min"), self.value(f"electrical.rails.{name}.max"))

    @property
    def pins(self) -> dict[str, str]:
        """Core pins of the stack connector: pin -> function."""
        return {p: d.function.value for p, d in self.record.pins.items()}


class MissionView(_Record):
    """A GenCube mission file with its profile and selected parts."""

    def __init__(self, path: str | Path, catalogue=None):
        core = _core()
        self.catalogue = catalogue or load_catalogue()
        path = Path(path)
        if not path.is_file():
            raise PartsError(f"mission file not found: {path}")
        try:
            project = self.catalogue.load_file(path, "gencube.mission/1")
        except core.GencubeError as exc:
            raise PartsError(f"{path}: {exc}") from exc
        super().__init__(project, path, f"mission {project.id}")
        self.project = project
        self.id = project.id
        self.profile = ProfileView(self.catalogue, project.profile)
        self.parts: dict[str, PartView] = {
            p.designator: PartView(self.catalogue, p.part, p.options, p.designator) for p in project.parts}
        self.harness = list(project.harness)

    def get(self, path: str) -> PartValue:
        return self.value(path)

    def stack(self, name: str | None = None) -> list[PartView]:
        """The parts of a stack in position order (the only stack when ``name`` is None)."""
        names = self.project.stacks()
        if name is None and len(names) > 1:
            raise PartsError(f"{self.ident}: name the stack, one of {names}")
        return [self.parts[p.designator] for p in self.project.stack_parts(name)]

    def stack_check(self, name: str | None = None):
        """GenCube's stack conflict check for a stack of this mission (a
        ``gencube.core.StackCheckResult``: pin states, findings, adapter proposals)."""
        return stack_check(self.profile, self.stack(name), self.catalogue)

    def completeness(self, groups=None) -> list[dict]:
        """Missing items over every selected part (see :meth:`PartView.completeness`)."""
        out = []
        for d, p in self.parts.items():
            for n in p.completeness(groups):
                out.append({"designator": d, **n})
        return out


def stack_check(profile: ProfileView, boards: list[PartView], catalogue=None):
    """Run GenCube's ``check_boards`` on part views (options already applied)."""
    core = _core()
    comp = None
    if catalogue is not None:
        from gencube.core.completeness import STACK_CHECK_GROUPS
        comp = core.design_completeness(catalogue, [b.id for b in boards], STACK_CHECK_GROUPS)
    return core.check_boards(profile.record, [(b.designator, b.record) for b in boards], comp)


def stack_findings(result, lang: str = "en") -> list[dict]:
    """A stack check result as plain rows: severity, code, pin, parts, text."""
    return [{"severity": f.severity, "code": f.code, "pin": f.pin, "parts": list(f.parts),
             "text": f.message(lang)} for f in result.findings]


def load_mission(path: str | Path, catalogue=None) -> MissionView:
    """A GenCube mission file (``gencube.mission/1``) as a :class:`MissionView`."""
    return MissionView(path, catalogue)


def default_mission() -> MissionView | None:
    """The mission named by ``$C2O_MISSION`` (a path), or ``None``."""
    env = os.environ.get("C2O_MISSION")
    return _mission_cached(str(Path(env).resolve())) if env else None


@lru_cache(maxsize=8)
def _mission_cached(path: str) -> MissionView:
    return MissionView(path)


# ---------------------------------------------------------------------------
# case-file references
# ---------------------------------------------------------------------------
def is_ref(raw: Any) -> bool:
    """True for ``{part: ...}``, ``{profile: ...}`` or ``{mission: ...}`` as written in a case."""
    return isinstance(raw, dict) and len(raw) == 1 and next(iter(raw)) in REF_FORMS


def resolve(ref: dict | str, mission: MissionView | None = None) -> PartValue:
    """Resolve a case-file reference against a mission.

    ``{part: "<designator>#<path>"}``, for example ``{part: "eps#power.outputs[0].current_limit"}``;
    ``{mission: "<path>"}``, for example ``{mission: "orbit.altitude_km"}``;
    ``{profile: "<path>"}``, for example ``{profile: "electrical.rails.VBAT.max"}``.
    A string is taken as ``form:rest`` (``"part:eps#mechanical.mass"``). Without a
    ``mission`` argument the file named by ``$C2O_MISSION`` is used.
    """
    if isinstance(ref, str):
        form, sep, rest = ref.partition(":")
        if not sep:
            raise PartsError(f"reference {ref!r}: write part:<designator>#<path>, mission:<path> or profile:<path>")
    elif is_ref(ref):
        form, rest = next(iter(ref.items()))
    else:
        raise PartsError(f"not a part, profile or mission reference: {ref!r}")
    if form not in REF_FORMS:
        raise PartsError(f"reference form {form!r}: one of {REF_FORMS}")
    _core()                                        # the clear message first, when GenCube is absent
    mission = mission or default_mission()
    if mission is None:
        raise PartsError(f"{{{form}: {rest}}} needs a GenCube mission file: pass mission= or set C2O_MISSION")
    rest = str(rest)
    if form == "part":
        designator, sep, path = rest.partition("#")
        if not sep or not path:
            raise PartsError(f"part reference {rest!r}: write <designator>#<path>")
        if designator not in mission.parts:
            raise PartsError(f"part reference {rest!r}: no designator {designator!r} in {mission.ident}; "
                             f"designators: {sorted(mission.parts)}")
        return mission.parts[designator].get(path)
    if form == "profile":
        return mission.profile.get(rest)
    return mission.get(rest)
