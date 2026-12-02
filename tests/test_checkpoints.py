import json

import pymupdf
import pytest
from test_engine import sample

from truth_seeker.cli import main
from truth_seeker.model import ValidationError
from truth_seeker.render import check_saved_artifacts
from truth_seeker.render_run import render_run
from truth_seeker.store import atomic_json, commit_generation, create_run


def test_checkpoints_share_portraits_and_preserve_graph(tmp_path):
    run = create_run(tmp_path, "案内役の検証")
    generation = commit_generation(run, sample())
    path = run / "checkpoints.json"
    atomic_json(path, [
        {"node_id": "node_new", "text": "新しい段階だよ。", "portrait": "intro"},
        {"node_id": "node_old", "text": "前の段階だよ。", "portrait": "intro"},
    ])
    result = render_run(run, "distribution", "all")
    folder = run / "render"
    scene = json.loads((folder / "scene.json").read_text())
    assert scene["graph_generation"] == generation
    assert [card["node_id"] for card in scene["checkpoints"]] == ["node_old", "node_new"]
    assert len(scene["nodes"]) == 3 and len(scene["edges"]) == 1
    assert result["checkpoint_count"] == 2 and result["reused_portraits"] == 1
    assert result["image_inventory"]["raster_images_in_scene"] == 0
    assert check_saved_artifacts(scene, folder) == {"svg": 0, "html": 0, "pdf": 0}
    svg = (folder / "map.svg").read_text()
    assert svg.count('id="guide-portrait-intro"') == 1
    assert svg.count('href="#guide-portrait-intro"') == 2
    html = (folder / "map.html").read_text()
    assert 'data-checkpoint-target="node_old"' in html
    with pymupdf.open(folder / "map.pdf") as pdf:
        assert "前の段階だよ。" in pdf[0].get_text()
        assert len(pdf[0].get_image_info()) == 2
    atomic_json(path, [{"node_id": "node_old", "text": "説明の差し替え。", "portrait": "intro"}])
    with pytest.raises(ValidationError, match="dependencies changed"):
        render_run(run, "distribution", "html")


def test_guide_rejects_unadopted_node(tmp_path):
    run = create_run(tmp_path, "検証")
    commit_generation(run, sample())
    atomic_json(run / "checkpoints.json", [
        {"node_id": "node_pending", "text": "まだ候補。", "portrait": "intro"},
    ])
    with pytest.raises(ValidationError, match="adopted node"):
        render_run(run, "distribution", "all")


def test_status_brief_keeps_generation_and_counts(tmp_path, capsys):
    run = create_run(tmp_path, "状況")
    generation = commit_generation(run, sample())
    assert main(["status", str(run), "--brief"]) == 0
    status = json.loads(capsys.readouterr().out)
    assert status["active_generation"] == generation
    assert status["adopted_nodes"] == 3 and status["adopted_edges"] == 1
    assert "summary" not in status and "execution_history" not in status
