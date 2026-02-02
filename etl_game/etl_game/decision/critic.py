from __future__ import annotations

from typing import Any


def evidence_quality_score(evd: list[dict[str, Any]]) -> float:
    """
    简化证据质量：有官方域名/权威域名加分；有摘要加分；有日期加分
    """
    score = 0.0
    for e in evd:
        if e.get("type") == "web":
            url = (e.get("ref") or "").lower()
            if any(
                d in url
                for d in [
                    "amazon.com",
                    "sellercentral.amazon",
                    "developer.amazonservices",
                ]
            ):
                score += 1.0
            if any(d in url for d in ["gov", "europa.eu", "iso.org", "iec.ch"]):
                score += 1.0
            if e.get("snippet"):
                score += 0.2
            if e.get("date"):
                score += 0.1
        else:
            score += 0.1
    return round(min(score / 3.0, 1.0), 3)


def critique(
    decision: dict[str, Any], evd_quality: float, violations: list[str]
) -> dict[str, Any]:
    """
    自检器：证据弱就降置信度/触发追加搜索；有硬红线就强制 NOT_DOABLE。
    """
    out = dict(decision)
    conf = float(out.get("confidence", 0.5))

    if violations:
        out["verdict"] = "NOT_DOABLE"
        out["confidence"] = 0.9
        out.setdefault("why", [])
        out["why"] = list(out["why"]) + [
            f"Hard rule violations: {', '.join(violations)}"
        ]
        return out

    if evd_quality < 0.35 and out.get("verdict") == "DOABLE":
        out["verdict"] = "NEED_MORE_INFO"
        out["confidence"] = max(0.45, conf - 0.2)
        out.setdefault("unknowns", [])
        out["unknowns"] = list(out["unknowns"]) + [
            "Evidence quality too weak; need authoritative sources."
        ]
        out.setdefault("next_actions", [])
        out["next_actions"] = list(out["next_actions"]) + [
            {
                "action": "web_search",
                "query": "Amazon restricted products policy category compliance requirements",
            }
        ]
    return out
