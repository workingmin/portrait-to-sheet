from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import quote

from portrait_to_sheet.core.config import AppConfig


def safe_slug(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "character"


def character_dirs(config: AppConfig, character_id: str) -> dict[str, Path]:
    slug = safe_slug(character_id)
    prompt_dir = config.prompt_dir / slug
    character_dir = config.character_dir / slug
    output_dir = config.output_dir / slug

    for directory in (prompt_dir, character_dir, output_dir):
        directory.mkdir(parents=True, exist_ok=True)

    return {
        "prompt": prompt_dir,
        "character": character_dir,
        "output": output_dir,
    }


def default_character_id(image_path: Path) -> str:
    return safe_slug(image_path.stem)


def encoded_image_ref(path: Path) -> str:
    return "file://" + quote(str(path.resolve()))
