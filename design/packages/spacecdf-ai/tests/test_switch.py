"""The deployment's AI switch (`c2o ai on|off` writes SPACECDF_AI) wins over configs/genai.yaml."""
from __future__ import annotations

import pytest

from spacecdf_ai import config as genai_config


@pytest.fixture(autouse=True)
def _fresh(monkeypatch):
    monkeypatch.delenv("SPACECDF_AI", raising=False)
    genai_config.reset_config()
    yield
    genai_config.reset_config()


def _file(tmp_path, enabled: bool):
    p = tmp_path / "genai.yaml"
    p.write_text("genai:\n  enabled: %s\n  capabilities:\n    design_advisor: true\n" % ("true" if enabled else "false"))
    return p


def test_without_the_switch_the_file_decides(tmp_path):
    assert genai_config.load_genai_config(_file(tmp_path, False)).enabled is False
    genai_config.reset_config()
    assert genai_config.load_genai_config(_file(tmp_path, True)).enabled is True


@pytest.mark.parametrize("value,file_says,expected", [
    ("on", False, True), ("ON", False, True), ("off", True, False), (" off ", True, False),
    ("", True, True), ("maybe", False, False), ("1", False, False),
])
def test_the_switch_overrides_the_file_only_when_it_says_on_or_off(tmp_path, monkeypatch, value, file_says, expected):
    monkeypatch.setenv("SPACECDF_AI", value)
    cfg = genai_config.load_genai_config(_file(tmp_path, file_says))
    assert cfg.enabled is expected
    assert cfg.is_capable("design_advisor") is expected


def test_the_repository_ships_with_the_advisor_off():
    assert genai_config.load_genai_config().enabled is False
