"""SpaceCDF KB — part sources: the SpaceCDF YAML files and the GenCube core part records.

Two sources sit behind one small interface (``list(category)``, ``get(id)``):

* ``YamlSource`` reads ``data/components/*.yaml`` as before. Ids, fields and files do not change,
  so stored studies keep working.
* ``CoreSource`` reads part records of the GenCube core (``gencube.core.Catalogue``): the public
  tier, plus the team's private store when ``GENCUBE_PRIVATE`` names it. Each record is mapped to
  the KB dict shape and given three more keys: ``gencube_ref`` (the core id), ``completeness``
  (the seven data groups: complete, partial, missing or not applicable, with what to upload) and
  ``provenance`` (source title, confidence, tier).

``gencube.core`` is imported lazily. When it is not installed the core source is empty and
``core_status()`` says so; nothing else changes.

A YAML record may name its core record with ``gencube_ref: <core id>``. It then shows the core
completeness beside its own fields. A YAML record with no link shows every group as missing, which
is the true state: the SpaceCDF files hold no pin table, address, grounding class or drawing.

Private values: a core record read through the private store carries ``provenance.tier: private``
on the record. SpaceCDF copies part values onto elements when a team selects a part, so a team
that configures a private store should treat its study database and project files as private too.
"""
from __future__ import annotations

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from .status import annotate, has_source, is_hidden, show_hidden_default

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).parent / "data"

#: Prefix of the id a core record has inside SpaceCDF.
CORE_PREFIX = "gencube:"
PRIVATE_ENV = "GENCUBE_PRIVATE"

#: The seven data groups of a GenCube part record, in display order.
GROUPS: tuple[str, ...] = ("pins", "electrical_limits", "grounding", "command_set",
                           "mechanical_drawing", "thermal_limits", "inhibits")

#: Core category -> (KB file stem, KB record category).
CORE_TO_KB: dict[str, tuple[str, str]] = {
    "structure": ("cubesat_structures", "cubesat_structure"),
    "eps": ("eps_boards", "eps_board"),
    "battery": ("batteries", "battery"),
    "solar_panel": ("solar_panels", "solar_panel"),
    "obc": ("obcs", "obc"),
    "uhf_radio": ("transponders", "transponder"),
    "sband_tx": ("transponders", "transponder"),
    "xband_tx": ("transponders", "transponder"),
    "antenna": ("antennas", "antenna"),
    "adcs_integrated": ("adcs_integrated", "adcs_integrated"),
    "reaction_wheel": ("reaction_wheels", "reaction_wheel"),
    "magnetorquer": ("magnetorquers", "magnetorquer"),
    "sun_sensor": ("sun_sensors", "sun_sensor"),
    "star_tracker": ("star_trackers", "star_tracker"),
    "gnss": ("gps_receivers", "gps_receiver"),
    "propulsion": ("thrusters", "thruster"),
    "camera": ("payload_imagers", "payload_imager"),
    "payload_processor": ("payload_controllers", "payload_controller"),
    "deployable": ("deorbit_devices", "deorbit_device"),
}
#: Core categories with no SpaceCDF file (docks, backplanes, adapters): listed under this stem.
CORE_OTHER_STEM = "gencube_other"

_BAND = {"uhf_radio": "UHF", "sband_tx": "S", "xband_tx": "X"}
_BUS_NAME = {"i2c": "I2C", "can": "CAN", "uart": "UART", "spi": "SPI", "rs422": "RS422", "rs485": "RS485",
             "usb": "USB", "ethernet": "Ethernet", "spacewire": "SpaceWire", "lvds": "LVDS"}

_TEXT = {
    "not_installed": {
        "en": "GenCube core not installed: its part records are not listed. Install the pinned copy "
              "(pip install -e <gencube>) to list them.",
        "fr": "Noyau GenCube non installé : ses fiches de pièces ne sont pas listées. Installez la copie "
              "épinglée (pip install -e <gencube>) pour les lister.",
    },
    "no_data": {
        "en": "GenCube core installed, but its catalogue was not found (set GENCUBE_ROOT).",
        "fr": "Noyau GenCube installé, mais son catalogue est introuvable (définissez GENCUBE_ROOT).",
    },
    "ready": {
        "en": "GenCube part records available: {n} ({tiers}).",
        "fr": "Fiches de pièces GenCube disponibles : {n} ({tiers}).",
    },
    "unlinked": {
        "en": "No GenCube record linked: define the data or upload the vendor document.",
        "fr": "Aucune fiche GenCube liée : définissez les données ou téléversez le document du fournisseur.",
    },
}


