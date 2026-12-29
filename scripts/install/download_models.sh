#!/usr/bin/env bash
# Pull local VLM and text models through Ollama.
#
# Defaults:
#   VLM_MODELS="qwen2.5vl:7b"
#   TEXT_MODELS="qwen2.5:7b"
#
# Examples:
#   VLM_MODELS="qwen3-vl:4b" TEXT_MODELS="qwen3:4b" ./scripts/install/download_models.sh
#   FORCE_PULL=1 ./scripts/install/download_models.sh

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

OLLAMA_HOST="${OLLAMA_HOST:-http://127.0.0.1:11434}"
FORCE_PULL="${FORCE_PULL:-0}"
VLM_MODELS="${VLM_MODELS:-qwen2.5vl:7b}"
TEXT_MODELS="${TEXT_MODELS:-qwen2.5:7b}"

log() {
  printf '[models] %s\n' "$*"
}

if ! command -v ollama >/dev/null 2>&1; then
  log "未安装 Ollama，请先运行 scripts/install/install_ollama.sh"
  exit 1
fi

log "检查 Ollama 服务：$OLLAMA_HOST"
if ! curl -fsSL "$OLLAMA_HOST/api/tags" >/dev/null; then
  log "无法连接 Ollama。可先运行 scripts/run.sh serve，或在另一个终端执行：ollama serve"
  exit 1
fi

list_local_models() {
  curl -fsSL "$OLLAMA_HOST/api/tags" | python3 -c '
import json
import sys
try:
    data = json.load(sys.stdin)
except json.JSONDecodeError:
    sys.exit(0)
for model in data.get("models", []):
    name = model.get("name", "")
    if name:
        print(name)
'
}

pull_model() {
  local model="$1"
  local local_models

  local_models="$(list_local_models)"

  if [[ "$FORCE_PULL" != "1" ]] && grep -Fxq "$model" <<<"$local_models"; then
    log "已存在，跳过：$model"
    return 0
  fi

  log "拉取模型：$model"
  ollama pull "$model"
}

for model in $VLM_MODELS; do
  pull_model "$model"
done

for model in $TEXT_MODELS; do
  pull_model "$model"
done

log "模型下载完成"
