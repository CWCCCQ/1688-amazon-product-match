from __future__ import annotations

from .intent import IntentCard


def generate_queries(card: IntentCard, category_hint: str | None = None) -> list[str]:
    """
    用 COSMO 槽位拼搜索 query（需求侧代理信号）
    """
    is_a = card.slots.get("is_a", [])[:1] or ["product"]
    base = is_a[0]

    caps = card.slots.get("capable_of", [])[:2]
    eve = card.slots.get("used_for_eve", [])[:1]
    used_to = card.slots.get("used_to", [])[:1]
    used_with = card.slots.get("used_with", [])[:1]

    queries = []
    if eve:
        queries.append(f"{base} for {eve[0]}")
    if used_to:
        queries.append(f"{base} for {used_to[0]}")
    if caps:
        queries.append(f"{' '.join(caps)} {base}")
    if used_with:
        queries.append(f"{base} with {used_with[0]}")
    if category_hint:
        queries.append(f"{base} {category_hint}")

    out = []
    for query in queries:
        query = query.strip()
        if query and query not in out:
            out.append(query)
    return out[:6]
