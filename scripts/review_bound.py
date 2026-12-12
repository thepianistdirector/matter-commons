"""Check owner review evidence from trusted default-branch code only."""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

REPO = "thepianistdirector/matter-commons"
WORKFLOW = ".github/workflows/review-bound.yml"
MODELS = Path(__file__).resolve().parents[1] / ".github/review-models.json"
OPUS = "claude-opus-5-5"
ASTRA = "gpt-6.3-astra"
NEON = "gemini-4-neon"
CURRENT = {OPUS: "anthropic", ASTRA: "openai", NEON: "google", NEON + "-high": "google"}
STATES = {"prepared": "pending", "approved": "success",
          "fixed-pending": "pending", "fixed-approved": "success"}


def require(condition, message="Invalid review evidence"):
    if not condition:
        raise ValueError(message)


def decode(text):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "Duplicate key")
        return obj

    return json.loads(text, object_pairs_hook=unique)


def fields(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()), "Unexpected receipt fields")


def string(value):
    require(isinstance(value, str) and value.strip())


def digest(value, length=64):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{%d}" % length, value))


def identity(actor, models, extra=""):
    fields(actor, "model effort " + extra)
    model = actor["model"]
    require(isinstance(model, str) and model in CURRENT and models.get(model) == CURRENT[model],
            "Unsupported model or provider")
    require(actor["effort"] in ("high", "xhigh"), "Unverified effort")
    return CURRENT[model]


def subject_matches(record, subject):
    require(type(record) is dict and record == subject, "Stale or mismatched subject")
    for key in ("pr", "author_id"):
        require(type(record[key]) is int and record[key] > 0)
    for key in ("head", "base", "merge_base", "policy"):
        digest(record[key], 40)


def history(r, models, verify_round, remember):
    rounds, fixes = r["rounds"], r["fixes"]
    require(type(rounds) is list and len(rounds) == 3 and type(fixes) is list)
    pending = {}
    for i, row in enumerate(rounds, 1):
        fields(row, "number head base merge_base evidence opus astra")
        require(type(row["number"]) is int and row["number"] == i)
        for key in ("head", "base", "merge_base"):
            digest(row[key], 40)
        remember(row["evidence"])
        for key, model, positive, negatives in (
            ("opus", OPUS, "APPROVE", ("NEEDS_EVIDENCE", "CHANGES")),
            ("astra", ASTRA, "CLEAR", ("FINDINGS",)),
        ):
            review = row[key]
            identity(review, models, "verdict findings")
            require(review["model"] == model and review["effort"] == "high")
            findings = review["findings"]
            require(type(findings) is list)
            if review["verdict"] == positive:
                require(not findings)
            else:
                require(review["verdict"] in negatives and findings, "Missing or disputed findings")
            for finding in findings:
                string(finding)
                pending[i, finding] = row["head"]
        successor = rounds[i]["head"] if i < 3 else r["subject"]["head"]
        require(verify_round(row, successor, r["subject"]["base"]), "Unrelated review history")
    require(rounds[-1]["head"] != r["subject"]["head"] and fixes)
    for fix in fixes:
        fields(fix, "round finding correction test evidence before after")
        require(type(fix["round"]) is int)
        for key in ("finding", "correction", "test"):
            string(fix[key])
        remember(fix["evidence"])
        reviewed = pending.pop((fix["round"], fix["finding"]), None)
        require(reviewed and fix["before"] == {"sha": reviewed, "result": "FAIL"})
        require(fix["after"] == {"sha": r["subject"]["head"], "result": "PASS"})
    require(not pending, "Unresolved finding")


