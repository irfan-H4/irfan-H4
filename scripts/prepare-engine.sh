#!/usr/bin/env bash
set -euo pipefail
: "${ENGINE_DIR:?Set ENGINE_DIR to a temporary directory for the pinned renderer}"
revision=ec3add6015b451b7e75c8f2a38632b5db277268c
git init -q "$ENGINE_DIR"
git -C "$ENGINE_DIR" fetch -q --depth 1 https://github.com/GermanAndresLopez/terminal-readme-github-stats.git "$revision"
git -C "$ENGINE_DIR" checkout -q --detach "$revision"
cd "$ENGINE_DIR"
npm ci --ignore-scripts --no-audit --no-fund
npm run build
