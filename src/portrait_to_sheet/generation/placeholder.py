from __future__ import annotations

from pathlib import Path

from portrait_to_sheet.generation.base import AssetGenerator


class PlaceholderGenerator(AssetGenerator):
    def generate(self, prompt: str, negative_prompt: str, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            "# Placeholder character asset\n\n"
            f"Positive prompt:\n{prompt}\n\n"
            f"Negative prompt:\n{negative_prompt}\n",
            encoding="utf-8",
        )
        return output_path
