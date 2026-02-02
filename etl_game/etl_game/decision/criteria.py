from __future__ import annotations

from typing import Any


def evaluate_success(
    *,
    raw: dict[str, Any],
    cost: dict[str, Any],
    constraints: dict[str, Any],
    evidence_quality: float,
    violations: list[str],
    category_rules: dict[str, Any] | None = None,
) -> dict[str, Any]:
    rules = category_rules or {}
    checks: list[dict[str, Any]] = []

    min_margin = max(
        float(constraints.get("min_margin", 0.0)),
        float(rules.get("min_margin", 0.0)),
    )
    margin = float(cost.get("margin", 0.0))
    checks.append(
        {
            "name": "margin",
            "passed": margin >= min_margin,
            "detail": f"margin={margin:.3f} vs min={min_margin:.3f}",
        }
    )

    max_weight = min(
        float(constraints.get("max_weight_kg", 99.0)),
        float(rules.get("max_weight_kg", 99.0)),
    )
    weight = float(cost.get("weight_kg", 0.0))
    checks.append(
        {
            "name": "weight",
            "passed": weight <= max_weight,
            "detail": f"weight_kg={weight:.3f} vs max={max_weight:.3f}",
        }
    )

    min_evidence = float(rules.get("evidence_quality_min", 0.0))
    checks.append(
        {
            "name": "evidence_quality",
            "passed": evidence_quality >= min_evidence,
            "detail": f"evidence_quality={evidence_quality:.3f} vs min={min_evidence:.3f}",
        }
    )

    checks.append(
        {
            "name": "risk_violations",
            "passed": not violations,
            "detail": "no hard violations" if not violations else ", ".join(violations),
        }
    )

    for rule in rules.get("required_attrs", []):
        key = rule.get("key")
        expected = rule.get("value")
        actual = (raw.get("attrs", {}) or {}).get(key)
        passed = actual == expected
        checks.append(
            {
                "name": f"attr:{key}",
                "passed": passed,
                "detail": f"{key}={actual} expected={expected}",
            }
        )

    return {
        "passed": all(check["passed"] for check in checks),
        "checks": checks,
    }
