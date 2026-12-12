"""Synthetic receipts exercise policy only. No GitHub writes or model calls."""

import json
import runpy
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "scripts/review_bound.py"
FLOW = ROOT / ".github/workflows/review-bound.yml"
HEAD, BASE, FORK, TRUST = (c * 40 for c in "abcd")
SUBJECT = dict(pr=9, head=HEAD, base=BASE, merge_base=FORK, author_id=11, policy=TRUST)
ASTRA, OPUS, NEON = "gpt-6.3-astra", "claude-opus-5-5", "gemini-4-neon"


def identity(model):
    return dict(model=model, effort="high")


def record(mode="APPROVALS"):
    r = dict(mode=mode, subject=SUBJECT.copy(), author=identity(ASTRA),
             author_evidence="f" * 64)
    if mode == "PREFLIGHT":
        return dict(r, reviewers=[identity(OPUS), identity(NEON)])
    r["approvals"] = [dict(**identity(model), subject=SUBJECT.copy(),
                           verdict="APPROVE", evidence=str(i) * 64)
                      for i, model in enumerate([OPUS, NEON], 1)]
    if mode == "BUILDER_FIXED":
        r.update(rounds=[], fixes=[])
        for i in (1, 2, 3):
            old = str(i) * 40
            finding = f"case-{i}"
            r["rounds"].append(dict(
                number=i, head=old, base=BASE, merge_base=FORK,
                evidence=str(i + 2) * 64,
                opus=dict(**identity(OPUS), verdict="NEEDS_EVIDENCE", findings=[finding]),
                astra=dict(**identity(ASTRA), verdict="FINDINGS", findings=[finding])))
            r["fixes"].append(dict(
                round=i, finding=finding, correction="Check the accepted revision",
                test="pytest tests/test_organizer.py", evidence=str(i + 5) * 64,
                before=dict(sha=old, result="FAIL"), after=dict(sha=HEAD, result="PASS")))
    return r


@pytest.fixture
def policy():
    return runpy.run_path(str(POLICY))


def check(policy, r):
    return policy["evaluate"](r, SUBJECT, lambda *args: True)


def test_trusted_trigger_and_no_candidate_checkout():
    text = FLOW.read_text()
    assert "repository_dispatch:" in text and "pull_request_target" not in text
    assert "github.event.pull_request" not in text and "github.sha" in text
    assert "persist-credentials: false" in text and "statuses: write" in text
    assert "contents: write" not in text and "python3 -I scripts/review_bound.py" in text
    assert "pull_request:" in (ROOT / ".github/workflows/ci.yml").read_text()


def test_two_independent_approvals_and_preflight(policy):
    assert check(policy, record()) == "approved"
    assert check(policy, record("PREFLIGHT")) == "prepared"
    signed = record()
    signed["author"]["effort"] = "xhigh"
    assert check(policy, signed) == "approved"
    signed["author"] = identity(OPUS)
    signed["approvals"][0].update(identity(ASTRA))
    assert check(policy, signed) == "approved"


@pytest.mark.parametrize("key", SUBJECT)
def test_current_subject_and_each_vote_are_bound(policy, key):
    for dest in ("subject", "vote"):
        r = record()
        binding = r["subject"] if dest == "subject" else r["approvals"][0]["subject"]
        binding[key] = 1 if key in ("pr", "author_id") else "9" * 40
        with pytest.raises(ValueError):
            check(policy, r)


@pytest.mark.parametrize("model", ["gpt-6.2-astra", "gpt-6.3", "GPT-6.3-ASTRA", "unknown",
                                   "gemini-4-neon-medium", "OpenAI Codex"])
def test_preserve_but_never_upgrade_historical_or_unverified_authors(policy, model):
    r = record()
    r["author"]["model"] = model
    with pytest.raises(ValueError):
        check(policy, r)
    assert r["author"]["model"] == model


@pytest.mark.parametrize("bad", ["low", "medium", "", None, True, "HIGH", "high-ish"])
def test_strict_effort(policy, bad):
    for actor in ("author", "reviewer"):
        r = record()
        (r["author"] if actor == "author" else r["approvals"][0])["effort"] = bad
        with pytest.raises(ValueError):
            check(policy, r)


def test_missing_partial_duplicate_self_and_unsupported_votes(policy):
    for change in [
        lambda r: r.pop("author_evidence"),
        lambda r: r.update(approvals=[]),
        lambda r: r["approvals"].pop(),
        lambda r: r["approvals"][1].update(model=ASTRA),
        lambda r: r["approvals"][0].update(model="gemini-4-neon-high"),
        lambda r: r["approvals"][0].update(verdict="CLEAR"),
        lambda r: r["approvals"][1].update(evidence="1" * 64),
        lambda r: r.update(override=True),
        lambda r: r.update(mode="APPROVE"),
        lambda r: r.update(author={"model": ASTRA}),
        lambda r: r["approvals"][1].update(evidence="short"),
    ]:
        r = record()
        change(r)
        with pytest.raises(ValueError):
            check(policy, r)


