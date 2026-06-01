#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/Users/link/Documents/New project/prompt_test"
GAME_ESSENTIAL="${1:-/绝对路径/game_essential.json}"
BASELINE="${2:-/绝对路径/baseline.md}"
OUTPUT_DIR="${3:-/绝对路径/debug_out}"

cd "$PROJECT_DIR"

python trend_prompt_lab/run.py \
  --game-essential "$GAME_ESSENTIAL" \
  --baseline "$BASELINE" \
  --output-dir "$OUTPUT_DIR"
