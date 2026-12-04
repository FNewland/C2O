"""ReqIF 1.2, StrictDoc and CSV exchange (D2 Appendix B case B-8; TOOL_MAP T1 validation).

Independent routes: the OMG ReqIF 1.2 schema (validated with lxml when a copy of reqif.xsd is
installed, for example by the Apache-2.0 ``reqif`` package), the ``reqif`` parser, and StrictDoc's
own SDoc reader. Those parsers are optional: set ``C2O_STRICTDOC_PYTHON`` to an interpreter that
has ``strictdoc`` and ``reqif`` installed (``pip install c2o-se-trace[strictdoc]``) to run them as
separate programs; the tests are skipped otherwise.
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from se_trace_testutil import EXAMPLES
from c2o_se_trace import exchange, model

STRICTDOC_PY = os.environ.get("C2O_STRICTDOC_PYTHON")


def _schema_dir() -> Path | None:
    env = os.environ.get("C2O_REQIF_XSD_DIR")
    if env:
        return Path(env)
    spec = importlib.util.find_spec("reqif")
    if spec and spec.origin:
        d = Path(spec.origin).parent / "reqif_schema"
        return d if (d / "reqif.xsd").is_file() else None
    if STRICTDOC_PY:
        out = subprocess.run([STRICTDOC_PY, "-I", "-c", "import reqif, os; print(os.path.dirname(reqif.__file__))"],
                             capture_output=True, text=True)
        d = Path(out.stdout.strip()) / "reqif_schema"
        return d if (d / "reqif.xsd").is_file() else None
    return None


def test_reqif_round_trip_is_lossless(seed):
    text = exchange.to_reqif(seed, "EOSAT-1 seed set", when="2026-12-04T00:00:00Z")
    back = exchange.from_reqif(text)
    assert [r.as_record() for r in back] == [r.as_record() for r in seed]


def test_reqif_uses_spacecdf_attribute_layout(seed, repo):
    """Attribute identifiers, object type and relation type as in SpaceCDF's exporter (read as text)."""
    src = (repo / "design/packages/spacecdf-agents/src/spacecdf_agents/exporters/reqif/adapter.py").read_text(encoding="utf-8")
    block = re.search(r"^ATTRIBUTES = \((.*?)^\S", src, re.S | re.M).group(1)
    scdf = re.findall(r'"([a-z_]+)"', block)
    ours = [a for a in exchange.ATTRIBUTES if a != "se_trace_record"]
    assert set(ours) <= set(scdf)
    for const in ("SPEC_OBJECT_TYPE_ID", "SPECIFICATION_TYPE_ID", "DATATYPE_STRING_ID"):
        assert f'{const} = "{getattr(exchange, const)}"' in src
    assert 'f"SCDF-ATTR-{name.upper()}"' in src
    text = exchange.to_reqif(seed)
    assert 'IDENTIFIER="SCDF-ATTR-THRESHOLD_PARAM_PATH"' in text and "SCDF-REL-DERIVES" in text


def test_reqif_without_the_record_falls_back_to_spacecdf_fields(seed):
    text = exchange.to_reqif(seed)
    text = re.sub(r'<ATTRIBUTE-VALUE-STRING THE-VALUE="\{[^"]*"\s*>\s*<DEFINITION>\s*'
                  r'<ATTRIBUTE-DEFINITION-STRING-REF>SCDF-ATTR-SE_TRACE_RECORD</ATTRIBUTE-DEFINITION-STRING-REF>\s*'
                  r'</DEFINITION>\s*</ATTRIBUTE-VALUE-STRING>', "", text)
    assert "SCDF-ATTR-SE_TRACE_RECORD</ATTRIBUTE-DEFINITION-STRING-REF>\n          </DEFINITION>" not in text
    back = {r.id: r for r in exchange.from_reqif(text)}
    dv = back["SR-DV-001"]
    assert dv.text.startswith("The propulsion system shall") and dv.level == "system"
    assert dv.method == ["A"] and sorted(dv.parent) == ["MR-002", "MR-004"]