def test_three_round_evidence_never_votes_for_its_builder(policy):
    r = record("BUILDER_FIXED")
    assert check(policy, r) == "fixed-approved"
    r["approvals"] = []
    assert check(policy, r) == "fixed-pending"
    r["rounds"][0]["opus"].update(verdict="CHANGES")
    r["rounds"][1]["opus"].update(verdict="APPROVE", findings=[])
    assert check(policy, r) == "fixed-pending"
    with pytest.raises(ValueError):
        policy["evaluate"](r, SUBJECT, lambda *args: False)


def test_incomplete_or_relabelled_history_blocks(policy):
    for change in [
        lambda r: r["rounds"].pop(),
        lambda r: r["rounds"].append(r["rounds"][-1]),
        lambda r: r["rounds"][1].update(number=1),
        lambda r: r["rounds"][0]["opus"].update(model=ASTRA),
        lambda r: r["rounds"][2]["astra"].update(verdict="UNVERIFIED"),
        lambda r: r["rounds"][0]["opus"].update(findings=[]),
        lambda r: r["rounds"][1]["astra"].update(effort="low"),
        lambda r: r["rounds"][1]["astra"].update(verdict="APPROVE"),
        lambda r: r["fixes"].pop(),
        lambda r: r["fixes"][1].update(correction=""),
        lambda r: r["fixes"][0].update(test=""),
        lambda r: r["fixes"][0]["before"].update(result="PASS"),
        lambda r: r["fixes"][1]["after"].update(sha=BASE),
        lambda r: r["rounds"][2].update(head=HEAD),
    ]:
        r = record("BUILDER_FIXED")
        change(r)
        with pytest.raises(ValueError):
            check(policy, r)


def source():
    owner = dict(id=31, type="User")
    return dict(action="review-bound-v1", sender=owner.copy(), client_payload={"receipt": record()},
                repository=dict(id=33, owner=owner, default_branch="main",
                                full_name="thepianistdirector/matter-commons"))


def fake_api(path):
    if path == "pulls/9":
        return dict(number=9, state="open", user=dict(id=11),
                    head=dict(sha=HEAD, repo=dict(id=33)), base=dict(sha=BASE, ref="topic", repo=dict(id=33)),
                    body="irrelevant", draft=True)
    if path == "git/ref/heads/main":
        return {"object": {"sha": TRUST}}
    if path == "git/ref/heads/topic":
        return {"object": {"sha": BASE}}
    if path == f"compare/{BASE}...{HEAD}":
        return {"merge_base_commit": {"sha": FORK}}
    if path == "actions/workflows/review-bound.yml":
        return dict(state="active", path=".github/workflows/review-bound.yml")
    if path.startswith("actions/workflows/ci.yml/runs?"):
        link = dict(number=9, head={"sha": HEAD}, base={"sha": BASE})
        return {"workflow_runs": [dict(head_sha=HEAD, status="completed", conclusion="success",
                                        event="pull_request", pull_requests=[link])]}
    raise AssertionError(path)


def test_live_reader_binds_owner_event_head_base_policy_and_ci(policy):
    decide = policy["decide"]
    event = source()
    assert decide(event, "31", TRUST, fake_api) == ("approved", SUBJECT)
    for change in [
        lambda e: e["sender"].update(id=90),
        lambda e: e["repository"].update(full_name="other/repo"),
        lambda e: e.update(action="issue_comment"),
        lambda e: e.update(client_payload={}),
    ]:
        bad = deepcopy(event)
        change(bad)
        with pytest.raises(ValueError):
            decide(bad, "31", TRUST, fake_api)
    with pytest.raises(ValueError):
        decide(event, "90", TRUST, fake_api)

    for route, change in [
        ("pulls/", lambda x: x["head"].update(sha=FORK)),
        ("pulls/", lambda x: x["user"].update(id=99)),
        ("pulls/", lambda x: x["head"]["repo"].update(id=89)),
        ("git/ref/heads/main", lambda x: x["object"].update(sha=FORK)),
        ("git/ref/heads/topic", lambda x: x["object"].update(sha=FORK)),
        ("compare/", lambda x: x["merge_base_commit"].update(sha=HEAD)),
        ("actions/workflows/review-", lambda x: x.update(state="disabled_manually")),
        ("actions/workflows/ci.", lambda x: x["workflow_runs"][0].update(conclusion="failure")),
        ("actions/workflows/ci.", lambda x: x["workflow_runs"][0]["pull_requests"][0]["base"].update(sha=HEAD)),
    ]:
        def api(path):
            result = fake_api(path)
            if path.startswith(route):
                change(result)
            return result

        with pytest.raises(ValueError):
            decide(event, "31", TRUST, api)


def test_preflight_fails_on_missing_consumer_or_model_and_never_grants_success(policy):
    event = source()
    plan = record("PREFLIGHT")
    event["client_payload"]["receipt"] = plan
    decide = policy["decide"]
    assert decide(event, "31", TRUST, fake_api)[0] == "prepared"
    assert policy["STATES"]["prepared"] == policy["STATES"]["fixed-pending"] == "pending"
    plan["reviewers"][1]["model"] = "unknown"
    with pytest.raises(ValueError):
        decide(event, "31", TRUST, fake_api)
    with pytest.raises(ValueError):
        policy["decode"]('{"receipt": 1, "receipt": 2}')


