# Scratchpad Continual Learning System (SCLS)

**Make the system remember what it got wrong.**

SCLS is a persistent, file-based continual learning framework for AI-assisted workflows. All learning is explicit, human-readable, and stored in versioned markdown files. No hidden memory. No magic. Just structured logs that compound over time.

## What This Is

A reusable framework that allows an AI assistant to improve across sessions by:

- Logging mistakes and the rules that prevent them from recurring.
- Recording user preferences so they never need to be repeated.
- Capturing decisions with rationale so context is never lost.
- Reviewing past failures before repeating work.
- Maintaining a session-by-session worklog for continuity.

## What This Is Not

- Not a RAG system.
- Not an embedding store.
- Not autocomplete improvement.
- Not dependent on any external service.

It is a disciplined note-taking system that an AI reads at the start of every session and updates at the end.

## Start Here

### 1. Understand the Session Loop

Every session follows this pattern:

**Pre-flight (start of session)**
1. Read `memory/00_INDEX.md` for current operating rules.
2. Read `memory/01_PREFERENCES.md` for user style and format rules.
3. Read latest entries in `memory/02_MISTAKES.md` and `memory/04_WORKLOG.md`.
4. Produce a short session plan using `templates/SESSION_TEMPLATE.md`.

**Execution**
- Work in small increments.
- If an error pattern appears, log it immediately.
- If the user corrects something, log it immediately.

**Post-flight (end of session)**
1. Update `memory/04_WORKLOG.md` with what happened.
2. Log mistakes and prevention rules in `memory/02_MISTAKES.md`.
3. Update `memory/03_DECISIONS.md` if any decisions were made.
4. Record next steps so the next session starts cleanly.

### 2. Review the Memory Files

| File | Purpose |
|------|---------|
| `memory/00_INDEX.md` | Entry point. Current operating rules. Links to all memory. |
| `memory/01_PREFERENCES.md` | User preferences, formatting rules, style constraints. |
| `memory/02_MISTAKES.md` | Running log of mistakes with prevention rules. |
| `memory/03_DECISIONS.md` | Architectural and workflow decisions with rationale. |
| `memory/04_WORKLOG.md` | Session-by-session log of work. |
| `memory/05_CHECKLIST.md` | Pre-flight and post-flight checklists. |
| `memory/06_TESTS_AND_GUARDS.md` | Guardrails, sanity checks, tripwires. |

### 3. Use the Templates

| Template | Purpose |
|----------|---------|
| `templates/SESSION_TEMPLATE.md` | Plan each session before starting. |
| `templates/POSTMORTEM_TEMPLATE.md` | Analyze what broke and why. |
| `templates/USER_PREFERENCE_CAPTURE.md` | Log new preferences when user corrects behavior. |

### 4. Use the CLI Tool

```bash
# Add a worklog entry
python tools/update_memory.py worklog --message "Implemented SCLS directory structure"

# Log a mistake
python tools/update_memory.py mistake --context "File creation" --mistake "Overwrote existing file" --fix "Check for existing files first" --prevention "Always check if file exists before writing"

# Record a decision
python tools/update_memory.py decision --decision "Use markdown for all memory" --alternatives "JSON, YAML, SQLite" --reason "Human readable, version control friendly, zero dependencies"

# Add a preference
python tools/update_memory.py preference --key "No em dashes" --value "Use periods or line breaks instead of em dashes" --example "Wrong: 'this -- that'. Right: 'this. that.'"
```

## Adopting SCLS in Another Repo

1. Copy the `memory/`, `templates/`, and `tools/` directories into your repo.
2. Copy `SESSION_START.md` to your repo root.
3. At the start of each AI session, instruct the assistant to read `SESSION_START.md` first.
4. The system is self-documenting. Read the memory files to understand what has been learned.
5. All files are markdown. No dependencies beyond Python standard library for the CLI tool.

## Directory Structure

```
/
  README.md                              # This file
  SESSION_START.md                       # Pre-flight checklist and memory links
  memory/
    00_INDEX.md                          # Entry point to all memory
    01_PREFERENCES.md                    # User preferences and style rules
    02_MISTAKES.md                       # Mistake log with prevention rules
    03_DECISIONS.md                      # Decision log with rationale
    04_WORKLOG.md                        # Session-by-session work log
    05_CHECKLIST.md                      # Pre-flight and post-flight checklists
    06_TESTS_AND_GUARDS.md              # Guardrails and validation rules
  templates/
    SESSION_TEMPLATE.md                  # Session planning template
    POSTMORTEM_TEMPLATE.md              # Failure analysis template
    USER_PREFERENCE_CAPTURE.md          # Preference capture template
  tools/
    update_memory.py                     # CLI tool for updating memory files
```

## Principles

1. All learning is written to disk. If it is not in a file, it does not exist.
2. Human-readable. Anyone can open these files and understand the system state.
3. Version controlled. Git tracks all changes to memory over time.
4. Compounding. Each session builds on all previous sessions.
5. No dependencies. Markdown files and Python standard library only.
