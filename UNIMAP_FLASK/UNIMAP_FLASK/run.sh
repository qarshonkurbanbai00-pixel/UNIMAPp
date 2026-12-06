#!/usr/bin/env bash
# UNIMAP: macOS / Linux іске қосу скрипті
set -e
cd "$(dirname "$0")"

PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
    PY="$c"; break
  fi
done
if [ -z "$PY" ]; then
  echo "[ҚАТЕ] Python 3.9+ табылмады. https://www.python.org/downloads/"
  exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
  echo "[1/4] Виртуалды орта құрылуда (.venv)..."
  "$PY" -m venv .venv
fi
echo "[2/4] Кітапханалар орнатылуда..."
.venv/bin/python -m pip install --disable-pip-version-check -q --upgrade pip || true
.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
echo "[3/4] SQLite базасы дайындалуда..."
.venv/bin/python -m database.seed
echo "[4/4] UNIMAP іске қосылуда (браузер өздігінен ашылады). Тоқтату: Ctrl+C"
exec .venv/bin/python app.py --open
