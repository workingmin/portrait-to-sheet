#!/usr/bin/env bash
# Install Ollama on macOS or Linux. Existing installations are left unchanged.
# Usage:
#   ./scripts/install/install_ollama.sh

set -euo pipefail

log() {
  printf '[ollama] %s\n' "$*"
}

if command -v ollama >/dev/null 2>&1; then
  log "已安装：$(ollama --version 2>/dev/null || true)"
  exit 0
fi

OS="$(uname -s)"

case "$OS" in
  Darwin)
    if command -v brew >/dev/null 2>&1; then
      log "使用 Homebrew 安装"
      brew install ollama
    else
      log "未检测到 Homebrew。请先安装 Homebrew，或从 https://ollama.com/download 手动下载"
      exit 1
    fi
    ;;

  Linux)
    log "使用官方安装脚本"
    curl -fsSL https://ollama.com/install.sh | sh
    ;;

  MINGW*|MSYS*|CYGWIN*)
    log "Windows 请手动下载安装：https://ollama.com/download"
    exit 1
    ;;

  *)
    log "不支持的系统：$OS"
    exit 1
    ;;
esac

log "安装完成：$(ollama --version 2>/dev/null || true)"
