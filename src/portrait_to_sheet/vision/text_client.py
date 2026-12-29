from __future__ import annotations

import requests

from portrait_to_sheet.core.config import AppConfig


class OllamaTextClient:
    def __init__(self, config: AppConfig):
        self.config = config

    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.config.text_model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0.3},
        }

        response = requests.post(
            f"{self.config.ollama_host}/api/chat",
            json=payload,
            timeout=self.config.ollama_timeout,
        )
        response.raise_for_status()
        data = response.json()
        return str(data.get("message", {}).get("content", "")).strip() or "模型未返回有效内容"
