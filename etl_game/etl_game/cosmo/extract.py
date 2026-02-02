from __future__ import annotations

from .intent import IntentCard


def extract_intent_from_cn(raw: dict) -> IntentCard:
    """
    快速版抽取器：规则/字典即可。后续你可以用 LLM 做更强抽取。
    """
    title = raw.get("title_cn", "")
    attrs = raw.get("attrs", {}) or {}

    card = IntentCard()

    if "手机支架" in title or "支架" in title:
        card.add("is_a", "phone stand")
    if "车载" in title or "出风口" in title:
        card.add("used_in_loc", "car")
        card.add("used_with", "car vent")

    if "磁吸" in title:
        card.add("capable_of", "magnetic")
    if "重力" in title:
        card.add("capable_of", "gravity clamp")
    if "旋转" in title or str(attrs.get("旋转", "")):
        card.add("capable_of", "360 rotation")

    card.add("used_for_eve", "driving navigation")
    card.add("used_by", "driver")
    card.add("used_for_aud", "smartphone users")
    card.add("used_to", "hands-free phone viewing")

    if str(attrs.get("是否带电", "")).strip() == "是":
        pass

    return card
