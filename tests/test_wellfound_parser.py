from src.scrape_jobs_static import parse_list_page

SAMPLE_HTML = """
<html><body>
<div class='listing'>
  <a href='/job/12345-data-analyst'>Data Analyst</a>
  <div class='meta'>Data Analyst at AcmeCorp – Remote £60k-£80k</div>
</div>
<div class='listing'>
  <a href='/job/23456-senior-data-analyst'>Senior Data Analyst</a>
  <div class='meta'>Senior Data Analyst at BetaLtd – London £75k-£95k</div>
</div>
</body></html>
"""


def test_parse_list_page_extracts_jobs():
    rows = parse_list_page(SAMPLE_HTML)
    assert len(rows) == 2
    first = rows[0]
    assert first['job_title'].lower().startswith('data analyst')
    assert first['company_name'] == 'AcmeCorp'
    assert first['salary_info'] == '60000-80000'
