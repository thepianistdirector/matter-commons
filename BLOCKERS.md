# Blockers

Items that require Lucas (owner) or external access before they can be closed. Newest first.

## 2026-12-08 — Publish Matter Commons project and quests to tanduna.com via MCP
Task/PR: Tracking issue #1   Branch: main
Blocked on: Tanduna MCP server (`tanduna.*` tools) is not yet available in this environment; waiting for Lucas's root thread to notify when MCP access to `tanduna.com` is ready.
Options: Wait for root thread MCP notification (cost: $0, reversible) / Manually import `tanduna/quests.json` in the Tanduna web UI (cost: owner time)   Recommendation: Wait for MCP notification while continuing repo-side builds; `tanduna/quests.json` and matching GitHub `quest` issues are ready to sync immediately once MCP tools appear.
Evidence: Tool catalog inspected at session start; no `tanduna.*` MCP tools declared yet.
