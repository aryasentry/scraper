from __future__ import annotations
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging
from .config import get_settings
from .db import fetch_jobs_without_description, update_job_description

LOGGER = logging.getLogger(__name__)

DESC_SELECTOR = '[data-test="job-description"] , .styles_description__'  

def get_driver(headless: bool = True):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
    return driver


def scrape_dynamic(limit: int | None = None, headless: bool | None = None):
    settings = get_settings()
    headless = settings.headless if headless is None else headless
    driver = get_driver(headless=headless)
    wait = WebDriverWait(driver, 25)
    try:
        jobs = fetch_jobs_without_description(settings.pg_dsn, limit=limit)
        for idx, j in enumerate(jobs, 1):
            url = j['job_url']
            if not url:
                continue
            driver.get(url)
            try:
                elem = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, DESC_SELECTOR)))
                desc = elem.text.strip()
                update_job_description(settings.pg_dsn, url, desc)
                LOGGER.info("[%s/%s] Updated description for %s (chars=%s)", idx, len(jobs), url, len(desc))
            except Exception as e:
                LOGGER.warning("[%s/%s] Failed to extract description %s: %s", idx, len(jobs), url, e)
                continue
    finally:
        driver.quit()

if __name__ == '__main__':  
    scrape_dynamic()