def text(key: str, lang: str = "en", **kw: Any) -> str:
    s = _TEXT[key]["fr" if str(lang).lower().startswith("fr") else "en"]
    return s.format(**kw) if kw else s


def missing_completeness(reason_key: str = "unlinked") -> dict[str, Any]:
    """The completeness of a record with no core data: every group missing."""
    return {"linked": False, "complete": False, "groups": {g: "missing" for g in GROUPS},
            "held_in": {g: "none" for g in GROUPS}, "needs_upload": [],
            "note": dict(_TEXT[reason_key])}


# --------------------------------------------------------------------------- YAML source

class YamlSource:
    """The SpaceCDF component files (``data/components/*.yaml``)."""

    name = "yaml"

    def __init__(self, data_dir: str | Path | None = None):
        self._dir = Path(data_dir) if data_dir else DATA_DIR

    def _file(self, category: str) -> Path:
        return self._dir / "components" / f"{category}.yaml"

    def categories(self) -> list[str]:
        d = self._dir / "components"
        return sorted(p.stem for p in d.glob("*.yaml")) if d.is_dir() else []

    def _raw(self, category: str) -> list[dict]:
        from spacecdf_common.config.loader import load_yaml
        path = self._file(category)
        if not path.exists():
            return []
        data = load_yaml(path) or {}
        items = data.get("components", data.get("items", [])) if isinstance(data, dict) else []
        return [c for c in items if isinstance(c, dict)] if isinstance(items, list) else []

    def list(self, category: str) -> list[dict]:
        out = []
        for c in self._raw(category):
            rec = annotate(c, category)
            rec["source_kind"] = "yaml"
            out.append(rec)
        return out

    def get(self, component_id: str) -> dict | None:
        for cat in self.categories():
            for c in self._raw(cat):
                if c.get("id") == component_id:
                    rec = annotate(c, cat)
                    rec["source_kind"] = "yaml"
                    return rec
        return None


# --------------------------------------------------------------------------- GenCube core source

def _core():
    """``gencube.core`` or ``None`` when it is not installed (lazy import)."""
    try:
        import gencube.core as core  # noqa: PLC0415 — optional dependency, imported on use
        return core
    except Exception:  # noqa: BLE001 — any import failure means "not available"
        return None


def _val(v: Any) -> Any:
    return getattr(v, "value", None) if v is not None else None


def _rng(r: Any) -> list[float] | None:
    if r is None or (r.min is None and r.max is None):
        return None
    return [r.min, r.max]


