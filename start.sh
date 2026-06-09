#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${1:-${PORT:-8505}}"
PYTHON_BIN="${PYTHON_BIN:-$ROOT_DIR/venv/bin/python}"
STREAMLIT_BIN="${STREAMLIT_BIN:-$ROOT_DIR/venv/bin/streamlit}"

if [[ ! "$PORT" =~ ^[0-9]+$ ]]; then
  echo "Port must be numeric. Usage: ./start.sh [port]"
  exit 1
fi

if [[ ! -x "$PYTHON_BIN" ]]; then
  if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="$(command -v python3)"
  else
    echo "Python was not found. Create a virtualenv or install python3."
    exit 1
  fi
fi

if [[ -x "$STREAMLIT_BIN" ]]; then
  STREAMLIT_CMD=("$STREAMLIT_BIN")
else
  STREAMLIT_CMD=("$PYTHON_BIN" -m streamlit)
fi

clean_python_cache() {
  find "$ROOT_DIR" \
    \( -path "$ROOT_DIR/venv" -o -path "$ROOT_DIR/.venv" -o -path "$ROOT_DIR/node_modules" \) -prune \
    -o -type d -name "__pycache__" -exec rm -rf {} +
  find "$ROOT_DIR" \
    \( -path "$ROOT_DIR/venv" -o -path "$ROOT_DIR/.venv" -o -path "$ROOT_DIR/node_modules" \) -prune \
    -o -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete
  rm -rf \
    "$ROOT_DIR/.pytest_cache" \
    "$ROOT_DIR/.mypy_cache" \
    "$ROOT_DIR/.ruff_cache" \
    "$ROOT_DIR/.streamlit/cache"
}

clean_streamlit_cache() {
  rm -rf "$HOME/.streamlit/cache"
}

close_port() {
  local pids=""

  if command -v lsof >/dev/null 2>&1; then
    pids="$(lsof -ti tcp:"$PORT" || true)"
  elif command -v fuser >/dev/null 2>&1; then
    pids="$(fuser "$PORT"/tcp 2>/dev/null || true)"
  fi

  if [[ -z "$pids" ]]; then
    return
  fi

  echo "Stopping process(es) on port $PORT: $pids"
  kill $pids 2>/dev/null || true
  sleep 1

  if command -v lsof >/dev/null 2>&1; then
    pids="$(lsof -ti tcp:"$PORT" || true)"
    if [[ -n "$pids" ]]; then
      kill -9 $pids 2>/dev/null || true
    fi
  fi
}

mkdir -p "$ROOT_DIR/reports" "$ROOT_DIR/logs"
cd "$ROOT_DIR"

clean_python_cache
clean_streamlit_cache
close_port

echo "Starting Streamlit on port $PORT"
exec "${STREAMLIT_CMD[@]}" run "$ROOT_DIR/ui.py" \
  --server.address 0.0.0.0 \
  --server.port "$PORT"
