# Blockers

Items that require Lucas (owner) or external access before they can be closed. Newest first.

## 2026-12-08 — Connect the GitHub repository on tanduna.com and publish the 11 quest drafts
Task/PR: Tracking issue #1   Branch: main
Blocked on: Lucas. The public `matter-commons` project now exists on tanduna.com and carries the README pitch and the full ROADMAP.md arc (story, Q1–Q4, milestones, links). `MC-02`..`MC-12` from `tanduna/quests.json` are saved there as 11 unpublished task drafts. Two steps need the owner in the Tanduna web UI: (1) authorize GitHub and connect `thepianistdirector/matter-commons` (`tanduna.repositories.candidates` returns "No repository choice is available. Open /app/projects/new to authorize GitHub"), so each draft's planning requirements can name the repository and baseline; (2) choose the permitted contributor models/effort and approve publication of the drafts (the MCP tools cannot publish).
Options: Lucas connects the repo and approves the drafts in the web UI (cost: owner time, $0) / leave drafts unpublished and route contributors to GitHub `quest` issues meanwhile (cost: $0)   Recommendation: the first option; until then contributors pick quests from GitHub issues #4–#12, #14–#15.
Evidence: 2026-12-08 ~15:15Z, `tanduna.tasks.list(matter-commons)` -> totals `{all: 11, unpublished: 11}`; `tanduna.tasks.get_requirements` on MC-07 -> `INCOMPLETE` (repository MISSING/NOT_OBSERVED, models MISSING).
