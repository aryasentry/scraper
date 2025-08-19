from __future__ import annotations
import time
import logging
from .http_utils import fetch_url
from bs4 import BeautifulSoup
from typing import List, Dict
from .config import get_settings
from .db import insert_job_summaries, init_db

LOGGER = logging.getLogger(__name__)
BASE2 = "https://weworkremotely.com/remote-jobs/search?term={term}" 

def parse_source2(html: str) -> List[Dict]:
    soup = BeautifulSoup(html, 'lxml')
    rows: List[Dict] = []
    for li in soup.select('section.jobs li a[href*="/remote-jobs/"]'):
        href = li.get('href')
        if not href:
            continue
        job_url = f"https://weworkremotely.com{href}" if href.startswith('/') else href
        text = li.get_text(" ", strip=True)
        parts = text.split('  ')
        title = parts[-1] if parts else None
        company = parts[0] if len(parts) > 1 else None
        rows.append({
            'job_title': title,
            'company_name': company,
            'location': None,
            'job_url': job_url,
            'salary_info': None,
        })
    seen = set()
    uniq = []
    for r in rows:
        if r['job_url'] not in seen:
            seen.add(r['job_url'])
            uniq.append(r)
    return uniq


def scrape_source2():
    settings = get_settings()
    init_db(settings.pg_dsn)
    term = settings.search_term.replace(' ', '+')
    url = BASE2.format(term=term)
    LOGGER.info("Fetching second source %s", url)
    resp = fetch_url(url)
    if not resp:
        LOGGER.warning("Failed to fetch second source after retries")
        return []
    rows = parse_source2(resp.text)
    for r in rows:
        r['source_site'] = 'WeWorkRemotely'
    insert_job_summaries(settings.pg_dsn, rows)
    LOGGER.info("Inserted %d rows from second source", len(rows))
    return rows

if __name__ == '__main__': 
    scrape_source2()
