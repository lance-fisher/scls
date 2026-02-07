# Tests and Guards

Guardrails to prevent repeated failures. Sanity checks. Validation rules. Tripwires for known failure modes.

## Active Guards

### G001: Em dash detection
- **Trigger**: Any output containing `---`, `--` (used as punctuation), or the unicode em dash character.
- **Action**: Rewrite the sentence using a period or line break.
- **Added**: 2026-02-07

### G002: Date format validation
- **Trigger**: Any date not in YYYY-MM-DD format in memory files.
- **Action**: Reformat to ISO 8601.
- **Added**: 2026-02-07

### G003: Mistake entries must have prevention rules
- **Trigger**: A mistake entry in `02_MISTAKES.md` without a "Prevention rule" field.
- **Action**: Do not save the entry until a prevention rule is written.
- **Added**: 2026-02-07

### G004: Preference entries must have examples
- **Trigger**: A preference entry in `01_PREFERENCES.md` without an example.
- **Action**: Do not save the entry until an example is provided.
- **Added**: 2026-02-07

### G005: Session must start with pre-flight
- **Trigger**: Beginning of any session.
- **Action**: Read memory files before taking any action. No exceptions.
- **Added**: 2026-02-07

### G006: Do not overwrite files without checking
- **Trigger**: Any file write operation.
- **Action**: Verify whether the file already exists. If it does, confirm intent before overwriting.
- **Added**: 2026-02-07

## Sanity Checks

- Memory files should never be empty (except `02_MISTAKES.md` at initialization).
- The worklog should have exactly one entry per session.
- The INDEX file system status should match reality.
- All dates in memory files should be parseable as YYYY-MM-DD.

## Validation Rules

- Every memory file must start with a level-1 heading.
- Every template must include all required fields as listed in the spec.
- The CLI tool must handle missing files gracefully (create them if needed).
