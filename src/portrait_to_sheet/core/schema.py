from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class CharacterVisualCard:
    source_image: str
    subject: dict[str, Any] = field(default_factory=dict)
    clothing: dict[str, Any] = field(default_factory=dict)
    pose: dict[str, Any] = field(default_factory=dict)
    composition: dict[str, Any] = field(default_factory=dict)
    lighting: dict[str, Any] = field(default_factory=dict)
    color: dict[str, Any] = field(default_factory=dict)
    background: dict[str, Any] = field(default_factory=dict)
    style: dict[str, Any] = field(default_factory=dict)
    positive_prompt: str = ""
    negative_prompt: str = ""
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_image": self.source_image,
            "subject": self.subject,
            "clothing": self.clothing,
            "pose": self.pose,
            "composition": self.composition,
            "lighting": self.lighting,
            "color": self.color,
            "background": self.background,
            "style": self.style,
            "positive_prompt": self.positive_prompt,
            "negative_prompt": self.negative_prompt,
            "notes": self.notes,
        }


@dataclass
class TurnaroundPrompt:
    character_id: str
    views: dict[str, dict[str, Any]]
    shared_prompt: str
    negative_prompt: str
    source_image: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "character_id": self.character_id,
            "source_image": self.source_image,
            "shared_prompt": self.shared_prompt,
            "negative_prompt": self.negative_prompt,
            "views": self.views,
        }
