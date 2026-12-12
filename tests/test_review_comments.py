"""Offline GitHub fixtures. No live review records or writes."""

import base64
import hashlib
import json
import runpy
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SHA = "a"*40
REPO = "thepianistdirector/matter-commons"
OWNER = {"id": 4, "login": "thepianistdirector", "type": "User"}
PROJECT = dict(full_name=REPO, owner=OWNER, id=1, default_branch="main", permissions={"push": True})
OPUS, ASTRA, NEON = "claude-opus-5-5", "gpt-6.3-astra", "gemini-4-neon"
BODY = f"Built-by: {ASTRA}\nBuilt-by-effort: high"
MARKER = "<!-- review-bound v1 -->"


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return runpy.run_path(str(ROOT / "scripts/review_comments.py"))


class Fixture:
    def __init__(self, number=23):
        self.archive = json.loads((ROOT / ".github/grouped-reviews.json").read_text())
        self.number = number
        self.pin = pin = self.archive["pulls"][str(number)]
        self.base, self.head = pin["base"], pin["candidate"]
        self.prior = {
            24: [("c706f3a8351ee77d44a3ce210634e7685fddfd51", "e11457136895b56a9f31a33376b28ca63500e0ca"),
                 ("c88d779fd02dc6c5dae05f7ab216340ed555a138", "3f792ceb8805ef525d282f5a45b8cf11b62cdaf6")],
            26: [("262e572fef103ca166392930d903b4b3ca6a7513", self.base),
                 ("25f8ef78992af8a693a2cb485b83a8f935a2a82b", self.base)],
        }.get(number, [])
        # Synthetic originals stand in for privately verified historical pins.
        if self.prior:
            pin["body_sha256_by_head"] = {
                head: hashlib.sha256(f"original {head}".encode()).hexdigest()
                for head, _ in self.prior + [(pin["reviewed"], self.base)]
            }
        self.pr = dict(number=number, state="open", merged=False, locked=False, user=OWNER.copy(),
                       head=dict(sha=self.head, repo=PROJECT), body=BODY,
                       base=dict(sha=self.base, ref="target", repo=PROJECT))
        self.event = dict(repository=PROJECT, issue={"number": number, "pull_request": {}}, action="created")
        link = dict(number=number, head=dict(sha=self.head), base=dict(sha=self.base))
        self.run = dict(id=91, event="pull_request", head_sha=self.head, conclusion="success",
                        status="completed", path=".github/workflows/ci.yml", pull_requests=[link],
                        head_repository=PROJECT, repository=PROJECT)
        self.commit = dict(sha=self.head, parents=[dict(sha=pin["reviewed"])])
        self.writes, self.rows, self.comments = [], [], []
        self.others = []
        self.statuses = []

    def api(self, path):
        if path.startswith("contents/"):
            file, ref = path[9:].split("?ref=")
            assert ref == SHA
            return dict(content=base64.b64encode((ROOT / file).read_bytes()).decode())
        if path.startswith("compare/"):
            left, right = path[8:].split("...")
            ancestor = dict(self.prior).get(right, left) if left == self.base else left
            return dict(status="ahead", merge_base_commit=dict(sha=ancestor))
        if path.startswith("actions/workflows/ci.yml/runs?"):
            return {"workflow_runs": [self.run]}
        if path.startswith(f"commits/{self.head}/statuses?per_page=100"):
            page = int(path.split("&page=")[1]) if "&page=" in path else 1
            return self.statuses[(page - 1)*100:page*100]
        if path.startswith("issues/"):
            return self.comments
        if path.startswith("pulls?"):
            return [self.pr, *self.others]
        if path.startswith("pulls/"):
            return deepcopy(self.pr)
        return {"": PROJECT, "user": OWNER, "git/ref/heads/main": {"object": {"sha": SHA}},
                "git/ref/heads/target": {"object": {"sha": self.base}},
                "actions/workflows/review-bound.yml": dict(state="active", id=32, path=".github/workflows/review-bound.yml"),
                "actions/runs/91": self.run, "commits/" + self.head: self.commit}[path]

    def record(self, **extra):
        common = dict(head_sha=self.head, base_sha=self.base, round=3, author_model=ASTRA,
                      author_effort="high", pr_body_sha256=hashlib.sha256(self.pr["body"].strip().encode()).hexdigest())
        self.rows.append({**common, **extra})
        return len(self.rows)

    def pair(self):
        steps, findings = [], []
        fixed = self.pin["candidate"] != self.pin["reviewed"]
        for i in ([1, 2, 3] if fixed else [3]):
            source = self.archive["sources"][str(i)]
            head, base = (self.pin["reviewed"], self.base) if i == 3 else self.prior[i-1]
            step = dict(round=i, head_sha=head, base_sha=base)
            for role, model, tag in [("technical", OPUS, "opus"), ("supplementary", ASTRA, "astra")]:
                verdict = self.pin[tag] if i == 3 else ("FINDINGS" if tag == "astra" else
                                                       "NEEDS_EVIDENCE" if i == 1 and self.number == 26 else "APPROVE")
                ids = [] if verdict in ("APPROVE", "CLEAR") else [role+str(i)]
                findings.extend(ids)
                ref = self.record(round=i, head_sha=head, base_sha=base, reviewer_model=model, effort="high", verdict=verdict,
                                  review_id=source[tag], findings=ids, evidence_sha256=self.pin["digest"])
                if fixed:
                    self.rows[-1]["pr_body_sha256"] = self.pin["body_sha256_by_head"][head]
                step[role] = ref
            steps.append(step)
        final = dict(repo=REPO, pull_number=self.pr["number"], target_sha=self.base,
                     evidence_sha256=self.pin["digest"], quota_evidence_sha256=self.archive["quotaEvidence"],
                     mode="neon-quota-outage")
        if fixed:
            fixes = [dict(id=x, finding="Invalid bound accepted", correction="Check finite values",
                          test="pytest tests/test_spec_schema.py", before="12 failed", after="34 passed")
                     for x in findings]
            self.record(**final, verdict="BUILDER_FIXED", kind="builder_correction", rounds=steps,
                        fixes=fixes, reviewed_parent=self.pin["reviewed"], checks="pytest", check_run_id=91)
        else:
            self.record(**final, verdict="RECORDED", kind="grouped_review", technical=1, supplementary=2)
        return self

    def render(self):
        self.comments = [dict(id=i, user=OWNER, created_at="2026-12-12", updated_at="2026-12-12",
                              body=MARKER+"\n```json\n"+json.dumps(row)+"\n```")
                         for i, row in enumerate(self.rows, 1)]

    def decide(self, gate, render=True):
        if render:
            self.render()
        self.writes = []

        def post(head, data):
            assert head == self.head and data["context"] == "review-bound"
            self.writes.append(data)
            return data

        gate["verify"](self.event, SHA, self.api, post, "81", self.archive)
        assert len(self.writes) == 1
        return self.writes[0]["state"]


