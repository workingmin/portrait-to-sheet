from __future__ import annotations

from pathlib import Path

from portrait_to_sheet.core.config import AppConfig
from portrait_to_sheet.core.paths import character_dirs, default_character_id
from portrait_to_sheet.core.schema import CharacterVisualCard
from portrait_to_sheet.prompts.reverse_prompt import build_reverse_prompt
from portrait_to_sheet.prompts.turnaround_prompt import extract_card, parse_model_json
from portrait_to_sheet.utils.file import read_json, write_json
from portrait_to_sheet.utils.image import image_to_data_url
from portrait_to_sheet.vision.ollama_vlm import OllamaVisionClient


def reverse_image(config: AppConfig, image_path: str | Path, character_id: str | None = None) -> dict:
    image = Path(image_path)
    slug = character_id or default_character_id(image)
    dirs = character_dirs(config, slug)

    client = OllamaVisionClient(config)
    prompt = build_reverse_prompt(str(image.resolve()))
    raw_text = client.analyze_image(image, prompt)

    raw = parse_model_json(raw_text)
    card = extract_card(raw, source_image=str(image.resolve()))

    result = {
        "character_id": slug,
        "source_image": str(image.resolve()),
        "image_data_url": image_to_data_url(image),
        "card": card.to_dict(),
        "model": config.vlm_model,
    }

    output_path = dirs["prompt"] / "reverse_result.json"
    write_json(output_path, result)
    return {"character_id": slug, "output_path": str(output_path), "card": card.to_dict()}


def load_reverse_result(config: AppConfig, input_path: str | Path) -> CharacterVisualCard:
    raw = read_json(Path(input_path))
    return extract_card(raw.get("card", {}), source_image=raw.get("source_image", str(input_path)))
