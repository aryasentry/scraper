# Job Listings Scraper (Wellfound + Second Source -> PostgreSQL)

## Overview
Python project to scrape UK-based "Data Analyst" (or configurable term) job listings from:
1. Wellfound (primary) – static HTML attempt with resilient retries.
2. A second remote job board (placeholder WWR example) for demonstration of multi-source ingestion.
3. Selenium enriches each listing with the full job description.

## Technology
- requests + BeautifulSoup (list pages)
- Selenium (dynamic job detail pages)
- PostgreSQL via psycopg2-binary
- Environment configuration via python-dotenv

## Project Structure
- `src/config.py` configuration loader
- `src/db.py` database helpers (create table, insert, select, update)
- `src/scrape_jobs_static.py` list page scraper (Wellfound summaries) with retry, jitter, salary normalization
- `src/scrape_jobs_static_source2.py` second source scraper (example)
- `src/scrape_jobs_dynamic.py` detail page scraper (descriptions) headless toggle
- `src/http_utils.py` shared HTTP fetch with backoff
- `schema.sql` table DDL

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item schema.sql schema_exec.sql
# Ensure DB exists beforehand: createdb internship_assessment (or via pgAdmin)
psql -d internship_assessment -f schema.sql  # or run manually
```

Create `.env` file:
```
PG_DSN=postgresql://user:pass@localhost:5432/internship_assessment
SEARCH_TERM=Data Analyst
LOCATION=United Kingdom
PAGES=2
HEADLESS=true
```

## Run Scraping
1. Primary source summaries:
```powershell
python -m src.scrape_jobs_static --pages 2 --term "Data Analyst" --location "United Kingdom" --show-sample
```
2. Second source (optional additional listings):
```powershell
python -m src.scrape_jobs_static_source2
```
3. Descriptions (dynamic enrichment):
```powershell
python -m src.scrape_jobs_dynamic  # respects HEADLESS env var
```
4. Full pipeline (all steps + dynamic):
```powershell
python -m src.run_all --pages 2 --dynamic-limit 50
```

## Table Schema
See `schema.sql` (matches assignment specification).

## Robustness Features
- Retries with exponential backoff & jitter (`http_utils.fetch_url`).
- Logging of sample rows & dynamic enrichment progress.
- Headless toggle via `HEADLESS` env or `--no-headless` flag in `run_all`.
- Salary normalization (e.g., `£60k-£80k` -> `60000-80000`).
- Basic heuristics for company & location extraction (tune selectors with real HTML).

## Remaining TODOs
- Improve selector specificity after inspecting live HTML (current are heuristic placeholders).
- Add integration test hitting a temporary in-memory DB (requires test container / local PG).
- Optional: extend schema with numeric salary_min / salary_max columns.

## License
Educational assignment project.