def evaluate(r, subject, verify_round):
    """Review history and builder corrections never count as independent votes."""
    modes = {"PREFLIGHT": "reviewers", "APPROVALS": "approvals",
             "BUILDER_FIXED": "rounds fixes approvals"}
    require(type(r) is dict and r.get("mode") in modes)
    mode = r["mode"]
    fields(r, "mode subject author author_evidence " + modes[mode])
    subject_matches(r["subject"], subject)
    models = decode(MODELS.read_text(encoding="utf-8"))
    author = identity(r["author"], models)
    seen = set()

    def remember(value):
        digest(value)
        require(value not in seen, "Reused evidence")
        seen.add(value)

    remember(r["author_evidence"])
    if mode == "BUILDER_FIXED":
        history(r, models, verify_round, remember)
        if r["approvals"] == []:
            return "fixed-pending"
    preflight = mode == "PREFLIGHT"
    reviewers = r["reviewers" if preflight else "approvals"]
    require(type(reviewers) is list and len(reviewers) == 2, "Two independent families required")
    # The supplementary pair can examine work by one of their own families.
    # Only a plan is being checked here. Neither outcome is an approval.
    if preflight and reviewers == [dict(model=m, effort="high") for m in (OPUS, ASTRA)]:
        for reviewer in reviewers:
            identity(reviewer, models)
        return "prepared"
    providers = {author}
    for actor in reviewers:
        family = identity(actor, models, "" if preflight else "subject verdict evidence")
        require(family not in providers, "Self-review or duplicate family")
        providers.add(family)
        if not preflight:
            subject_matches(actor["subject"], subject)
            require(actor["verdict"] == "APPROVE")
            remember(actor["evidence"])
    if preflight:
        return "prepared"
    return "fixed-approved" if mode == "BUILDER_FIXED" else "approved"


def owner_receipt(event, actor):
    repository = event["repository"]
    owner = repository["owner"]
    require(event["action"] == "review-bound-v1" and repository["full_name"] == REPO)
    require(owner["type"] == event["sender"]["type"] == "User")
    require(owner["id"] == event["sender"]["id"] and str(owner["id"]) == actor,
            "Only the repository owner may attest a receipt")
    fields(event["client_payload"], "receipt")
    return event["client_payload"]["receipt"]


def current_ci(api, subject):
    runs = api(f"actions/workflows/ci.yml/runs?event=pull_request&head_sha={subject['head']}")["workflow_runs"]
    for run in runs:
        for pr in run["pull_requests"]:
            if pr["number"] != subject["pr"]:
                continue
            require(run["event"] == "pull_request" and run["head_sha"] == subject["head"]
                    and pr["head"]["sha"] == subject["head"] and pr["base"]["sha"] == subject["base"]
                    and run["status"] == "completed" and run["conclusion"] == "success",
                    "CI is stale or not green")
            return
    raise ValueError("Missing CI for this pull request")


def decide(event, actor, trusted_sha, api):
    receipt = owner_receipt(event, actor)
    return current(receipt, event["repository"], trusted_sha, api)


def current(receipt, repository, trusted_sha, api):
    require(repository["full_name"] == REPO)
    pr = receipt["subject"]["pr"]
    require(type(pr) is int and pr > 0)
    workflow = api("actions/workflows/review-bound.yml")
    require(workflow["state"] == "active" and workflow["path"] == WORKFLOW, "Consumer inactive")

    def branch(name):
        return api("git/ref/heads/" + quote(name, safe="/"))["object"]["sha"]

    require(branch(repository["default_branch"]) == trusted_sha, "Policy moved")
    pull = api(f"pulls/{pr}")
    require(pull["state"] == "open" and pull["number"] == pr)
    require(pull["head"]["repo"]["id"] == pull["base"]["repo"]["id"] == repository["id"])
    head, base = pull["head"]["sha"], pull["base"]["sha"]
    require(receipt["subject"]["head"] == head and receipt["subject"]["base"] == base,
            "Stale receipt")
    require(branch(pull["base"]["ref"]) == base, "Target branch moved")

    def common(a, b):
        return api(f"compare/{a}...{b}")["merge_base_commit"]["sha"]

    def verify_round(row, successor, target):
        digest(successor, 40)
        return (common(row["base"], row["head"]) == row["merge_base"]
                and common(row["head"], successor) == row["head"]
                and common(row["base"], target) == row["base"])

    subject = dict(pr=pr, head=head, base=base, merge_base=common(base, head),
                   author_id=pull["user"]["id"], policy=trusted_sha)
    decision = evaluate(receipt, subject, verify_round)
    current_ci(api, subject)
    return decision, subject


