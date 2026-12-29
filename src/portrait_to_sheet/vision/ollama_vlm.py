from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

import requests

from portrait_to_sheet.core.config import AppConfig


class OllamaVisionClient:
    def __init__(self, config: AppConfig):
        self.config = config

    def analyze_image(self, image_path: Path, prompt: str) -> str:
        payload: dict[str, Any] = {
            "model": self.config.vlm_model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                    "images": [base64.b64encode(image_path.read_bytes()).decode("utf-8")],
                }
            ],
            "stream": False,
            "options": {"temperature": 0.2},
        }

        response = requests.post(
            f"{self.config.ollama_host}/api/chat",
            json=payload,
            timeout=self.config.ollama_timeout,
        )
        response.raise_for_status()
        data = response.json()
        return str(data.get("message", {}).get("content", "")).strip() or "模型未返回有效内容"
