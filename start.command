#!/bin/bash
# Installs, builds, starts and opens Smart Buffet Optimizer on a Mac.
# Everything goes into this folder (backend_core/.venv, frontend/node_modules). Nothing global, no sudo.
# Installing and building happen again only when something they depend on has changed.
set -euo pipefail
cd "$(dirname "$0")"
VENV="$PWD/backend_core/.venv"
PORT="${SMART_BUFFET_PORT:-8000}"
# SBO_GATEWAY=1 puts Nginx in front (gateway/README.md). A gateway that cannot run is an error:
# this never goes on without it.
GATEWAY="${SBO_GATEWAY:-0}"

case "$GATEWAY" in
  0) ;;
  1)
    if ! command -v nginx >/dev/null; then
      echo "Chế độ gateway cần Nginx. Cài bằng: brew install nginx"
      exit 1
    fi
    if ! [[ "$PORT" =~ ^[1-9][0-9]*$ ]]; then
      echo "SMART_BUFFET_PORT phải là số, không bắt đầu bằng 0."
      exit 1
    fi
    ;;
  *)
    echo "SBO_GATEWAY chỉ nhận 0 (chạy trực tiếp) hoặc 1 (qua Nginx)."
    exit 1
    ;;
esac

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
# The programs in .venv hold its path, so a moved or copied one starts over.
if [ -f "$VENV/.sbo-backend" ] && [[ "$(cat "$VENV/.sbo-backend")" != "$VENV Python "* ]]; then
  python3 -m venv --clear "$VENV"
fi
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
# The install remembers its place and this Python.
NEEDS="$VENV $("$VENV/bin/python" -V) $(digest backend_core/pyproject.toml backend_core/requirements.lock)"
if [ "$NEEDS" != "$(cat "$VENV/.sbo-backend" 2>/dev/null)" ]; then
  (cd backend_core && "$VENV/bin/python" -m pip install --quiet --disable-pip-version-check \
    -c requirements.lock -e ".[api]")
  echo "$NEEDS" > "$VENV/.sbo-backend"
fi

echo "2/3 Build giao diện…"
NEEDS="$PWD $(digest frontend/src frontend/index.html frontend/*.json frontend/vite.config.ts)"
if [ "$NEEDS" != "$(cat "$VENV/.sbo-web" 2>/dev/null)" ] || [ ! -f backend_core/app/web/index.html ]; then
  # A Mac without Node gets a private copy inside .venv, from PyPI like the other packages.
  if ! node -e 'const [a, b] = process.versions.node.split("."); process.exit(a > 22 || (a == 22 && b >= 12) ? 0 : 1)' 2>/dev/null; then
    "$VENV/bin/python" -m pip install --quiet --disable-pip-version-check "nodejs-wheel>=24,<25"
    export PATH="$VENV/bin:$PATH"
  fi
  (cd frontend && npm ci --no-fund --no-audit --loglevel=error && npm run --silent build)
  echo "$NEEDS" > "$VENV/.sbo-web"
fi

echo "3/3 Chạy ở http://127.0.0.1:$PORT (Ctrl+C để dừng)"
open_when_ready() {
  [ -z "${SBO_NO_BROWSER:-}" ] || return 0
  (
    for _ in $(seq 60); do
      if curl --silent --fail "http://127.0.0.1:$PORT/api/v1/health" >/dev/null; then
        open "http://127.0.0.1:$PORT/"
        break
      fi
      sleep 0.5
    done
  ) &
}
if [ "$GATEWAY" = 0 ]; then
  open_when_ready
  exec "$VENV/bin/python" -m app serve
fi

# -- Gateway: Core listens in a private folder, Nginx is the only one with a port --
RUN=""
CORE=""
NGINX=""
stop() {
  status=$?
  trap - EXIT
  trap '' INT TERM HUP
  # Nginx first, so that Core has nothing left to answer. Then whatever else was started here.
  for pid in $NGINX $(jobs -p); do
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
  done
  [ -z "$RUN" ] || rm -rf "$RUN"
  exit "$status"
}
trap stop EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP

TEMPORARY="${TMPDIR:-/tmp}"
RUN="$(mktemp -d "${TEMPORARY%/}/sbo.XXXXXX")"  # mode 0700
if ! [[ "$RUN" =~ ^/[A-Za-z0-9/._+-]+$ ]]; then
  echo "Thư mục tạm có ký tự không dùng được. Đặt TMPDIR sang thư mục khác."
  exit 1
fi
sed -e "s|__PORT__|$PORT|g" -e "s|__RUN__|$RUN|g" gateway/nginx.conf > "$RUN/nginx.conf"
nginx -e stderr -q -t -p "$RUN" -c "$RUN/nginx.conf"

SMART_BUFFET_GATEWAY_SOCKET="$RUN/core.sock" "$VENV/bin/python" -m app serve &
CORE=$!
for _ in $(seq 120); do
  if [ -S "$RUN/core.sock" ] || ! kill -0 "$CORE" 2>/dev/null; then break; fi
  sleep 0.25
done
if ! [ -S "$RUN/core.sock" ] || ! kill -0 "$CORE" 2>/dev/null; then
  echo "Core không khởi động được. Đã dừng."
  exit 1
fi

nginx -e stderr -p "$RUN" -c "$RUN/nginx.conf" &
NGINX=$!
open_when_ready
while kill -0 "$CORE" 2>/dev/null && kill -0 "$NGINX" 2>/dev/null; do sleep 1; done
echo "Gateway hoặc Core đã dừng. Đã tắt cả hai, không chuyển sang chế độ trực tiếp."
exit 1
