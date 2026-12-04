"""Helpers shared by the c2o_web tests (unique module name across tools/)."""


def who(email):
    """Headers of an IAP request in iap-header mode, plus the CSRF header the pages send."""
    return {"X-Goog-Authenticated-User-Email": f"accounts.google.com:{email}", "X-C2O-Tools": "1"}


async def wait_run(client, email, tool, run_id, timeout=60):
    import asyncio
    for _ in range(int(timeout * 10)):
        r = await client.get(f"/api/tools/{tool}/runs/{run_id}", headers=who(email))
        j = await r.json()
        if j["status"]["state"] not in ("queued", "running"):
            return j
        await asyncio.sleep(0.1)
    raise AssertionError("run did not finish")
