"""Build the per-response impact lookup used by the web calculator.

Engine: EcoLogits (https://ecologits.ai), an open-source method from the GenAI
Impact non-profit that estimates usage and embodied impacts of LLM API calls from
model size, generated tokens, data centre PUE/WUE and the local electricity mix.
Each value is a range (min, max) because closed models do not publish their size.

    python -m aifootprint.grid    # writes data/impact_grid.json
"""

from __future__ import annotations

import json
import warnings
from importlib.metadata import version
from pathlib import Path

from ecologits.estimations import text_impacts

MODELS = {
    "openai/gpt-5.4": "OpenAI GPT-5.4",
    "openai/gpt-5.4-mini": "OpenAI GPT-5.4 mini",
    "anthropic/claude-sonnet-5-5": "Anthropic Claude Sonnet 5.5",
    "anthropic/claude-haiku-5-5": "Anthropic Claude Haiku 5.5",
    "google/gemini-3.5-flash": "Google Gemini 3.5 Flash",
    "mistralai/mistral-medium-3.5": "Mistral Medium 3.5",
}
ZONES = {"default": "Provider default", "IRL": "Ireland", "SWE": "Sweden", "USA": "United States"}
TOKENS = [100, 250, 500, 1000, 2000, 4000, 8000]
OUT = Path(__file__).resolve().parents[2] / "data" / "impact_grid.json"


def _rng(v) -> list[float]:
    val = v.value
    return [float(val.min), float(val.max)] if hasattr(val, "min") else [float(val), float(val)]


def build() -> dict:
    grid: dict = {}
    for mid in MODELS:
        grid[mid] = {}
        for zone in ZONES:
            rows = []
            for t in TOKENS:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    r = text_impacts(mid, input_tokens=0, output_tokens=t,
                                     datacenter_location=None if zone == "default" else zone)
                rows.append({
                    "tokens": t,
                    "kwh": _rng(r.energy),
                    "kgco2e": _rng(r.gwp),
                    "kgco2e_embodied": _rng(r.embodied.gwp),
                    "water_l": _rng(r.wcf),
                })
            grid[mid][zone] = rows
    return {
        "engine": f"EcoLogits {version('ecologits')}",
        "models": MODELS,
        "zones": ZONES,
        "tokens": TOKENS,
        "grid": grid,
    }


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(build(), indent=1))
    print("wrote", OUT)