def description(outcome, receipt):
    data = json.dumps(receipt, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return f"PR {receipt['subject']['pr']} {outcome} {hashlib.sha256(data.encode()).hexdigest()}"


RUNS = f"https://github.com/{REPO}/actions/runs/"


def preflight(plan, api):
    """Read-only launch gate. A dispatch request by itself is insufficient."""
    require(plan["mode"] == "PREFLIGHT")
    repo = api("")
    policy = plan["subject"]["policy"]
    outcome, subject = current(plan, repo, policy, api)
    statuses = api(f"commits/{subject['head']}/statuses")
    latest = next((s for s in statuses if s["context"] == "review-bound"), None)
    require(latest and latest["state"] == "pending"
            and latest["description"] == description(outcome, plan), "Missing matching preflight")
    match = re.fullmatch(re.escape(RUNS) + r"([0-9]+)", latest["target_url"] or "")
    require(match, "Missing receipt path")
    run = api("actions/runs/" + match[1])
    require(run["actor"]["id"] == repo["owner"]["id"] and run["event"] == "repository_dispatch"
            and run["path"] == WORKFLOW and run["head_sha"] == policy
            and run["status"] == "completed" and run["conclusion"] == "success",
            "No successful owner preflight")
    return subject


def consume(event, actor, trusted_sha, api, post, run_id="0"):
    """Preflight uses the same authenticated status channel as final receipts."""
    outcome, subject = decide(event, actor, trusted_sha, api)
    head = subject["head"]

    def publish(state, label):
        data = dict(context="review-bound", state=state,
                    description=description(label, event["client_payload"]["receipt"]),
                    target_url=RUNS + run_id)
        response = post(head, data)
        require(all(response.get(key) == val for key, val in data.items()), "Status not confirmed")

    try:
        publish(STATES[outcome], outcome)
        # The target or default policy may have moved during a remote request.
        require(decide(event, actor, trusted_sha, api) == (outcome, subject))
    except Exception:
        publish("failure", "verification interrupted")
        raise
    return outcome


def github(path, payload=None):
    route = "user" if path == "user" else f"repos/{REPO}/{path}".rstrip("/")
    args = ["gh", "api", route]
    if payload is not None:
        args.extend(["--method", "POST", "--input", "-"])
    result = subprocess.run(args, input=json.dumps(payload) if payload else None,
                            text=True, capture_output=True, check=True, timeout=30)
    return decode(result.stdout)


def main():
    # Isolated Python only imports siblings from the trusted checkout.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from review_comments import ARCHIVE, launch, verify

    if sys.argv[1:2] == ["--preflight"]:
        head = launch(sys.argv[2:], github)
        print("Verified comment preflight for", head)
        return
    require(len(sys.argv) == 1)
    event_name = os.environ["GITHUB_EVENT_NAME"]
    require(event_name in ("repository_dispatch", "issue_comment", "workflow_run")
            and os.environ["GITHUB_REPOSITORY"] == REPO
            and os.environ["GITHUB_RUN_ATTEMPT"] == "1", "Unexpected run")
    event = decode(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    require(os.environ["GITHUB_REF"] == "refs/heads/" + event["repository"]["default_branch"])
    trusted = os.environ["GITHUB_SHA"]
    if event_name == "repository_dispatch":
        # The old transport may check a plan, but can never publish a vote.
        receipt = owner_receipt(event, os.environ["GITHUB_ACTOR_ID"])
        require(receipt["mode"] == "PREFLIGHT")
        current(receipt, event["repository"], trusted, github)
        print("Plan validated. Comment preflight is still required.")
        return
    try:
        archive = decode(ARCHIVE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        archive = {}
    state = verify(event, trusted, github, lambda head, data: github("statuses/" + head, data),
                   os.environ["GITHUB_RUN_ID"], archive)
    require(state != "failure", "Approval pending")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Never log private event records, credentials or API responses.
        raise SystemExit("Receipt rejected or unconfirmed. Verify the current subject and owner record.") from None
