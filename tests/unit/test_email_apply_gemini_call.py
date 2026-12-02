import core.email_apply as email_apply


def test_email_draft_calls_gemini_with_parameters_the_function_accepts(monkeypatch):
    """Regression: the call used max_tokens/temperature kwargs that call_gemini_api does not have (HTTP 500)."""
    import inspect

    from core.ai_drafter import call_gemini_api
    seen = {}

    def fake_gemini(*args, **kwargs):
        inspect.signature(call_gemini_api).bind(*args, **kwargs)      # raises TypeError on unknown kwargs
        seen["kwargs"] = kwargs
        return '{"to_email": "hr@x.id", "title": "Staff", "company": "PT X", "subject": "Lamaran Staff - Budi", "body": "Halo"}'

    monkeypatch.setattr("core.ai_drafter.call_gemini_api", fake_gemini)
    monkeypatch.setattr(email_apply, "call_gemini_api", fake_gemini, raising=False)
    draft = email_apply.draft_email_application(
        job_text="Dibutuhkan Staff Finance di PT X, kirim CV ke hr@x.id", profile={"personal_info": {"full_name": "Budi"}},
        api_key="a-long-enough-key", user_id="u1", use_gemini=True,
    )
    assert draft["subject"] and draft["body"]
