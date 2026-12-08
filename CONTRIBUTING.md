# Contributing to Matter Commons

Welcome! Matter Commons is built by senior mechanical engineers, electronics engineers, firmware/manufacturing specialists, and AI-assisted developers. You can contribute via **[Tanduna](https://tanduna.com/projects/matter-commons)** or directly through a **GitHub Pull Request**.

## Quick start

1. Pick an open task from [tanduna/quests.json](tanduna/quests.json) (`MC-01`..`MC-12`) or the GitHub issues labeled [`quest`](https://github.com/thepianistdirector/matter-commons/issues?q=is%3Aissue+is%3Aopen+label%3Aquest). Starter tasks with no prerequisites are tagged `good first issue`.
2. Comment on the issue (or claim the quest on Tanduna) so contributors do not duplicate work.
3. Read [AGENTS.md](AGENTS.md) and [ROADMAP.md](ROADMAP.md) to align with the project's engineering invariants.
4. For new `MC-*` quests, fork or branch from `main`, implement test-first (failing test before fix/feature), and run the quest's `test_command`. (If you are completing a legacy saved `W*-T*` Tanduna task revision, follow its pinned base commit and contract in [TASKS.md](TASKS.md) until those revisions are synced to `MC-01`..`MC-12`.)
5. Open a focused Pull Request against `main`.

## Pull Request checklist

Every PR must include:

- **Quest / Issue reference:** e.g., `Refs #3 (MC-01)`.
- **Scope discipline:** Keep changes within the quest's declared `scope_paths` unless discussed first.
- **Reproducible verification:** Exact `pytest` (or quest `test_command`) output proving the acceptance criteria pass, including negative test cases where applicable.
- **Evidence honesty:** Clearly separate analytical/simulated estimates, datasheet claims, and physical prototype measurements. Keep unrun checks visible; never self-report skipped checks as passing.
- **No secrets or private data:** Never commit API keys, credentials, proprietary CAD/EDA files, or customer data.

## Engineering standards

- **Editable sources over opaque renders:** Mechanical and electronic adapters must preserve parametric sources (OpenSCAD, FreeCAD-Python, KiCad S-expressions, structured BOMs).
- **Explicit units and tolerances:** Every critical dimension must carry units, tolerances, and a requirement or assumption reference.
- **Human-gated spend:** Sourcing and manufacturing integrations prepare auditable quote/order packages and must never trigger purchases or fabrication orders without explicit human authorization.
- **Coding agents welcome:** If you use an AI coding agent, give it one scoped quest, review the diff yourself, and include real test output. Accepted engineering quality matters more than generated volume.

## License

By contributing, you agree that your contributions will be licensed under the repository's [GNU AGPL-3.0](LICENSE) license, with proper attribution and compatible third-party license records.
