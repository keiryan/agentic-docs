"""Command line interface exposing orchestrator status information."""
from __future__ import annotations

import argparse

from state import StateNotFoundError, load_state, summarize_progress


def status_command(args: argparse.Namespace) -> None:
    try:
        summary = summarize_progress(load_state())
    except StateNotFoundError as exc:
        raise SystemExit(str(exc)) from exc

    print(f"Project: {summary['project_title']}")
    print(f"Completion: {summary['completion_percentage']}%")
    print("\nQuestion Status:")
    for entry in summary["questions"]:
        identifier = entry.get("identifier")
        status = entry.get("status")
        print(f"- {identifier}: {status}")

    outstanding = summary.get("outstanding", {})
    if outstanding:
        print("\nOutstanding Clarifications:")
        for identifier, items in outstanding.items():
            print(f"  {identifier}:")
            for item in items:
                print(f"    - {item}")
    else:
        print("\nNo outstanding clarifications. Great job!")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Agentic documentation CLI")
    subparsers = parser.add_subparsers(dest="command")

    status_parser = subparsers.add_parser("status", help="Show workflow status")
    status_parser.set_defaults(func=status_command)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not hasattr(args, "func"):
        parser.print_help()
        return

    args.func(args)


if __name__ == "__main__":
    main()
