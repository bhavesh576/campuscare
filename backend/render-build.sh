#!/usr/bin/env bash
# Render build script for CampusCare backend
set -o errexit
set -o pipefail
set -o nounset

echo "==> Installing Python dependencies"
pip install --upgrade pip
pip install -r requirements.txt

echo "==> Staging frontend into backend/static"
# Resolve paths relative to this script so it works regardless of cwd
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
STATIC_DIR="$SCRIPT_DIR/static"

rm -rf "$STATIC_DIR"
cp -r "$REPO_ROOT/frontend" "$STATIC_DIR"
rm -f "$STATIC_DIR/server.py"

echo "==> Frontend staged at $STATIC_DIR"
ls -la "$STATIC_DIR"
