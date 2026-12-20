"""Annual footprint of an AI usage profile, from the per-response lookup grid.

A profile says who uses AI, how often, how long the answers are and which models
they use. Everything is a range because the per-response figures are ranges.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

GRID = Path(__file__).resolve().parents[2] / "data" / "impact_grid.json"
METRICS = ("kwh", "kgco2e", "kgco2e_embodied", "water_l")


def _interp(rows: list[dict], tokens: float, metric: str) -> list[float]:
    pts = [r["tokens"] for r in rows]
    if tokens <= pts[0]:
        return [v * tokens / pts[0] for v in rows[0][metric]]
    for a, b in zip(rows, rows[1:]):
        if tokens <= b["tokens"]:
            w = (tokens - a["tokens"]) / (b["tokens"] - a["tokens"])
            return [a[metric][i] + w * (b[metric][i] - a[metric][i]) for i in range(2)]
    last = rows[-1]
    return [v * tokens / last["tokens"] for v in last[metric]]


@dataclass
class Profile:
    name: str
    users: int
    responses_per_user_day: float
    tokens_per_response: float
    working_days: int = 220
    model_mix: dict[str, float] = field(default_factory=dict)  # model id -> share of responses
    zone: str = "default"

    @property
    def responses_per_year(self) -> float:
        return self.users * self.responses_per_user_day * self.working_days


def annual(profile: Profile, grid: dict | None = None) -> dict:
    g = grid or json.loads(GRID.read_text())
    total = {m: [0.0, 0.0] for m in METRICS}
    share_sum = sum(profile.model_mix.values())
    for model, share in profile.model_mix.items():
        rows = g["grid"][model][profile.zone]
        n = profile.responses_per_year * share / share_sum
        for m in METRICS:
            lo, hi = _interp(rows, profile.tokens_per_response, m)
            total[m][0] += lo * n
            total[m][1] += hi * n
    return {
        "profile": profile.name,
        "responses_per_year": profile.responses_per_year,
        "mwh": [v / 1000 for v in total["kwh"]],
        "tco2e": [v / 1000 for v in total["kgco2e"]],
        "tco2e_embodied": [v / 1000 for v in total["kgco2e_embodied"]],
        "water_m3": [v / 1000 for v in total["water_l"]],
    }


# Worked example for the same fictional company as the Supplier Alignment Tracker.
# Every usage number below is an assumption chosen to be plausible, not a measurement.
NORTHWALL = [
    Profile("Everyday assistant (all staff)", users=300, responses_per_user_day=20, tokens_per_response=400,
            model_mix={"openai/gpt-5.4": 0.6, "anthropic/claude-sonnet-5-5": 0.25, "google/gemini-3.5-flash": 0.15}),
    Profile("Coding agents (engineering)", users=80, responses_per_user_day=150, tokens_per_response=1500,
            model_mix={"anthropic/claude-sonnet-5-5": 0.7, "openai/gpt-5.4": 0.3}),
]

if __name__ == "__main__":
    for p in NORTHWALL:
        r = annual(p)
        print(p.name, {k: [round(x, 2) for x in v] if isinstance(v, list) else v for k, v in r.items()})
