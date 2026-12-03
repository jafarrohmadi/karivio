"""The offline CV parser (used when the plan has no Gemini) must find the school, not a fragment of a bullet."""
from core.cv_parser import _regex_parse_cv

CV = """Nadia Putri Rahma
Data Analyst · Jakarta Selatan · nadia@example.com · +62 812-3456-7890
Experience
Data Analyst — PT Sinar Retail Nusantara
• Built Tableau and Power BI dashboards used by 40+ store managers.
Education
Universitas Indonesia — S1 Statistika 2016 – 2020
GPA 3.62 / 4.00
Skills
SQL, Python, Tableau, Power BI
"""


def test_school_is_the_university_line_not_text_containing_ui():
    edu = _regex_parse_cv(CV)["education"]
    assert edu and edu[0]["school"].startswith("Universitas Indonesia")
    assert "Tableau" not in edu[0]["school"]


def test_abbreviation_alone_still_counts():
    edu = _regex_parse_cv("Budi Santoso\nITB — S1 Teknik Informatika 2015 2019\n" + "x " * 40)["education"]
    assert edu and edu[0]["school"].startswith("ITB")


def test_no_school_when_only_words_contain_the_letters():
    assert _regex_parse_cv("Andi Wijaya\nBuilt a Guide for its users\n" + "x " * 40)["education"] == []
