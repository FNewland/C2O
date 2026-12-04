"""Export a controller and estimator configuration that the EOSAT-1 simulator's AOCS model
can load (an ``aocs.yaml`` overlay).

What can be exported (``data/sim_aocs_keys.yaml``):

* ``control.modes.<MODE>.{omega_n_rad_s, zeta, pointing_sigma_deg, min_dwell_s, power_w}``
  (the simulator computes Kp = 2 I omega_n^2 and Kd = 2 zeta I omega_n from them);
* ``control.transitions.*`` (detumble exit rate and hold, ...);
* ``magnetorquers.bdot_gain_am2_per_tps``, ``magnetorquers.desaturation.gain_per_s``,
  ``.deadband_nms``, ``magnetorquers.coarse_sun_mag.*``;
* ``sensors.gyro.*`` and ``sensors.star_tracker.*`` (the noise models the simulator's MEKF is
  built from, so an estimator tuning is exported as the sensor model it assumes);
* ``attitude_error_deadband_deg``.

Rules: mode and transition keys must be in the simulator schema; keys inside the free-form
blocks must already exist in the shipped ``aocs.yaml`` (so a misspelt key fails here, not
silently in the simulator); values are plain numbers in the simulator's units (the key
suffixes). Outputs: the overlay, the merged ``aocs.yaml`` and, for the software-in-the-loop
route, a copy of the configuration directory with the merged file in place (written under
``--out``; nothing is ever written into ``sim/``).
"""
from __future__ import annotations

import copy
import math
import shutil
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent / "data"


class ExportError(ValueError):
    pass


def sim_keys() -> dict:
    return yaml.safe_load((DATA / "sim_aocs_keys.yaml").read_text(encoding="utf-8"))


def _walk_keys(d: dict, prefix=""):
    for k, v in d.items():
        p = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, dict):
            yield from _walk_keys(v, p)
        else:
            yield p, v


def _has_path(d: dict, path: str) -> bool:
    cur = d
    for k in path.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return False
        cur = cur[k]
    return True


def check_overlay(overlay: dict, base_aocs: dict) -> list[str]:
    """Problems that would stop (or silently mislead) the simulator; empty when loadable."""
    keys = sim_keys()
    errs = []
    for top, val in overlay.items():
        if top == "control":
            for k, v in val.items():
                if k == "modes":
                    for mode, mv in v.items():
                        if mode not in keys["modes"]:
                            errs.append(f"control.modes.{mode}: unknown mode (one of {keys['modes']})")
                            continue
                        for mk in mv:
                            if mk not in keys["mode_keys"]:
                                errs.append(f"control.modes.{mode}.{mk}: not a simulator key")
                elif k == "transitions":
                    for tk in v:
                        if tk not in keys["transition_keys"]:
                            errs.append(f"control.transitions.{tk}: not a simulator key")
                else:
                    errs.append(f"control.{k}: not a simulator key")
        elif top in keys["free_form_blocks"]:
            for path, _ in _walk_keys(val, top):
                if not _has_path(base_aocs, path):
                    errs.append(f"{path}: not in the shipped aocs.yaml (the model would not read it)")
        elif top in keys["top_level_scalars"]:
            pass
        else:
            errs.append(f"{top}: gnc_lab does not export this block")
    for path, v in _walk_keys(overlay):
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(float(v)):
            errs.append(f"{path}: value must be a finite number, got {v!r}")
    return errs


def merge(base: dict, overlay: dict) -> dict:
    out = copy.deepcopy(base)

    def rec(dst, src):
        for k, v in src.items():
            if isinstance(v, dict) and isinstance(dst.get(k), dict):
                rec(dst[k], v)
            else:
                dst[k] = copy.deepcopy(v)
    rec(out, overlay)
    return out


def overlay_from_design(modes: dict | None = None, transitions: dict | None = None,
                        bdot_gain: float | None = None, desat_gain: float | None = None,
                        desat_deadband: float | None = None, sensors: dict | None = None,
                        deadband_deg: float | None = None, coarse_sun_mag: dict | None = None) -> dict:
    ov: dict = {}
    if modes or transitions:
        ov["control"] = {}
        if modes:
            ov["control"]["modes"] = {k: dict(v) for k, v in modes.items()}
        if transitions:
            ov["control"]["transitions"] = dict(transitions)
    mt: dict = {}
    if bdot_gain is not None:
        mt["bdot_gain_am2_per_tps"] = float(bdot_gain)
    if desat_gain is not None or desat_deadband is not None:
        mt["desaturation"] = {}
        if desat_gain is not None:
            mt["desaturation"]["gain_per_s"] = float(desat_gain)
        if desat_deadband is not None:
            mt["desaturation"]["deadband_nms"] = float(desat_deadband)
    if coarse_sun_mag:
        mt["coarse_sun_mag"] = dict(coarse_sun_mag)
    if mt:
        ov["magnetorquers"] = mt
    if sensors:
        ov["sensors"] = {k: dict(v) for k, v in sensors.items()}
    if deadband_deg is not None:
        ov["attitude_error_deadband_deg"] = float(deadband_deg)
    return ov


HEADER = ("# aocs.yaml overlay written by c2o_gnc_lab {version} ({date}).\n"
          "# Merge it into sim/configs/eosat1/subsystems/aocs.yaml (or use the merged copy\n"
          "# next to it). Keys follow the simulator schema (smo_common.config.schemas).\n")


def write(out_dir: str | Path, overlay: dict, base_path: str | Path, version: str = "",
          config_root: str | Path | None = None) -> dict:
    """Write ``aocs_overlay.yaml`` and the merged ``aocs.yaml``; with ``config_root`` also a
    full configuration directory copy ``config/`` with the merged file in place."""
    from datetime import date
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    base_text = Path(base_path).read_text(encoding="utf-8")
    base = yaml.safe_load(base_text)
    errs = check_overlay(overlay, base)
    if errs:
        raise ExportError("; ".join(errs))
    head = HEADER.format(version=version, date=date.today().isoformat())
    p_ov = out / "aocs_overlay.yaml"
    p_ov.write_text(head + yaml.safe_dump(overlay, sort_keys=False), encoding="utf-8")
    merged = merge(base, overlay)
    p_m = out / "aocs.yaml"
    p_m.write_text(head + "# Merged with the shipped file; comments of the shipped file are not kept.\n"
                   + yaml.safe_dump(merged, sort_keys=False), encoding="utf-8")
    paths = {"overlay": p_ov, "merged": p_m}
    if config_root is not None:
        dst = out / "config"
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(config_root, dst)
        (dst / "subsystems" / "aocs.yaml").write_text(p_m.read_text(encoding="utf-8"), encoding="utf-8")
        paths["config_dir"] = dst
    return paths
