"""Shape checks for the Tanduna roadmap, quarter plan and project images."""

from __future__ import annotations

import json
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ROADMAP = REPO_ROOT / "tanduna" / "roadmap.json"
QUARTER_PLAN = REPO_ROOT / "tanduna" / "quarter-plan.json"
IMAGES_DIR = REPO_ROOT / "docs" / "assets" / "tanduna"
MAX_IMAGE_BYTES = 3 * 1024 * 1024


def _load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _check_text(value, limit: int, where: str) -> None:
    assert isinstance(value, str), f"{where}: must be a string"
    assert 0 < len(value.strip()) and len(value) <= limit, f"{where}: 1-{limit} chars"


def _check_goals(goals: list[str], where: str) -> None:
    assert isinstance(goals, list) and 1 <= len(goals) <= 8, f"{where}: 1-8 goals"
    for goal in goals:
        assert isinstance(goal, str) and goal.strip(), f"{where}: empty goal"
        assert len(goal) <= 240, f"{where}: goal over 240 chars: {goal[:40]}..."


def test_roadmap_json_has_exact_shape_and_limits() -> None:
    roadmap = _load(ROADMAP)
    assert set(roadmap) == {"vision", "horizons", "quarters"}
    _check_text(roadmap["vision"], 1200, "vision")

    horizons = roadmap["horizons"]
    assert [h["label"] for h in horizons] == ["5 years", "3 years", "12 months"]
    for horizon in horizons:
        assert set(horizon) == {"label", "summary", "goals"}
        _check_text(horizon["summary"], 800, horizon["label"])
        _check_goals(horizon["goals"], horizon["label"])

    quarters = roadmap["quarters"]
    assert [(q["label"], q["status"]) for q in quarters] == [
        ("Q1 · Dec 2026–Feb 2027", "now"),
        ("Q2 · Mar–May 2027", "next"),
        ("Q3 · Jun–Aug 2027", "later"),
        ("Q4 · Sep–Nov 2027", "later"),
    ]
    for quarter in quarters:
        assert set(quarter) == {"label", "status", "theme", "summary", "goals"}
        _check_text(quarter["theme"], 120, quarter["label"])
        _check_text(quarter["summary"], 800, quarter["label"])
        _check_goals(quarter["goals"], quarter["label"])


def test_quarter_plan_has_six_waves_with_unique_quests() -> None:
    plan = _load(QUARTER_PLAN)
    waves = plan["waves"]
    assert [w["wave"] for w in waves] == [1, 2, 3, 4, 5, 6]
    for wave in waves:
        assert wave["name"].startswith(f"Wave {wave['wave']} · ")
        assert 3 <= len(wave["quests"]) <= 12, f"wave {wave['wave']} has {len(wave['quests'])}"

    quests = [q for w in waves for q in w["quests"]]
    # Fewer, substantial quests after the 2026-12-09 quality review; never padding.
    assert 25 <= len(quests) <= 70
    ids = [q["id"] for q in quests]
    task_ids = [q["taskId"] for q in quests]
    assert len(ids) == len(set(ids)), "a quest appears in two waves"
    assert len(task_ids) == len(set(task_ids)), "a Tanduna task appears twice"
    replaced = [old for q in quests for old in q.get("replaces", [])]
    assert len(replaced) == len(set(replaced)), "an old quest is replaced twice"
    assert not set(replaced) & set(ids), "a replaced quest is still listed"

    wave_of = {q["id"]: w["wave"] for w in waves for q in w["quests"]}
    for wave in waves:
        for quest in wave["quests"]:
            for dep in quest.get("dependsOn", []):
                assert dep in wave_of, f"{quest['id']} depends on unknown {dep}"
                assert wave_of[dep] <= wave["wave"], f"{quest['id']} depends on later {dep}"


def test_images_manifest_lists_committed_images_with_one_cover_first() -> None:
    images = _load(IMAGES_DIR / "images.json")
    assert 2 <= len(images) <= 6
    assert images[0].get("cover") is True
    assert sum(1 for img in images if img.get("cover")) == 1
    total = 0
    for img in images:
        path = IMAGES_DIR / img["file"]
        assert path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
        assert path.is_file(), f"missing image {img['file']}"
        size = path.stat().st_size
        assert size <= MAX_IMAGE_BYTES, f"{img['file']} is over 3 MiB"
        total += size
        assert len(img["altText"].strip()) >= 20, f"{img['file']} needs real alt text"
    assert total <= 8 * 1024 * 1024


