from __future__ import annotations

import requests
from bs4 import BeautifulSoup

from ..config import settings


def fetch_snippet(url: str, max_len: int = 400) -> str:
    try:
        response = requests.get(
            url,
            timeout=settings.http_timeout,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        text = soup.get_text(" ", strip=True)
        return text[:max_len]
    except Exception:
        return ""
