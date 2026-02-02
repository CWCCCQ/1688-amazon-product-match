from __future__ import annotations

from pathlib import Path

import yaml


def load_yaml(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def apply_risk_rules(raw: dict, ruleset: dict) -> tuple[list[str], list[str]]:
    """
    返回：violations（硬红线）、warnings（软风险）
    """
    violations: list[str] = []
    warnings: list[str] = []
    attrs = raw.get("attrs", {}) or {}
    title = raw.get("title_cn", "")

    if str(attrs.get("是否带电", "")).strip() == "是":
        msg = ruleset.get("battery", {}).get(
            "message", "Contains battery/electric component"
        )
        if ruleset.get("battery", {}).get("hard_block", True):
            violations.append(msg)
        else:
            warnings.append(msg)

    for kw in ruleset.get("brand_watchlist", []):
        if kw.lower() in title.lower():
            warnings.append(f"Potential trademark/brand risk keyword: {kw}")

    return violations, warnings
