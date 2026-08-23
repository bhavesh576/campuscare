#!/usr/bin/env bash
# Render build script for CampusCare backend
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

# Copy static frontend into backend/static so FastAPI can serve it at /
STATIC_DIR="$(dirname "$0")/static"
rm -rf "$STATIC_DIR"
cp -r "$(dirname "$0")/../frontend" "$STATIC_DIR"
# Drop the local dev proxy server.py — it's not needed in production
rm -f "$STATIC_DIR/server.py"
echo "Frontend staged at $STATIC_DIR"
