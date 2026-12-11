#!/bin/bash
# Lingomap: build site from src/ into public/ and push (Cloudflare auto-deploys main).
# Usage (from repo root): tools/deploy.sh "opis zmiany"
set -e
cd "$(dirname "$0")/.."
MSG="${1:-Update site}"
(cd src && python3 build.py && rm -rf ../public && mv dist ../public)
git add -A
git diff --cached --quiet && { echo "no changes"; exit 0; }
git -c user.name="JaroMike" -c user.email="mjaroszek007@gmail.com" commit -qm "$MSG"
git -c push.negotiate=true push
