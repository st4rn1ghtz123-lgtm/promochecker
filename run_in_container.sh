#!/bin/bash
set -e
echo "=== Patching buildozer ==="
/home/user/.venv/bin/python /app/patch_buildozer.py
echo "=== Running buildozer ==="
/home/user/.venv/bin/buildozer -v android debug
