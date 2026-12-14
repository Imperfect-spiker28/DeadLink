# DeadLink Architecture

## Source Modules

- `src/deadlink/__init__.py`
- `src/deadlink/checker.py`
- `src/deadlink/cli.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
