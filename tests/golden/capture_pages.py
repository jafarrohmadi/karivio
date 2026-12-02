"""
Render every server-side page with a matrix of inputs and dump the HTML to a JSON file.
Used to prove a template refactor is byte-identical:

    python tests/golden/capture_pages.py /tmp/golden_before.json   # before refactor
    python tests/golden/capture_pages.py /tmp/golden_after.json    # after refactor
    python tests/golden/compare.py /tmp/golden_before.json /tmp/golden_after.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

USERS = [
    None,
    {"full_name": "Budi Santoso", "email": "budi@karivio.test", "tier": "UNPAID", "headline": "Staff Finance"},
    {"full_name": "Siti Aminah Rahma", "email": "siti@karivio.test", "tier": "STANDAR"},
    {"full_name": "Andi <b>X</b>", "email": "andi@karivio.test", "tier": "PRO", "headline": "Tax & Audit"},
    {"full_name": "Dewi", "email": "dewi@karivio.test", "tier": "VIP", "headline": "HR"},
]
PROFILE = {
    "personal_info": {"full_name": "Budi Santoso", "headline": "Finance Staff", "email": "b@x.id", "phone": "0812",
                      "city": "Bandung", "linkedin": "linkedin.com/in/budi"},
    "education": [{"school": "UNPAD", "degree": "S1", "field_of_study": "Akuntansi", "start_year": "2015", "end_year": "2019", "grade": "3.6"}],
    "skills": ["Excel", "Tax", "SAP"], "summary": "Profesional keuangan.",
}
TAILORED = {
    "headline": "Finance & Tax <Specialist>", "summary": "Ringkasan & <ok>.",
    "skills": ["Excel", "Tax & VAT", "SAP"],
    "experiences": [
        {"title": "Staff", "company": "PT A & B", "period": "2019-2022", "location": "Jakarta", "bullets": ["Menyusun laporan", "Rekonsiliasi <bank>"]},
        {"title": "Intern", "company": "PT C", "period": "2018", "bullets": []},
    ],
}


def capture():
    out = {}

    def put(key, fn, *a, **kw):
        try:
            out[key] = fn(*a, **kw)
        except Exception as exc:  # record failures so before/after must fail identically
            out[key] = f"__ERROR__ {type(exc).__name__}: {exc}"

    from core import admin_page, auth_pages, blog_pages, cv_tailor, dashboard_page, landing_page, landing_page_en, legal_pages

    for lang in ("id", "en"):
        for err in (None, "Email atau sandi salah <script>"):
            put(f"login/{lang}/{bool(err)}", auth_pages.render_login_page, error_msg=err, lang=lang)
            put(f"register/{lang}/{bool(err)}", auth_pages.render_register_page, error_msg=err, lang=lang)
        for i, u in enumerate(USERS):
            put(f"pricing/{lang}/{i}", auth_pages.render_pricing_page, user_info=u, lang=lang)
        put(f"privacy/{lang}", legal_pages.render_privacy_policy_page, lang=lang)
        put(f"terms/{lang}", legal_pages.render_terms_of_service_page, lang=lang)
        for page in ("privacy", "terms", "other"):
            put(f"legalnav/{lang}/{page}", legal_pages._render_legal_nav, page, lang)
        put(f"landing/{lang}", landing_page.render_landing_page, lang=lang)
    put("forgot", auth_pages.render_forgot_password_page)
    for tok in ("abc123", "x<y>&z"):
        put(f"reset/{tok}", auth_pages.render_reset_password_page, token=tok)
    put("landing_en_direct", landing_page_en.render_landing_page_en)
    put("admin", admin_page.get_admin_html)
    put("blog/index", blog_pages.render_blog_index_page)
    arts = blog_pages.ARTICLES
    for a in arts[:3]:
        related = [x for x in arts if x["slug"] != a["slug"]][:3]
        put(f"blog/detail/{a['slug']}", blog_pages.render_blog_detail_page, a, related)
    put("blog/styles", blog_pages._get_blog_shared_styles)
    for i, u in enumerate(USERS):
        put(f"dashboard/{i}", dashboard_page.get_dashboard_html, user=u)
    for tpl in ("resume_com", "classic", "modern", None):
        put(f"cv/{tpl}", cv_tailor.render_ats_cv_html, PROFILE, TAILORED, tpl or "resume_com")
        put(f"cv_empty/{tpl}", cv_tailor.render_ats_cv_html, {}, {}, tpl or "resume_com")
    return out


if __name__ == "__main__":
    data = capture()
    with open(sys.argv[1], "w") as fh:
        json.dump(data, fh)
    errs = [k for k, v in data.items() if str(v).startswith("__ERROR__")]
    print(f"captured {len(data)} pages, {sum(len(v) for v in data.values())/1e6:.1f} MB, {len(errs)} errors")
    for k in errs[:8]:
        print("  ", k, data[k][:100])
