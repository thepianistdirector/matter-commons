# Review evidence for Matter Commons

## Before spending or requesting a review

From a trusted checkout of the deployed default branch, run the following
read-only check with the PR number and actual identities. This example is
only for an author verified as Astra at high effort.

```sh
python3 -I scripts/review_bound.py --preflight "$PR" gpt-6.3-astra@high claude-opus-5-5@high gemini-4-neon@high
```

Stop on failure. The check compares the local reader, workflows, model map
and archive with the default tip. It verifies the open PR, owner access to the
comment channel, ordinary CI, the reviewer plan and a real consumer run for
this head and description. A verified missing-approvals failure is expected
before reviews. A startup failure is a blocker. Repeat after changes.

Use exact `Built-by:` and `Built-by-effort:` lines in the description. The
current OpenAI ID is `gpt-6.3-astra`. Effort must be `high` or `xhigh`.
Keep historical identities such as `gpt-6.2-astra` unchanged in the archive.
A generic tool label, inferred identity or unsupported model cannot qualify.
Use the literal `external` in the author position only for a non-owner with
no model or effort declaration. The same-repository check still applies.

## Live reader

An issue comment on an open PR or completion of CI or the unprivileged
metadata notification wakes the trusted default-branch reader. The
reader writes to the `review-bound` status on the evaluated head. After
posting success it checks the PR, target, comments, withdrawal history and
CI again. If confirmation fails or the evidence changes, it posts a failure
on that same head. The reader never executes candidate code or evidence
commands. The former dispatch channel is limited to read-only plan validation. A dispatch cannot record
a vote or replace the launch check.

Only the repository owner can attest records. Each original, unedited
conversation comment begins with `<!-- review-bound v1 -->` followed by one
JSON object in a fenced `json` block. Never include private reports, credentials,
personal names or session links. Check the private originals before attesting
anything. The reader verifies bindings and structure, not the contents of
private receipts. Record withdrawals explicitly and preserve the comment history.

Deleting a marked owner comment or editing its original text records a
failure with the comment ID. Later evaluations read the full status history
for that PR and head. Only ordinary approvals posted after the highest such
ID can count. A removed objection cannot restore an archived sequence.
An unreadable history blocks success.

For independent approvals include the following fields.

- `head_sha`, `target_sha` and `base_sha` identify the exact candidate, live
  target tip and actual merge base. Use full lowercase commit IDs.
- `pr_body_sha256` is the lowercase SHA-256 of the trimmed UTF-8 description.
  `author_model` and `author_effort` must match the verified declaration.
  For `external`, omit author effort.
- Include `round` (1 through 3), `reviewer_model`, `effort`, `verdict` and
  a distinct full `evidence_sha256`. Only `APPROVE` without outstanding
  findings can count. Two families independent of each other and the author
  are required. A later objection withdraws the corresponding approval.

## Fixed historical scope

The [registry](../.github/grouped-reviews.json) contains historical digests
only. The separate provider map retains its flat format. No empty registry,
new PR, policy PR, PR description or generic outage claim can authorize this
exception. The contract follows Build Commons at
`83ac4e327a241276479d77bacda5b25272d54f85` with Matter Commons checks.

Only the pinned candidates for #23 and #27 can use the unchanged route.
The two owner comments must be in order. Opus 5.5 High must have returned
`APPROVE` and Astra 6.3 High must have returned `CLEAR`. Astra supplies
supplementary evidence only. Both records bind the author, effort, body,
round, reviewed head, merge base and evidence digest. Include the original
provider digest as `review_id` and empty `findings` arrays.

The final owner record binds the same subject with `target_sha`, `repo`,
`pull_number`, `mode` equal to `neon-quota-outage`, full `evidence_sha256`
and `quota_evidence_sha256`. Omit `reviewer_model`. Use `kind` equal to
`grouped_review`, `verdict` equal to `RECORDED` and numeric `technical` and
`supplementary` comment IDs.

Only #24 and #26 can use the pinned correction route. Keep all six original
owner comments in chronological order. Include the exact provider digest
for each round, the actual verdicts, matching historical body digests and
all finding IDs. Each historical `pr_body_sha256` must match the trusted
registry entry `body_sha256_by_head` for that reviewed head. The current
registry lacks those originals, so this route remains blocked for both PRs.
Neither the current description nor agreement between comments can replace
the originals. Both round-three votes must carry the pinned `evidence_sha256`.

Use `kind` equal to `builder_correction`, `verdict` equal to
`BUILDER_FIXED` and the same final binding fields. Also include

- `rounds` with three ordered entries containing `round`, `head_sha`,
  `base_sha`, `technical` and `supplementary`.
- `fixes` with exactly one record per distinct finding ID. Each contains
  `id`, `finding`, `correction`, `test`, `before` and `after`. Keep genuine
  failing and passing observations. Prefix them with `FAIL` and `PASS` respectively
  or the actual positive counts such as `1 failed` and `1 passed`. A partial pass,
  unverified or disputed finding blocks this route.
- `reviewed_parent`, `checks` and `check_run_id` (the GitHub Actions CI
  workflow run ID). The approved parent must be the only parent. The
  corrected commit must have successful repository CI for this PR.

Intervening or later owner objections invalidate the archived sequence.
Keep integration checks, Gauntlet and repository protections separate.
Recheck the current head, target, merge base and description at integration.
See [offline fixtures](../tests/test_review_comments.py) for the record shapes.
