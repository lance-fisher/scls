# Decisions Log

Each entry follows this structure:
- **Decision**: What was decided.
- **Alternatives considered**: What else was evaluated.
- **Why this was chosen**: Rationale.

---

## D001: Use markdown for all memory storage

- **Date**: 2026-02-07
- **Decision**: All SCLS memory is stored in markdown files within the repo.
- **Alternatives considered**:
  - JSON files. Structured but harder to read and edit by hand.
  - YAML files. Slightly better readability than JSON but adds a parsing dependency.
  - SQLite database. Powerful queries but opaque, not diffable, not human-readable in git.
  - External service (database, API). Adds infrastructure, latency, and failure modes.
- **Why this was chosen**: Markdown is human-readable, version-controlled by git, requires zero dependencies, and can be edited with any text editor. The system is designed for transparency. Markdown makes every piece of memory visible and auditable.

## D002: Python standard library only for CLI tool

- **Date**: 2026-02-07
- **Decision**: `tools/update_memory.py` uses only Python standard library modules.
- **Alternatives considered**:
  - Click or argparse-based CLI with pip dependencies.
  - Shell scripts.
  - Node.js script.
- **Why this was chosen**: Zero dependency footprint. The tool must work in any environment with Python 3.6+. No pip install step. No virtual environment requirement. Reduces friction to adoption.
