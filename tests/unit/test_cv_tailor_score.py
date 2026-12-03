"""The ATS score is a percentage: tailoring must never push it past 100, and must still show an improvement."""
import pytest

from core.cv_tailor import analyze_and_tailor_cv

PROFILE = {
    "personal_info": {"full_name": "Nadia Putri Rahma", "headline": "Data Analyst"},
    "skills": ["SQL", "Python", "Tableau", "Power BI", "A/B Testing", "Excel", "dbt", "Looker Studio"],
    "experiences": [{"title": "Data Analyst", "company": "PT Sinar", "description": "SQL Python Tableau dashboards A/B testing dbt Excel"}],
    "education": [{"school": "Universitas Indonesia", "degree": "S1", "field_of_study": "Statistika"}],
}

JOBS = [
    "SQL Python Tableau Power BI A/B Testing Excel dbt Looker Studio",       # everything already on the CV
    "We need a Data Analyst with SQL, Python, Tableau, A/B testing and dbt.",
    "Looking for a Kubernetes and Terraform engineer with Go and Rust experience.",  # little overlap
    "",
]


@pytest.mark.parametrize("jd", JOBS)
def test_scores_stay_within_a_percentage_and_improve(jd):
    out = analyze_and_tailor_cv(PROFILE, "Data Analyst", "PT X", jd, [], None)
    before, after = out["before_score"], out["after_score"]
    assert 0 <= before < after <= 100, (before, after)
