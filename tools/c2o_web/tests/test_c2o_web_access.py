"""Who may see what: identity modes, per-person workspaces, instructors, CSRF."""
import time

import pytest

from c2o_web.config import Config
from c2o_web_testlib import wait_run, who

A, B, PROF = "alice@c2o.live", "bob@c2o.live", "prof@c2o.live"
CASE = "schema: c2o.webfake.square/1\ntitle: alice's secret case\nx: 4\n"


async def test_health_and_index_without_identity_rules(cfg, make_client):
    c = await make_client(cfg)
    r = await c.get("/healthz")
    assert r.status == 200 and await r.text() == "ok"
    r = await c.get("/")                      # no IAP header in iap-header mode
    assert r.status == 401
    r = await c.get("/", headers=who(A))
    assert r.status == 200
    html = await r.text()
    assert 'href="/webfake"' in html and '<html lang="en">' in html


async def test_cases_are_private_to_their_owner(cfg, make_client):
    c = await make_client(cfg)
    r = await c.put("/api/tools/webfake/cases/secret.yaml", json={"yaml": CASE}, headers=who(A))
    assert r.status == 200, await r.text()
    assert [x["name"] for x in (await (await c.get("/api/tools/webfake/cases", headers=who(A))).json())["cases"]] == ["secret.yaml"]
    # Bob sees nothing and cannot read, run or download it by name
    assert (await (await c.get("/api/tools/webfake/cases", headers=who(B))).json())["cases"] == []
    assert (await c.get("/api/tools/webfake/cases/secret.yaml", headers=who(B))).status == 404
    assert (await c.get("/api/tools/webfake/cases/secret.yaml/download", headers=who(B))).status == 404
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "secret.yaml"}, headers=who(B))
    assert r.status == 404
    # Alice's run is invisible to Bob, even with its id
    r = await c.post("/api/tools/webfake/runs", json={"source": "case", "name": "secret.yaml"}, headers=who(A))
    run_id = (await r.json())["id"]
    await wait_run(c, A, "webfake", run_id)
    assert (await c.get(f"/api/tools/webfake/runs/{run_id}", headers=who(B))).status == 404
    assert (await c.get(f"/api/tools/webfake/runs/{run_id}/download", headers=who(B))).status == 404
    assert (await c.get(f"/api/tools/webfake/runs/{run_id}/files/square_result.md", headers=who(B))).status == 404
    assert (await (await c.get("/api/tools/webfake/runs", headers=who(B))).json())["runs"] == []


async def test_instructors_see_counts_never_text(cfg, make_client):
    c = await make_client(cfg)
    await c.put("/api/tools/webfake/cases/secret.yaml", json={"yaml": CASE}, headers=who(A))
    assert (await c.get("/admin", headers=who(A))).status == 403
    assert (await c.get("/api/admin/usage", headers=who(A))).status == 403
    r = await c.get("/admin", headers=who(PROF))
    assert r.status == 200
    page = await r.text()
    assert "secret" not in page and A not in page
    u = await (await c.get("/api/admin/usage", headers=who(PROF))).json()
    assert u["usage"]["workspaces"] == 1 and u["usage"]["cases"] == 1
    assert "secret" not in str(u) and A not in str(u)
    # an instructor cannot open a student's case either
    assert (await c.get("/api/tools/webfake/cases/secret.yaml", headers=who(PROF))).status == 404


async def test_csrf_header_and_origin(cfg, make_client):
    c = await make_client(cfg)
    h = {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{A}"}
    r = await c.put("/api/tools/webfake/cases/x.yaml", json={"yaml": CASE}, headers=h)   # no X-C2O-Tools
    assert r.status == 403
    r = await c.put("/api/tools/webfake/cases/x.yaml", json={"yaml": CASE},
                    headers={**who(A), "Origin": "https://evil.example"})
    assert r.status == 403
    r = await c.put("/api/tools/webfake/cases/x.yaml", json={"yaml": CASE},
                    headers={**who(A), "Origin": f"http://{c.server.host}:{c.server.port}"})
    assert r.status == 200


async def test_local_mode_uses_a_browser_cookie(tmp_path, make_client):
    c = await make_client(Config(data_dir=tmp_path / "d", auth="local"))
    r = await c.get("/api/me")
    assert r.status == 200 and (await r.json())["local"] is True
    assert "c2o_lb" in r.cookies and r.cookies["c2o_lb"].value.startswith("local:")


async def test_delete_my_workspace(cfg, make_client):
    c = await make_client(cfg)
    await c.put("/api/tools/webfake/cases/a.yaml", json={"yaml": CASE}, headers=who(A))
    assert (await c.delete("/api/me", headers=who(A))).status == 200
    assert (await (await c.get("/api/tools/webfake/cases", headers=who(A))).json())["cases"] == []


# ---------------------------------------------------------------- IAP signed header
jwt = pytest.importorskip("jwt")


def _keypair():
    from cryptography.hazmat.primitives.asymmetric import ec
    import json
    key = ec.generate_private_key(ec.SECP256R1())
    jwk = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(key.public_key()))
    jwk.update(kid="k1", alg="ES256")
    return key, {"keys": [jwk]}


def _token(key, aud, email=A, iss="https://cloud.google.com/iap", kid="k1"):
    now = int(time.time())
    return jwt.encode({"aud": aud, "iss": iss, "email": email, "iat": now, "exp": now + 600}, key,
                      algorithm="ES256", headers={"kid": kid})


async def test_iap_jwt_is_verified(tmp_path, make_client):
    key, jwks = _keypair()
    aud = "/projects/1/global/backendServices/2"
    c = await make_client(Config(data_dir=tmp_path / "d", auth="iap", iap_audiences=(aud,), iap_keys=jwks))
    ok = await c.get("/api/me", headers={"X-Goog-IAP-JWT-Assertion": _token(key, aud)})
    assert ok.status == 200 and (await ok.json())["who"] == A
    assert (await c.get("/api/me")).status == 401
    assert (await c.get("/api/me", headers={"X-Goog-IAP-JWT-Assertion": _token(key, "/other")})).status == 401
    assert (await c.get("/api/me", headers={"X-Goog-IAP-JWT-Assertion": _token(key, aud, iss="x")})).status == 401
    other, _ = _keypair()
    assert (await c.get("/api/me", headers={"X-Goog-IAP-JWT-Assertion": _token(other, aud)})).status == 401
    # the plain e-mail header is ignored in this mode
    assert (await c.get("/api/me", headers={"X-Goog-Authenticated-User-Email": "accounts.google.com:" + A})).status == 401


async def test_iap_without_audience_refuses(tmp_path, make_client):
    key, jwks = _keypair()
    c = await make_client(Config(data_dir=tmp_path / "d", auth="iap", iap_keys=jwks))
    r = await c.get("/api/me", headers={"X-Goog-IAP-JWT-Assertion": _token(key, "/a")})
    assert r.status == 401 and (await r.json())["error"] == "auth.audience_unset"
