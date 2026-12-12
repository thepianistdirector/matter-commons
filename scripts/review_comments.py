"""Default-branch review reader. Adapted from Build Commons 83ac4e327a24."""

import base64
import hashlib
import re
import subprocess
from pathlib import Path
from urllib.parse import quote

from review_bound import (ASTRA, CURRENT, MODELS, OPUS, REPO, RUNS, WORKFLOW,
                          current_ci, decode, digest, identity, require, string)

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / ".github/grouped-reviews.json"
MARKER = "<!-- review-bound v1 -->"
MODE = "neon-quota-outage"
MISSING = "Need two independent cross-family approvals"
# Earlier rounds are immutable history, never a source of current votes.
PRIOR = {
    24: [("c706f3a8351ee77d44a3ce210634e7685fddfd51", "APPROVE"),
         ("c88d779fd02dc6c5dae05f7ab216340ed555a138", "APPROVE")],
    26: [("262e572fef103ca166392930d903b4b3ca6a7513", "NEEDS_EVIDENCE"),
         ("25f8ef78992af8a693a2cb485b83a8f935a2a82b", "APPROVE")],
}


def family(model, effort):
    return identity(dict(model=model, effort=effort), decode(MODELS.read_text()))


def declaration(pr, owner):
    def values(label):
        return [line[len(label):].strip() for line in (pr["body"] or "").splitlines()
                if line.startswith(label)]

    names, efforts = values("Built-by:"), values("Built-by-effort:")
    if pr["user"]["id"] != owner["id"]:
        require(not names and not efforts)
        return {"author_model": "external"}
    require(len(names) == len(efforts) == 1)
    family(names[0], efforts[0])
    return dict(author_model=names[0], author_effort=efforts[0])


def pages(api, path):
    for page in range(1, 101):
        batch = api(f"{path}per_page=100&page={page}")
        require(type(batch) is list)
        yield from batch
        if len(batch) < 100:
            return
    raise ValueError("Incomplete listing")


def records(api, number, owner):
    result = {}
    for item in pages(api, f"issues/{number}/comments?"):
        user = item.get("user") or {}
        if user.get("id") != owner["id"] or user["login"].lower() != owner["login"].lower():
            continue
        body = (item["body"] or "").strip()
        if not body.startswith(MARKER):
            continue
        key = item["id"]
        require(type(key) is int and key > 0 and key not in result)
        require(item["created_at"] and item["updated_at"] == item["created_at"])
        block = re.fullmatch(re.escape(MARKER) + r"\s*```json\s+(.*?)\s*```", body, re.S)
        require(block and "```" not in block[1])
        row = decode(block[1])
        require(type(row) is dict)
        result[key] = row
    return dict(sorted(result.items()))


def branch(api, ref):
    value = api("git/ref/heads/" + quote(ref, safe="/"))["object"]["sha"]
    digest(value, 40)
    return value


def binding(pr, repo, tip, api):
    require(repo["full_name"] == REPO and repo["owner"]["type"] == "User")
    require(pr["base"]["repo"]["id"] == pr["head"]["repo"]["id"] == repo["id"])
    require(branch(api, repo["default_branch"]) == tip)
    target = branch(api, pr["base"]["ref"])
    head = pr["head"]["sha"]
    digest(head, 40)
    base = api(f"compare/{target}...{head}")["merge_base_commit"]["sha"]
    digest(base, 40)
    current_ci(api, dict(head=head, base=target, pr=pr["number"]))
    return dict(**declaration(pr, repo["owner"]), head_sha=head, base_sha=base,
                target_sha=target, pr_body_sha256=hashlib.sha256((pr["body"] or "").strip().encode()).hexdigest())


def bound(row, subject):
    return (all(row.get(k) == value for k, value in subject.items())
            and ("author_effort" in row) == ("author_effort" in subject)
            and type(row.get("round")) is int and 1 <= row["round"] <= 3)


