from __future__ import annotations


def estimate_costs(raw: dict, target: dict, thresholds: dict) -> dict:
    """
    快速版成本模型：足够用于“能不能做”的第一关。
    你后续可接 FBA 真实费率表 / Referral fee / 头程报价等。
    """
    price_ladder = raw.get("price_ladder", [])
    purchase_cny = price_ladder[0]["price_cny"] if price_ladder else 10.0
    fx = thresholds.get("fx_cny_usd", 7.2)
    purchase_usd = purchase_cny / fx

    package = raw.get("package", {}) or {}
    weight = float(package.get("weight_kg", 0.5))

    prep_usd = thresholds.get("prep_usd", 0.35)
    inbound_usd = thresholds.get("inbound_usd_per_kg", 4.0) * max(weight, 0.1)

    landed = purchase_usd + prep_usd + inbound_usd

    sell_price = thresholds.get("assumed_sell_price_usd", 18.99)
    referral_rate = thresholds.get("referral_fee_rate", 0.15)
    referral_fee = sell_price * referral_rate

    if weight <= 0.5:
        fba_fee = thresholds.get("fba_fee_small", 3.5)
    elif weight <= 1.0:
        fba_fee = thresholds.get("fba_fee_medium", 4.5)
    else:
        fba_fee = thresholds.get("fba_fee_large", 6.5)

    ad_rate = thresholds.get("ad_rate", 0.12)
    ad_cost = sell_price * ad_rate

    returns_rate = thresholds.get("returns_rate", 0.04)
    returns_reserve = sell_price * returns_rate

    amazon_cost = referral_fee + fba_fee + ad_cost + returns_reserve
    profit = sell_price - landed - amazon_cost
    margin = profit / sell_price

    return {
        "purchase_usd": round(purchase_usd, 4),
        "landed_cost_usd": round(landed, 4),
        "sell_price_usd": round(sell_price, 2),
        "amazon_cost_usd": round(amazon_cost, 4),
        "profit_usd": round(profit, 4),
        "margin": round(margin, 4),
        "weight_kg": weight,
        "referral_fee": round(referral_fee, 4),
        "fba_fee": round(fba_fee, 4),
    }