def test_trusted_notification():
    flow = (ROOT / ".github/workflows/review-bound.yml").read_text()
    assert "issue_comment:" in flow and "workflow_run:" in flow
    assert "pull_request_target" not in flow and "download-artifact" not in flow
    meta = (ROOT / ".github/workflows/review-metadata.yml").read_text()
    assert "permissions: {}" in meta and "checkout" not in meta


@pytest.mark.parametrize("number", [23, 24, 26, 27])
def test_verified_archive(gate, number):
    f = Fixture(number).pair()
    assert f.decide(gate) == "success"
    f.archive = {}
    assert f.decide(gate) == "failure"


@pytest.mark.parametrize("fault", [
    lambda f: f.rows.clear(), lambda f: f.rows.pop(0),
    lambda f: f.rows[0].update(effort="medium"), lambda f: f.rows[0].update(round=True),
    lambda f: f.rows[1].update(verdict="APPROVE"), lambda f: f.rows[1].update(verdict="UNVERIFIED"),
    lambda f: f.rows[0].update(findings=["open"]), lambda f: f.rows[0].update(reviewer_model=ASTRA),
    lambda f: f.rows[1].update(review_id="f"*64), lambda f: f.rows[-1].update(target_sha=SHA),
    lambda f: f.rows[-1].update(quota_evidence_sha256="a"*64),
    lambda f: f.pr.update(body=BODY+" changed"), lambda f: f.pr.update(number=36),
    lambda f: f.pr["user"].update(id=12), lambda f: f.others.append(f.pr),
    lambda f: f.pin.update(candidate=SHA), lambda f: f.pin.update(base=SHA),
    lambda f: f.rows[-1].update(evidence_sha256="a"*16),
    lambda f: f.rows[0].update(head_sha=SHA), lambda f: f.rows[0].update(author_model="gpt-6.2-astra"),
    lambda f: f.rows[0].update(verdict="CHANGES"), lambda f: f.record(verdict="REVOKED"),
])
def test_direct_rejections(gate, fault):
    f = Fixture().pair()
    fault(f)
    assert f.decide(gate) == "failure"


