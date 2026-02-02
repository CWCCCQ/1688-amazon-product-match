from __future__ import annotations

from typing import Any

from .base import Connector


class Mock1688(Connector):
    def fetch_item(self, item_id: str) -> dict[str, Any]:
        return {
            "platform": "1688",
            "item_id": item_id,
            "title_cn": "手机支架 车载出风口 重力夹 360度旋转",
            "images": ["https://example.com/img1.jpg"],
            "attrs": {"材质": "ABS", "旋转": "360度", "是否带电": "否"},
            "price_ladder": [{"qty": 1, "price_cny": 8.5}, {"qty": 50, "price_cny": 6.8}],
            "moq": 1,
            "lead_time_days": 3,
            "supplier": {"name": "某某配件厂", "score": 82},
            "package": {"weight_kg": 0.22, "size_cm": [12, 9, 6]},
        }
