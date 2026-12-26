#!/usr/bin/env bash
# Run reproducible CLI demos for palette-swap, token-budget, usecase-tests, and evals.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "=== 1. palette-swap: scan vibe-coded starter app ==="
python3 "$ROOT/skills/palette-swap/scripts/palette_tool.py" scan "$ROOT/demos/cli-fixtures/vibe-app"
echo
echo "=== 2. palette-swap: export paired light/dark shadcn tokens (kyoto-vermilion) ==="
python3 "$ROOT/skills/palette-swap/scripts/palette_tool.py" show kyoto-vermilion --format shadcn
echo
echo "=== 3. token-budget: project multi-turn context cost across skills/ (top 5) ==="
python3 "$ROOT/skills/token-budget/scripts/estimate_tokens.py" "$ROOT/skills" --top 5 --turns 4 --budget 100000 || true
echo
echo "=== 4. usecase-tests: naive test vs use-case test on \$100 / 3 penny-rounding bug ==="
python3 -m unittest discover -s "$ROOT/demos/cli-fixtures/usecase-bug" -p "test_demo.py" -v
echo
echo "=== 5. evals: validate trigger and output-contract datasets ==="
python3 "$ROOT/evals/check_response.py" --validate