def corrected_ci(api, final, parent):
    head = final["head_sha"]
    string(final["checks"])
    run_id = final["check_run_id"]
    require(type(run_id) is int and run_id > 0 and final["reviewed_parent"] == parent)
    commit = api("commits/" + head)
    require(commit["sha"] == head and [p["sha"] for p in commit["parents"]] == [parent])
    run = api(f"actions/runs/{run_id}")
    require(run["id"] == run_id and run["path"] == ".github/workflows/ci.yml"
            and run["repository"]["full_name"] == run["head_repository"]["full_name"] == REPO
            and run["event"] == "pull_request" and run["head_sha"] == head
            and run["status"] == "completed" and run["conclusion"] == "success")
    require(any(p["number"] == final["pull_number"] and p["head"]["sha"] == head
                and p["base"]["sha"] == final["target_sha"] for p in run["pull_requests"]))


def archived(rows, subject, number, archive, api):
    """Verify the entire sequence. An intervening objection cannot be skipped."""
    require(number in (23, 24, 26, 27) and archive.get("repository") == REPO)
    pin = archive["pulls"][str(number)]
    final_id = max(rows)
    final = rows[final_id]
    require(bound(final, subject) and subject["author_model"] == ASTRA
            and final["repo"] == REPO and type(final["pull_number"]) is int
            and final["pull_number"] == number and "reviewer_model" not in final
            and final["mode"] == MODE and final["round"] == pin["round"] == 3
            and pin["candidate"] == subject["head_sha"] and pin["base"] == subject["base_sha"]
            and final["evidence_sha256"] == pin["digest"]
            and final["quota_evidence_sha256"] == archive["quotaEvidence"])
    digest(pin["digest"])
    digest(archive["quotaEvidence"])
    fixed = number in PRIOR
    if fixed:
        require(final["kind"] == "builder_correction" and final["verdict"] == "BUILDER_FIXED")
        steps = final["rounds"]
        require(type(steps) is list and len(steps) == 3)
    else:
        require(final["kind"] == "grouped_review" and final["verdict"] == "RECORDED")
        require(pin["astra"] == "CLEAR")
        steps = [final]

    refs, findings, sources = [], set(), {pin["digest"], archive["quotaEvidence"]}
    require(len(sources) == 2 and pin["opus"] == "APPROVE")
    previous = None
    for i, step in enumerate(steps, 1 if fixed else 3):
        require(type(step["round"]) is int and step["round"] == i)
        head, base = step["head_sha"], step["base_sha"]
        digest(head, 40)
        digest(base, 40)
        if i == 3:
            require(head == pin["reviewed"] and base == pin["base"])
            outcomes = (pin["opus"], pin["astra"])
        else:
            expected, verdict = PRIOR[number][i - 1]
            require(head == expected)
            outcomes = (verdict, "FINDINGS")
        require(api(f"compare/{subject['target_sha']}...{head}")["merge_base_commit"]["sha"] == base)
        if previous:
            require(api(f"compare/{previous}...{head}")["status"] == "ahead")
        previous = head
        for key, model, source, expected in (
            ("technical", OPUS, "opus", outcomes[0]), ("supplementary", ASTRA, "astra", outcomes[1])
        ):
            ref = step[key]
            require(type(ref) is int and ref < final_id)
            refs.append(ref)
            vote = rows[ref]
            require(vote["reviewer_model"] == model and vote["verdict"] == expected
                    and expected in ("APPROVE", "NEEDS_EVIDENCE", "FINDINGS", "CLEAR"))
            family(model, vote["effort"])
            require(vote["effort"] == "high" and vote["author_model"] == ASTRA
                    and vote["author_effort"] == subject["author_effort"])
            require(type(vote["round"]) is int and vote["round"] == i
                    and vote["head_sha"] == head and vote["base_sha"] == base)
            # Two matching assertions cannot establish the original description.
            original = pin["body_sha256_by_head"][head] if fixed else subject["pr_body_sha256"]
            digest(original)
            require(vote["pr_body_sha256"] == original)
            if i == 3:
                require(vote["evidence_sha256"] == pin["digest"])
            receipt = vote["review_id"]
            digest(receipt)
            require(receipt == archive["sources"][str(i)][source] and receipt not in sources)
            sources.add(receipt)
            ids = vote["findings"]
            require(type(ids) is list and bool(ids) == (expected in ("FINDINGS", "NEEDS_EVIDENCE")))
            for finding in ids:
                string(finding)
                findings.add(finding)
    require(refs + [final_id] == list(rows))
    if fixed:
        require(pin["astra"] == "FINDINGS" and type(final["fixes"]) is list and final["fixes"])
        for fix in final["fixes"]:
            require(set(fix) == {"id", "finding", "correction", "test", "before", "after"})
            for key in ("finding", "correction", "test", "before", "after"):
                string(fix[key])
            before, after = fix["before"].strip(), fix["after"].strip()
            require(re.match(r"^(FAIL|[1-9][0-9]* failed)\b", before))
            require(re.match(r"^(PASS|[1-9][0-9]* passed)\b", after))
            require(not re.search(r"\b(fail(?:ed|ure)?|error[s]?|unverified)\b", after, re.I))
            require(fix["id"] in findings)
            findings.remove(fix["id"])
        require(not findings)
        corrected_ci(api, final, previous)
    return "Verified historical correction" if fixed else "Verified historical pair"


