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


# --- Gemini reply handling ---------------------------------------------------------------------
from core.cv_parser import loads_lenient_json, parse_cv_to_profile  # noqa: E402


def test_lenient_json_reads_fenced_and_trailing_comma_replies():
    assert loads_lenient_json('```json\n{"a": [1, 2,], "b": {"c": 1,},}\n```') == {"a": [1, 2], "b": {"c": 1}}
    assert loads_lenient_json('Here you go: {"a": 1} thanks') == {"a": 1}
    assert loads_lenient_json("no json here") is None
    assert loads_lenient_json('{"a": ') is None


def test_ai_experiences_survive_a_trailing_comma(monkeypatch):
    import core.ai_drafter as drafter
    seen = {}

    def fake(*args, **kwargs):
        seen.update(kwargs)
        return ('{"personal_info": {"full_name": "Nadia Putri Rahma",}, "education": [], '
                '"experiences": [{"title": "Data Analyst", "company": "PT Sinar Retail Nusantara",},], "skills": ["SQL",],}')

    monkeypatch.setattr(drafter, "call_gemini_api", fake)
    out = parse_cv_to_profile(CV, api_key="k", user_id="u1", tier="PRO")
    assert out["ai_powered"] is True
    assert out["experiences"][0]["company"] == "PT Sinar Retail Nusantara"
    assert seen.get("json_mode") is True


def test_gemini_request_asks_for_json_when_requested(monkeypatch):
    import json as _json
    import core.ai_drafter as ai
    bodies = []

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return _json.dumps({"candidates": [{"content": {"parts": [{"text": "{}"}]}}]}).encode()

    def fake_urlopen(req, timeout=0):
        bodies.append(_json.loads(req.data.decode()))
        return Resp()

    monkeypatch.setattr(ai.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(ai, "_check_and_reserve_gemini_quota", lambda **k: True)
    ai.call_gemini_api("k", "json please unique-1", json_mode=True)
    ai.call_gemini_api("k", "plain please unique-2")
    assert bodies[0]["generationConfig"]["responseMimeType"] == "application/json"
    assert "responseMimeType" not in bodies[1]["generationConfig"]


def test_fallback_skips_retired_models_and_remembers_a_404(monkeypatch):
    import io
    import json as _json
    import urllib.error
    import core.ai_drafter as ai
    tried = []

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return _json.dumps({"candidates": [{"content": {"parts": [{"text": "ok"}]}}]}).encode()

    def fake_urlopen(req, timeout=0):
        model = req.full_url.split("/models/")[1].split(":")[0]
        tried.append(model)
        if model == "gemini-flash-latest":
            raise urllib.error.HTTPError(req.full_url, 429, "quota", {}, io.BytesIO(b""))
        if model == "gemini-flash-lite-latest":
            raise urllib.error.HTTPError(req.full_url, 404, "gone", {}, io.BytesIO(b""))
        return Resp()

    monkeypatch.setattr(ai.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(ai, "_check_and_reserve_gemini_quota", lambda **k: True)
    monkeypatch.setattr(ai, "_RETIRED_MODELS", set())
    assert "gemini-2.5-flash" not in ai.GEMINI_FALLBACK_MODELS
    assert ai.call_gemini_api("k", "first unique prompt", model="gemini-flash-latest") == "ok"
    assert tried == ["gemini-flash-latest", "gemini-flash-lite-latest", "gemini-3.1-flash-lite"]
    tried.clear()
    ai.call_gemini_api("k", "second unique prompt", model="gemini-flash-latest")
    assert "gemini-flash-lite-latest" not in tried  # a 404 model is not retried in this process
