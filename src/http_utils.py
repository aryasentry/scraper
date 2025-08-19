"""HTTP helper utilities with simple retry/backoff for polite scraping."""
from __future__ import annotations
import time
import random
import logging
from typing import Optional
import requests

LOGGER = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-GB,en;q=0.8",
}


def fetch_url(
    url: str,
    *,
    timeout: int = 30,
    max_retries: int = 3,
    backoff_base: float = 0.75,
    session: Optional[requests.Session] = None,
):
    """Fetch a URL with basic exponential backoff.

    Returns a Response on HTTP 200, else None.
    """
    sess = session or requests.Session()
    for attempt in range(1, max_retries + 1):
        try:
            resp = sess.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
        except Exception as e:  # network error
            LOGGER.warning(
                "Network error attempt %s/%s %s: %s", attempt, max_retries, url, e
            )
            resp = None
        else:
            if resp.status_code == 200:
                return resp
            LOGGER.warning(
                "Non-200 (%s) attempt %s/%s for %s",
                resp.status_code,
                attempt,
                max_retries,
                url,
            )
        if attempt < max_retries:
            delay = backoff_base * (2 ** (attempt - 1))
            delay += random.uniform(0, 0.4)
            time.sleep(delay)
    return None