class CoreSource:
    """Part records of the GenCube core as SpaceCDF components.

    ``private`` is the private store folder; by default the ``GENCUBE_PRIVATE`` environment
    variable. With neither, only the public tier is read.
    """

    name = "gencube"

    def __init__(self, root: str | Path | None = None, private: str | Path | None = None):
        self._root = root
        self._private = private if private is not None else (os.environ.get(PRIVATE_ENV) or None)
        self._cat = None
        self._error: str | None = None
        self._records: dict[str, dict] | None = None

    # -- state --------------------------------------------------------------
    @property
    def catalogue(self):
        if self._cat is None and self._error is None:
            core = _core()
            if core is None:
                self._error = "not_installed"
                return None
            try:
                if self._private:
                    self._cat = core.Catalogue(root=self._root, private=self._private, use_private=True)
                else:
                    self._cat = core.Catalogue(root=self._root, use_private=False)
            except Exception as exc:  # noqa: BLE001 — a missing data root is a state, not a crash
                logger.info("GenCube catalogue not available: %s", exc)
                self._error = "no_data"
        return self._cat

    @property
    def available(self) -> bool:
        return self.catalogue is not None

    @property
    def uses_private(self) -> bool:
        return bool(self._private) and self.available

    def status(self) -> dict[str, Any]:
        if not self.available:
            key = self._error or "not_installed"
            return {"available": False, "reason": key, "parts": 0, "tiers": [],
                    "message": dict(_TEXT[key])}
        tiers = ["public"] + (["private"] if self.uses_private else [])
        n = len(self._all())
        return {"available": True, "reason": "", "parts": n, "tiers": tiers, "root": str(self.catalogue.root),
                "message": {lang: text("ready", lang, n=n, tiers=" + ".join(tiers)) for lang in ("en", "fr")}}

    # -- mapping ------------------------------------------------------------
    def completeness_of(self, core_id: str) -> dict[str, Any]:
        """``{linked, complete, groups, held_in, needs_upload}`` of a core part, by its core id."""
        cat = self.catalogue
        core = _core()
        if cat is None or core is None:
            return missing_completeness(self._error or "not_installed")
        try:
            st = core.part_status(cat, core_id)
        except Exception as exc:  # noqa: BLE001 — unknown id or unreadable record
            out = missing_completeness("unlinked")
            out["error"] = str(exc)
            return out
        groups, held, needs = {}, {}, []
        for g in st.groups:
            name = str(getattr(g.group, "value", g.group))
            groups[name] = str(getattr(g.status, "value", g.status))
            held[name] = g.held_in
            for u in g.needs_upload:
                needs.append({"group": name, "item": u.item, "vendor_document": u.vendor_document,
                              "how_to_obtain": str(getattr(u.how_to_obtain, "value", u.how_to_obtain))})
        return {"linked": True, "complete": bool(st.complete), "groups": groups, "held_in": held,
                "needs_upload": needs, "documents": len(st.documents or [])}

    def _map(self, core_id: str) -> dict | None:
        cat = self.catalogue
        if cat is None:
            return None
        try:
            loaded = cat.load("part", core_id)
        except Exception as exc:  # noqa: BLE001 — one bad record must not hide the others
            logger.warning("GenCube part %s not readable: %s", core_id, exc)
            return None
        p = loaded.model
        ccat = str(getattr(p.category, "value", p.category))
        stem, kb_cat = CORE_TO_KB.get(ccat, (CORE_OTHER_STEM, ccat))
        prov = p.provenance
        src = getattr(prov, "source", None)
        private = bool(getattr(loaded, "private_paths", None))
        rec: dict[str, Any] = {
            "id": f"{CORE_PREFIX}{p.id}",
            "name": " ".join(x for x in (p.identity.model, p.identity.variant) if x),
            "manufacturer": p.identity.vendor,
            "category": kb_cat,
            "_file": stem,
            "source_kind": "gencube",
            "gencube_ref": {"id": p.id, "options": {}},
            "gencube_category": ccat,
        }
        mass_g = _val(p.mechanical.mass)
        if isinstance(mass_g, (int, float)):
            rec["mass_kg"] = round(float(mass_g) / 1000.0, 6)      # core holds grams
        size = _val(p.mechanical.size_mm)
        if isinstance(size, list) and len(size) == 3:
            rec["dimensions_mm"] = size
        loads = {k: _val(v) for k, v in (p.power.loads or {}).items() if isinstance(_val(v), (int, float))}
        if loads:
            rec["power_modes_w"] = loads
            rec["power_w"] = max(loads.values())
        interfaces = []
        for b in p.buses:
            n = _BUS_NAME.get(str(getattr(b.type, "value", b.type)).lower(), str(getattr(b.type, "value", b.type)).upper())
            if n not in interfaces:
                interfaces.append(n)
        stack_type = p.stack.type
        if stack_type == "PC104-H1H2":
            rec["form_factor"] = "PC/104"
            interfaces.append("PC/104")
        if interfaces:
            rec["interfaces"] = interfaces
        addresses = [int(_val(b.address)) for b in p.buses
                     if str(getattr(b.type, "value", b.type)).lower() == "i2c" and isinstance(_val(b.address), (int, float))]
        if addresses:
            rec["i2c_address"] = addresses
        op = _rng(p.thermal.operating)
        if op:
            rec["operating_temp_c"] = op
        sv = _rng(p.thermal.survival)
        if sv:
            rec["survival_temp_c"] = sv
        tclass = str(getattr(p.thermal.thermal_class, "value", p.thermal.thermal_class))
        if tclass and tclass != "unknown":
            rec["thermal_class"] = tclass
        gclass = str(getattr(p.grounding.grounding_class, "value", p.grounding.grounding_class))
        if gclass and gclass != "unknown":
            rec["grounding_class"] = gclass
        if p.ports:
            rec["ports"] = [{"name": k, "port_class": str(getattr(v.port_class, "value", v.port_class)),
                             "connector": v.connector} for k, v in p.ports.items()]
        supplies = [{"name": s.name, "voltage_v": _rng(s.voltage)} for s in p.power.supplies if _rng(s.voltage)]
        outputs = [{"name": o.name, "voltage_v": _rng(o.voltage)} for o in p.power.outputs if _rng(o.voltage)]
        perf: dict[str, Any] = {}
        if supplies:
            perf["supplies"] = supplies
        if outputs:
            perf["outputs"] = outputs
        if ccat in _BAND:
            perf["band"] = _BAND[ccat]
        if perf:
            rec["performance"] = perf
        trl = _val(p.heritage.trl)
        if isinstance(trl, (int, float)):
            rec["trl"] = int(trl)
        if p.heritage.missions:
            rec["heritage_missions"] = list(p.heritage.missions)
        if src is not None:
            rec["sources"] = [x for x in (src.url, src.title) if x][:1] or [src.title]
        elif p.identity.url:
            rec["sources"] = [p.identity.url]
        rec["provenance"] = {
            "source": getattr(src, "title", None), "rev": getattr(src, "rev", None),
            "confidence": str(getattr(prov.confidence, "value", prov.confidence) or ""),
            "tier": "private" if private else "public",
        }
        es = str(getattr(p.export_control.status, "value", p.export_control.status))
        if es and es != "unknown":
            rec["export"] = {"status": {"permit_required": "permit_check", "controlled": "controlled",
                                        "none_known": "none_known"}.get(es, es),
                             "basis": {"en": p.export_control.basis or "", "fr": p.export_control.basis or ""},
                             "entry": p.export_control.basis or "", "derived": "gencube"}
        if p.open_hardware:
            rec["open_hardware"] = True
        rec["completeness"] = self.completeness_of(p.id)
        out = annotate(rec, kb_cat)
        # a core record is listed for selection even when its data groups are missing: the flags say so
        return out

    def _all(self) -> dict[str, dict]:
        if self._records is None:
            self._records = {}
            cat = self.catalogue
            if cat is not None:
                for cid in cat.ids("part"):
                    rec = self._map(cid)
                    if rec is not None:
                        self._records[rec["id"]] = rec
        return self._records

    # -- interface ----------------------------------------------------------
    def categories(self) -> list[str]:
        return sorted({r["_file"] for r in self._all().values()})

    def list(self, category: str) -> list[dict]:
        return [dict(r) for r in self._all().values() if r["_file"] == category]

    def get(self, component_id: str) -> dict | None:
        cid = str(component_id or "")
        if not cid.startswith(CORE_PREFIX):
            cid = CORE_PREFIX + cid
        r = self._all().get(cid)
        return dict(r) if r else None

    def part(self, core_id: str):
        """The core ``PartRecord`` itself (for the stack check), or ``None``."""
        cat = self.catalogue
        if cat is None:
            return None
        try:
            return cat.part(str(core_id).removeprefix(CORE_PREFIX))
        except Exception:  # noqa: BLE001
            return None


