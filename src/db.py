from __future__ import annotations
import psycopg2
import psycopg2.extras
from contextlib import contextmanager
from typing import List, Dict, Iterable, Optional

DDL = """CREATE TABLE IF NOT EXISTS job_listings (
 id SERIAL PRIMARY KEY,
 job_title VARCHAR(255),
 company_name VARCHAR(255),
 location VARCHAR(255),
 job_url VARCHAR(512) UNIQUE,
 salary_info TEXT,
 job_description TEXT,
 source_site VARCHAR(100),
 scraped_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);"""

@contextmanager
def get_conn(dsn: str):
    conn = psycopg2.connect(dsn)
    try:
        yield conn
    finally:
        conn.close()


def init_db(dsn: str):
    with get_conn(dsn) as conn, conn.cursor() as cur:
        cur.execute(DDL)
        conn.commit()


def insert_job_summaries(dsn: str, rows: List[Dict]):
    if not rows:
        return 0
    sql = ("INSERT INTO job_listings (job_title, company_name, location, job_url, salary_info, source_site) "
           "VALUES (%(job_title)s, %(company_name)s, %(location)s, %(job_url)s, %(salary_info)s, %(source_site)s) "
           "ON CONFLICT (job_url) DO NOTHING")
    with get_conn(dsn) as conn, conn.cursor() as cur:
        psycopg2.extras.execute_batch(cur, sql, rows, page_size=100)
        conn.commit()
    return len(rows)


def fetch_jobs_without_description(dsn: str, limit: Optional[int] = None) -> List[Dict]:
    q = "SELECT job_url FROM job_listings WHERE job_description IS NULL"
    if limit:
        q += " LIMIT %s"
    with get_conn(dsn) as conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        if limit:
            cur.execute(q, (limit,))
        else:
            cur.execute(q)
        return list(cur.fetchall())


def update_job_description(dsn: str, job_url: str, description: str):
    sql = "UPDATE job_listings SET job_description=%s WHERE job_url=%s"
    with get_conn(dsn) as conn, conn.cursor() as cur:
        cur.execute(sql, (description, job_url))
        conn.commit()
