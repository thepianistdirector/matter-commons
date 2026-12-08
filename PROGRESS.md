# Progress

Current status of **Matter Commons** (`main`).

## Current milestone: Launch Readiness & M1 (v0.1 Foundation)

- **Owner direction recorded (2026-12-08):**
  - 12-month north star: AI copilot to generate manufacturing-ready enclosures and PCBs in one click (`2026-12-08-matter-commons-matter-commons-north-star-347ae2`).
  - First users/contributors: Senior mechanical and electronics engineers in heavy or regulated industry (`2026-12-08-matter-commons-matter-commons-audience-13426e`).
  - v0.1 proof: Reference industrial environmental sensor end-to-end (`2026-12-08-matter-commons-matter-commons-first-release-584dbd`).
  - Scope boundary: Regulated certification excluded; Year-1 direct purchasing/manufacturing integration in scope with explicit human spend approval (`2026-12-08-matter-commons-matter-commons-out-of-scope-221f99`).
- **License verification:** `gh api repos/thepianistdirector/matter-commons/license --jq .license.spdx_id` confirmed `AGPL-3.0` on verbatim FSF `LICENSE` file.
- **Contributor readiness & ambitious 12-month roadmap (PR #2 merged + T1b):**
  - `README.md`, `ROADMAP.md`, `CONTRIBUTING.md`, `AGENTS.md`, `PROGRESS.md`, `BLOCKERS.md` aligned with the ambitious 12-month Q1–Q4 vision (compress 8 weeks of industrial hardware engineering into 10 minutes with one-click editable enclosures, PCBs, automated gates, and human-gated sourcing/manufacturing).
  - `tanduna/quests.json` expanded to 12 scoped quests (`MC-01`..`MC-12`) mapped across Q1–Q4 (3 zero-prerequisite `good first issue` starter quests), with matching GitHub `quest` issues.
  - Legacy planning docs (`TASKS.md`, `project-plan.json`, `task-contracts.json`) marked as superseded by `tanduna/quests.json`.
  - Python 3.11+ `pyproject.toml`, readiness test suite (`tests/test_repo_readiness.py`), `.github/review-models.json`, and GitHub Actions CI (`.github/workflows/ci.yml` on `ubuntu-latest`, per `2026-12-08-global-oss-public-repos-github-free-r-d5c787`) active and green.

## Next up

- Build **T2 (`MC-01`, #3)**: Reference industrial environmental sensor spec & `matter-commons validate-spec` CLI.
- Build **T3 (`MC-02`)**: Units, tolerances, coordinate frames & cross-artifact design lineage engine.
- Build **T4 (`MC-03`)** & **T5 (`MC-04`)**: Parametric enclosure CAD adapter and KiCad board & BOM adapter.
- Build **T6 (`MC-05`)**: Automated board-to-case fit & clearance verifier.
