# Blockers

Items that require Lucas (owner) or external access before they can be closed. Newest first.

## 2026-12-08 — Q1 quarter plan waits on Tanduna quest editing (one blocking review fix) (resolved: corrected plan `tpub_d73298f7206a1c3ef3a4ff6a0b193494` published with every fix applied, review PASSED)
Task/PR: quarter plan `tpub_bb8b8f4209321506e47295fff26a76fb` (proposal `prp_572e81193aa6a24b0632bdd29c90ce83`)   Branch: n/a
Blocked on: Tanduna quest editing / re-plan (announced, not live). The 53 new quests are submitted as one six-wave plan. The pre-publication review returned CHANGES_REQUESTED with one blocking finding: MC-24 (lid gasket groove) needs `specs/env-sensor-v1/lineage.json` in its allowed paths, so the groove dimensions become lineage entries rather than hard-coded values. Submitted quests are immutable. Today the only fix is a new poll plus a third copy of all 53 quests, and the quarter brief update forbids duplicating quests. The fix and nine advisory clarifications are listed in `tanduna/quarter-plan.json` under `publication.fixWhenEditingShips`.
Options: wait for quest editing, apply the fixes, and re-review (cost: $0, delay) / recreate the 53 quests on a new poll now (cost: 53 more orphaned copies)   Recommendation: wait.
Evidence: 2026-12-08, `tanduna.task_publications.get(tpub_bb8b8f…)` -> status SUBMITTED, review CHANGES_REQUESTED, 1 blocking + 10 advisory findings.

## 2026-12-08 — Project images committed; Tanduna upload waits for imageUrl support (resolved: cover and three illustrations added by URL, cover first)
Task/PR: depth roadmap PR   Branch: task/depth-roadmap-quarter
Blocked on: Tanduna `add_image` accepting an image URL from the connected repo (announced). The cover and three illustrations are in `docs/assets/tanduna/` (JPEG, 1672 x 941, under 0.5 MiB each), listed with alt text in `docs/assets/tanduna/images.json`, cover first. Inline base64 upload was not attempted (378k–560k characters per image).
Options: upload by URL once supported (cost: $0)   Recommendation: that.
Evidence: `tanduna.projects.get(matter-commons)` -> no images yet.

## 2026-12-08 — Orphaned quest copies and open polls on Tanduna (resolved 2026-12-09: the five stuck submissions are withdrawn with `task_publications.withdraw`, which cancels their quests; the unlinked polls `prp_14a264…` and `prp_796d…` are declined and CANCELLED)
Task/PR: proposals `prp_14a264…`, `prp_0857…`; publication `tpub_a00219…`   Branch: n/a
Blocked on: Lucas or Tanduna cleanup. An earlier submission of this quarter (`tpub_a00219…`, review CHANGES_REQUESTED) locked 53 earlier quest versions that can no longer be edited or reused, and two older polls are still open. They are not published, so contributors do not see them.
Options: Tanduna archives them when re-plan ships / Lucas closes the polls in the web UI   Recommendation: archive with re-plan.

## 2026-12-08 — Connect the GitHub repository on tanduna.com and publish the 11 quest drafts (resolved: repository connected, wave 1 published as `tpub_abdc78ae…`)
Task/PR: Tracking issue #1   Branch: main
Blocked on: Lucas. The public `matter-commons` project now exists on tanduna.com and carries the README pitch and the full ROADMAP.md arc (story, Q1–Q4, milestones, links). `MC-02`..`MC-12` from `tanduna/quests.json` are saved there as 11 unpublished task drafts. Two steps need the owner in the Tanduna web UI: (1) authorize GitHub and connect `thepianistdirector/matter-commons` (`tanduna.repositories.candidates` returns "No repository choice is available. Open /app/projects/new to authorize GitHub"), so each draft's planning requirements can name the repository and baseline; (2) choose the permitted contributor models/effort and approve publication of the drafts (the MCP tools cannot publish).
Options: Lucas connects the repo and approves the drafts in the web UI (cost: owner time, $0) / leave drafts unpublished and route contributors to GitHub `quest` issues meanwhile (cost: $0)   Recommendation: the first option; until then contributors pick quests from GitHub issues #4–#12, #14–#15.
Evidence: 2026-12-08 ~15:15Z, `tanduna.tasks.list(matter-commons)` -> totals `{all: 11, unpublished: 11}`; `tanduna.tasks.get_requirements` on MC-07 -> `INCOMPLETE` (repository MISSING/NOT_OBSERVED, models MISSING).
