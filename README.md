# DeadLink

Zero-dependency HTML and Markdown internal/external link and anchor integrity checker for CI/CD.

## Features

- **Multi-format extraction** — Scans `.html`, `.htm`, and `.md` files for `<a href>`, `<img src>`, and `[text](target)` links while ignoring fenced code blocks.
- **Relative file & anchor verification** — Validates relative file paths and `#fragment` anchors offline.
- **Optional live HTTP/HTTPS probing (`--check-external`)** — Checks external URLs concurrently with `ThreadPoolExecutor` (`HEAD` with `GET` fallback).
- **CI-ready** — Outputs `--json` reports and `--fail-on-broken` exit codes.

## Installation

```bash
pip install -e .
```

## Usage

```bash
deadlink check docs/ --fail-on-broken --json
```
