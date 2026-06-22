#!/data/user/0/com.hermesagent.android/files/usr/bin/sh
set -eu
ROOT="/sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite"
LOG_DIR="$ROOT/../../08_logs"
mkdir -p "$LOG_DIR"
cd "$ROOT"

stop_matches() {
  PATTERN="$1"
  ps -ef 2>/dev/null | grep "$PATTERN" | grep -v grep | while read -r _ PID _REST; do
    kill "$PID" 2>/dev/null || true
  done
}

stop_matches "uvicorn backend.main:app"
stop_matches "uvicorn app.main:app"
stop_matches "pocketbase serve --http=127.0.0.1:8090"
sleep 1

if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi

sh scripts/start_pocketbase.sh > "$LOG_DIR/luna-nails-pocketbase.log" 2>&1 &
PB_PID=$!
echo "$PB_PID" > "$LOG_DIR/luna-nails-pocketbase.pid"

sleep 2
python - <<'PY' || true
import urllib.request
try:
    with urllib.request.urlopen('http://127.0.0.1:8090/api/health', timeout=4) as r:
        print('PocketBase OK:', r.status)
except Exception as exc:
    print('PocketBase pendiente/no disponible:', exc)
PY

echo "Dharynails Studios arriba: http://127.0.0.1:${APP_PORT:-8000}"
echo "PocketBase admin opcional: http://127.0.0.1:8090/_/"
exec python -m uvicorn app.main:app --host "${APP_HOST:-127.0.0.1}" --port "${APP_PORT:-8000}"
