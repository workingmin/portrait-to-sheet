from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class AppConfig:
    data_dir: Path
    prompt_dir: Path
    character_dir: Path
    output_dir: Path
    ollama_host: str
    ollama_timeout: int
    vlm_model: str
    text_model: str

    @classmethod
    def load(cls, config_path: str | Path | None = None) -> AppConfig:
        path = Path(config_path) if config_path else PROJECT_ROOT / "configs" / "default.yaml"
        raw: dict[str, Any] = {}

        if path.exists():
            raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

        ollama = raw.get("ollama", {}) or {}
        models = raw.get("models", {}) or {}

        data_dir = Path(os.getenv("DATA_DIR", raw.get("data_dir", "data")))
        if not data_dir.is_absolute():
            data_dir = PROJECT_ROOT / data_dir

        return cls(
            data_dir=data_dir,
            prompt_dir=PROJECT_ROOT / raw.get("prompt_dir", "data/prompts"),
            character_dir=PROJECT_ROOT / raw.get("character_dir", "data/character_cards"),
            output_dir=PROJECT_ROOT / raw.get("output_dir", "data/outputs"),
            ollama_host=os.getenv("OLLAMA_HOST", ollama.get("host", "http://127.0.0.1:11434")).rstrip("/"),
            ollama_timeout=int(os.getenv("OLLAMA_TIMEOUT", ollama.get("timeout", 120))),
            vlm_model=os.getenv("VLM_MODEL", models.get("vision", "qwen2.5vl:7b")),
            text_model=os.getenv("TEXT_MODEL", models.get("text", "qwen2.5:7b")),
        )
