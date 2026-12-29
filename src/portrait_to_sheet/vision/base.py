from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class VisionClient(ABC):
    @abstractmethod
    def analyze_image(self, image_path: Path, prompt: str) -> str:
        raise NotImplementedError
