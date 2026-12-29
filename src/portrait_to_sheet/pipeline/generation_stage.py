from __future__ import annotations

from pathlib import Path

from portrait_to_sheet.core.config import AppConfig
from portrait_to_sheet.core.paths import character_dirs
from portrait_to_sheet.generation.placeholder import PlaceholderGenerator
from portrait_to_sheet.utils.file import read_json, write_json


def generate_assets(config: AppConfig, turnaround_path: str | Path, character_id: str | None = None) -> dict:
    path = Path(turnaround_path)
    raw = read_json(path)
    slug = character_id or path.parent.name
    dirs = character_dirs(config, slug)
    generator = PlaceholderGenerator()

    outputs: list[dict] = []
    for view, view_data in raw.get("views", {}).items():
        prompt = view_data.get("prompt", "")
        negative = view_data.get("negative_prompt", raw.get("negative_prompt", ""))
        output_file = dirs["output"] / f"{view}.md"
        generator.generate(prompt, negative, output_file)
        outputs.append({"view": view, "output_path": str(output_file), "prompt": prompt})

    manifest = {
        "character_id": slug,
        "provider": "placeholder",
        "outputs": outputs,
        "source_turnaround": str(path.resolve()),
    }
    manifest_path = dirs["output"] / "manifest.json"
    write_json(manifest_path, manifest)
    return {"character_id": slug, "output_path": str(manifest_path), "outputs": outputs}