def test_delivery_graph_and_review_cards():
    from graphlib import TopologicalSorter

    waves = _load(QUARTER_PLAN)["waves"]
    cards = (REPO_ROOT / "docs/quests.md").read_text()
    graph = {}
    retired = set()
    for wave in waves:
        assert wave["demo"] in cards
        for quest in wave["quests"]:
            key = quest["id"]
            assert cards.count(f"/quests/{quest['taskId']})") == 1
            assert f"### {key} " in cards
            assert quest["revision"] >= 1
            retired.update(quest.get("replaces", []))
            deps = quest["dependsOn"] + quest.get("briefPrerequisites", [])
            assert len(set(deps)) == len(deps)
            assert all(dep in graph for dep in deps), f"Check order for {key}"
            graph[key] = deps
    assert len(graph) == 31 and len(retired) == 53
    assert set(TopologicalSorter(graph).static_order()) == graph.keys()
    for key in ("MC-64", "MC-67", "MC-70", "MC-79"):
        assert "MC-25" in graph[key]
    for key in ("MC-70", "MC-76"):
        assert "MC-08" in graph[key]


def test_public_targets_match_the_roadmap():
    roadmap = (REPO_ROOT / "ROADMAP.md").read_text()
    for quarter in _load(ROADMAP)["quarters"]:
        assert quarter["theme"] in roadmap
        for goal in quarter["goals"]:
            assert goal in roadmap


def test_studio_pilot_preserves_the_sensor_and_portable_source():
    roadmap = (REPO_ROOT / "ROADMAP.md").read_text()
    guide = (REPO_ROOT / "docs/studio.md").read_text()
    for target in ("2029", "2031", "2036", "MC-ENV-01", "30 November 2027", "two independent"):
        assert target in roadmap
    for i in range(1, 7):
        assert guide.count(f"## Wave {i} ") == 1
    for item in ("OpenSCAD", "STEP", "3MF", "CSV", "MC-74", "stale", "MCP"):
        assert item in guide


def test_review_checkout_points_to_the_complete_example():
    readme = (REPO_ROOT / "README.md").read_text()
    assert "matter-commons workbench review.html" in readme
    assert "synthetic" in readme.lower()
    assert "docs/feedback.md" in readme


def test_checkout_and_demo_links_use_the_same_immutable_revision():
    import re

    readme = (REPO_ROOT / "README.md").read_text()
    guide = (REPO_ROOT / "docs/studio.md").read_text()
    pins = re.findall(r"^git checkout --detach ([a-f0-9]{40})$", readme, re.MULTILINE)
    assert len(pins) == 1 and "git clone --branch" not in readme
    for text in (readme, guide):
        links = re.findall(r"/blob/([^/]+)/docs/(?:agent|feedback|organizer)\.md", text)
        assert len(links) >= 2 and set(links) == set(pins)
    assert (REPO_ROOT / "docs/assets/organizer-review.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_historical_target_is_distinct_from_the_offline_pilot():
    instructions = (REPO_ROOT / "AGENTS.md").read_text()
    roadmap = (REPO_ROOT / "ROADMAP.md").read_text()
    assert "Compress 8 weeks" in instructions and "into 10 minutes" in instructions
    assert "Historical target" in roadmap and "offline pilot" in roadmap
    project = _load(REPO_ROOT / "tanduna/quests.json")["project"]
    assert project["status"].startswith("Historical milestone map")
    assert project["north_star"].startswith("Compress 8 weeks of industrial hardware engineering into 10 minutes")


def test_review_guides_preserve_author_relative_independence():
    for name in ("CONTRIBUTING.md", "BLOCKERS.md"):
        guide = (REPO_ROOT / name).read_text()
        assert "For OpenAI-authored work" in guide
        assert "Opus 5.5" in guide and "Gemini 4 Neon" in guide
        assert "author’s own family" in guide


def test_studio_installs_dev_dependencies_before_first_test():
    guide = (REPO_ROOT / "docs/studio.md").read_text()
    install = "python -m pip install -e '.[dev]'"
    assert install in guide and guide.index(install) < guide.index("pytest")


def test_unknown_authorship_cannot_bypass_independent_review():
    for name in ("CONTRIBUTING.md", "BLOCKERS.md"):
        guide = (REPO_ROOT / name).read_text()
        assert "If authorship is unknown or unverified" in guide
        assert "require both approvals and block integration" in guide
