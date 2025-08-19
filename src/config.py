from __future__ import annotations
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Settings:
    pg_dsn: str
    search_term: str = "Data Analyst"
    location: str = "United Kingdom"
    pages: int = 2  
    source_site: str = "Wellfound"
    headless: bool = True


def get_settings() -> Settings:
    dsn = os.environ.get("PG_DSN")
    if not dsn:
        raise RuntimeError("PG_DSN not set in environment (.env)")
    headless_env = os.environ.get("HEADLESS", "true").lower()
    headless = headless_env in {"1", "true", "yes", "on"}
    return Settings(
        pg_dsn=dsn,
        search_term=os.environ.get("SEARCH_TERM", "Data Analyst"),
        location=os.environ.get("LOCATION", "United Kingdom"),
        pages=int(os.environ.get("PAGES", "2")),
        source_site="Wellfound",
        headless=headless,
    )
