"""Rows added on 15 December 2026 (findings TL-01, TL-02 and the LSP rows of file 12 L-07):
SpaceX Table 6-2 as three ordinary models, with no fleet model."""
from pathlib import Path

import pytest
import yaml

from c2o_testlevels.standards import MODELS, StandardError, load_standard, shipped
from c2o_testlevels.vibration import random_level

PKG = Path(__file__).resolve().parents[1]
ENV = yaml.safe_load((PKG / "examples" / "eosat1" / "spx_rpug_v11_environment.yaml").read_text(encoding="utf-8"))
MPE = ENV["random_mpe"]["breakpoints"]


def test_spacex_table_6_2_is_three_ordinary_models():
    std = load_standard("spx-rpug")
    assert "spx-rpug" in shipped() and MODELS == ("qualification", "protoflight", "acceptance")
    got = {m: std.model_rule("random", m).value for m in MODELS}
    assert got == {"qualification": {"margin_db": 3.0, "duration_s": 120},
                   "protoflight": {"margin_db": 0.0, "duration_s": 60},
                   "acceptance": {"margin_db": 0.0, "duration_s": 60}}
    assert all(std.model_rule("random", m).cite().endswith("[TO CONFIRM]") for m in MODELS)
    with pytest.raises(StandardError):
        std.model_rule("random", "fleet")                 # no fleet model (owner ruling 14)
    text = (PKG / "src" / "c2o_testlevels" / "data" / "spx_rpug_v11.yaml").read_text(encoding="utf-8")
    assert "fleet" not in text.lower() and "Copyright SpaceX" in text
    assert std.rule("signature", "frequency_shift_pct").value == 10.0
    assert std.rule("signature", "first_mode_min_hz").value == 40.0
    assert std.model_rule("shock", "qualification").value["margin_db"] == 6.0


def test_provider_protoflight_is_the_mpe_and_the_series_baseline_is_higher():
    spx = random_level(MPE, "protoflight", "spx-rpug", workmanship_floor=False)
    assert spx.grms == pytest.approx(5.57, abs=0.01) and spx.duration_s == 60
    gevs = random_level(MPE, "protoflight", "gevs", workmanship_floor=True)
    assert gevs.grms == pytest.approx(8.19, abs=0.005) and gevs.grms > spx.grms      # TL-02
    qual = random_level(MPE, "qualification", "spx-rpug", workmanship_floor=False)
    assert qual.duration_s == 120 and qual.grms == pytest.approx(5.57 * 2 ** 0.5, abs=0.02)


def test_lsp_rows():
    lsp = load_standard("lsp-317")
    assert lsp.model_rule("random", "protoflight").status == "V"          # unchanged row
    assert lsp.model_rule("random", "qualification").value == {"margin_db": 6.0, "duration_s": 180}
    assert lsp.model_rule("random", "acceptance").value == {"margin_db": 0.0, "duration_s": 60}
    assert lsp.model_rule("shock", "protoflight").value["margin_db"] == 3.0
    bake = lsp.rule("thermal", "bakeout")
    assert bake.value["temperature_c"] == 70.0 and bake.value["dwell_h"] == 3.0 and bake.status == "C"
    assert lsp.rule("thermal", "bakeout_fallback").value == {"temperature_c": 60.0, "dwell_h": 6.0}
    assert lsp.has("shock", "random_equivalent")
