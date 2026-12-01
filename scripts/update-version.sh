#!/usr/bin/env bash
# Refresh only stable_version from Central, or verify it with --check.
set -euo pipefail
exec python3 "$(dirname "$0")/release-version.py" "$@"
