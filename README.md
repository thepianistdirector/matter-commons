# Matter Commons

**Will the insert still fit if I make it wider?** Matter Commons helps designers and the people reviewing their changes trace a fit decision back to a number in an editable file.

Take a two-piece desk organizer. Its tray opening is 80 mm wide. Both pieces can vary by ±0.2 mm. Subtract the widest insert from the narrowest opening.

| Insert width | Worst total gap | Decision |
| --- | --- | --- |
| 79 mm | 79.8 − 79.2 = 0.6 mm | Fits |
| 79.8 mm | 79.8 − 80 = −0.2 mm | Conflict |
| 79.4 mm | 79.8 − 79.6 = 0.2 mm | Fits again |

These are illustrative assumptions. The rule allows zero total gap. This checks one width only. It tells you nothing about depth, material or physical performance.

**Available on main at [17e082e](https://github.com/thepianistdirector/matter-commons/commit/17e082ee08cb775f48caa3ec55d3c92c1d13790f)** · A Python CLI validates a written specification. The [organizer demo](https://github.com/thepianistdirector/matter-commons/pull/35) is in review. To try it now, use the demo checkout below. It includes the fit engine and portable exports.

## Try the organizer in review

This exercise uses a pinned draft of PR #35. From an empty parent directory with Python 3.11+ on Linux or macOS, run

```sh
git clone --no-checkout https://github.com/thepianistdirector/matter-commons.git
cd matter-commons
git checkout --detach 813701af2dfd950352f33bbecd9debf72a2cde3e
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
matter-commons workbench review.html
```

Open `review.html` offline. Follow the correction, then inspect a **synthetic** observation that contradicts the calculation. Review the 78.9 mm redesign, compare two fictional quotes and save a workshop ZIP. No supplier is contacted. No physical result is claimed.

[Rebuild from the ZIP](https://github.com/thepianistdirector/matter-commons/blob/813701af2dfd950352f33bbecd9debf72a2cde3e/docs/feedback.md) · [Review an agent proposal](https://github.com/thepianistdirector/matter-commons/blob/813701af2dfd950352f33bbecd9debf72a2cde3e/docs/agent.md) · [Try the width slider](https://github.com/thepianistdirector/matter-commons/blob/813701af2dfd950352f33bbecd9debf72a2cde3e/docs/organizer.md)

<details>
<summary>Preview the conflict in the draft</summary>

![The example insert is too wide at the tolerance limits by 0.2 mm](docs/assets/organizer-review.png)

</details>

## How to run

Use Python 3.11+ and a POSIX shell. From the repository root, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
matter-commons validate-spec specs/env-sensor-v1/spec.json
```

Expect **14 requirements, 13 measurable, 1 unresolved and 4 physical tests required**. Open [the input](specs/env-sensor-v1/spec.json) and find `REQ-ENV-010`. An open question with a rationale is valid. All four physical tests are unrun. The validator checks the record, and leaves physical verification to people.

Try a failure without editing the source. The following command should exit 1 and identify a missing rationale.

```sh
python - <<'PYTHON'
import json
import subprocess
import tempfile
from pathlib import Path

spec = json.loads(Path("specs/env-sensor-v1/spec.json").read_text())
question = next(r for r in spec["requirements"] if r["status"] == "unresolved")
del question["unresolved_rationale"]
with tempfile.TemporaryDirectory() as folder:
    copy = Path(folder) / "copy.json"
    copy.write_text(json.dumps(spec))
    raise SystemExit(subprocess.call(["matter-commons", "validate-spec", str(copy)]))
PYTHON
```

## From the organizer to a sensor

[Follow the design through six demos](docs/studio.md). Our 2036 goal is an open product engineering studio where you can describe an object, compare designs, build it and repair it after a supplier disappears. Keep the editable parametric source alongside STEP, 3MF and the bill of materials.

The [2027 pilot](ROADMAP.md) follows one MC-ENV-01 revision through an editable enclosure, a KiCad board, a sourced parts list and manufacturing checks. By 30 November, an independent team should reproduce the files and a deliberate conflict. A computed gap is a prediction. Comparing it with a documented prototype measurement is a separate target. All four physical tests remain unrun.

## How to contribute

Try **MC-63**. Write a test that catches a nonexistent setup command in a copy of the contribution guide. Check [availability on Tanduna](https://tanduna.com/projects/matter-commons/quests) first, then follow the [quest cards](docs/quests.md) and [pull request guide](CONTRIBUTING.md).

[Progress](PROGRESS.md) · [Review gates](BLOCKERS.md) · [12-month roadmap](ROADMAP.md) · [AGPL-3.0](LICENSE)
