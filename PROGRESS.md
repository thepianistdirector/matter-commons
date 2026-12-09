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

- **MC-01 delivered (PR #17, closes #3):** `specs/env-sensor-v1/spec.json` + `SPEC.md` (14 requirements: 13 measurable, 1 explicitly unresolved; 4 physical tests `not_run`), `matter-commons validate-spec` with structured diagnostics for missing checks, missing rationale, regulated-certification claims, unbacked physical-test results and malformed input.

- **Q1 quarter planned (2026-12-08):** 56 quests in six two-week waves (W1 11, W2 10, W3 8, W4 9, W5 10, W6 8). `MC-02`, `MC-07` and `MC-08` are published on Tanduna (plan `tpub_abdc78aed4fb786239ddfc0412035219`). The 53 new quests (`MC-03`..`MC-06`, `MC-09`, `MC-11`..`MC-58`) are published as one plan (`tpub_d73298f7206a1c3ef3a4ff6a0b193494`, proposal `prp_ddda24ed43c9934066cbb38f0845e7d9`), a correction of the frozen submission `tpub_bb8b8f…` with the MC-24 fix and the nine advisory fixes applied; its review PASSED. The four project images are on the Tanduna project page. The grouping is in `tanduna/quarter-plan.json`; the long-term roadmap is in `tanduna/roadmap.json`, and the project images are in `docs/assets/tanduna/`.

- **Q1 quarter re-planned (2026-12-09):** after a quality review, 53 small published quests (`MC-02`..`MC-07`, `MC-09`, `MC-11`..`MC-24`, `MC-26`..`MC-50`, `MC-52`..`MC-58`) are superseded on Tanduna and shown as moved to plan `tpub_2ef17c9339bbb19f82b305c2d580630b` (proposal `prp_fc4bff93ca2e2f3135a4ccadb7af4825`, review PASSED). It publishes 28 substantial quests, `MC-60`..`MC-87`: 27 merge the old quests with their acceptance criteria carried over, and `MC-75` (generated files checked by KiCad, OpenSCAD and FreeCAD in CI) is new. `MC-08`, `MC-25` (goal reworded) and `MC-51` stay published. The quarter now has 31 quests (W1 7, W2 4, W3 3, W4 5, W5 6, W6 6); a PR over its quest's size class adds a "Size justification" section.

## Next up (open quests for contributors)

- Wave 1, published on Tanduna and open now: **`MC-60`** units, tolerances, frames and design lineage; **`MC-61`** sourced parts and materials catalog with evidence labels; **`MC-62`** specification schema and open engineering decisions; **`MC-63`** contributor quickstart with lint in CI; **`MC-08`** (#10) DFM/DFA rule catalog; **`MC-25`** electronics record; **`MC-51`** reference sensor guide.
