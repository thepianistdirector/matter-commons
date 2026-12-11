# Matter Commons

**Will the insert still fit if I make it wider?** Matter Commons helps designers and the people reviewing their changes trace a fit decision back to a number in an editable file.

Take a two-piece desk organizer. Its tray opening is 80 mm wide. Both pieces can vary by ±0.2 mm. Subtract the widest insert from the narrowest opening.

| Insert width | Worst total gap | Decision |
| --- | --- | --- |
| 79 mm | 79.8 − 79.2 = 0.6 mm | Fits |
| 79.8 mm | 79.8 − 80 = −0.2 mm | Conflict |
| 79.4 mm | 79.8 − 79.6 = 0.2 mm | Fits again |

These are illustrative assumptions. The rule allows zero total gap. This checks one width only. It tells you nothing about depth, material or physical performance.

**Available on main at [17e082e](https://github.com/thepianistdirector/matter-commons/commit/17e082ee08cb775f48caa3ec55d3c92c1d13790f)** · A Python CLI validates a written specification. The organizer above is a worked calculation. Interactive editing, fit reports and portable design exports are [development goals](ROADMAP.md).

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
python -c 'import json,pathlib,tempfile,subprocess
spec=json.loads(pathlib.Path("specs/env-sensor-v1/spec.json").read_text())
next(r for r in spec["requirements"] if r["status"]=="unresolved").pop("unresolved_rationale")
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d)/"copy.json"
    p.write_text(json.dumps(spec))
    raise SystemExit(subprocess.call(["matter-commons","validate-spec",str(p)]))'
```

## How to contribute

Start with **MC-51**. Compare the requirement IDs in the JSON file with a plain-language guide. Write a test that catches an invented ID. Check [availability on Tanduna](https://tanduna.com/projects/matter-commons/quests) first, then follow the [quest cards](docs/quests.md) and [pull request guide](CONTRIBUTING.md).

[Progress](PROGRESS.md) · [Review gates](BLOCKERS.md) · [12-month roadmap](ROADMAP.md) · [AGPL-3.0](LICENSE)
