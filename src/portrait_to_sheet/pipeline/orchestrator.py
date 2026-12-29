from __future__ import annotations

from pathlib import Path

from portrait_to_sheet.core.config import AppConfig
from portrait_to_sheet.pipeline.generation_stage import generate_assets
from portrait_to_sheet.pipeline.reverse_stage import reverse_image
from portrait_to_sheet.pipeline.turnaround_stage import build_turnaround


def run_pipeline(config: AppConfig, image_path: str | Path, character_id: str | None = None) -> dict:
    reverse_result = reverse_image(config, image_path, character_id)
    turnaround_result = build_turnaround(config, reverse_result["output_path"], character_id)
    generation_result = generate_assets(config, turnaround_result["output_path"], character_id)

    return {
        "character_id": reverse_result["character_id"],
        "reverse_result": reverse_result,
        "turnaround_result": turnaround_result,
        "generation_result": generation_result,
    }
