"""Command-line interface for DeadLink."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .checker import check_links


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="deadlink",
        description="Check HTML and Markdown files for broken internal or external links.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_chk = sub.add_parser("check", help="Check files or directories for broken links")
    p_chk.add_argument("path", default=".", nargs="?", help="File or directory (default: .)")
    p_chk.add_argument("--check-external", action="store_true", help="Probe http/https URLs live")
    p_chk.add_argument("--fail-on-broken", action="store_true", help="Exit 1 when broken links exist")
    p_chk.add_argument("--json", action="store_true", help="Emit JSON report")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "check":
        try:
            report = check_links(args.path, check_external=args.check_external)
        except FileNotFoundError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        if args.json:
            print(
                json.dumps(
                    {
                        "files_scanned": report.files_scanned,
                        "links_checked": report.links_checked,
                        "broken_count": len(report.broken),
                        "broken": [
                            {
                                "file": b.file,
                                "line": b.line,
                                "target": b.target,
                                "reason": b.reason,
                            }
                            for b in report.broken
                        ],
                    },
                    indent=2,
                )
            )
        else:
            print(
                f"Checked {report.links_checked} link(s) across {report.files_scanned} file(s): "
                f"{len(report.broken)} broken"
            )
            for b in report.broken:
                print(f"[BROKEN] {b.file}:{b.line} -> {b.target} ({b.reason})")

        if args.fail_on_broken and report.broken:
            return 1
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
