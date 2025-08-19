from pathlib import Path
import sys
from bs4 import BeautifulSoup

# add root
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.scrape_jobs_static_source2 import parse_source2

def test_parse_source2_empty():
    assert parse_source2('<html></html>') == []

SAMPLE_HTML = """
<section class='jobs'>
 <li>
  <a href='/remote-jobs/sample-company-senior-data-analyst-12345'>SampleCo  Senior Data Analyst</a>
 </li>
</section>
"""

def test_parse_source2_basic():
    rows = parse_source2(SAMPLE_HTML)
    assert len(rows) == 1
    assert rows[0]['job_title'] == 'Senior Data Analyst'
    assert rows[0]['company_name'] == 'SampleCo'
    assert rows[0]['job_url'].endswith('sample-company-senior-data-analyst-12345')