def _xsd_validate(schema_dir: Path, doc: Path) -> list[str]:
    from lxml import etree
    xml_xsd = ('<?xml version="1.0"?><xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema" '
               'targetNamespace="http://www.w3.org/XML/1998/namespace">'
               '<xs:attribute name="lang" type="xs:language"/><xs:attribute name="space" type="xs:NCName"/>'
               '<xs:attribute name="base" type="xs:anyURI"/><xs:attribute name="id" type="xs:ID"/>'
               '<xs:attributeGroup name="specialAttrs"><xs:attribute ref="xml:base"/><xs:attribute ref="xml:lang"/>'
               '<xs:attribute ref="xml:space"/><xs:attribute ref="xml:id"/></xs:attributeGroup></xs:schema>')
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "schema"
        shutil.copytree(schema_dir, dst)
        x = Path(td) / "xml.xsd"
        x.write_text(xml_xsd, encoding="utf-8")
        for f in dst.rglob("*.xsd"):       # the OMG copy imports the XML namespace with an empty location
            s = f.read_text(encoding="utf-8")
            s2 = re.sub(r'(namespace="http://www.w3.org/XML/1998/namespace"\s+schemaLocation=)""', r'\1"' + x.as_uri() + '"', s)
            if s2 != s:
                f.write_text(s2, encoding="utf-8")
        schema = etree.XMLSchema(etree.parse(str(dst / "reqif.xsd")))
        ok = schema.validate(etree.parse(str(doc)))
        return [] if ok else [f"{e.line}: {e.message}" for e in schema.error_log]


def test_reqif_validates_against_the_omg_schema(seed, tmp_path):
    pytest.importorskip("lxml")
    d = _schema_dir()
    if d is None:
        pytest.skip("no OMG reqif.xsd installed (pip install reqif, or set C2O_REQIF_XSD_DIR)")
    good = tmp_path / "seed.reqif"
    good.write_text(exchange.to_reqif(seed), encoding="utf-8")
    assert _xsd_validate(d, good) == []
    bad = tmp_path / "bad.reqif"
    bad.write_text(good.read_text(encoding="utf-8").replace('IDENTIFIER="SR-DV-001" LAST-CHANGE', 'IDENTIFIER="SR-DV-001" X-LAST', 1),
                   encoding="utf-8")
    assert _xsd_validate(d, bad)          # the check can fail


_SD_SCRIPT = r"""
import json, sys
from strictdoc.formats.sdoc.reader import SDReader
from reqif.parser import ReqIFParser
doc = SDReader().read(open(sys.argv[1], encoding="utf-8").read(), file_path=sys.argv[1])
nodes = [{"uid": n.reserved_uid, "parents": [r.ref_uid for r in n.relations]} for n in doc.section_contents]
b = ReqIFParser.parse(sys.argv[2])
c = b.core_content.req_if_content
print(json.dumps({"sdoc": nodes, "reqif_objects": [o.identifier for o in c.spec_objects],
                  "reqif_relations": len(c.spec_relations)}))
"""


def test_strictdoc_and_reqif_parsers_read_the_exports(seed, tmp_path):
    if not STRICTDOC_PY:
        pytest.skip("set C2O_STRICTDOC_PYTHON to a Python with strictdoc and reqif to run this cross-check")
    sd = tmp_path / "seed.sdoc"
    sd.write_text(exchange.to_sdoc(seed, "EOSAT-1 seed set"), encoding="utf-8")
    rq = tmp_path / "seed.reqif"
    rq.write_text(exchange.to_reqif(seed), encoding="utf-8")
    script = tmp_path / "parse.py"
    script.write_text(_SD_SCRIPT, encoding="utf-8")
    p = subprocess.run([STRICTDOC_PY, "-I", str(script), str(sd), str(rq)], capture_output=True, text=True,
                       cwd=str(tmp_path), timeout=300)
    assert p.returncode == 0, p.stderr[-2000:]
    out = json.loads(p.stdout)
    assert [n["uid"] for n in out["sdoc"]] == [r.id for r in seed]
    assert {n["uid"]: n["parents"] for n in out["sdoc"]} == {r.id: r.parent for r in seed}
    assert out["reqif_objects"] == [r.id for r in seed]
    assert out["reqif_relations"] == sum(max(0, len(r.parent) - 1) for r in seed)


def test_sdoc_round_trip(seed):
    text = exchange.to_sdoc(seed, "EOSAT-1 seed set")
    assert text.startswith("[DOCUMENT]\nTITLE: EOSAT-1 seed set\n\n[GRAMMAR]")
    assert [r.as_record() for r in exchange.from_sdoc(text)] == [r.as_record() for r in seed]


def test_rtm_csv_and_yaml_export(seed, tmp_path):
    from c2o_se_trace import cases
    rows = cases.run_rtm(EXAMPLES / "requirements").data["rows"]
    csv_text = exchange.rtm_csv(rows)
    assert csv_text.splitlines()[0] == ",".join(exchange.RTM_CSV_COLUMNS)
    assert len(csv_text.splitlines()) == 48
    p = tmp_path / "again.yaml"
    p.write_text(exchange.requirements_yaml(seed, "AGAIN"), encoding="utf-8")
    assert [r.as_record() for r in model.load_requirements(p)] == [r.as_record() for r in seed]
