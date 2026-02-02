from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass
class TemplateBandit:
    """
    最小 bandit：epsilon-greedy
    """

    epsilon: float = 0.15
    stats: dict[str, dict[str, float]] = field(default_factory=dict)

    def choose(self, keys: list[str]) -> str:
        for k in keys:
            self.stats.setdefault(k, {"n": 0.0, "reward": 0.0})
        if random.random() < self.epsilon:
            return random.choice(keys)
        best = None
        best_val = -1e9
        for k in keys:
            s = self.stats[k]
            n = max(s["n"], 1.0)
            val = s["reward"] / n
            if val > best_val:
                best_val, best = val, k
        return best or random.choice(keys)

    def update(self, key: str, reward: float) -> None:
        self.stats.setdefault(key, {"n": 0.0, "reward": 0.0})
        self.stats[key]["n"] += 1.0
        self.stats[key]["reward"] += float(reward)
