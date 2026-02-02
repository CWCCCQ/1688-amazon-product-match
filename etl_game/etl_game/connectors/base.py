from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Connector(ABC):
    @abstractmethod
    def fetch_item(self, item_id: str) -> dict[str, Any]:
        raise NotImplementedError


class ConnectorRegistry:
    def __init__(self) -> None:
        self._m: dict[str, Connector] = {}

    def register(self, name: str, connector: Connector) -> None:
        self._m[name] = connector

    def get(self, name: str) -> Connector:
        if name not in self._m:
            raise KeyError(f"Connector not found: {name}")
        return self._m[name]
