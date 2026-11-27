#!/usr/bin/env bash
# Re-run the code metrics used in docs/00-baseline-metrics.md.
# Usage (from the repo root, with the backend venv active):  bash metrics/measure.sh
# Needs: radon (pip install radon) and Node (npx downloads jscpd/eslint on first run).
set -u
cd "$(dirname "$0")/.."

PY_SRC="backend/server.py"
[ -d backend/app ] && PY_SRC="backend/server.py backend/app"

echo "=== Backend: raw size ==="
radon raw -s $PY_SRC | sed -n '/\*\* Total \*\*/,$p'

echo; echo "=== Backend: cyclomatic complexity (C or worse listed) ==="
radon cc -s -a -nc $PY_SRC
radon cc -a $PY_SRC | tail -1

echo; echo "=== Backend: maintainability index per file ==="
radon mi -s $PY_SRC

echo; echo "=== Backend: smells counts ==="
echo "direct db calls outside repositories: $(grep -rE 'await db\.' $PY_SRC | grep -v repositories | wc -l)"
echo "inline admin checks:                  $(grep -rE "role != .admin." $PY_SRC | wc -l)"
echo "isoformat/fromisoformat occurrences:  $(grep -roE 'isoformat' $PY_SRC | wc -l)"

APP_JS=$(find frontend/src -name '*.js' -not -path '*/components/ui/*' -not -name 'use-toast.js' | sort)

echo; echo "=== Frontend: lines per hand-written file (largest first) ==="
wc -l $APP_JS | sort -rn | head -20

echo; echo "=== Frontend: duplication (jscpd) ==="
npx --yes jscpd@4 frontend/src --ignore "**/components/ui/**,**/hooks/use-toast.js" \
  --min-lines 4 --min-tokens 30 --reporters console --silent 2>/dev/null | tail -3

echo; echo "=== Frontend: smell counts ==="
echo "manual Authorization headers: $(grep -rE 'Authorization' $APP_JS | grep -v 'src/api/' | wc -l)"
echo "direct axios calls outside src/api: $(grep -rE 'axios\.(get|post|put|delete)' $APP_JS | grep -v 'src/api/' | wc -l)"
echo "ui components shipped: $(ls frontend/src/components/ui | wc -l)"
