#!/bin/bash
# QonaqHub — one-click start on macOS.
# Starts: PostgreSQL (Docker, :5442) → backend :8000 → QonaqHub site :5173 → QA Center API :8100 + UI :5174.
# Never kills foreign processes: if a port is busy, it reports it and suggests an alternative.
set -u
cd "$(dirname "$0")"
ROOT="$(pwd)"
RUN="$ROOT/.run"; mkdir -p "$RUN"
say() { printf "\033[1;36m▶ %s\033[0m\n" "$*"; }
warn() { printf "\033[1;33m⚠ %s\033[0m\n" "$*"; }

port_busy() { lsof -nP -iTCP:"$1" -sTCP:LISTEN -t >/dev/null 2>&1; }
ours() { [ -f "$RUN/$2.pid" ] && kill -0 "$(cat "$RUN/$2.pid")" 2>/dev/null && lsof -nP -iTCP:"$1" -sTCP:LISTEN -t | grep -qx "$(cat "$RUN/$2.pid")"; }

check_port() { # port name
  if port_busy "$1"; then
    if ours "$1" "$2"; then say "$2 already running on :$1 (started by QonaqHub)"; return 1; fi
    warn "Port $1 is used by another program (PID $(lsof -nP -iTCP:$1 -sTCP:LISTEN -t | head -1)). QonaqHub will NOT stop it."
    for alt in $(seq $(( $1 + 10 )) $(( $1 + 30 ))); do port_busy "$alt" || { warn "Safe alternative: free port $alt — set ${3:-PORT}=$alt and run again."; break; }; done
    return 2
  fi
  return 0
}

command -v docker >/dev/null || { warn "Docker Desktop is required: https://www.docker.com/products/docker-desktop"; exit 1; }
docker info >/dev/null 2>&1 || { say "Starting Docker Desktop…"; open -a Docker; for i in $(seq 1 60); do docker info >/dev/null 2>&1 && break; sleep 2; done; }

if [ ! -d .venv ]; then
  say "Creating Python virtual environment…"
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements-dev.txt
fi
[ -f .env ] || { say "Creating .env with a random JWT secret"; sed "s/^JWT_SECRET=.*/JWT_SECRET=$(.venv/bin/python -c 'import secrets;print(secrets.token_urlsafe(48))')/" .env.example > .env; }
[ -d frontend/node_modules ] || (say "npm install (frontend)…"; cd frontend && npm install --no-audit --no-fund >/dev/null)
[ -d qa_center/web/node_modules ] || (say "npm install (QA Center)…"; cd qa_center/web && npm install --no-audit --no-fund >/dev/null)

say "PostgreSQL (Docker, 127.0.0.1:5442)"
docker compose up -d db >/dev/null
for i in $(seq 1 40); do docker exec qonaqhub-db pg_isready -U qonaq >/dev/null 2>&1 && break; sleep 1; done
.venv/bin/alembic upgrade head >/dev/null 2>&1 && say "Migrations applied"
if [ "$(docker exec qonaqhub-db psql -U qonaq -d qonaqhub -Atc 'select count(*) from hotels' 2>/dev/null || echo 0)" = "0" ]; then
  say "Loading demo data"; .venv/bin/python seed_data/seed.py --reset
fi

start() { # name port cmd...
  local name=$1 port=$2; shift 2
  check_port "$port" "$name"; local rc=$?
  [ $rc -eq 0 ] || return 0
  nohup "$@" > "$RUN/$name.log" 2>&1 &
  echo $! > "$RUN/$name.pid"
  say "$name → http://localhost:$port (PID $(cat "$RUN/$name.pid"))"
}
start backend 8000 .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --app-dir backend
start frontend 5173 bash -c "cd frontend && exec npx vite --port 5173 --strictPort"
start qa_api 8100 .venv/bin/uvicorn qa_center.server.app:app --host 127.0.0.1 --port 8100
start qa_web 5174 bash -c "cd qa_center/web && exec npx vite --port 5174 --strictPort"

for i in $(seq 1 30); do curl -fs http://127.0.0.1:8000/api/health >/dev/null && break; sleep 1; done
say "Ready:"
echo "   QonaqHub      http://localhost:5173"
echo "   QA Center     http://localhost:5174   (Exam Defense Mode: /defense)"
echo "   Swagger       http://localhost:8000/docs"
echo "   Grafana       docker compose --profile monitoring up -d  →  http://localhost:3000"
echo "   Stop:         ./STOP_MAC.command"
sleep 2; open "http://localhost:5174" 2>/dev/null; open "http://localhost:5173" 2>/dev/null
