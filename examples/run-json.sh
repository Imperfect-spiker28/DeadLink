#!/usr/bin/env bash
set -euo pipefail
echo 'Running DeadLink checks'
pytest -q
