from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class AssetGenerator(ABC):
    @abstractmethod
    def generate(self, prompt: str, negative_prompt: str, output_path: Path) -> Path:
        raise NotImplementedError
