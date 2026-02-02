from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Verdict = Literal["DOABLE", "NOT_DOABLE", "NEED_MORE_INFO"]


class TaskRequest(BaseModel):
    source_platform: str = Field(..., examples=["1688"])
    source_item_id: str = Field(..., examples=["123"])
    target_marketplace: str = Field(..., examples=["amazon_us"])
    category_hint: str | None = None
    constraints: dict[str, Any] = Field(
        default_factory=lambda: {
            "min_margin": 0.25,
            "restricted_ok": False,
            "max_weight_kg": 1.0,
        }
    )


class Evidence(BaseModel):
    type: Literal["platform_api", "web", "calc", "rule"]
    ref: str
    title: str | None = None
    source: str | None = None
    date: str | None = None
    snippet: str | None = None
    score: float | None = None


class DecisionReport(BaseModel):
    task_id: str
    verdict: Verdict
    confidence: float
    why: list[str]
    assumptions: list[str]
    unknowns: list[str]
    next_actions: list[dict[str, Any]]
    evidence: list[Evidence]
    success_passed: bool
    success_criteria: list[dict[str, Any]]
    versions: dict[str, str]
    iterations: int
