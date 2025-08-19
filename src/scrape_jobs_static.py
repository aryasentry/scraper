from __future__ import annotations
import time
import logging
import re
import argparse
import random
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from urllib.parse import urlencode
from .config import get_settings
from .db import insert_job_summaries, init_db
from .http_utils import fetch_url

LOGGER = logging.getLogger(__name__)
BASE = "https://wellfound.com/jobs"


def build_url(page: int, term: str, location: str) -> str:
    params = {"query": term, "location": location, "page": page}
    return f"{BASE}?{urlencode(params)}"


SALARY_PATTERN = re.compile(r'£?\d[\d,]*(?:k)?(?:\s*[-–]\s*£?\d[\d,]*(?:k)?)?', re.I)


def normalize_salary(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    txt = raw.strip()
    def expand(part: str) -> str:
        part = part.lower().replace(',', '')
        if part.endswith('k') and part[:-1].isdigit():
            return str(int(part[:-1]) * 1000)
        return part
    if '-' in txt or '–' in txt:
        sep = '-' if '-' in txt else '–'
        a, b = [p.strip(' £') for p in txt.split(sep, 1)]
        return f"{expand(a)}-{expand(b)}"
    return expand(txt.lstrip('£'))


def parse_list_page(html: str) -> List[Dict]:
    soup = BeautifulSoup(html, 'lxml')
    jobs: List[Dict] = []
    for card in soup.select('a[href*="/job/"]'):
        href = card.get('href')
        if not href or not href.startswith('/') or '/companies/' in href:
            continue
        text_space = card.get_text(" ", strip=True)
        title = text_space or None
        job_url = f"https://wellfound.com{href}" if href.startswith('/') else href
        container = card.find_parent(['div', 'li', 'article'])
        context_text = container.get_text(" ", strip=True) if container else text_space
        company = None
        location = None
        if ' at ' in context_text:
            pre, post = context_text.split(' at ', 1)
            if not title or len(pre) < len(title) + 10:
                title = pre.strip() or title
            company = post.split(' ', 1)[0][:255]
        for token in ['Remote', 'United Kingdom', 'London', 'England', 'UK']:
            if token in context_text:
                location = token
                break
        salary_match = SALARY_PATTERN.search(context_text)
        salary_info = normalize_salary(salary_match.group(0)) if salary_match else None
        jobs.append({
            'job_title': title,
            'company_name': company,
            'location': location,
            'job_url': job_url,
            'salary_info': salary_info,
        })
    seen = set()
    unique = []
    for j in jobs:
        if j['job_url'] not in seen:
            seen.add(j['job_url'])
            unique.append(j)
    return unique


def scrape_wellfound_list(pages: int | None = None, term: str | None = None, location: str | None = None) -> List[Dict]:
    settings = get_settings()
    init_db(settings.pg_dsn)
    summaries: List[Dict] = []
    sess = requests.Session()
    pages = pages or settings.pages
    term = term or settings.search_term
    location = location or settings.location
    for page in range(1, pages + 1):
        url = build_url(page, term, location)
        LOGGER.info("Fetching list page %s", url)
        resp = fetch_url(url, session=sess)
        if not resp:
            LOGGER.warning("Giving up on page %s after retries", page)
            break
        rows = parse_list_page(resp.text)
        for r in rows:
            if not r['job_title'] or not r['job_url']:
                continue
            r['source_site'] = settings.source_site
        summaries.extend(rows)
        time.sleep(0.8 + random.uniform(0, 0.6))
    if summaries:
        insert_job_summaries(settings.pg_dsn, summaries)
    LOGGER.info("Inserted %d summary rows", len(summaries))
    return summaries


def cli():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
    parser = argparse.ArgumentParser(description='Scrape Wellfound listings')
    parser.add_argument('--pages', type=int, help='Number of pages')
    parser.add_argument('--term', type=str, help='Search term override')
    parser.add_argument('--location', type=str, help='Location override')
    parser.add_argument('--show-sample', action='store_true', help='Print first few parsed rows')
    args = parser.parse_args()
    rows = scrape_wellfound_list(pages=args.pages, term=args.term, location=args.location)
    if args.show_sample:
        for r in rows[:5]:
            LOGGER.info("Sample row: %s", r)


if __name__ == '__main__':  # pragma: no cover
    cli()
