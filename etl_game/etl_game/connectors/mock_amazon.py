from __future__ import annotations

from typing import Any

from .base import Connector


class MockAmazon(Connector):
    def fetch_item(self, item_id: str) -> dict[str, Any]:
        return {"platform": "amazon", "item_id": item_id}
