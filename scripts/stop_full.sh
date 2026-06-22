#!/data/user/0/com.hermesagent.android/files/usr/bin/sh
set -eu
ps -ef 2>/dev/null | grep "uvicorn backend.main:app\|uvicorn app.main:app\|pocketbase serve --http=127.0.0.1:8090" | grep -v grep | while read -r _ PID _REST; do
  kill "$PID" 2>/dev/null || true
done
echo "Rosa Talca Studio y PocketBase detenidos."
