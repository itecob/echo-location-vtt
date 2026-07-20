#!/usr/bin/env bash
set -euo pipefail

APP_DIR='/home/itecob/echo-location-vtt'
PYTHON_BIN="$APP_DIR/.venv/bin/python"
LOG_FILE='/tmp/echo-location-vtt.log'
RUNTIME='echo_vtt.integrated_runtime'
cd "$APP_DIR"

PROCESS_PREFIX="$PYTHON_BIN -c from $RUNTIME import main; raise SystemExit(main())"

matching_pids() {
  for proc_dir in /proc/[0-9]*; do
    pid=${proc_dir#/proc/}
    [ -r "$proc_dir/cmdline" ] || continue
    command_line=$(tr "\0" " " <"$proc_dir/cmdline")
    case "$command_line" in
      "$PROCESS_PREFIX"*) printf "%s\n" "$pid" ;;
    esac
  done
}

for pid in $(matching_pids); do
  kill -TERM "$pid" 2>/dev/null || true
done

deadline=$((SECONDS + 5))
while [ "$SECONDS" -lt "$deadline" ]; do
  [ -z "$(matching_pids)" ] && break
  sleep 1
done

for pid in $(matching_pids); do
  kill -KILL "$pid" 2>/dev/null || true
done

setsid "$PYTHON_BIN" -c "from $RUNTIME import main; raise SystemExit(main())" \
  </dev/null >"$LOG_FILE" 2>&1 &
