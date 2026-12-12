from __future__ import annotations

import json
import pathlib
import re

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_required_contributor_files_exist() -> None:
    required = [
        "README.md",
        "ROADMAP.md",
        "CONTRIBUTING.md",
        "AGENTS.md",
        "PROGRESS.md",
        "BLOCKERS.md",
        "LICENSE",
        "tanduna/quests.json",
        ".github/workflows/ci.yml",
        ".github/review-models.json",
    ]
    missing = [p for p in required if not (REPO_ROOT / p).is_file()]
    assert not missing, f"Missing required contributor-readiness files: {missing}"


def test_review_models_use_exact_ids_and_distinct_provider_families() -> None:
    path = REPO_ROOT / ".github/review-models.json"
    models = json.loads(path.read_text(encoding="utf-8"))
    assert models == {
        "claude-opus-5-5": "anthropic",
        "gpt-6.3-astra": "openai",
        "gemini-4-neon": "google",
        "gemini-4-neon-high": "google",
        "gemini-4-neon-medium": "google",
    }
    for alias in ("gpt-6.2-astra", "gpt", "gpt-6.3", "gpt-6.3-astra-low", "GPT-6.3-ASTRA"):
        assert alias not in models

    # Different effort labels must never imply independent providers.
    assert models["gemini-4-neon-high"] == models["gemini-4-neon-medium"]
    assert models["gpt-6.3-astra"] != models["claude-opus-5-5"]


def test_license_is_agpl_v3() -> None:
    text = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in text
    assert "Version 3, 19 November 2007" in text


def test_readme_has_pitch_run_and_contribution_paths() -> None:
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert "tanduna.com" in readme.lower()
    assert "agpl-3.0" in readme.lower()
    assert "how to run" in readme.lower()
    assert "how to contribute" in readme.lower()
    assert "pull request" in readme.lower() or "github pr" in readme.lower()


def test_roadmap_reflects_recorded_direction_and_milestones() -> None:
    roadmap = (REPO_ROOT / "ROADMAP.md").read_text(encoding="utf-8")
    lower = roadmap.lower()
    assert "one click" in lower or "one-click" in lower
    assert "senior" in lower and ("mechanical" in lower or "electronics" in lower)
    assert "environmental sensor" in lower
    assert "regulated certification" in lower
    assert "purchasing" in lower and "manufacturing" in lower

    quests_data = json.loads((REPO_ROOT / "tanduna/quests.json").read_text(encoding="utf-8"))
    defined_milestones = set(re.findall(r"^##\s+(M\d+)\b", roadmap, flags=re.MULTILINE))
    assert len(defined_milestones) >= 4, "ROADMAP.md must define milestones M1..Mn"
    defined_quarters = set(re.findall(r"^###?\s+(Q[1-4])\b", roadmap, flags=re.MULTILINE))
    assert defined_quarters == {"Q1", "Q2", "Q3", "Q4"}, (
        f"ROADMAP.md must define all four quarters Q1..Q4, found {sorted(defined_quarters)}"
    )
    for q in quests_data["quests"]:
        assert q["milestone"] in defined_milestones, (
            f"Quest {q['id']} references unknown milestone {q['milestone']}"
        )
        assert q.get("quarter") in defined_quarters, (
            f"Quest {q['id']} must map to a valid quarter Q1..Q4"
        )


def test_tanduna_quests_manifest_valid_and_pickable() -> None:
    manifest = json.loads((REPO_ROOT / "tanduna/quests.json").read_text(encoding="utf-8"))
    project = manifest["project"]
    assert project["slug"] == "matter-commons"
    assert project["license"] == "AGPL-3.0"
    assert project["repo"] == "https://github.com/thepianistdirector/matter-commons"

    quests = manifest["quests"]
    assert 6 <= len(quests) <= 12, f"Expected 6-12 quests, found {len(quests)}"

    ids = [q["id"] for q in quests]
    assert len(ids) == len(set(ids)), "Quest IDs must be unique"
    id_set = set(ids)
    valid_difficulties = {"easy", "medium", "hard"}

    required_fields = (
        "id",
        "title",
        "quarter",
        "milestone",
        "difficulty",
        "objective",
        "acceptance_criteria",
        "scope_paths",
        "test_command",
        "expected_deliverable",
        "depends_on",
        "good_first_issue",
    )
    for q in quests:
        for field in required_fields:
            assert field in q, f"Quest {q.get('id')} missing field {field}"
        assert q["difficulty"] in valid_difficulties
        assert isinstance(q["objective"], str) and q["objective"].strip()
        assert isinstance(q["acceptance_criteria"], list) and len(q["acceptance_criteria"]) >= 2
        assert isinstance(q["scope_paths"], list) and len(q["scope_paths"]) >= 1
        assert isinstance(q["test_command"], str) and q["test_command"].strip()
        assert isinstance(q["expected_deliverable"], str) and q["expected_deliverable"].strip()
        assert isinstance(q["depends_on"], list)
        for dep in q["depends_on"]:
            assert dep in id_set, f"Quest {q['id']} depends on unknown quest {dep}"
            assert dep != q["id"], f"Quest {q['id']} cannot depend on itself"

    # Acyclic dependency check
    visiting: set[str] = set()
    visited: set[str] = set()
    by_id = {q["id"]: q for q in quests}

    def dfs(qid: str) -> None:
        if qid in visited:
            return
        assert qid not in visiting, f"Cycle detected involving quest {qid}"
        visiting.add(qid)
        for dep in by_id[qid]["depends_on"]:
            dfs(dep)
        visiting.remove(qid)
        visited.add(qid)

    for qid in ids:
        dfs(qid)

    starter_quests = [q for q in quests if q["good_first_issue"] and not q["depends_on"]]
    assert len(starter_quests) >= 2, "At least 2 good_first_issue quests must have no prerequisites"


def test_cli_quests_declare_cli_and_entrypoint_scope() -> None:
    manifest = json.loads((REPO_ROOT / "tanduna/quests.json").read_text(encoding="utf-8"))
    by_id = {q["id"]: q for q in manifest["quests"]}
    assert "pyproject.toml" in by_id["MC-01"]["scope_paths"], (
        "MC-01 must include pyproject.toml so it can register the matter-commons console script"
    )
    for q in manifest["quests"]:
        mentions_cli = "matter-commons " in q["objective"] or "matter-commons " in q["expected_deliverable"]
        if mentions_cli:
            scopes = set(q["scope_paths"])
            assert "src/matter_commons/cli.py" in scopes or "src/matter_commons/**" in scopes, (
                f"Quest {q['id']} promises a CLI command but excludes src/matter_commons/cli.py from scope_paths"
            )


def test_legacy_tasks_doc_marked_superseded() -> None:
    tasks_md = (REPO_ROOT / "TASKS.md").read_text(encoding="utf-8").lower()
    assert "superseded" in tasks_md and "tanduna/quests.json" in tasks_md
    plan = json.loads((REPO_ROOT / "project-plan.json").read_text(encoding="utf-8"))
    contracts = json.loads((REPO_ROOT / "task-contracts.json").read_text(encoding="utf-8"))
    assert plan.get("supersededBy") == "tanduna/quests.json"
    assert contracts.get("supersededBy") == "tanduna/quests.json"
