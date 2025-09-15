#!/bin/zsh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

# Backend venv
if [ ! -d "$BACKEND_DIR/.venv" ]; then
	python3 -m venv "$BACKEND_DIR/.venv"
fi
source "$BACKEND_DIR/.venv/bin/activate"
pip install --upgrade pip >/dev/null
pip install -r "$BACKEND_DIR/requirements.txt" >/dev/null

# Launch backend (ensure working directory is backend so 'app' is importable)
(
	cd "$BACKEND_DIR"
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
) &
BACKEND_PID=$!

deactivate

# Frontend deps
cd "$FRONTEND_DIR"
if [ ! -d node_modules ]; then
	npm install --silent
fi

( npm run dev -- --host ) &
FRONTEND_PID=$!

cd "$SCRIPT_DIR"

echo "Backend PID: $BACKEND_PID, Frontend PID: $FRONTEND_PID"
echo "Backend: http://localhost:8000 | Frontend: http://localhost:5173"

echo "Press Ctrl+C to stop both."
trap 'kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true' INT TERM
wait
