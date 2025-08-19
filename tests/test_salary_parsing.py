from src.scrape_jobs_static import normalize_salary, SALARY_PATTERN

def test_normalize_salary_single_value():
    assert normalize_salary("£60k") == "60000"
    assert normalize_salary("60000") == "60000"

def test_normalize_salary_range():
    assert normalize_salary("£60k-£80k") == "60000-80000"

def test_salary_pattern_matches():
    txt = "Compensation: £55k - £70k plus bonus"
    m = SALARY_PATTERN.search(txt)
    assert m
    assert normalize_salary(m.group(0)) == "55000-70000"
