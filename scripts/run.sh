#!/usr/bin/env bash
# Unified runtime entry for portrait-to-sheet.
#
# Shell responsibilities:
#   - check local prerequisites
#   - start Ollama
#   - forward pipeline commands to the Python CLI
#
# Usage:
#   ./scripts/run.sh check
#   ./scripts/run.sh serve
#   ./scripts/run.sh reverse --input <image> [--output <json>]
#   ./scripts/run.sh turnaround --input <reverse-json> [--output <json>]
#   ./scripts/run.sh generate --input <turnaround-json> [--output <dir>]
#   ./scripts/run.sh pipeline --input <image> [--character-id <id>]
#   ./scripts/run.sh <cli-args...>

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

OLLAMA_HOST="${OLLAMA_HOST:-http://127.0.0.1:11434}"
LOG_DIR="${LOG_DIR:-/tmp/portrait-to-sheet}"
LOG_FILE="$LOG_DIR/ollama.log"

log() {
  printf '[run] %s\n' "$*"
}

err() {
  printf '[run] %s\n' "$*" >&2
}

check_cmd() {
  local name="$1"
  if command -v "$name" >/dev/null 2>&1; then
    printf '✅ %-12s %s\n' "$name" "$(command -v "$name")"
  else
    printf '❌ %-12s 未安装\n' "$name"
  fi
}

check_environment() {
  check_cmd python3
  check_cmd git
  check_cmd curl
  check_cmd ollama

  if [[ -d .venv ]]; then
    printf '✅ %-12s .venv\n' "venv"
  else
    printf '⚠️  %-12s 未检测到 .venv，可运行 scripts/setup.sh --python-only\n' "venv"
  fi

  if curl -fsSL "$OLLAMA_HOST/api/tags" >/dev/null 2>&1; then
    printf '✅ %-12s Ollama 服务可连接\n' "ollama"
  else
    printf '⚠️  %-12s Ollama 服务不可连接：%s\n' "ollama" "$OLLAMA_HOST"
  fi
}

start_ollama() {
  if ! command -v ollama >/dev/null 2>&1; then
    err "未安装 Ollama，请先运行 scripts/setup.sh --ollama-only"
    exit 1
  fi

  if curl -fsSL "$OLLAMA_HOST/api/tags" >/dev/null 2>&1; then
    log "Ollama 已在运行：$OLLAMA_HOST"
    return 0
  fi

  mkdir -p "$LOG_DIR"
  log "启动 Ollama，日志：$LOG_FILE"
  nohup ollama serve >"$LOG_FILE" 2>&1 &

  for _ in 1 2 3 4 5 6 7 8 9 10; do
    if curl -fsSL "$OLLAMA_HOST/api/tags" >/dev/null 2>&1; then
      log "Ollama 已启动：$OLLAMA_HOST"
      return 0
    fi
    sleep 1
  done

  err "Ollama 启动超时，请查看日志：$LOG_FILE"
  exit 1
}

run_python_cli() {
  local python_cmd=python3

  if [[ -x "$PROJECT_ROOT/.venv/bin/python" ]]; then
    python_cmd="$PROJECT_ROOT/.venv/bin/python"
  fi

  "$python_cmd" -m portrait_to_sheet.cli "$@"
}

require_file() {
  local path="$1"
  if [[ ! -f "$path" ]]; then
    err "文件不存在：$path"
    exit 1
  fi
}

if [[ $# -eq 0 ]]; then
  err "缺少子命令。可用：check / serve / reverse / turnaround / generate / pipeline"
  exit 1
fi

SUBCOMMAND="$1"
shift

case "$SUBCOMMAND" in
  check)
    check_environment
    ;;

  serve)
    start_ollama
    ;;

  reverse)
    local input_path=""
    local character_id=""

    while [[ $# -gt 0 ]]; do
      case "$1" in
        --input) input_path="${2:-}"; shift 2 ;;
        --character-id) character_id="${2:-}"; shift 2 ;;
        *) err "未知参数：$1"; exit 1 ;;
      esac
    done

    if [[ -z "$input_path" ]]; then
      err "用法：./scripts/run.sh reverse --input <image> [--character-id <id>]"
      exit 1
    fi
    require_file "$input_path"

    start_ollama
    if [[ -n "$character_id" ]]; then
      run_python_cli reverse --input "$input_path" --character-id "$character_id"
    else
      run_python_cli reverse --input "$input_path"
    fi
    ;;

  turnaround)
    local input_path=""
    local character_id=""

    while [[ $# -gt 0 ]]; do
      case "$1" in
        --input) input_path="${2:-}"; shift 2 ;;
        --character-id) character_id="${2:-}"; shift 2 ;;
        *) err "未知参数：$1"; exit 1 ;;
      esac
    done

    if [[ -z "$input_path" ]]; then
      err "用法：./scripts/run.sh turnaround --input <reverse-json> [--character-id <id>]"
      exit 1
    fi
    require_file "$input_path"

    if [[ -n "$character_id" ]]; then
      run_python_cli turnaround --input "$input_path" --character-id "$character_id"
    else
      run_python_cli turnaround --input "$input_path"
    fi
    ;;

  generate)
    local input_path=""
    local character_id=""

    while [[ $# -gt 0 ]]; do
      case "$1" in
        --input) input_path="${2:-}"; shift 2 ;;
        --character-id) character_id="${2:-}"; shift 2 ;;
        *) err "未知参数：$1"; exit 1 ;;
      esac
    done

    if [[ -z "$input_path" ]]; then
      err "用法：./scripts/run.sh generate --input <turnaround-json> [--character-id <id>]"
      exit 1
    fi
    require_file "$input_path"

    if [[ -n "$character_id" ]]; then
      run_python_cli generate --input "$input_path" --character-id "$character_id"
    else
      run_python_cli generate --input "$input_path"
    fi
    ;;

  pipeline)
    local input_path=""
    local character_id=""

    while [[ $# -gt 0 ]]; do
      case "$1" in
        --input) input_path="${2:-}"; shift 2 ;;
        --character-id) character_id="${2:-}"; shift 2 ;;
        *) err "未知参数：$1"; exit 1 ;;
      esac
    done

    if [[ -z "$input_path" ]]; then
      err "用法：./scripts/run.sh pipeline --input <image> [--character-id <id>]"
      exit 1
    fi
    require_file "$input_path"

    start_ollama
    if [[ -n "$character_id" ]]; then
      run_python_cli pipeline --input "$input_path" --character-id "$character_id"
    else
      run_python_cli pipeline --input "$input_path"
    fi
    ;;

  -h|--help)
    cat <<'EOF'
Usage: ./scripts/run.sh <command> [options]

Commands:
  check                                    Check Python, Git, curl, Ollama and connectivity
  serve                                    Start Ollama if it is not running
  reverse --input <image> [--output <json>]
                                           Reverse image into structured prompts
  turnaround --input <reverse-json> [--output <json>]
                                           Build three-view prompts from reverse result
  generate --input <turnaround-json> [--output <dir>]
                                           Generate character sheet assets
  pipeline --input <image> [--character-id <id>]
                                           Run the full local pipeline
EOF
    ;;

  *)
    # Forward any unknown command to the Python CLI for future extensibility.
    run_python_cli "$SUBCOMMAND" "$@"
    ;;
esac
