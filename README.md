# AI Footprint Estimator

What does a company's use of ChatGPT, Claude or Gemini cost in energy, carbon and water? This tool gives an honest range instead of a single made-up number, and says where the answer belongs in a GHG inventory.

**Live calculator:** https://parv-develops.github.io/portfolio/projects/ai-footprint-estimator/

## Why it exists

Data centres used 23% of Ireland's metered electricity in 2025, up from 5% in 2015 (CSO). Boards and staff now ask sustainability teams what their own AI rollout adds, and some Dublin sustainability job ads list "AI usage and environmental impact" as a duty. Closed model providers do not publish model sizes, so any estimate carries real uncertainty. This tool shows that uncertainty rather than hiding it.

## How it works

1. `aifootprint.grid` runs [EcoLogits](https://ecologits.ai) 0.12 (GenAI Impact) for six current models, five response lengths (100 to 8,000 output tokens) and four grid locations (provider default, Ireland, Sweden, USA). It saves the low and high estimate for energy, usage carbon, embodied carbon and water to `data/impact_grid.json`.
2. `aifootprint.scenario` turns a usage profile (people, responses a day, tokens per response, working days, model mix) into an annual range by interpolating the grid.
3. The web page runs the same maths in the browser, so it works without a server.

## Worked example: Northwall Digital (fictional)

| Use | Assumptions | MWh a year | tCO2e a year | Water, m³ |
|---|---|---|---|---|
| Everyday assistant | 300 staff, 20 responses a day, ~400 tokens | 0.93 to 1.62 | 0.39 to 0.65 | 3.4 to 6.2 |
| Coding agents | 80 engineers, 150 agent steps a day, ~1,500 tokens | 4.95 to 8.15 | 2.05 to 3.28 | 16.8 to 31.4 |

The usage numbers are assumptions chosen to be plausible, not measurements. Together they come to roughly 0.1% to 0.2% of the 1,887 tCO2e spend-based Scope 3 estimate from the [Supplier Alignment Tracker](https://github.com/parv-develops/supplier-alignment-tracker) for the same company.

## Where it goes in a GHG inventory

- AI bought as a service (ChatGPT Enterprise, Copilot, API calls): Scope 3 Category 1, purchased services. Use provider-specific data when published.
- Models hosted in your own cloud account: also Category 1, where cloud provider carbon reports apply.
- Models on your own servers: Scope 2, through the electricity you buy.

## Run it

```bash
pip install -e ".[dev]"
python -m aifootprint.grid       # rebuild data/impact_grid.json
python -m aifootprint.scenario   # print the Northwall example
pytest
```

## Limits

- Closed model sizes are estimates, which is where most of the range comes from.
- Input tokens and prompt caching are not modelled by EcoLogits yet, so long-context use is likely under-counted.
- Training emissions are not included.
- Methods disagree: Google reports 0.24 Wh for a median Gemini text prompt (Elsworth et al., 2025), while EcoLogits gives 1.7 to 3.2 Wh for a 500-token Gemini 3.5 Flash answer. They measure different things, so a disclosure should state the method and give a range.

## Sources

- EcoLogits / GenAI Impact, version 0.12.0: https://ecologits.ai
- CSO, Data Centres Metered Electricity Consumption 2025: https://www.cso.ie
- Elsworth et al., Measuring the environmental impact of delivering AI at Google scale, arXiv 2508.15734, August 2025

MIT licence. Built by Parv Sharma.
