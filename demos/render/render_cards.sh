#!/usr/bin/env bash
# Re-render all 4 Retina (3200x1920) X launch cards from demos/render/*.html using headless Chrome.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CHROME="${CHROME_BIN:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"

if [ ! -x "$CHROME" ]; then
  CHROME="$(command -v google-chrome || command -v chromium || true)"
fi
if [ -z "$CHROME" ]; then
  echo "error: Chrome/Chromium not found. Set CHROME_BIN to your browser binary." >&2
  exit 1
fi

for pair in \
  "card-01-palette-swap.html:x-01-palette-swap.png" \
  "card-02-design-brief.html:x-02-design-brief.png" \
  "card-03-usecase-tests.html:x-03-usecase-tests.png" \
  "card-04-prompt-budget-writer.html:x-04-prompt-budget-writer.png"
do
  src="${pair%%:*}"
  dst="${pair##*:}"
  "$CHROME" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
    --window-size=1600,960 --force-device-scale-factor=2 --virtual-time-budget=6000 \
    --screenshot="$ROOT/demos/assets/$dst" \
    "file://$ROOT/demos/render/$src" 2>/dev/null
  echo "Rendered demos/assets/$dst"
done
