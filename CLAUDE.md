# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Python-based phone-number scrapers that use Playwright browser automation to collect contact data for the dihadi platform.

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

## Commands

```bash
pytest                                          # all tests
pytest scrapers/tests/test_<name>.py           # single scraper test
pytest -k "test_<function_name>"               # single test by name
black .
isort .
flake8 .
mypy .
```

## Architecture

- `scrapers/` — one module per target source (e.g. `scrapers/justdial.py`, `scrapers/indiamart.py`)
- `scrapers/base.py` — abstract `BaseScraper` with shared Playwright lifecycle (launch, login, paginate, close)
- `scrapers/tests/` — pytest tests per scraper, using Playwright's `async_playwright` fixture
- `config/` — source-specific config (selectors, URLs, rate limits) kept separate from logic
- `utils/` — shared helpers (dedup, phone normalisation, retry wrappers)
- `output/` — gitignored; scraped CSVs/JSONs land here

Results are consumed by `dihadi-core`'s API layer.

## Code Style

- Python line length: 100 (`black` + `flake8`)
- `isort` profile: `black`
- All scrapers are `async`; use `async_playwright` context manager pattern
- Type-annotate all public functions; `mypy --strict` target

## Quality + Commits

- Commit style: `type(scope): description` (matches dihadi-core)
- No AI attribution in commit messages
- Run `black`, `isort`, `flake8`, `mypy`, and relevant `pytest` before commit