@pytest.mark.parametrize("fault", [
    lambda f: f.rows[-1]["fixes"].pop(), lambda f: f.rows[-1]["fixes"][0].update(test=""),
    lambda f: f.rows[-1]["fixes"][0].update(before="34 passed"),
    lambda f: f.rows[-1]["rounds"].pop(), lambda f: f.rows[-1].update(checks=""),
    lambda f: f.rows[2].update(review_id="1"*64), lambda f: f.rows[4].update(verdict="NEEDS_EVIDENCE"),
    lambda f: f.rows[1].update(verdict="UNVERIFIED"), lambda f: f.rows[5].update(findings=[]),
    lambda f: f.commit["parents"].append({"sha": SHA}), lambda f: f.commit["parents"][0].update(sha=SHA),
    lambda f: f.run.update(head_sha=SHA), lambda f: f.run.update(path=".github/workflows/other.yml"),
    lambda f: f.run.update(id=999), lambda f: f.run.update(conclusion="failure"),
    lambda f: f.run.update(head_repository={"full_name": "other/repo"}),
    lambda f: f.run.update(repository={"full_name": "other/repo"}), lambda f: f.run.update(pull_requests=[]),
])
def test_correction_rejections(gate, fault):
    f = Fixture(26).pair()
    fault(f)
    assert f.decide(gate) == "failure"


@pytest.mark.parametrize("n", [23, 26])
def test_intervening_revocation(gate, n):
    f = Fixture(n).pair()
    f.rows.insert(-2, {**f.rows[-3], "verdict": "CHANGES", "findings": ["withdrawn"]})
    last = f.rows[-1]
    step = last["rounds"][-1] if n == 26 else last
    step["supplementary"] += 1
    assert f.decide(gate) == "failure"


def test_owner_records(gate):
    for change in (dict(user={"id": 99, "login": OWNER["login"]}), dict(updated_at="later"),
                   dict(body=MARKER+"\n```json\n{\n```"), dict(body=MARKER+'\n```json\n{"x":1,"x":2}\n```')):
        f = Fixture().pair()
        f.render()
        f.comments[0].update(change)
        assert f.decide(gate, False) == "failure"


def ordinary(external=False):
    f = Fixture()
    if external:
        f.pr["user"] = {"id": 17}
        f.pr["body"] = "Contributor"
    for i, model in enumerate([OPUS, NEON]):
        f.record(verdict="APPROVE", reviewer_model=model, effort="high", target_sha=f.base,
                 evidence_sha256=str(i+1)*64)
        if external:
            f.rows[-1]["author_model"] = "external"
            del f.rows[-1]["author_effort"]
    return f


