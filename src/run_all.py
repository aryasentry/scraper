"""Unified runner: scrape Wellfound + second source then dynamic descriptions."""
from __future__ import annotations
import logging
import argparse
from .scrape_jobs_static import scrape_wellfound_list
from .scrape_jobs_static_source2 import scrape_source2
from .scrape_jobs_dynamic import scrape_dynamic

def main(argv=None):
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
    parser = argparse.ArgumentParser(description='Run full job scraping pipeline')
    parser.add_argument('--pages', type=int, help='Pages for Wellfound')
    parser.add_argument('--term', type=str, help='Search term override')
    parser.add_argument('--location', type=str, help='Location override')
    parser.add_argument('--dynamic-limit', type=int, help='Limit dynamic detail fetches')
    parser.add_argument('--no-headless', action='store_true', help='Run browser visible (disable headless)')
    args = parser.parse_args(argv)

    summaries = scrape_wellfound_list(pages=args.pages, term=args.term, location=args.location)
    logging.info("Wellfound summaries: %d", len(summaries))
    scrape_source2()
    scrape_dynamic(limit=args.dynamic_limit, headless=not args.no_headless)

if __name__ == '__main__':  # pragma: no cover
    main()
