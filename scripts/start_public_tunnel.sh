#!/data/user/0/com.hermesagent.android/files/usr/bin/sh
set -eu
ROOT="/sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite"
LOG_DIR="$ROOT/../../08_logs"
mkdir -p "$LOG_DIR" /data/user/0/com.hermesagent.android/files/home/.ssh
LOG="$LOG_DIR/luna-nails-public-tunnel.log"
PIDFILE="$LOG_DIR/luna-nails-public-tunnel.pid"
URLFILE="$LOG_DIR/luna-nails-public-url.txt"

if [ -f "$PIDFILE" ]; then
  OLD="$(cat "$PIDFILE" 2>/dev/null || true)"
  if [ -n "$OLD" ]; then kill "$OLD" 2>/dev/null || true; fi
fi
ps -ef 2>/dev/null | grep 'ssh .*serveo.net' | grep -v grep | while read -r _ PID _REST; do
  kill "$PID" 2>/dev/null || true
done
: > "$LOG"
rm -f "$URLFILE"

ssh -tt \
  -o UserKnownHostsFile=/data/user/0/com.hermesagent.android/files/home/.ssh/known_hosts \
  -o StrictHostKeyChecking=no \
  -o ServerAliveInterval=30 \
  -o ExitOnForwardFailure=yes \
  -R 80:127.0.0.1:8000 serveo.net > "$LOG" 2>&1 &
PID=$!
echo "$PID" > "$PIDFILE"

for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
  URL="$(grep -Eo 'https://[^ ]+' "$LOG" | head -n 1 | tr -d '\r' || true)"
  if [ -n "$URL" ]; then
    echo "$URL" > "$URLFILE"
    echo "$URL"
    exit 0
  fi
  if ! kill -0 "$PID" 2>/dev/null; then
    echo "El túnel se cerró antes de entregar URL. Log: $LOG" >&2
    sed -n '1,80p' "$LOG" >&2 || true
    exit 1
  fi
  sleep 1
done

echo "No se obtuvo URL pública todavía. Revisa: $LOG" >&2
exit 1
