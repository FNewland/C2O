"""Worked example v3: step notes and approval actions shown, each tool once on /missions, check details as words."""
from dataclasses import replace

import yaml

from c2o_core import mission
from c2o_web.adapters._generic import detail_text
from c2o_web_mission_fixture import make_package
from c2o_web_testlib import who

A = "alice@c2o.live"


def _with_notes_and_actions(root):
    doc = yaml.safe_load((root / "mission.yaml").read_text(encoding="utf-8"))
    sq = doc["thread"][1]
    sq["notes"] = {"en": "Platform notes: [P-01] the host runs the structure check only.",
                   "fr": "Notes de plateforme : [P-01] le serveur n'exécute que la vérification de structure."}
    sq["approval"]["actions"] = [{"id": "A-07", "owner": "Systems engineer", "due": "AR", "merges": ["A-39"],
                                  "text": {"en": "Obtain the mass allocation.", "fr": "Obtenir l'allocation de masse."}},
                                 {"id": "A-10", "owner": "Thermal seat", "due": "CDR", "assigned": True,
                                  "text": {"en": "Choose a thicker layer.", "fr": "Choisir une couche plus épaisse."}}]
    doc["thread"].append(dict(doc["thread"][0], id="up-again"))          # a tool twice in the thread
    doc["thread"][-1]["approval"] = dict(doc["thread"][0]["approval"], id="APR-0009")
    (root / "mission.yaml").write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
    mission.write_manifest(root)
    mission.load(root)


async def test_notes_and_actions_on_the_pages(cfg, make_client, tmp_path):
    root = make_package(tmp_path / "missions")
    _with_notes_and_actions(root)
    c = await make_client(replace(cfg, missions_dir=tmp_path / "missions"))
    html = await (await c.get("/missions/demo", headers=who(A))).text()
    assert "[P-01] the host runs the structure check only." in html
    assert "A-07" in html and "due AR" in html and "A-10" in html
    ex = await (await c.get("/webfake/example", headers=who(A))).text()
    assert "Obtain the mass allocation." in ex and "owner Systems engineer, due at AR" in ex
    assert "merges A-39" in ex and "assigned by the deciding seats" in ex
    assert "[P-01]" in ex
    fr = await (await c.get("/webfake/example?lang=fr", headers=who(A))).text()
    assert "allocation de masse." in fr and "échéance AR" in fr and "Notes de plateforme" in fr


async def test_missions_list_names_each_tool_once(cfg, make_client, tmp_path):
    root = make_package(tmp_path / "missions")
    _with_notes_and_actions(root)
    c = await make_client(replace(cfg, missions_dir=tmp_path / "missions"))
    html = await (await c.get("/missions", headers=who(A))).text()
    line = html[html.index("Tools in its thread:"):]
    line = line[:line.index("</p>")]
    assert line.count(">elsewhere<") == 1          # one link, not two
    assert line.count('href="/webfake/example') == 1


def test_check_details_printed_as_mappings_read_as_words():
    assert detail_text("{'apid': 1, 'crc_ok': True, 'pus_version': 'PUS_C'}") == "apid 1, crc_ok yes, pus_version PUS_C"
    assert detail_text("[1, False]") == "1, no"
    assert detail_text("12.4 kg vs 12.0 kg") == "12.4 kg vs 12.0 kg"
    assert detail_text("{not python}") == "{not python}"
