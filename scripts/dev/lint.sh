#!/usr/bin/env bash
# Placeholder lint script. Configure ruff/shellcheck after project dependencies are added.

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

echo "[lint] 占位：后续接入 ruff check、shellcheck 与 bash 语法检查"
