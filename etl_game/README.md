# ETL Game MVP

Minimal runnable framework for a 1688 → Amazon feasibility loop (demo uses phone stands) with:

- Multi-platform connectors (mock 1688/Amazon).
- COSMO intent cards (semantic slots).
- Mandatory web search evidence.
- Self-iteration loop (judge → critic → revised search).
- Versioned rulesets/prompts.

## Quickstart

```bash
cd etl_game
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -U pip
pip install -e .
cp .env.example .env
python -m etl_game.runner --demo
```

Optional API:

```bash
uvicorn etl_game.main_api:app --reload
```
