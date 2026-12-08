# Blockers

Items that require Lucas (owner) or external access before they can be closed. Newest first.

## 2026-12-08 — Create the Matter Commons project on tanduna.com, then publish roadmap and quests
Task/PR: Tracking issue #1   Branch: main
Blocked on: The Tanduna root thread or Lucas must confirm or create the public `matter-commons` project on tanduna.com. The `tanduna.*` MCP tools are available, but `tanduna.projects.search("matter-commons")` returns no project, and creating a public project is a public action this project's agents do not take on their own. Once it exists, the saved legacy `W*-T*` Tanduna task revisions must also be superseded by `MC-01`..`MC-12` from `tanduna/quests.json`.
Options: Tanduna root/Lucas creates the project, then this project's agent syncs ROADMAP.md and `tanduna/quests.json` through MCP (cost: $0, reversible) / Lucas imports `tanduna/quests.json` in the Tanduna web UI (cost: owner time)   Recommendation: the first option. `tanduna/quests.json` and the matching GitHub `quest` issues (#3–#12, #14–#15) are ready to load; contributors can already pick quests from GitHub.
Evidence: 2026-12-08 ~14:50Z, `tanduna.projects.search("matter-commons")` -> `{"projects":[]}`. The README link `tanduna.com/projects/matter-commons` resolves only once the project exists.
