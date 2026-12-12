import base64
import json
import re
from io import BytesIO
from zipfile import ZipFile

from matter_commons.cli import main
from matter_commons.packet import verify


def test_standalone_workbench_matches_export(tmp_path):
    html = tmp_path / "index.html"
    assert main(["workbench", str(html)]) == 0
    assert main(["workbench", str(html)]) == 1
    text = html.read_text()
    assert "<script src=" not in text and "fetch(" not in text
    data = json.loads(re.search(r'<script type="application/json" id="demo">(.*?)</script>', text)[1])
    assert [s["gap_mm"] for s in data["steps"]] == ["-0.2", "0.2", "-0.2", "0.7"]
    assert data["steps"][2]["kind"] == "synthetic"
    assert set(data["packets"]) == {"East", "South"}
    for name, views in data["packets"].items():
        assert set(views) == {"workshop", "run", "cost"}
        for key, payload in views.items():
            path = tmp_path / (name + key)
            path.mkdir()
            with ZipFile(BytesIO(base64.b64decode(payload))) as z:
                for item in z.namelist():
                    assert "/" not in item
                    (path / item).write_bytes(z.read(item))
            assert verify(path)["ok"]


def test_feedback_keeps_the_exact_reviewed_revision():
    from matter_commons.workbench import demo

    data = demo()
    reviewed = data["steps"][1]["revision"]
    assert reviewed == data["feedback"]["prediction"]["revision"]
    assert reviewed == data["feedback"]["observation"]["revision"]


def test_shop_evidence_matches_the_selected_workshop_zip():
    from matter_commons.workbench import demo

    data = demo()
    assert data["quote"]["selected"] is None
    for shop, views in data["packets"].items():
        decision = data["decisions"][shop]
        assert decision["ok"] and decision["selected"]["shop"] == shop
        with ZipFile(BytesIO(base64.b64decode(views["workshop"]))) as archive:
            assert json.loads(archive.read("fit.json")) == decision["selected"]["fit"]
            assert json.loads(archive.read("manifest.json"))["revision"] == decision["revision"]
            assert all((entry.external_attr >> 16) & 0o777 == 0o600 for entry in archive.infolist())