def decision(rows, subject, number, archive, api, withdrawn=0):
    votes = {}
    for key, row in rows.items():
        if row.get("verdict") == "BUILDER_FIXED" and row.get("head_sha") == subject["head_sha"]:
            require(row.get("mode") == MODE and row.get("kind") == "builder_correction")
            if key != max(rows):
                archived({k: v for k, v in rows.items() if k <= key}, subject, number, archive, api)
        if row.get("head_sha") != subject["head_sha"]:
            if not re.fullmatch("[0-9a-f]{40}", row.get("head_sha") or ""):
                votes.clear()
            continue
        if "mode" in row:
            votes.clear()
            continue
        model = row.get("reviewer_model")
        provider = CURRENT.get(model)
        if not provider:
            votes.clear()
            continue
        votes.pop(provider, None)
        if (provider == CURRENT.get(subject["author_model"]) or not bound(row, subject)
                or row.get("verdict") != "APPROVE" or row.get("findings", [])):
            continue
        family(model, row["effort"])
        digest(row["evidence_sha256"])
        if key > withdrawn:
            votes[provider] = row["evidence_sha256"]
    if rows and rows[max(rows)].get("mode") == MODE:
        require(not withdrawn)
        return archived(rows, subject, number, archive, api)
    if len(set(votes.values())) >= 2:
        return "Two independent approvals"
    return MISSING


def stamp(number, subject):
    return f"PR {number} {subject['pr_body_sha256'][:20]} {subject['target_sha'][:16]}"


def withdrawal(event, owner, number):
    if event.get("action") not in ("edited", "deleted"):
        return None
    comment = event["comment"]
    original = event.get("changes", {}).get("body", {}).get("from", comment["body"])
    if comment["user"]["id"] == owner["id"] and original.lstrip().startswith(MARKER):
        key = comment["id"]
        require(type(key) is int and key > 0)
        return f"PR {number} withdrawn through comment {key}"


def withdrawn_through(api, head, number):
    """Append-only failures can invalidate old votes, never confer approval."""
    prefix = f"PR {number} withdrawn through comment "
    cutoff = 0
    for status in pages(api, f"commits/{head}/statuses?"):
        if status["context"] != "review-bound" or status["state"] != "failure":
            continue
        description = status["description"] or ""
        if description.startswith(prefix):
            key = description[len(prefix):]
            require(re.fullmatch("[1-9][0-9]*", key))
            cutoff = max(cutoff, int(key))
    return cutoff


