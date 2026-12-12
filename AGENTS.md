# AGENTS.md — Matter Commons

Instructions for coding agents and human contributors working in `matter-commons`.

## Direction (recorded owner decisions)

All strategic decisions below are recorded by Lucas (owner) on 2026-12-08:

- **12-month north star:** Compress 8 weeks of cross-discipline industrial hardware engineering into 10 minutes via an open-source AI copilot that generates manufacturing-ready, editable enclosures and PCBs in one click (`owner: 2026-12-08-matter-commons-matter-commons-north-star-347ae2`, `2026-12-08-matter-commons-matter-commons-ambition-direct-e5c671`).
- **First users and contributors:** Senior mechanical and electronics engineers in heavy or regulated industry (`owner: 2026-12-08-matter-commons-matter-commons-audience-13426e`).
- **First release (v0.1, Q1) proof:** The reference industrial environmental sensor (`MC-ENV-01`) end-to-end — formal specification, typed units/tolerances/design-lineage engine, parametric CAD and KiCad/BOM adapters, and automated board-to-case fit verification (`owner: 2026-12-08-matter-commons-matter-commons-first-release-584dbd`).
- **Scope boundary:** Regulated certification (UL, CE, FDA, ATEX, IEC 61508 compliance signoff) is out of scope. Direct purchasing and manufacturing integration (BOM sourcing, multi-fab quote packs, order-package handoff) IS in scope for Year 1 (Q3), always gated by explicit human approval before any spend (`owner: 2026-12-08-matter-commons-matter-commons-out-of-scope-221f99`).
- **CI runner:** This is a public OSS repository; GitHub Actions runs on GitHub's free hosted `ubuntu-latest` runners (`owner: 2026-12-08-global-oss-public-repos-github-free-r-d5c787`).

## Architecture and stack

- **Language & packaging:** Python 3.11+ (`pyproject.toml`), `pytest` for verification, `matter-commons` CLI (`src/matter_commons/cli.py`, planned in `MC-01`).
- **Core engine (`src/matter_commons/`, planned across M1–M6):** Pure-Python, deterministic modules for specifications, typed units/tolerances, coordinate frames, unified MCAD/ECAD/BOM constraint lineage, CAD & KiCad/BOM adapters, 3D fit/stackup verification, DFM/DFA & electrical/thermal gates, closed-loop copilot synthesis (`copilot/`), human-gated sourcing (`sourcing/`), and `.mcpack` portable archives.
- **Native tool interoperability:** Compile to and parse real editable engineering formats (OpenSCAD `.scad`, FreeCAD-Python `.py`, KiCad `.kicad_pcb` S-expressions, structured CSV/JSON BOMs). Never substitute opaque meshes or uneditable renders.

## Engineering invariants

1. **Traceable parameters:** Every critical dimension links to a requirement ID or explicit assumption, with explicit units, coordinate frames, and tolerances.
2. **Closed-loop verification, never silent fallback:** Unit mismatches, oversized boards, displaced mounting holes, DFM/electrical violations, missing components, and unsupported geometry operations must return structured, requirement-linked diagnostics.
3. **Separate evidence classes:** Strictly distinguish analytical/simulated estimates, manufacturer datasheet claims, and measured physical prototype data.
4. **No autonomous spend:** Purchasing and manufacturing integrations prepare auditable quote/order payloads and enforce a hard human-approval gate before any spend or external submission.
5. **License:** GNU AGPL-3.0 (`LICENSE`). Preserve attribution and reject incompatible third-party licenses.

## Workflow and verification

- Work one vertical task per branch and PR, test-first (failing test before implementation).
- Run `pytest` on GitHub Actions CI (`ubuntu-latest`) or remote Linux runners—never heavy test suites on a local laptop.
- Keep `ROADMAP.md`, `PROGRESS.md`, `BLOCKERS.md`, and `tanduna/quests.json` (plus matching GitHub `quest` issues) synchronized as milestones land.
- Cross-family PR review allowlist lives in `.github/review-models.json`.
- For current OpenAI work, use exactly `gpt-6.3-astra` at high effort or higher. The allowlist records providers only. Verify effort, authorship and independent cross-family review against the current head SHA separately. Preserve historical attribution as recorded.

### Review preflight

Before starting an audit, follow [the receipt procedure](docs/review-bound.md) on the trusted default branch. Run `python3 -I scripts/review_bound.py --preflight PR AUTHOR REVIEWER1 REVIEWER2` with exact identities and effort. Require a verified owner comment path and a current consumer run before spending. Stop if the consumer, exact models, effort, current commit pair or receipt path cannot be verified. A grouped outcome or builder correction cannot replace independent approval.
