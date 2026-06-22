#!/data/user/0/com.hermesagent.android/files/usr/bin/sh
set -eu
ROOT="/sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite"
PB_HOME="/data/user/0/com.hermesagent.android/files/home/FabrickAgentVault/bin/pocketbase"
PB_LOCAL="$ROOT/pocketbase/pocketbase"
if [ -x "$PB_HOME" ]; then
  PB="$PB_HOME"
elif [ -x "$PB_LOCAL" ]; then
  PB="$PB_LOCAL"
else
  echo "PocketBase no está instalado. Ejecuta: python scripts/install_pocketbase.py"
  exit 1
fi
cd "$ROOT/pocketbase"
exec "$PB" serve --http=127.0.0.1:8090
