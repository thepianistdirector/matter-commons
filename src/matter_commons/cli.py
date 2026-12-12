from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from matter_commons import assistant, explorer, organizer, packet, studio, workbench
from matter_commons.spec_validator import validate_spec_file


def _cmd_validate_spec(args: argparse.Namespace) -> int:
    result = validate_spec_file(args.spec_path)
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
    p_spec.set_defaults(func=_cmd_validate_spec)

    fit = sub.add_parser("organizer", help="Review a desk organizer and export a passing design.")
    fit.add_argument("--design", help="Read a portable design.json instead of the example.")
    fit.add_argument("--insert", help="Set the insert width in mm.")
    fit.add_argument("--out", help="Create a new folder with the drawing, design and report.")
    fit.add_argument("--json", action="store_true", help="Print the review as JSON.")
    fit.set_defaults(func=organizer.run)

    explore = sub.add_parser("explore", help="Write the offline desk organizer explorer.")
    explore.add_argument("path", help="New HTML file to create.")
    explore.set_defaults(func=explorer.run)

    operation = sub.add_parser("studio", help="Run an offline design operation.")
    operation.add_argument("operation", choices=sorted(studio.OPERATIONS | studio.EXPORTS))
    operation.add_argument("path", help="JSON input file or - for stdin")
    operation.add_argument("--out", help="New directory for a file export")
    operation.set_defaults(func=studio.run)

    verify = sub.add_parser("verify-packet", help="Compare a folder with its local manifest.")
    verify.add_argument("path")
    verify.set_defaults(func=packet.run)

    accept = sub.add_parser("accept-design", help="Save an explicitly reviewed width in a new folder.")
    accept.add_argument("design")
    accept.add_argument("proposal")
    accept.add_argument("--out", required=True)
    accept.add_argument("--digest", required=True)
    accept.set_defaults(func=assistant.accept)

    bench = sub.add_parser("workbench", help="Write an offline organizer review and sample packets.")
    bench.add_argument("path", help="New HTML file")
    bench.set_defaults(func=workbench.run)

    rebuild = sub.add_parser("rebuild-packet", help="Regenerate the six workshop design files locally.")
    rebuild.add_argument("path", help="Unpacked workshop folder")
    rebuild.add_argument("--out", required=True, help="Separate, new output directory")
    rebuild.set_defaults(func=packet.run_rebuild)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
