from __future__ import annotations

from pathlib import Path

from portrait_to_sheet.core.config import AppConfig
from portrait_to_sheet.core.paths import character_dirs
from portrait_to_sheet.pipeline.reverse_stage import load_reverse_result
from portrait_to_sheet.prompts.turnaround_prompt import build_turnaround_prompt
from portrait_to_sheet.utils.file import write_json


def build_turnaround(config: AppConfig, reverse_result: str | Path, character_id: str | None = None) -> dict:
    reverse_path = Path(reverse_result)
    card = load_reverse_result(config, reverse_path)
    slug = character_id or reverse_path.parent.name
    dirs = character_dirs(config, slug)

    turnaround = build_turnaround_prompt(card)
    turnaround.character_id = slug
    result = turnaround.to_dict()
    result["source_reverse_result"] = str(reverse_path.resolve())

    output_path = dirs["prompt"] / "turnaround_prompt.json"
    write_json(output_path, result)
    return {"character_id": slug, "output_path": str(output_path), "turnaround": result}
