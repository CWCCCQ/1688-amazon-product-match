from __future__ import annotations

from typing import Any
from urllib.parse import urlencode

import requests
from bs4 import BeautifulSoup

from ..config import settings
from .base import WebSearch


class DuckDuckGoHTML(WebSearch):
    """
    一个最简“能跑”的 web search。
    生产建议换成可控的搜索 API（Serper/Brave/SerpAPI 等）并做域名白名单。
    """

    def search(self, query: str, k: int = 5) -> list[dict[str, Any]]:
        params = {"q": query}
        url = "https://duckduckgo.com/html/?" + urlencode(params)
        response = requests.get(
            url,
            timeout=settings.http_timeout,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        results = []
        for anchor in soup.select("a.result__a")[:k]:
            title = anchor.get_text(" ", strip=True)
            href = anchor.get("href")
            results.append({"title": title, "url": href})
        return results
