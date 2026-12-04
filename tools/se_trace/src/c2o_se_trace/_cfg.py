"""Reading EOSAT-1 values through ``c2o_core.eosat1`` with one local workaround.

``Eosat1Config.get`` converts by key suffix. For keys whose explicit unit the core's unit table
does not know (``capacitance_j_per_k`` maps to "J/K", which ``c2o_core.units`` lacks, so
``get("subsystems/tcs.yaml:network.nodes.prop.capacitance_j_per_k")`` raises ``UnitError``),
this helper falls back to the value as written and builds the same provenance (file, key,
git blob SHA) from the loader's public ``raw`` plus the file hash. The value is then SI
already (J/K). Reported to the core maintainer; remove when the core knows "J/K".
"""
from __future__ import annotations

from ._core import units

try:
    from c2o_core.eosat1 import Provenance, git_blob_sha
except ImportError:  # pragma: no cover
    Provenance = None


def get(cfg, ref: str, si: bool = True):
    """(value, provenance text) of ``file.yaml:key``, ``numbers:<row>`` or ``ext:<key>``."""
    try:
        val = cfg.get(ref) if ":" in ref else cfg.resolve(ref)   # resolve: "aocs.mass_properties.mass_kg" shorthand
        return (val.v if si else val.raw), str(val.source)
    except units.UnitError:
        raw = cfg.raw(ref)
        rel, _, key = ref.partition(":")
        sha = git_blob_sha((cfg.root / rel).read_bytes())
        return raw, str(Provenance(rel, key, sha))


def unit_known(ref: str, cfg) -> bool:
    try:
        cfg.get(ref)
        return True
    except units.UnitError:
        return False