def verify(event, trusted, api, post, run_id, archive):
    repo = event["repository"]
    require(repo["full_name"] == REPO and repo["owner"]["login"].lower() == REPO.split("/")[0])
    if "workflow_run" in event:
        run = event["workflow_run"]
        if run["event"] != "pull_request":
            return
        matches = [p for p in pages(api, "pulls?state=open&") if p["head"]["sha"] == run["head_sha"]]
        if not matches:
            return
        number = matches[0]["number"]
    else:
        require("pull_request" in event["issue"])
        number = event["issue"]["number"]
    require(type(number) is int and number > 0)
    path = f"pulls/{number}"
    pr = api(path)
    head = pr["head"]["sha"]
    digest(head, 40)
    if pr["state"] != "open" or pr["merged"] or event.get("workflow_run", {}).get("head_sha", head) != head:
        return

    def publish(state, message):
        data = dict(context="review-bound", state=state, description=message, target_url=RUNS + run_id)
        response = post(head, data)
        require(all(response.get(k) == v for k, v in data.items()), "Unconfirmed review status")
        return state

    def check_pr(current):
        require(current["number"] == number and current["state"] == "open"
                and not current["merged"] and current["head"]["sha"] == head)
        require(current["body"] == pr["body"] and current["base"]["ref"] == pr["base"]["ref"]
                and current["user"]["id"] == pr["user"]["id"])

    def snapshot(current):
        check_pr(current)
        matches = [p["number"] for p in pages(api, "pulls?state=open&") if p["head"]["sha"] == head]
        require(matches == [number])
        rows = records(api, number, repo["owner"])
        cutoff = withdrawn_through(api, head, number)
        subject = binding(current, repo, trusted, api)
        return subject, rows, cutoff

    try:
        removed = withdrawal(event, repo["owner"], number)
    except (KeyError, ValueError, TypeError, AttributeError):
        return publish("failure", "Unverified comment event")
    if removed:
        # Record the event even if CI or the remaining comments are unreadable.
        return publish("failure", removed)
    try:
        subject, rows, cutoff = original = snapshot(pr)
        verdict = decision(rows, subject, number, archive, api, cutoff)
        require(snapshot(api(path)) == original)
        check_pr(api(path))
        message = verdict + " " + stamp(number, subject)
    except (KeyError, ValueError, TypeError, IndexError, AttributeError, RuntimeError,
            OSError, subprocess.SubprocessError):
        return publish("failure", "Unverified review evidence or CI")
    if verdict == MISSING:
        return publish("failure", message)

    try:
        publish("success", message)
        require(snapshot(api(path)) == original)
        require(decision(rows, subject, number, archive, api, cutoff) == verdict)
        check_pr(api(path))
    except Exception:
        # Even a lost POST response can leave a green status on the old head.
        return publish("failure", "Review status or evidence changed during publication")
    return "success"


def launch(args, api):
    """Read-only preflight for the actual public comment channel."""
    require(len(args) == 4 and re.fullmatch("[1-9][0-9]*", args[0]))
    number = int(args[0])
    repo = api("")
    require(api("user")["id"] == repo["owner"]["id"] and repo["permissions"]["push"] is True)
    tip = branch(api, repo["default_branch"])
    workflow = api("actions/workflows/review-bound.yml")
    require(workflow["state"] == "active" and workflow["path"] == WORKFLOW)
    for file in (WORKFLOW, ".github/workflows/review-metadata.yml", "scripts/review_bound.py",
                 "scripts/review_comments.py", ".github/review-models.json", ".github/grouped-reviews.json"):
        remote = api(f"contents/{file}?ref={tip}")
        require((ROOT / file).read_bytes() == base64.b64decode(remote["content"]))
    path = f"pulls/{number}"
    pr = api(path)
    require(pr["state"] == "open" and not pr["locked"] and not pr["merged"])
    subject = binding(pr, repo, tip, api)
    expected = subject["author_model"]
    if expected != "external":
        expected += "@" + subject["author_effort"]
    require(args[1] == expected)
    providers = {CURRENT.get(subject["author_model"], "external")}
    for value in args[2:]:
        model, effort = value.split("@")
        providers.add(family(model, effort))
    require(len(providers) == 3 and isinstance(api(f"issues/{number}/comments?per_page=1"), list))
    statuses = api(f"commits/{subject['head_sha']}/statuses?per_page=100")
    latest = next((s for s in statuses if s["context"] == "review-bound"), None)
    require(latest and latest["creator"]["login"] == "github-actions[bot]")
    match = re.fullmatch(re.escape(RUNS) + "([1-9][0-9]*)", latest["target_url"] or "")
    require(match and latest["description"].endswith(stamp(number, subject)))
    require(latest["state"] == "success" or (latest["state"] == "failure"
            and latest["description"].startswith(MISSING)))
    run = api("actions/runs/" + match[1])
    require(run["path"] == WORKFLOW and run["workflow_id"] == workflow["id"]
            and run["event"] in ("issue_comment", "workflow_run")
            and run["head_sha"] == tip and run["status"] == "completed"
            and run["conclusion"] == latest["state"])
    current = api(path)
    require(current["body"] == pr["body"] and current["state"] == "open" and not current["locked"]
            and current["user"]["id"] == pr["user"]["id"] and current["base"]["ref"] == pr["base"]["ref"]
            and binding(current, repo, tip, api) == subject)
    return subject["head_sha"]
