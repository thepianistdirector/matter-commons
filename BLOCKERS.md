# Blockers

Items that require Lucas (owner) or external access before they can be closed. Newest first.

## 2026-12-08 — Publish Matter Commons project and quests to tanduna.com via MCP (and re-sync legacy W*-T* revisions)
Task/PR: Tracking issue #1   Branch: main
Blocked on: Tanduna MCP server (`tanduna.*` tools) is not yet available in this environment; waiting for Lucas's root thread to notify when MCP access to `tanduna.com` is ready. Once available, the saved legacy `W*-T*` Tanduna task revisions must also be re-synced/superseded by `MC-01`..`MC-12` in `tanduna/quests.json`.
Options: Wait for root thread MCP notification (cost: $0, reversible) / Manually import `tanduna/quests.json` in the Tanduna web UI (cost: owner time)   Recommendation: Wait for MCP notification while continuing repo-side builds; `tanduna/quests.json` and matching GitHub `quest` issues (#3–#12, #14–#15) are ready to sync immediately once MCP tools appear.
Evidence: Tool catalog inspected at session start; no `tanduna.*` MCP tools declared yet. Update 2026-12-08 ~14:50Z: `tanduna.*` MCP tools are now visible, but `tanduna.projects.search("matter-commons")` returns no project, so there is nothing to sync into yet; creating the public project is a public mutation left to the Tanduna root/Lucas. The README link `tanduna.com/projects/matter-commons` resolves only once the project exists.
