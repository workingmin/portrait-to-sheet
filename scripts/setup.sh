#!/usr/bin/env bash
# One-click local environment setup for portrait-to-sheet.
#
# Usage:
#   ./scripts/setup.sh                 # Full setup: Python venv, Ollama, models, check
#   ./scripts/setup.sh --check         # Check environment only
#   ./scripts/setup.sh --python-only   # Prepare Python virtual environment
#   ./scripts/setup.sh --ollama-only   # Install or verify Ollama
#   ./scripts/setup.sh --models-only  # Pull models through Ollama
#   ./scripts/setup.sh --force-pull    # Re-pull models when model download is enabled

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

INSTALL_DIR="$PROJECT_ROOT/scripts/install"

RUN_PYTHON=1
RUN_OLLAMA=1
RUN_MODELS=1
FORCE_PULL=0

usage() {
  cat <<'EOF'
Usage: ./scripts/setup.sh [options]

Options:
  --check           Check environment only; do not install or pull anything
  --python-only     Prepare Python virtual environment only
  --ollama-only     Install or verify Ollama only
  --models-only     Pull models through Ollama only
  --force-pull      Force re-pull models during model download
  -h, --help        Show this help message
EOF
}

log() {
  printf '[setup] %s\n' "$*"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check)
      RUN_PYTHON=0
      RUN_OLLAMA=0
      RUN_MODELS=0
      ;;
    --python-only)
      RUN_OLLAMA=0
      RUN_MODELS=0
      ;;
    --ollama-only)
      RUN_PYTHON=0
      RUN_MODELS=0
      ;;
    --models-only)
      RUN_PYTHON=0
      RUN_OLLAMA=0
      ;;
    --force-pull)
      FORCE_PULL=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      log "未知参数：$1"
      usage
      exit 1
      ;;
  esac
  shift
done

if [[ "$RUN_PYTHON" == "1" ]]; then
  log "准备 Python 虚拟环境"
  "$INSTALL_DIR/setup_python_env.sh"
fi

if [[ "$RUN_OLLAMA" == "1" ]]; then
  log "检查并安装 Ollama"
  "$INSTALL_DIR/install_ollama.sh"
fi

if [[ "$RUN_MODELS" == "1" ]]; then
  log "通过 Ollama 拉取本地模型"
  FORCE_PULL="$FORCE_PULL" "$INSTALL_DIR/download_models.sh"
fi

log "执行环境检查"
"$PROJECT_ROOT/scripts/run.sh" check

log "安装流程完成"
