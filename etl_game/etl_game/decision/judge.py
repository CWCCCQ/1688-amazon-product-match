from __future__ import annotations

import json
import requests
from typing import Any

from ..config import settings


class LLMClient:
    """
    可插拔：没 key 就走“模板决策”；有 key 则走 OpenAI ChatCompletions（示例）。
    """

    def __init__(self) -> None:
        self.key = settings.openai_api_key
        self.model = settings.openai_model

    def available(self) -> bool:
        return bool(self.key)

    def chat(self, system: str, user: str) -> str:
        if not self.available():
            return json.dumps(
                {
                    "verdict": "NEED_MORE_INFO",
                    "confidence": 0.55,
                    "why": ["LLM not configured, fallback mode."],
                    "assumptions": ["Using simplified rules + cost model only."],
                    "unknowns": [
                        "Need more market demand signal (reviews/competition)."
                    ],
                    "next_actions": [
                        {
                            "action": "web_search",
                            "query": "amazon dog leash review median competition",
                        }
                    ],
                },
                ensure_ascii=False,
            )

        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        }
        response = requests.post(url, headers=headers, json=payload, timeout=40)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


def safe_json_parse(text: str) -> dict[str, Any]:
    """
    允许 LLM 输出带杂质文本；尽量截取 JSON
    """
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        return json.loads(text)
    i, j = text.find("{"), text.rfind("}")
    if i >= 0 and j > i:
        return json.loads(text[i : j + 1])
    raise ValueError("Cannot parse JSON from LLM output")
