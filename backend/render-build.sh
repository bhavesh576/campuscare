#!/usr/bin/env bash
# Render build script for CampusCare backend
set -o errexit
set -o pipefail
set -o nounset

echo "==> Installing Python dependencies"
pip install --upgrade pip
pip install -r requirements.txt

echo "==> Build complete (frontend served in-place from ../frontend)"
