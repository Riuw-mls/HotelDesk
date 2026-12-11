#!/bin/bash
# Stops ONLY the processes QonaqHub started (PIDs recorded in .run/*.pid). Foreign processes are never touched.
cd "$(dirname "$0")"
for f in .run/*.pid; do
  [ -f "$f" ] || continue
  pid=$(cat "$f"); name=$(basename "$f" .pid)
  if kill -0 "$pid" 2>/dev/null; then
    pkill -TERM -P "$pid" 2>/dev/null; kill -TERM "$pid" 2>/dev/null && echo "stopped $name (PID $pid)"
  fi
  rm -f "$f"
done
touch .run/perf.stop   # stops a running load test started by QonaqHub
if [ "${1:-}" = "--all" ]; then
  docker compose --profile monitoring --profile security --profile full stop && echo "QonaqHub containers stopped (data volume kept)"
else
  echo "PostgreSQL container keeps running (use ./STOP_MAC.command --all to stop QonaqHub containers too)."
fi
