# Matter Commons

**Turn 8 weeks of industrial mechanical + PCB engineering into 10 minutes.**
Matter Commons is building an open-source (AGPL-3.0) **AI hardware copilot** for **senior mechanical and electronics engineers in heavy and regulated industries** whose 12-month goal is generating **manufacturing-ready, editable enclosures and PCBs in one click**—complete with worst-case tolerance stackup checks, DFM/DFA and electrical/thermal gates, native FreeCAD/OpenSCAD and KiCad sources, and human-gated direct purchasing and fabrication handoff.

> **Current state:** Pre-v0.1 active build. One-click synthesis (`MC-09`, Q2) and direct sourcing/order handoff (`MC-10`, Q3) are on the 12-month roadmap; **v0.1 (Q1, `MC-01`..`MC-05`)** is in active build to prove the reference **industrial environmental sensor (`MC-ENV-01`)** end-to-end (with `MC-06` and `MC-07` following in Q1). `MC-01` (reference spec + `matter-commons validate-spec`) is delivered; `MC-02`..`MC-05` are open quests.

![Matter Commons: aspirational vision reference, not a product screenshot](assets/vision-concept.png)

## Why this matters

By our project estimate, industrial hardware teams typically spend 6–14 weeks per revision on fragmented MCAD/ECAD handoffs, mounting-hole collisions found after cutting aluminum, uneditable AI meshes, and obsolete BOM parts caught at procurement. Our 12-month target is to compress that estimated 8-week engineering cycle into 10 minutes: Matter Commons is designed to replace that loop with one unified, traceable constraint graph that will compile directly into native FreeCAD/OpenSCAD and KiCad files and verify fit, tolerances, DFM, and sourcing before a single chip is cut.

- **12-Month Vision & Q1–Q4 Roadmap:** [ROADMAP.md](ROADMAP.md)
- **Live progress:** [PROGRESS.md](PROGRESS.md)
- **Pickable quests (Q1–Q4):** [tanduna/quests.json](tanduna/quests.json) and GitHub issues labeled [`quest`](https://github.com/thepianistdirector/matter-commons/issues?q=is%3Aissue+is%3Aopen+label%3Aquest)
- **Owner-only blockers:** [BLOCKERS.md](BLOCKERS.md)

## Scope boundary

- **In scope (Year 1):** Unified MCAD/ECAD/BOM constraint graph, editable FreeCAD/OpenSCAD & KiCad generation, automated 3D fit/tolerance-stackup/DFM/electrical gates, one-click AI copilot synthesis, portable `.mcpack` archives, and direct purchasing & manufacturing integration (always gated by explicit human approval before any spend).
- **Out of scope:** Regulated certification and safety-critical compliance signoff (e.g., UL, CE, FDA, ATEX, IEC 61508). Accredited labs and licensed engineers own formal certification.

## How to run

Requires Python 3.11+:

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/matter-commons validate-spec specs/env-sensor-v1/spec.json
```

All PRs run automated checks on GitHub Actions (`.github/workflows/ci.yml`, `ubuntu-latest`).

## How to contribute

Contribute via **[Tanduna](https://tanduna.com/projects/matter-commons)** or directly via a **GitHub Pull Request**:

1. **Pick a quest:** Browse [Matter Commons on Tanduna](https://tanduna.com/projects/matter-commons), inspect [tanduna/quests.json](tanduna/quests.json), or claim an open GitHub issue labeled `quest` (`good first issue` marks zero-prerequisite starter quests).
2. **Read the rules:** Review [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), and [ROADMAP.md](ROADMAP.md).
3. **Build test-first:** Create a focused branch, add a failing test before your change and prove it passes after, and keep edits inside the quest's declared `scope_paths`.
4. **Submit a PR:** Open a GitHub PR referencing the quest ID (e.g., `Refs #3 (MC-01)`) with exact test output and acceptance-criteria evidence.

## Open engineering foundations

Matter Commons compiles to and interoperates with established open engineering tools rather than locking engineers into black-box geometry:

- [FreeCAD](https://github.com/FreeCAD/FreeCAD) & [OpenSCAD](https://openscad.org/)
- [KiCad](https://www.kicad.org/)

## License

Published under [GNU AGPL-3.0](LICENSE). See [assets/README.md](assets/README.md) for concept image provenance.