@lru_cache(maxsize=4)
def _core_source(private: str | None, root: str | None) -> CoreSource:
    return CoreSource(root=root, private=private)


def core_source() -> CoreSource:
    """The process-wide core source for the current ``GENCUBE_PRIVATE`` / ``GENCUBE_ROOT``."""
    return _core_source(os.environ.get(PRIVATE_ENV) or None, os.environ.get("GENCUBE_ROOT") or None)


def reset_core_source() -> None:
    """Forget the cached core source (tests, or after an upload to the private store)."""
    _core_source.cache_clear()


def core_status() -> dict[str, Any]:
    return core_source().status()


def gencube_ref_id(record: dict | None) -> str | None:
    """The core id a record points to: ``gencube_ref`` as a string or ``{id: ...}``."""
    ref = (record or {}).get("gencube_ref")
    if isinstance(ref, dict):
        ref = ref.get("id")
    return str(ref) if ref else None


def with_completeness(record: dict) -> dict:
    """``record`` with its ``completeness``: the linked core record's, or every group missing."""
    if isinstance(record.get("completeness"), dict):
        return record
    ref = gencube_ref_id(record)
    out = dict(record)
    out["completeness"] = core_source().completeness_of(ref) if ref else missing_completeness("unlinked")
    return out


def list_components(category: str, include_hidden: bool | None = None, source: str = "all",
                    data_dir: str | Path | None = None) -> list[dict]:
    """Components of one category from both sources, annotated, hidden records left out by default."""
    if include_hidden is None:
        include_hidden = show_hidden_default()
    out: list[dict] = []
    if source in ("all", "yaml"):
        for rec in YamlSource(data_dir).list(category):
            if not include_hidden and is_hidden(rec):
                continue
            out.append(with_completeness(rec))
    if source in ("all", "gencube"):
        out.extend(core_source().list(category))
    return out


def find_component(component_id: str, data_dir: str | Path | None = None) -> dict | None:
    """One record by id from either source (hidden records included: they resolve by id)."""
    cid = str(component_id or "")
    if not cid:
        return None
    if cid.startswith(CORE_PREFIX):
        return core_source().get(cid)
    return YamlSource(data_dir).get(cid)


__all__ = ["CORE_PREFIX", "CoreSource", "GROUPS", "YamlSource", "core_source", "core_status",
           "find_component", "gencube_ref_id", "has_source", "list_components", "missing_completeness",
           "reset_core_source", "with_completeness"]
