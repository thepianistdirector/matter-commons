# Progress

Current status of **Matter Commons** (`main`).

## Current milestone: Launch Readiness & M1 (v0.1 Foundation)

- **Owner direction recorded (2026-12-08):**
  - 12-month north star: AI copilot to generate manufacturing-ready enclosures and PCBs in one click (`2026-12-08-matter-commons-matter-commons-north-star-347ae2`).
  - First users/contributors: Senior mechanical and electronics engineers in heavy or regulated industry (`2026-12-08-matter-commons-matter-commons-audience-13426e`).
  - v0.1 proof: Reference industrial environmental sensor end-to-end (`2026-12-08-matter-commons-matter-commons-first-release-584dbd`).
  - Scope boundary: Regulated certification excluded; Year-1 direct purchasing/manufacturing integration in scope with explicit human spend approval (`2026-12-08-matter-commons-matter-commons-out-of-scope-221f99`).
- **License verification:** `gh api repos/thepianistdirector/matter-commons/license --jq .license.spdx_id` confirmed `AGPL-3.0` on verbatim FSF `LICENSE` file.
- **Contributor readiness (T1):**
  - `README.md`, `ROADMAP.md`, `CONTRIBUTING.md`, `AGENTS.md`, `PROGRESS.md`, `BLOCKERS.md` updated to current direction.
  - `tanduna/quests.json` authored with 10 scoped quests (`MC-01` through `MC-10`, including 3 zero-prerequisite `good first issue` starter quests), with matching GitHub `quest` issues `#3`–`#12` published.
  - Legacy planning docs (`TASKS.md`, `project-plan.json`, `task-contracts.json`) marked as superseded by `tanduna/quests.json`.
  - Python 3.11+ `pyproject.toml`, readiness test suite (`tests/test_repo_readiness.py`), `.github/review-models.json`, and GitHub Actions CI (`.github/workflows/ci.yml`) added.

## Next up

- Build **T2 (`MC-01`, #3)**: Reference industrial environmental sensor spec & `matter-commons validate-spec` CLI.
- Build **T3 (`MC-02`)**: Units, tolerances, coordinate frames & cross-artifact design lineage engine.
- Build **T4 (`MC-03`)** & **T5 (`MC-04`)**: Parametric enclosure CAD adapter and KiCad board & BOM adapter.
- Build **T6 (`MC-05`)**: Automated board-to-case fit & clearance verifier.
