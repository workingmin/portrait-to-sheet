from __future__ import annotations

import json
from typing import Any

from portrait_to_sheet.core.schema import CharacterVisualCard, TurnaroundPrompt

VIEW_NAMES = {
    "front": "正面全身站立视图，人物正对镜头，双臂自然下垂，双脚平行，表情平静",
    "side": "左侧面全身站立视图，人物面向画面左侧，身体保持直立，服装轮廓清晰",
    "back": "背面全身站立视图，人物背对镜头，头部与肩背线条清晰，发型和服装背面可见",
}


def build_shared_prompt(card: CharacterVisualCard) -> str:
    fields = [
        card.subject.get("age_appearance", ""),
        card.subject.get("gender_expression", ""),
        card.subject.get("hair", ""),
        card.subject.get("face_shape", ""),
        card.clothing.get("top", ""),
        card.clothing.get("bottom", ""),
        card.clothing.get("accessories", ""),
        card.clothing.get("color", ""),
        card.style.get("medium", ""),
    ]
    parts = [part.strip() for part in fields if str(part).strip()]
    return ", ".join(parts)


def build_turnaround_prompt(card: CharacterVisualCard) -> TurnaroundPrompt:
    shared = build_shared_prompt(card)
    views: dict[str, dict[str, Any]] = {}

    for view_key, description in VIEW_NAMES.items():
        prompt = (
            f"character turnaround sheet, full body, {shared}, "
            f"{description}, neutral studio background, consistent facial features, "
            "consistent clothing and proportions, clean reference sheet, high detail"
        )
        views[view_key] = {
            "description": description,
            "prompt": prompt,
            "negative_prompt": card.negative_prompt or "deformed anatomy, bad hands, extra fingers, face distortion, mismatched clothing, text, watermark, low resolution",
        }

    return TurnaroundPrompt(
        character_id="",
        source_image=card.source_image,
        views=views,
        shared_prompt=shared,
        negative_prompt="deformed anatomy, bad hands, extra fingers, face distortion, mismatched clothing, text, watermark, low resolution",
    )


def extract_card(raw: dict[str, Any], source_image: str) -> CharacterVisualCard:
    card = CharacterVisualCard(source_image=source_image)
    for field_name in ("subject", "clothing", "pose", "composition", "lighting", "color", "background", "style"):
        value = raw.get(field_name, {})
        if isinstance(value, dict):
            setattr(card, field_name, value)
        elif isinstance(value, str) and value.strip():
            getattr(card, field_name)["description"] = value.strip()

    card.positive_prompt = str(raw.get("positive_prompt", "")).strip()
    card.negative_prompt = str(raw.get("negative_prompt", "")).strip()
    notes = raw.get("notes", [])
    card.notes = notes if isinstance(notes, list) else [str(notes)]
    return card


def parse_model_json(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start >= 0 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise
