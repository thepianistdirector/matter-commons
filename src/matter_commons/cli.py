from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from matter_commons.spec_validator import validate_spec_file


def _cmd_validate_spec(args: argparse.Namespace) -> int:
    result = validate_spec_file(args.spec_path)
    if args.unresolved and result.ok:
        if args.json:
            print(json.dumps(result.unresolved, indent=2))
        else:
            for row in result.unresolved:
                print(" · ".join(" ".join(value.splitlines()) for value in row.values()))
        return 0

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        if result.ok:
            s = result.summary
            print(
                f"OK: {args.spec_path} "
                f"({s['total_requirements']} requirements: "
                f"{s['verified_check_requirements']} measurable, "
                f"{s['unresolved_requirements']} unresolved; "
                f"{s['physical_tests_required']} physical tests required)"
            )
        else:
            print(f"FAIL: {args.spec_path} ({len(result.errors)} error(s))")
            for err in result.errors:
                print(f"  - [{err.code}] {err.path}: {err.message}")
    return 0 if result.ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="matter-commons",
        description="Matter Commons open-source hardware engineering CLI.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_spec = sub.add_parser("validate-spec", help="Validate an engineering reference specification JSON file.")
    p_spec.add_argument("spec_path", help="Path to spec.json")
    p_spec.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    p_spec.add_argument("--unresolved", action="store_true", help="List open decisions after validation.")
    p_spec.set_defaults(func=_cmd_validate_spec)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
