from __future__ import annotations

from typing import Dict, List

from pydantic import BaseModel, Field

SLOTS = [
    "is_a",
    "capable_of",
    "used_to",
    "used_for_eve",
    "used_for_aud",
    "used_in_loc",
    "used_with",
    "used_by",
]


class IntentCard(BaseModel):
    slots: Dict[str, List[str]] = Field(default_factory=lambda: {s: [] for s in SLOTS})

    def add(self, slot: str, value: str) -> None:
        if slot not in self.slots:
            self.slots[slot] = []
        val = value.strip()
        if val and val not in self.slots[slot]:
            self.slots[slot].append(val)
