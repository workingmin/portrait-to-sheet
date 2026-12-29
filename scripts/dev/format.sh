#!/usr/bin/env bash
# Placeholder formatting script. Configure ruff/prettier after project dependencies are added.

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

echo "[format] 占位：后续接入 ruff format 与脚本格式化"