@pytest.mark.parametrize("external", [True, False])
def test_ordinary(gate, external):
    f = ordinary(external)
    assert f.decide(gate) == "success"
    f.rows.append({**f.rows[0], "verdict": "CHANGES", "effort": "low"})
    assert f.decide(gate) == "failure"
    f.rows.append({**f.rows[0], "evidence_sha256": "9"*64})
    assert f.decide(gate) == "success"
    f.rows.append({"verdict": "REVOKED"})
    assert f.decide(gate) == "failure"


@pytest.mark.parametrize("model", [ASTRA, "gpt-6.2-astra", "gemini-4-neon-high",
                                   "gemini-4-neon-medium", "GPT-6.3-ASTRA", "codex"])
def test_no_alias_or_duplicate_family(gate, model):
    f = ordinary()
    f.rows[0]["reviewer_model"] = model
    assert f.decide(gate) == "failure"


def test_preflight_and_closed_pr(gate):
    f = Fixture()
    args = ["23", ASTRA+"@high", OPUS+"@high", NEON+"@high"]
    launch = gate["launch"]
    with pytest.raises(ValueError):
        launch(args, f.api)
    assert f.decide(gate) == "failure"
    f.statuses = [dict(f.writes[0], creator=dict(login="github-actions[bot]"))]
    run = dict(workflow_id=32, path=".github/workflows/review-bound.yml", event="issue_comment",
               head_sha=SHA, status="completed", conclusion="failure")
    api = lambda path: run if path == "actions/runs/81" else f.api(path)
    assert launch(args, api) == f.head
    for change in [dict(conclusion="startup_failure"), dict(workflow_id=42), dict(head_sha=f.head)]:
        with pytest.raises(ValueError):
            launch(args, lambda path: {**run, **change} if path == "actions/runs/81" else f.api(path))
    for model in [ASTRA+"@high", NEON+"@medium", "codex@high"]:
        with pytest.raises(ValueError):
            launch(args[:3]+[model], api)
    f.pr["state"] = "closed"
    gate["verify"](f.event, SHA, api, lambda *args: pytest.fail("closed"), "81", f.archive)


def test_notification_is_only_a_wake_up_signal(gate):
    f = Fixture().pair()
    f.event = dict(repository=PROJECT, workflow_run=dict(event="pull_request", head_sha=f.head))
    assert f.decide(gate) == "success"
    f.event["workflow_run"]["head_sha"] = SHA
    gate["verify"](f.event, SHA, f.api, lambda *args: pytest.fail("wrong head"), "81", f.archive)


def test_late_change_to_body_target_or_evidence(gate):
    for fault in ("body", "target", "comments"):
        f = Fixture().pair()
        f.render()
        seen, writes = set(), []

        def read(path):
            if path in seen:
                if path.startswith("pulls/") and fault == "body":
                    f.pr["body"] += "!"
                if path.startswith("issues/") and fault == "comments":
                    f.comments.pop()
                if path == "git/ref/heads/target" and fault == "target":
                    return {"object": {"sha": SHA}}
            seen.add(path)
            return f.api(path)

        def post(head, data):
            writes.append(data["state"])
            return data

        gate["verify"](f.event, SHA, read, post, "81", f.archive)
        assert writes == ["failure"]


@pytest.mark.parametrize("fault", [
    lambda f: f.rows[0].update(verdict="APPROVE", findings=[]),
    lambda f: f.rows[-1]["rounds"][1].update(head_sha=SHA),
    lambda f: f.rows[0].update(pr_body_sha256=SHA*2),
    lambda f: f.rows[4].update(evidence_sha256="0"*64),
    lambda f: f.rows[-1]["fixes"][0].update(after="  "),
    lambda f: f.rows[-1]["fixes"][0].update(unresolved=True),
    lambda f: f.rows[-1]["fixes"][0].update(before="still failing", after="still failing"),
])
def test_unverified_history(gate, fault):
    f = Fixture(26).pair()
    fault(f)
    assert f.decide(gate) == "failure"


