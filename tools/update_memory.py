#!/usr/bin/env python3
"""
SCLS Memory Update Tool

CLI tool for appending structured entries to SCLS memory files.
Uses only Python standard library. No external dependencies.

Usage:
    python tools/update_memory.py worklog --message "Did the thing"
    python tools/update_memory.py mistake --context "..." --mistake "..." --fix "..." --prevention "..."
    python tools/update_memory.py decision --decision "..." --alternatives "..." --reason "..."
    python tools/update_memory.py preference --key "..." --value "..." --example "..."
    python tools/update_memory.py guard --id "G007" --trigger "..." --action "..."

Accepts flags or JSON input via --json flag.
"""

import argparse
import json
import os
import sys
from datetime import date

MEMORY_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "memory")

MEMORY_FILES = {
    "worklog": os.path.join(MEMORY_DIR, "04_WORKLOG.md"),
    "mistake": os.path.join(MEMORY_DIR, "02_MISTAKES.md"),
    "decision": os.path.join(MEMORY_DIR, "03_DECISIONS.md"),
    "preference": os.path.join(MEMORY_DIR, "01_PREFERENCES.md"),
    "guard": os.path.join(MEMORY_DIR, "06_TESTS_AND_GUARDS.md"),
}


def today():
    return date.today().isoformat()


def ensure_file_exists(filepath):
    """Create the file with a heading if it does not exist."""
    if not os.path.exists(filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        name = os.path.basename(filepath).replace(".md", "").lstrip("0123456789_")
        with open(filepath, "w") as f:
            f.write(f"# {name}\n\n")
        print(f"Created missing file: {filepath}")


def append_to_file(filepath, content):
    """Append content to a file, ensuring a blank line separator."""
    ensure_file_exists(filepath)
    with open(filepath, "a") as f:
        f.write("\n" + content + "\n")
    print(f"Updated: {filepath}")


def format_worklog(args):
    message = args.message if hasattr(args, "message") and args.message else args.data.get("message", "")
    if not message:
        print("Error: --message is required for worklog entries.", file=sys.stderr)
        sys.exit(1)
    return f"## Worklog Entry - {today()}\n\n- {message}"


def format_mistake(args):
    if hasattr(args, "json_input") and args.json_input:
        data = args.data
        context = data.get("context", "")
        mistake = data.get("mistake", "")
        fix = data.get("fix", "")
        prevention = data.get("prevention", "")
    else:
        context = args.context
        mistake = args.mistake
        fix = args.fix
        prevention = args.prevention

    missing = []
    if not context:
        missing.append("--context")
    if not mistake:
        missing.append("--mistake")
    if not fix:
        missing.append("--fix")
    if not prevention:
        missing.append("--prevention")

    if missing:
        print(f"Error: Required fields missing: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    return (
        f"## {today()}\n\n"
        f"- **Date**: {today()}\n"
        f"- **Context**: {context}\n"
        f"- **Mistake**: {mistake}\n"
        f"- **Fix**: {fix}\n"
        f"- **Prevention rule**: {prevention}"
    )


def format_decision(args):
    if hasattr(args, "json_input") and args.json_input:
        data = args.data
        decision = data.get("decision", "")
        alternatives = data.get("alternatives", "")
        reason = data.get("reason", "")
    else:
        decision = args.decision
        alternatives = args.alternatives
        reason = args.reason

    missing = []
    if not decision:
        missing.append("--decision")
    if not alternatives:
        missing.append("--alternatives")
    if not reason:
        missing.append("--reason")

    if missing:
        print(f"Error: Required fields missing: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    return (
        f"## {today()}\n\n"
        f"- **Date**: {today()}\n"
        f"- **Decision**: {decision}\n"
        f"- **Alternatives considered**: {alternatives}\n"
        f"- **Why this was chosen**: {reason}"
    )


def format_preference(args):
    if hasattr(args, "json_input") and args.json_input:
        data = args.data
        key = data.get("key", "")
        value = data.get("value", "")
        example = data.get("example", "")
    else:
        key = args.key
        value = args.value
        example = args.example

    missing = []
    if not key:
        missing.append("--key")
    if not value:
        missing.append("--value")
    if not example:
        missing.append("--example")

    if missing:
        print(f"Error: Required fields missing: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    return (
        f"### {key}\n"
        f"- **Rule**: {value}\n"
        f"- **Example**: {example}"
    )


def format_guard(args):
    if hasattr(args, "json_input") and args.json_input:
        data = args.data
        guard_id = data.get("id", "")
        trigger = data.get("trigger", "")
        action = data.get("action", "")
    else:
        guard_id = args.id
        trigger = args.trigger
        action = args.action

    missing = []
    if not guard_id:
        missing.append("--id")
    if not trigger:
        missing.append("--trigger")
    if not action:
        missing.append("--action")

    if missing:
        print(f"Error: Required fields missing: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    return (
        f"### {guard_id}\n"
        f"- **Trigger**: {trigger}\n"
        f"- **Action**: {action}\n"
        f"- **Added**: {today()}"
    )


FORMATTERS = {
    "worklog": format_worklog,
    "mistake": format_mistake,
    "decision": format_decision,
    "preference": format_preference,
    "guard": format_guard,
}


def main():
    parser = argparse.ArgumentParser(
        description="SCLS Memory Update Tool. Appends structured entries to memory files."
    )
    parser.add_argument(
        "--json",
        dest="json_input",
        type=str,
        default=None,
        help="Pass entry data as a JSON string instead of flags.",
    )

    subparsers = parser.add_subparsers(dest="command", help="Type of memory entry to add.")

    # Worklog
    wl = subparsers.add_parser("worklog", help="Add a worklog entry.")
    wl.add_argument("--message", "-m", type=str, help="Worklog message.")

    # Mistake
    mk = subparsers.add_parser("mistake", help="Log a mistake.")
    mk.add_argument("--context", type=str, default="", help="What was being done.")
    mk.add_argument("--mistake", type=str, default="", help="What went wrong.")
    mk.add_argument("--fix", type=str, default="", help="What corrected it.")
    mk.add_argument("--prevention", type=str, default="", help="How to prevent recurrence.")

    # Decision
    dc = subparsers.add_parser("decision", help="Record a decision.")
    dc.add_argument("--decision", type=str, default="", help="What was decided.")
    dc.add_argument("--alternatives", type=str, default="", help="Alternatives considered.")
    dc.add_argument("--reason", type=str, default="", help="Why this was chosen.")

    # Preference
    pr = subparsers.add_parser("preference", help="Add a preference.")
    pr.add_argument("--key", type=str, default="", help="Preference name.")
    pr.add_argument("--value", type=str, default="", help="Preference rule.")
    pr.add_argument("--example", type=str, default="", help="Example of correct behavior.")

    # Guard
    gd = subparsers.add_parser("guard", help="Add a guard/tripwire.")
    gd.add_argument("--id", type=str, default="", help="Guard ID (e.g. G007).")
    gd.add_argument("--trigger", type=str, default="", help="What triggers this guard.")
    gd.add_argument("--action", type=str, default="", help="What to do when triggered.")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Handle JSON input
    if args.json_input:
        try:
            args.data = json.loads(args.json_input)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON input: {e}", file=sys.stderr)
            sys.exit(1)

    formatter = FORMATTERS.get(args.command)
    if not formatter:
        print(f"Error: Unknown command '{args.command}'.", file=sys.stderr)
        sys.exit(1)

    entry = formatter(args)
    filepath = MEMORY_FILES[args.command]
    append_to_file(filepath, entry)


if __name__ == "__main__":
    main()
