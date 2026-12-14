#!/usr/bin/env bash
echo '### DeadLink Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
