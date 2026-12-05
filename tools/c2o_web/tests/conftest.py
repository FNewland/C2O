import sys
from pathlib import Path

import pytest
import pytest_asyncio
from aiohttp.test_utils import TestClient, TestServer

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
FAKE = HERE / "c2o_web_fake_tool"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(FAKE / "src"))
sys.path.insert(0, str(HERE))
CORE_SRC = HERE.parents[1] / "c2o_core" / "src"
if CORE_SRC.is_dir() and str(CORE_SRC) not in sys.path:
    sys.path.append(str(CORE_SRC))        # c2o_core.mission, when c2o_core is not installed

from c2o_web import registry  # noqa: E402
from c2o_web.config import Config  # noqa: E402
from c2o_web.server import make_app  # noqa: E402


def fake_tools():
    t = registry.make_tool("webfake", "c2o_webfake.cli", FAKE, summary="fake tool for tests", version="9.9.9")
    return {"webfake": t}


@pytest.fixture
def cfg(tmp_path):
    return Config(data_dir=tmp_path / "data", auth="iap-header", instructors=frozenset({"prof@c2o.live"}),
                  run_timeout_s=20, extra_sys_path=(str(FAKE / "src"),))


@pytest_asyncio.fixture
async def make_client():
    clients = []

    async def _make(cfg, tools=None):
        app = make_app(cfg, fake_tools() if tools is None else tools)
        c = TestClient(TestServer(app))
        await c.start_server()
        clients.append(c)
        return c
    yield _make
    for c in clients:
        await c.close()


