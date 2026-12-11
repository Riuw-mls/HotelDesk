@echo off
REM QonaqHub - start on Windows (Docker Desktop, Python 3.12+, Node 20+ required)
cd /d "%~dp0"
if not exist .run mkdir .run
if not exist .venv ( py -3 -m venv .venv && .venv\Scripts\pip install -r requirements-dev.txt )
if not exist .env copy .env.example .env >nul & echo Please set JWT_SECRET in .env
docker compose up -d db
timeout /t 5 >nul
.venv\Scripts\alembic upgrade head
.venv\Scripts\python seed_data\seed.py
if not exist frontend\node_modules ( pushd frontend & call npm install & popd )
if not exist qa_center\web\node_modules ( pushd qa_center\web & call npm install & popd )
for %%P in (8000 5173 8100 5174) do ( netstat -ano | findstr /R /C:":%%P .*LISTENING" >nul && echo Port %%P is busy - QonaqHub will not stop foreign programs. Choose another port. )
start "QonaqHub backend" /min .venv\Scripts\uvicorn app.main:app --host 127.0.0.1 --port 8000 --app-dir backend
start "QonaqHub site" /min cmd /c "cd frontend && npx vite --port 5173 --strictPort"
start "QA Center API" /min .venv\Scripts\uvicorn qa_center.server.app:app --host 127.0.0.1 --port 8100
start "QA Center UI" /min cmd /c "cd qa_center\web && npx vite --port 5174 --strictPort"
timeout /t 6 >nul
start http://localhost:5174
start http://localhost:5173
echo Stop: close the four "QonaqHub" / "QA Center" windows.
