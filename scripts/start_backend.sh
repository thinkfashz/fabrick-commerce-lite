#!/data/user/0/com.hermesagent.android/files/usr/bin/sh
set -eu
ROOT="/sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite"
cd "$ROOT"
if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi
exec python -m uvicorn backend.main:app --host "${APP_HOST:-127.0.0.1}" --port "${APP_PORT:-8000}"
