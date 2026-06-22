#!/data/user/0/com.hermesagent.android/files/usr/bin/sh
ROOT="/sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite"
LOG_DIR="$ROOT/../../08_logs"
PIDFILE="$LOG_DIR/luna-nails-public-tunnel.pid"
if [ -f "$PIDFILE" ]; then
  PID="$(cat "$PIDFILE" 2>/dev/null || true)"
  if [ -n "$PID" ]; then kill "$PID" 2>/dev/null || true; fi
  rm -f "$PIDFILE"
fi
ps -ef 2>/dev/null | grep 'ssh .*serveo.net' | grep -v grep | while read -r _ PID _REST; do
  kill "$PID" 2>/dev/null || true
done
echo "Túnel público Luna Nails detenido."
