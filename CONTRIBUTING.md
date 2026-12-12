# Contributing to Matter Commons

## Getting started

Use Python 3.11 or newer on Linux or macOS. Start in an empty parent directory.

```sh
git clone https://github.com/thepianistdirector/matter-commons.git
cd matter-commons
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
matter-commons validate-spec specs/env-sensor-v1/spec.json
```

Expect one unresolved question. Try the [negative example](README.md) before changing the source.

Choose a [review card](docs/quests.md) and check the [live claim](https://tanduna.com/projects/matter-commons/quests). For example, MC-63 starts by checking these commands for drift. Read the full brief including the current revision, allowed paths, base, model instructions, test commands and size budget. Wait for prerequisites. Claim once before submitting as a Tanduna contributor. Check existing PRs first. GitHub issues track earlier milestones and may cover several current tasks.

## One change per pull request

1. Read [AGENTS.md](AGENTS.md). Branch from current main. Honor pinned revisions and check again before submitting. Stop on a conflicting claim or contract.
2. Show a failing test, implement the smallest complete change and run each proof command plus the suite. Use Linux CI or Cloud for heavy tests.
3. Preserve units, tolerances, frames and source IDs. Separate assumptions, estimates, published data and measurements. Keep editable inputs and reject unsupported data explicitly.
4. Include the ID, exact output, unrun checks, and a diff review. Use the branch or Quest link specified by Tanduna for a claimed PR. Explain any overage under “Size justification”. Leave unfinished or unclaimed maintainer work in draft and label it accurately.
5. Require green CI and independent reviews on the current commit. For OpenAI-authored work, both Opus 5.5 and Gemini 4 Neon must approve. If authorship is unknown or unverified, require both approvals and block integration until the author and reviewer independence are verified on the current commit. For every author, require the full set of independent approvals specified by the applicable policy. A review from the author’s own family cannot count. Recheck after edits. Record completion only after merge and verified acceptance.

Keep private data and credentials out of files. Preserve attribution and [AGPL-3.0](LICENSE) compatibility. No external submissions, purchases or certification claims.
