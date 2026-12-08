# Matter Commons

**Matter Commons is building an open-source (AGPL-3.0) AI hardware copilot whose 12-month goal is helping senior mechanical and electronics engineers in heavy and regulated industries generate manufacturing-ready enclosures and PCBs in one click—backed by traceable requirements, parametric CAD/KiCad outputs, automated fit and DFM checks, and human-gated purchasing and manufacturing handoff.**

> **Current state:** Pre-v0.1 repository scaffold and quest catalog; one-click generation (`MC-09`) is the 12-month goal, and v0.1 (`MC-01`..`MC-05`) is the planned end-to-end industrial environmental sensor proof.

![Matter Commons: aspirational vision reference, not a product screenshot](assets/vision-concept.png)

## Status

**Pre-v0.1 (Active build — Contributor-ready).**
The repository is open for contributions ahead of v0.1, which proves the reference **industrial environmental sensor** end-to-end: specification, units/tolerances and design-lineage engine, parametric enclosure CAD adapter, KiCad board & BOM adapter, and automated board-to-case fit verification.

- **Roadmap:** [ROADMAP.md](ROADMAP.md)
- **Live progress:** [PROGRESS.md](PROGRESS.md)
- **Pickable quests:** [tanduna/quests.json](tanduna/quests.json) and GitHub issues labeled [`quest`](https://github.com/thepianistdirector/matter-commons/issues?q=is%3Aissue+is%3Aopen+label%3Aquest)
- **Owner-only blockers:** [BLOCKERS.md](BLOCKERS.md)

## Scope boundary

- **In scope (Year 1):** Traceable parametric enclosures, KiCad PCB/BOM generation, automated board-to-case fit and DFM checks, one-click AI copilot synthesis, and direct purchasing/manufacturing integration (always gated by explicit human approval before spend).
- **Out of scope:** Regulated certification and safety-critical compliance signoff (e.g., UL, CE, FDA, ATEX, IEC 61508). Accredited labs and licensed engineers own formal certification.

## How to run

Requires Python 3.11+:

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
```

All PRs run automated checks via GitHub Actions (`.github/workflows/ci.yml`).

## How to contribute

You can contribute either through **[Tanduna](https://tanduna.com/projects/matter-commons)** or directly via a **GitHub Pull Request**:

1. **Pick a quest:** Browse [Matter Commons on Tanduna](https://tanduna.com/projects/matter-commons), inspect [tanduna/quests.json](tanduna/quests.json), or pick an open GitHub issue labeled `quest` (start with `good first issue` if you are new).
2. **Read the rules:** Review [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md).
3. **Build test-first:** Create a focused branch, add a test that fails before your change and passes after, and keep changes inside the quest's declared `scope_paths`.
4. **Submit a PR:** Open a GitHub PR referencing the quest ID (e.g. `MC-01`) with the exact test command output and acceptance-criteria evidence.

## Related open ecosystems

Matter Commons builds on and interoperates with established open engineering tools rather than replacing their geometry kernels or schematic editors:

- [FreeCAD](https://github.com/FreeCAD/FreeCAD) & [OpenSCAD](https://openscad.org/)
- [KiCad](https://www.kicad.org/)

## License

Published under [GNU AGPL-3.0](LICENSE). See [assets/README.md](assets/README.md) for concept image provenance.
