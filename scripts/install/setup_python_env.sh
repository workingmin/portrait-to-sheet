#!/usr/bin/env bash
# Create and activate the project Python virtual environment.
# Usage:
#   ./scripts/install/setup_python_env.sh
#   PYTHON_BIN=python3.12 VENV_DIR=.venv DEV=0 ./scripts/install/setup_python_env.sh

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

PYTHON_BIN="${PYTHON_BIN:-python3}"
VENV_DIR="${VENV_DIR:-.venv}"
INSTALL_DEV="${INSTALL_DEV:-1}"

log() {
  printf '[setup] %s\n' "$*"
}

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  log "未找到 Python：$PYTHON_BIN"
  exit 1
fi

log "检查 Python 版本"
"$PYTHON_BIN" --version

if [[ ! -d "$VENV_DIR" ]]; then
  log "创建虚拟环境：$VENV_DIR"
  "$PYTHON_BIN" -m venv "$VENV_DIR"
else
  log "虚拟环境已存在：$VENV_DIR"
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

python -m pip install --upgrade pip setuptools wheel

if [[ "$INSTALL_DEV" == "1" && -f requirements-dev.txt ]]; then
  log "安装运行与开发依赖"
  pip install -r requirements-dev.txt
elif [[ -f requirements.txt ]]; then
  log "安装运行依赖"
  pip install -r requirements.txt
else
  log "未发现 requirements.txt，仅完成虚拟环境创建"
fi

log "完成。后续可执行：source $VENV_DIR/bin/activate"
