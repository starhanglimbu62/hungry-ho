#!/usr/bin/env sh
# Run all Hungry Ho services.
#
# This script tries to start everything needed for local development.
# Behavior:
#  - If `docker-compose` is available it calls `docker-compose up --build`.
#  - Otherwise it attempts to start services locally:
#      * activates `.venv` if present
#      * runs `python manage.py migrate`
#      * checks presence of `onnxruntime` and the ONNX model file (prints guidance)
#      * starts Celery worker and beat if `celery` is available
#      * starts Django dev server
#      * starts frontend dev server if `node` and `npm` are available in `frontend/`
#
# Logs are written into `logs/` (created if missing).

set -eu

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT_DIR"

mkdir -p logs

command_exists() {
  command -v "$1" >/dev/null 2>&1
}

echo "[run_all] Project root: $ROOT_DIR"

if command_exists docker-compose || command_exists docker; then
  echo "[run_all] docker-compose (or docker) available. Launching via docker-compose..."
  # prefer docker-compose but fall back to docker compose
  if command_exists docker-compose; then
    docker-compose up --build
    exit 0
  else
    docker compose up --build
    exit 0
  fi
fi

# Local mode
if [ -f .venv/bin/activate ]; then
  echo "[run_all] Activating virtualenv .venv"
  # shellcheck source=/dev/null
  . .venv/bin/activate
else
  echo "[run_all] No .venv found. Proceeding with system Python. Recommended: create and activate .venv"
fi

echo "[run_all] Installing/updating pip tools (no-op if already current)."
if command_exists pip; then
  pip install --upgrade pip >/dev/null 2>&1 || true
fi

echo "[run_all] Running Django migrations"
python manage.py migrate --noinput || true

# Check onnxruntime and model
echo "[run_all] Checking local ONNX model and runtime"
if python -c "import importlib,sys
importlib.util.find_spec('onnxruntime') or sys.exit(1)" >/dev/null 2>&1; then
  echo "[run_all] onnxruntime installed"
else
  echo "[run_all] onnxruntime not installed in venv; install with: pip install onnxruntime"
fi

MODEL_PATH="${ROOT_DIR}/emotions/models/emotion-ferplus-8.onnx"
if [ -f "$MODEL_PATH" ]; then
  echo "[run_all] ONNX model exists at $MODEL_PATH"
else
  echo "[run_all] ONNX model not found at $MODEL_PATH"
  echo "[run_all] The app will use heuristic or OpenAI fallback. To enable local ONNX inference, place the FER+ ONNX model at: $MODEL_PATH"
fi

# Start Celery if available
if command_exists celery; then
  echo "[run_all] Starting Celery worker (logs -> logs/celery.log)"
  celery -A hungryho worker -l info >logs/celery.log 2>&1 &
  CELERY_PID=$!
  echo "[run_all] Celery worker PID: $CELERY_PID"
  # start beat if available
  echo "[run_all] Starting Celery beat (logs -> logs/celery-beat.log)"
  celery -A hungryho beat -l info >logs/celery-beat.log 2>&1 &
  CELERY_BEAT_PID=$!
  echo "[run_all] Celery beat PID: $CELERY_BEAT_PID"
else
  echo "[run_all] Celery not installed or not in PATH; skipping worker/beat"
fi

# Start Django dev server
echo "[run_all] Starting Django dev server (logs -> logs/django.log)"
nohup python manage.py runserver 0.0.0.0:8000 >logs/django.log 2>&1 &
DJANGO_PID=$!
echo "[run_all] Django dev server PID: $DJANGO_PID"

# Start frontend if Node present
if [ -d frontend ] && command_exists node && command_exists npm; then
  echo "[run_all] Starting frontend (frontend/) via npm (logs -> logs/frontend.log)"
  (cd frontend && npm install >/dev/null 2>&1 || true; npm run dev >"$ROOT_DIR/logs/frontend.log" 2>&1) &
  FRONTEND_PID=$!
  echo "[run_all] Frontend PID: $FRONTEND_PID"
else
  echo "[run_all] No Node/npm or frontend folder not present — skipping frontend dev server"
fi

echo "[run_all] All services started in local mode. Tail logs with e.g. 'tail -f logs/django.log'"
echo "[run_all] To stop backgrounded processes run 'kill PID' for the listed PIDs above"

wait
