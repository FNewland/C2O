"""The capture fixes of 13 December 2026 (CAPTURE_FIXES_2026-12-13.md) stay tied to SpaceCDF as built.

* the guided view's "Show everything" controls the capture presses exist with the test ids it uses;
* the analysis inputs the video seed defines are the ones the frontend gate and the server gate
  require (design/frontend/src/guide/gating.ts, spacecdf_server/routers/guide.py);
* the Python reading of an input's value matches gating.ts readInputValues on the cases that matter
  (a value the gate compares must not read as "changed since it was confirmed");
* no storyboard waits for the logbook's old "Close the logbook" button.
"""
import re

import yaml

from c2ovideo import capture, nfi_seed
from c2ovideo.storyboard import REPO, ROOT

FRONT = REPO / "design" / "frontend" / "src"


def test_show_everything_controls_exist():
    wb = (FRONT / "workbench" / "LevelWorkbench.tsx").read_text(encoding="utf-8")
    rail = (FRONT / "guide" / "GuideRail.tsx").read_text(encoding="utf-8")
    assert 'data-testid="tabs-show-everything"' in wb
    assert 'data-testid="show-everything"' in rail
    assert capture.SHOW_EVERYTHING_BUTTON == "[data-testid=tabs-show-everything]"
    assert capture.SHOW_EVERYTHING_BOX == "[data-testid=show-everything]"


def _gating_required() -> dict:
    src = (FRONT / "guide" / "gating.ts").read_text(encoding="utf-8")
    block = src[src.index("export const ANALYSES"):]
    out = {}
    for m in re.finditer(r"\n  (\w+): \{\n    id: '(\w+)'.*?required: \[([^\]]*)\]", block, re.S):
        keys = re.findall(r"'([\w.]+)'", m.group(3))
        if "...BUDGET_DOMAINS" in m.group(3):
            keys += [f"budget.{d}" for d in re.findall(r"'(\w+)'", src[src.index("BUDGET_DOMAINS = ["):].split("]")[0])]
        out[m.group(2)] = keys
    return out


def test_required_inputs_match_the_frontend_gate():
    req = _gating_required()
    assert req, "gating.ts ANALYSES not found"
    assert req == nfi_seed.REQUIRED


def test_required_inputs_match_the_server_gate():
    src = (REPO / "design" / "packages" / "spacecdf-server" / "src" / "spacecdf_server" / "routers" / "guide.py").read_text(encoding="utf-8")
    for analysis, keys in nfi_seed.REQUIRED.items():
        line = re.search(rf'"{analysis}": \[([^\]]*)\]', src)
        assert line, analysis
        if "*_BUDGETS" in line.group(1):
            assert keys[1:] == [f"budget.{d}" for d in nfi_seed.BUDGET_DOMAINS]
        else:
            assert re.findall(r'"([\w.]+)"', line.group(1)) == keys


def test_every_required_input_has_an_owner():
    keys = {k for ks in nfi_seed.REQUIRED.values() for k in ks}
    assert keys <= set(nfi_seed.OWNER)
    src = (FRONT / "guide" / "gating.ts").read_text(encoding="utf-8")
    for k, seat in nfi_seed.OWNER.items():
        if k.startswith("budget."):
            continue
        m = re.search(rf"'?{re.escape(k)}'?: \{{\n    key: '{re.escape(k)}'[^}}]*?owners: \[([^\]]*)\]", src, re.S)
        assert m, k
        assert seat in re.findall(r"'(\w+)'", m.group(1)), k


def test_input_values_read_like_the_browser():
    study = {"requirements": {
        "spacecraft_class": "nano", "design_lifetime_years": 3, "target_mass_kg": 6.0,
        "orbit": {"orbit_type": "sso", "altitude_km": 590.0, "inclination_deg": 97.75, "ltan": None},
        "payloads": [{"name": "SWIR", "mass_kg": 0.19, "power_w": 2.7, "data_rate_mbps": None, "duty_cycle_percent": 5}],
        "link": {"band": None}}}
    els = [{"element_type": "subsystem", "subsystem_domain": "eps", "mass_kg": 0.79, "power_avg_w": None},
           {"element_type": "subsystem", "subsystem_domain": "thermal", "mass_kg": 0.21, "power_avg_w": 0.0},
           {"element_type": "component", "name": "x"}, {"element_type": "component", "name": "gone", "deleted_at": "x"},
           {"element_type": "unit", "name": "out", "in_scope": False}]
    v = nfi_seed.input_values(study, els, [{"name": "Safe"}, {"id": "nominal"}], [{"name": "GS B"}, "GS A"],
                              [{"threshold_param_path": "a", "verification_method": "T"}, {"threshold_param_path": "b"}])
    assert v["mission.class"] == "nano" and v["mission.lifetime"] == 3 and v["mission.mass_limit"] == 6.0
    assert v["orbit"] == {"type": "sso", "altitude_km": 590.0, "inclination_deg": 97.75}       # no empty ltan
    assert v["payload.resources"] == {"n": 1, "res": [{"name": "SWIR", "mass_kg": 0.19, "power_w": 2.7, "duty_pct": 5}]}
    assert v["link"] is None
    assert v["budget.power"] == {"mass_kg": 0.79}                        # eps is power; no power value
    assert v["budget.thermal"] == {"mass_kg": 0.21, "power_w": 0.0}      # a zero is a value
    assert v["budget.aocs"] is None
    assert v["components"] == 1
    assert v["modes"] == ["Safe", "nominal"] and v["ground.stations"] == ["GS A", "GS B"]
    assert v["requirements.thresholds"] == 1


def test_no_storyboard_waits_for_the_old_logbook_close_button():
    """WP7: the logbook is docked; it collapses to a strip ("Collapse the logbook to a strip").
    V-SCDF-08 is held (its take is rewritten when its hold is lifted)."""
    for p in sorted((ROOT / "storyboards").glob("*.yaml")):
        sb = yaml.safe_load(p.read_text(encoding="utf-8"))
        if sb.get("hold"):
            continue
        assert "name: Close the logbook}" not in p.read_text(encoding="utf-8"), p.name