def test_ordinary_declarations_and_objections(gate):
    for text in [BODY+"\nBuilt-by: "+ASTRA, BODY.replace("high", "medium"),
                 BODY.replace(ASTRA, "gpt-6.2-astra"), "", BODY.replace(ASTRA, "codex")]:
        f = ordinary()
        f.pr["body"] = text
        assert f.decide(gate) == "failure"
    f = ordinary()
    f.rows.append({**f.rows[1], "mode": "invalid", "verdict": "CHANGES"})
    assert f.decide(gate) == "failure"
    f = ordinary()
    f.rows.append({"head_sha": "broken", "verdict": "REVOKED"})
    assert f.decide(gate) == "failure"


def test_invalid_disposition_is_not_ignored_beside_votes(gate):
    f = ordinary()
    f.rows.insert(0, {"head_sha": f.head, "verdict": "BUILDER_FIXED", "rounds": []})
    assert f.decide(gate) == "failure"


def test_prior_plan_receipts_cannot_publish_a_vote(gate, monkeypatch):
    entry = runpy.run_path(str(ROOT / "scripts/review_bound.py"))
    monkeypatch.setenv("GITHUB_EVENT_NAME", "repository_dispatch")
    monkeypatch.setenv("GITHUB_REPOSITORY", REPO)
    monkeypatch.setenv("GITHUB_ACTOR_ID", "4")
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
    monkeypatch.setenv("GITHUB_SHA", SHA)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(ROOT / ".github/grouped-reviews.json"))
    monkeypatch.setattr("sys.argv", ["review_bound.py"])
    namespace = entry["main"].__globals__
    event = dict(repository=PROJECT, sender=OWNER, action="review-bound-v1",
                 client_payload={"receipt": {"mode": "APPROVALS"}})
    monkeypatch.setitem(namespace, "decode", lambda _: event)
    monkeypatch.setitem(namespace, "github", lambda *args: pytest.fail("unexpected GitHub call"))
    with pytest.raises(ValueError):
        entry["main"]()


@pytest.mark.parametrize("number", [23, 24, 26, 27])
def test_comment_entrypoint_writes_one_status_only(gate, monkeypatch, tmp_path, number):
    f = Fixture(number).pair()
    f.render()
    # Exercise the live reader with the same synthetic archive as the votes.
    import review_comments
    fixture_archive = tmp_path / "archive.json"
    fixture_archive.write_text(json.dumps(f.archive))
    monkeypatch.setattr(review_comments, "ARCHIVE", fixture_archive)
    event = tmp_path / "event.json"
    event.write_text(json.dumps(f.event))
    for k, v in dict(EVENT_NAME="issue_comment", REPOSITORY=REPO, EVENT_PATH=str(event),
                     RUN_ATTEMPT="1", RUN_ID="81", SHA=SHA, REF="refs/heads/main").items():
        monkeypatch.setenv("GITHUB_" + k, v)
    monkeypatch.setattr("sys.argv", ["review_bound.py"])
    entry = runpy.run_path(str(ROOT / "scripts/review_bound.py"))

    def fake(path, payload=None):
        if payload is None:
            return f.api(path)
        assert path == "statuses/" + f.head
        f.writes.append(payload)
        return payload

    monkeypatch.setitem(entry["main"].__globals__, "github", fake)
    entry["main"]()
    assert [(item["state"], item["context"]) for item in f.writes] == [("success", "review-bound")]