def test_preflight_needs_confirmed_receipt_and_live_generation(policy):
    event = source()
    event["client_payload"]["receipt"] = record("PREFLIGHT")
    writes = []

    def post(head, status):
        writes.append((head, status))
        return status

    run = policy["consume"]
    assert run(event, "31", TRUST, fake_api, post) == "prepared"
    assert writes[0][0] == HEAD and writes[0][1]["state"] == "pending"
    with pytest.raises(ValueError):
        run(event, "31", TRUST, fake_api, lambda *args: {})
    with pytest.raises(ValueError):
        run(event, "32", TRUST, fake_api, post)
    assert len(writes) == 1


def test_moved_base_cannot_leave_a_success_status(policy):
    writes = []

    def api(path):
        data = fake_api(path)
        if path == "git/ref/heads/topic" and writes:
            data["object"]["sha"] = FORK
        return data

    def post(head, status):
        writes.append(status["state"])
        return status

    with pytest.raises(ValueError):
        policy["consume"](source(), "31", TRUST, api, post)
    assert writes[-1] == "failure"


def test_grouped_preflight_supports_supplementary_same_family_without_a_vote(policy):
    r = record("PREFLIGHT")
    r["reviewers"][1] = identity(ASTRA)
    assert check(policy, r) == "prepared"
    r["reviewers"][1] = identity(OPUS)
    with pytest.raises(ValueError):
        check(policy, r)


def test_launch_check_requires_a_matching_owner_run_and_pending_plan(policy):
    event = source()
    plan = record("PREFLIGHT")
    event["client_payload"]["receipt"] = plan
    statuses = []
    run = dict(event="repository_dispatch", head_sha=TRUST, actor={"id": 31},
               path=".github/workflows/review-bound.yml", status="completed", conclusion="success")

    def api(path):
        if path == "":
            return event["repository"]
        if path == f"commits/{HEAD}/statuses":
            return statuses
        if path == "actions/runs/51":
            return run
        return fake_api(path)

    def post(head, status):
        statuses.append(status)
        return status

    launch = policy["preflight"]
    with pytest.raises(ValueError):
        launch(plan, api)
    policy["consume"](event, "31", TRUST, api, post, run_id="51")
    assert launch(plan, api) == SUBJECT
    for key, value in [("actor", {"id": 9}), ("head_sha", BASE), ("conclusion", "failure"),
                       ("event", "pull_request"), ("path", ".github/workflows/ci.yml")]:
        saved = run[key]
        run[key] = value
        with pytest.raises(ValueError):
            launch(plan, api)
        run[key] = saved
    plan["reviewers"][1] = identity(ASTRA)
    with pytest.raises(ValueError):
        launch(plan, api)


def test_exact_effort_and_subject_in_preflight_plan(policy):
    plan = record("PREFLIGHT")
    plan["reviewers"][0]["effort"] = "medium"
    with pytest.raises(ValueError):
        check(policy, plan)
    plan = record("PREFLIGHT")
    plan["subject"]["pr"] = True
    with pytest.raises(ValueError):
        check(policy, plan)


def test_final_history_requires_a_real_commit_chain_and_owner_attestation(policy):
    event = source()
    event["client_payload"]["receipt"] = record("BUILDER_FIXED")
    calls = []

    def api(path):
        if path.startswith("compare/") and path != f"compare/{BASE}...{HEAD}":
            left, right = path.removeprefix("compare/").split("...")
            calls.append((left, right))
            ancestor = FORK if left == BASE and right != BASE else left
            return {"merge_base_commit": {"sha": ancestor}}
        return fake_api(path)

    assert policy["decide"](event, "31", TRUST, api)[0] == "fixed-approved"
    assert ("3" * 40, HEAD) in calls
    event["client_payload"]["receipt"]["rounds"][0]["merge_base"] = HEAD
    with pytest.raises(ValueError):
        policy["decide"](event, "31", TRUST, api)


def test_self_family_grouped_result_never_satisfies_approvals(policy):
    r = record("BUILDER_FIXED")
    r["approvals"][1].update(identity(ASTRA))
    with pytest.raises(ValueError):
        check(policy, r)
    r["approvals"][1].update(identity(NEON))
    r["approvals"][0]["subject"]["merge_base"] = BASE
    with pytest.raises(ValueError):
        check(policy, r)


def test_unknown_identity_cannot_be_inferred_from_a_pull_description(policy):
    event = source()
    event["client_payload"]["receipt"]["author"] = {"model": "unknown", "effort": "high"}

    def api(path):
        data = fake_api(path)
        if path.startswith("pulls/"):
            data["body"] = "Built-by: gpt-6.3-astra (high)"
        return data

    with pytest.raises(ValueError):
        policy["decide"](event, "31", TRUST, api)
