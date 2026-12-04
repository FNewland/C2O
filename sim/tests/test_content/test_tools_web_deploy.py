"""The engineering tools' web front-end (tools/c2o_web) is wired into the GCP
deployment consistently: TOOLS table, firewall, health check, IAP audience,
compose service, image, env templates and the runbook (docs/plan_2026-12/TOOLS_WEB.md)."""
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

SIM = Path(__file__).resolve().parents[2]
ROOT = SIM.parent
GCP = ROOT / "deploy" / "gcp"
WEB = ROOT / "tools" / "c2o_web"

pytestmark = pytest.mark.skipif(not (GCP.exists() and WEB.exists()),
                                reason="deploy/gcp or tools/c2o_web not in this checkout")


def _tools_table():
    src = (GCP / "common.sh").read_text()
    body = re.search(r'TOOLS="\n(.*?)\n"', src, re.DOTALL).group(1)
    return [ln.split(None, 5) for ln in body.splitlines() if ln.strip()]


def test_tools_host_is_in_the_tools_table():
    rows = {r[0]: r for r in _tools_table()}
    assert rows["tools"][:5] == ["tools", "tools", "8100", "ground", "all"]
    ports = [r[2] for r in _tools_table()]
    assert len(ports) == len(set(ports)), "two tool pages on one port"


def test_setup_opens_the_port_and_checks_healthz():
    setup = (GCP / "setup.sh").read_text()
    fw = re.search(r'fw "\$FW_LB" (\S+) "\$TAG_GROUND"', setup).group(1)
    assert "tcp:8100" in fw.split(",")
    assert re.search(r'tool_hc\(\) \{[^}]*\[ "\$1" = tools \] && path=/healthz', setup)


def test_tools_audience_reaches_the_container():
    setup = (GCP / "setup.sh").read_text()
    boot = (GCP / "vm-bootstrap.sh").read_text()
    assert '"$PREFIX-be-tools"' in setup and "c2o-iap-audience-tools=" in setup
    assert "C2O_WEB_IAP_AUDIENCES=$(printf '%s' \"$(attr c2o-iap-audience-tools)\"" in boot
    env = (GCP / "env" / "ground.env.example").read_text()
    assert re.search(r"^C2O_WEB_AUTH=iap$", env, re.M)
    # the MCS audiences are not widened by the tools backend
    loop = re.search(r'for b in "\$BE_OPS" "\$BE_SIM" "\$BE_PLAN"; do', setup)
    assert loop


def test_compose_runs_c2o_web_in_its_own_container():
    d = yaml.safe_load((SIM / "docker" / "compose.yaml").read_text(encoding="utf-8"))
    svc = d["services"]["tools"]
    assert set(svc["profiles"]) == {"ground", "local-demo"}
    assert svc["build"] == {"context": "../..", "dockerfile": "tools/c2o_web/Dockerfile"}
    assert "network_mode" not in svc                     # cannot reach the MCS/GSG on loopback
    assert svc["ports"] == ["${SMO_PUBLISH_ADDR:-127.0.0.1}:8100:8100"]
    assert "tools-workspace:/data" in svc["volumes"] and "tools-workspace" in d["volumes"]
    assert svc["read_only"] is True and svc["cap_drop"] == ["ALL"]
    assert "no-new-privileges:true" in svc["security_opt"]
    assert "8100/healthz" in svc["healthcheck"]["test"][-1]
    published = [p for s in d["services"].values() for p in s.get("ports", [])]
    assert sum(p.endswith(":8100") for p in published) == 1


def test_image_installs_every_tool_and_no_sim_code():
    df = (WEB / "Dockerfile").read_text()
    assert "for d in tools/*/" in df and 'pip install -e "$d"' in df
    assert "pip install -e tools/c2o_core -e tools/c2o_web" in df
    assert 'CMD ["c2o-web", "--host", "0.0.0.0", "--port", "8100"]' in df
    assert "USER 10003" in df
    ign = [ln.strip() for ln in (WEB / "Dockerfile.dockerignore").read_text().splitlines()
           if ln.strip() and not ln.startswith("#")]
    assert ign[0] == "*"
    allowed = {ln for ln in ign if ln.startswith("!")}
    assert allowed == {"!tools/", "!sim/configs/eosat1/", "!books/O1-*/numbers.json", "!design/docs/assets/fonts/"}


def test_c2o_web_imports_nothing_from_sim():
    for p in (WEB / "src").rglob("*"):
        if p.suffix in (".py", ".js", ".css"):
            src = p.read_text(encoding="utf-8")
            assert not re.search(r"^\s*(from|import)\s+smo_", src, re.M), p
            assert "smo_common" not in src and "design-system.css" not in src, p


def test_runbook_documents_the_tools_host():
    readme = (GCP / "README.md").read_text()
    assert "https://tools.c2o.live" in readme and ":8100" in readme
    assert "tools-workspace" in readme
    assert "C2O_WEB_RETENTION_H" in readme
