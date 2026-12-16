"""The two server images install the same GenCube commit (design/Dockerfile.web and tools/c2o_web/Dockerfile)."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
FILES = ("design/Dockerfile.web", "tools/c2o_web/Dockerfile")


def _arg(text: str, name: str) -> str:
    found = re.findall(rf"^ARG {name}=(\S+)$", text, flags=re.MULTILINE)
    assert len(found) == 1, (name, found)
    return found[0]


def test_both_images_pin_the_same_gencube_commit():
    texts = [(REPO / f).read_text(encoding="utf-8") for f in FILES]
    refs = {_arg(t, "GENCUBE_REF") for t in texts}
    urls = {_arg(t, "GENCUBE_URL") for t in texts}
    assert len(refs) == 1 and len(urls) == 1, (refs, urls)
    assert re.fullmatch(r"[0-9a-f]{40}", refs.pop()), "pin a full commit id, not a branch"


def test_the_install_step_cannot_stop_a_build_and_mounts_no_private_store():
    for f in FILES:
        text = (REPO / f).read_text(encoding="utf-8")
        assert 'echo "NOT INSTALLED: GenCube' in text, f
        assert "GENCUBE_PRIVATE" not in text, f