def test_invalid_owner_comment_or_receipt_path_cannot_prepare(gate):
    f = Fixture()
    args = ["23", ASTRA+"@high", OPUS+"@high", NEON+"@high"]
    for prefix, value in [("user", dict(id=99)), ("issues/", None),
                          ("contents/", {"content": ""}), ("actions/workflows/review-bound.yml", {})]:
        def api(path):
            return value if path.startswith(prefix) else f.api(path)
        with pytest.raises((ValueError, KeyError)):
            gate["launch"](args, api)


@pytest.mark.parametrize("before,after", [("PASS", "FAIL"), ("0 failed", "34 passed"),
                                           ("12 failed", "33 passed, 1 failed"), ("FAIL", "UNVERIFIED")])
def test_unproven_regressions_cannot_clear_a_finding(gate, before, after):
    f = Fixture(26).pair()
    f.rows[-1]["fixes"][0].update(before=before, after=after)
    assert f.decide(gate) == "failure"


@pytest.mark.parametrize("action", ["deleted", "edited"])
@pytest.mark.parametrize("historical", [False, True])
def test_durable_withdrawal(gate, action, historical):
    f = Fixture().pair() if historical else ordinary()
    f.rows.append({**f.rows[0], "verdict": "CHANGES", "findings": ["withdrawn"]})
    assert f.decide(gate) == "failure"
    comment = f.comments[-1]
    f.event.update(action=action, comment=comment)
    if action == "deleted":
        f.comments.pop()
    else:
        f.event["changes"] = {"body": {"from": comment["body"]}}
        comment.update(body="removed", updated_at="later")
    assert f.decide(gate, False) == "failure"
    # Only persisted statuses survive a new workflow process. Bury the
    # withdrawal behind an unrelated page and a newer ordinary failure.
    f.statuses = ([dict(context="other")] * 100
                  + [dict(context="review-bound", state="failure", description="CI pending"),
                     dict(f.writes[0], creator=dict(login="github-actions[bot]"))])
    f.event = dict(repository=PROJECT, workflow_run=dict(event="pull_request", head_sha=f.head))
    assert f.decide(gate, False) == "failure"
    if not historical:
        later = ordinary()
        later.render()
        for i, item in enumerate(later.comments, 4):
            f.comments.append({**item, "id": i})
            assert f.decide(gate, False) == ("failure" if i == 4 else "success")


@pytest.mark.parametrize("number", [24, 26])
@pytest.mark.parametrize("index", [0, 2, 4])
def test_bound_historical_body(gate, number, index):
    f = Fixture(number).pair()
    assert f.decide(gate) == "success"
    for vote in f.rows[index:index + 2]:
        vote["pr_body_sha256"] = "e"*64
    assert f.decide(gate) == "failure"


@pytest.mark.parametrize("number", [24, 26])
def test_missing_historical_pin(gate, number):
    f = Fixture(number).pair()
    del f.pin["body_sha256_by_head"]
    assert f.decide(gate) == "failure"


@pytest.mark.parametrize("index", [4, 5])
def test_missing_third_round_digest(gate, index):
    f = Fixture(26).pair()
    del f.rows[index]["evidence_sha256"]
    assert f.decide(gate) == "failure"


@pytest.mark.parametrize("fault", ["target", "body", "comments", "ci", "unreadable", "unconfirmed"])
def test_reconcile_live_status_after_publication(gate, fault):
    f = ordinary()
    f.render()

    def post(head, data):
        assert head == f.head and data["context"] == "review-bound"
        f.writes.append(data.copy())
        if data["state"] == "success":
            if fault == "target":
                f.base = SHA
            if fault == "body":
                f.pr["body"] += "!"
            if fault == "comments":
                f.comments.pop()
            if fault == "ci":
                f.run.update(conclusion="failure")
            if fault == "unconfirmed":
                return {}
        return data

    def read(path):
        if f.writes and fault == "unreadable":
            raise RuntimeError("read failed")
        return f.api(path)

    result = gate["verify"](f.event, SHA, read, post, "81", f.archive)
    assert [row["state"] for row in f.writes] == ["success", "failure"]
    assert result == "failure"
