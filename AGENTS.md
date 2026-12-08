# AGENTS.md — Matter Commons

Instructions for coding agents and human contributors working in `matter-commons`.

## Direction (recorded owner decisions)

All strategic decisions below are recorded by Lucas (owner) on 2026-12-08:

- **12-month north star:** An open-source AI copilot to generate manufacturing-ready enclosures and PCBs in one click (`owner: 2026-12-08-matter-commons-matter-commons-north-star-347ae2`).
- **First users and contributors:** Senior mechanical and electronics engineers in heavy or regulated industry (`owner: 2026-12-08-matter-commons-matter-commons-audience-13426e`).
- **First release (v0.1) proof:** The reference industrial environmental sensor end-to-end — formal specification, units/tolerances/design-lineage engine, parametric CAD and KiCad/BOM adapters, and automated board-to-case fit verification (`owner: 2026-12-08-matter-commons-matter-commons-first-release-584dbd`).
- **Scope boundary:** Regulated certification (e.g., UL, CE, FDA, ATEX, IEC 61508 signoff) is explicitly out of scope. Direct purchasing and manufacturing integration (BOM sourcing, fab quote/order-package handoff) IS in scope for Year 1, always gated by explicit human approval before any spend (`owner: 2026-12-08-matter-commons-matter-commons-out-of-scope-221f99`).

## Architecture and stack

- **Language & packaging:** Python 3.11+ (`pyproject.toml`), `pytest` for verification.
- **Core design (`src/matter_commons/`):** Pure-Python, deterministic models for specifications, typed units/tolerances, coordinate frames, design lineage, CAD/EDA adapters, board-to-case fit checks, DFM rules, and manufacturing export bundles.
- **External tool interoperability:** Emit and parse real editable engineering formats (OpenSCAD `.scad`, FreeCAD-Python `.py`, KiCad `.kicad_pcb` S-expressions, structured CSV/JSON BOMs). Never replace editable engineering sources with opaque meshes or uneditable renders.

## Engineering invariants

1. **Traceable parameters:** Every critical dimension links to a requirement ID or explicit assumption, with explicit units and tolerances.
2. **Fail loudly on invalid geometry or parts:** Unit mismatches, oversized boards, displaced mounting holes, missing components, and unsupported operations must return structured, requirement-linked diagnostics rather than silent fallbacks.
3. **Separate evidence classes:** Clearly distinguish simulated/analytical estimates, manufacturer datasheet claims, and measured physical prototype data.
4. **No autonomous spend:** Purchasing and manufacturing integrations prepare verified quote/order packages and require explicit human confirmation before spending money or submitting orders.
5. **License:** GNU AGPL-3.0 (`LICENSE`). Do not change license terms or silently mix incompatible third-party licenses.

## Workflow and verification

- Work one vertical task per branch and PR, test-first (failing test before implementation).
- Run `pytest` via CI or a remote Linux runner; keep commits small, focused, and written in English.
- Keep `PROGRESS.md`, `BLOCKERS.md`, `ROADMAP.md`, and `tanduna/quests.json` accurate as milestones land.
- Cross-family PR review allowlist lives in `.github/review-models.json`.
