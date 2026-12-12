# Review receipts

The repository owner attests to private evidence through GitHub's authenticated
`repository_dispatch` event. The event type is `review-bound-v1`. Put exactly
one `receipt` object in `client_payload`. Use the owner account of this personal
repository. No native review or merge is produced. Never send credentials,
session URLs, personal names, raw reports or proprietary inputs.

## Before an audit

Use a trusted checkout of the deployed default branch. Assemble a private
`plan.json` with the following fields.

- `mode` is `PREFLIGHT`.
- `subject` includes the integer `pr`, numeric GitHub PR `author_id` and full
  lowercase commit IDs for `head`, target tip `base`, actual `merge_base` and
  trusted default branch `policy`. Use GitHub's comparison of base to head.
- `author` is the verified builder's exact `model` and `effort`.
  `author_evidence` is the SHA-256 of the private authorship record.
  A GitHub account by itself cannot establish the builder model.
- `reviewers` is an array of two identities. Use the two other providers for
  approvals. For the supplementary grouped process use Opus then Astra at high
  effort. That pair can supply observations even when one shares the author's
  provider. It cannot confer a same-family approval.

The owner dispatches that plan as the receipt. Wait for the **Review bound**
run to finish successfully. Before launching any review, run

```sh
python3 -I scripts/review_bound.py --preflight plan.json
```

This read-only command checks the deployed workflow, exact model support,
current PR and successful CI, then matches the plan digest to the pending
`review-bound` status and its successful owner run. Any failure blocks launch.
No launch is authorized by a local test or an undelivered workflow draft.

## Final evidence

Use the same subject and author fields. Keep every original identity and
outcome in the owner's evidence archive. Current model IDs come from the
trusted provider map. Use `high` or `xhigh` and only supported combinations.
A medium model suffix cannot become high through a field change. Preserve
historical identities such as `gpt-6.2-astra` verbatim in the archive. Missing
proof or an unsupported identity blocks current approval.

For `APPROVALS`, replace the planned reviewers with `approvals`. Each approval
contains `model`, `effort`, the complete matching `subject`, `verdict` equal to
`APPROVE` and a distinct `evidence` digest. Two different provider families
independent of the author are required.

For `BUILDER_FIXED`, include these additional records.

- `rounds` contains exactly three ordered records. Each includes `number`,
  `head`, `base`, `merge_base`, `evidence`, `opus` and `astra`.
  Each reviewer supplies `model`, `effort`, original `verdict` and a
  `findings` array of stable identifiers. Opus uses `APPROVE`, `CHANGES`
  or `NEEDS_EVIDENCE`. Astra uses `CLEAR` or `FINDINGS`. Keep unresolved,
  disputed and unverified outcomes blocked. Do not invent a missing round.
- `fixes` covers every (round, finding) pair. Each record includes `round`,
  `finding`, a concise `correction`, the regression `test`, an `evidence`
  digest and two objects containing `sha` and `result`. The `before` result
  must be `FAIL` on the reviewed revision. The `after` result must be
  `PASS` on the corrected head. Commands are data and are never executed.
- With `approvals` set to an empty array, a complete correction is pending.
  Success still requires both independent current approvals. No extra audit
  is launched by the workflow.

All evidence digests are distinct full lowercase SHA-256 values. The owner
must verify the original records before attesting them. The workflow checks
their bindings and structure, and cannot independently authenticate the
contents of private reports. See the synthetic cases in
[the policy tests](../tests/test_review_bound.py) for the exact wire format.

## Integration boundary

Only the default-branch workflow reads the owner event and writes a commit
status. It reads GitHub metadata and checks ordinary CI separately. It never
runs candidate code. No candidate description or provider map authorizes a
status. A changed base, head, merge base or policy invalidates the receipt.
GitHub commit statuses follow a head SHA, so compare the exact subject again
at integration and require a fresh receipt after a move. Never infer consent
from an older green status. Require all repository and task gates separately.
