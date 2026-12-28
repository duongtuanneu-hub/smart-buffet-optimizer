#!/bin/bash
# Installs, builds, starts and opens Smart Buffet Optimizer on a Mac.
# Everything goes into this folder (backend/.venv, frontend/node_modules). Nothing global, no sudo.
# Installing and building happen again only when something they depend on has changed.
set -euo pipefail
cd "$(dirname "$0")"
VENV="$PWD/backend/.venv"
PORT="${SMART_BUFFET_PORT:-8000}"

if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then
  echo "Cần Python 3.11 trở lên: https://www.python.org/downloads/"
  exit 1
fi
if python3 -c 'import socket, sys; sys.exit(socket.socket().connect_ex(("127.0.0.1", int(sys.argv[1]))))' "$PORT"; then
  echo "Cổng $PORT đang được dùng, có thể bởi một bản đang chạy ở cửa sổ khác."
  echo "Tắt bản đó, hoặc dùng cổng khác: SMART_BUFFET_PORT=8001 ./start.command"
  exit 1
fi

digest() { find "$@" -type f -print0 | sort -z | xargs -0 shasum | shasum; }

echo "1/3 Cài backend…"
# The programs in .venv hold the path of this folder, so a moved or copied folder starts over.
if [ -f "$VENV/.sbo-backend" ] && [[ "$(cat "$VENV/.sbo-backend")" != "$PWD Python "* ]]; then
  python3 -m venv --clear "$VENV"
fi
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
# The install remembers this folder and this Python.
NEEDS="$PWD $("$VENV/bin/python" -V) $(digest backend/pyproject.toml backend/requirements.lock)"
if [ "$NEEDS" != "$(cat "$VENV/.sbo-backend" 2>/dev/null)" ]; then
  (cd backend && "$VENV/bin/python" -m pip install --quiet --disable-pip-version-check \
    -c requirements.lock -e ".[api]")
  echo "$NEEDS" > "$VENV/.sbo-backend"
fi

echo "2/3 Build giao diện…"
NEEDS="$PWD $(digest frontend/src frontend/index.html frontend/*.json frontend/vite.config.ts)"
if [ "$NEEDS" != "$(cat "$VENV/.sbo-web" 2>/dev/null)" ] || [ ! -f backend/src/smart_buffet/web/index.html ]; then
  # A Mac without Node gets a private copy inside .venv, from PyPI like the other packages.
  if ! node -e 'const [a, b] = process.versions.node.split("."); process.exit(a > 22 || (a == 22 && b >= 12) ? 0 : 1)' 2>/dev/null; then
    "$VENV/bin/python" -m pip install --quiet --disable-pip-version-check "nodejs-wheel>=24,<25"
    export PATH="$VENV/bin:$PATH"
  fi
  (cd frontend && npm ci --no-fund --no-audit --loglevel=error && npm run --silent build)
  echo "$NEEDS" > "$VENV/.sbo-web"
fi

echo "3/3 Chạy ở http://127.0.0.1:$PORT (Ctrl+C để dừng)"
if [ -z "${SBO_NO_BROWSER:-}" ]; then
  (
    for _ in $(seq 60); do
      if curl --silent --fail "http://127.0.0.1:$PORT/api/v1/health" >/dev/null; then
        open "http://127.0.0.1:$PORT/"
        break
      fi
      sleep 0.5
    done
  ) &
fi
exec "$VENV/bin/python" -m smart_buffet serve
