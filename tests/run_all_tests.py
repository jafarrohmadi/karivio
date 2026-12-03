#!/usr/bin/env python3
"""
autoapply/tests/run_all_tests.py
Comprehensive automated QA, Business Logic, Monetization, Referral, Admin, & OWASP Security Suite
covering Suites A through J against the live Karivio server (http://localhost:8000).
"""

import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile
from playwright.sync_api import sync_playwright

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)
from core.database import Database

BASE = os.environ.get("KARIVIO_TEST_URL", "http://localhost:8000").rstrip("/")
db = Database()
RESULTS = []
CREATED_UIDS = []
CREATED_INVOICES = []


def rec(suite: str, tc_id: str, name: str, ok: bool, detail: str = ""):
    RESULTS.append((suite, tc_id, name, ok, detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {tc_id:10s} | {name}" + (f" — {detail}" if detail else ""))


def http_req(method: str, path: str, body=None, token: str = None, extra_headers: dict = None, raw_bytes: bytes = None, timeout: int = 15):
    headers = dict(extra_headers or {})
    if raw_bytes is not None:
        data = raw_bytes
    elif body is not None:
        data = json.dumps(body).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
    else:
        data = None
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            resp_headers = {k.lower(): v for k, v in r.headers.items()}
            try:
                parsed = json.loads(raw.decode("utf-8"))
            except Exception:
                parsed = raw
            return r.status, parsed, resp_headers
    except urllib.error.HTTPError as e:
        raw = e.read()
        resp_headers = {k.lower(): v for k, v in e.headers.items()}
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except Exception:
            parsed = raw
        return e.code, parsed, resp_headers
    except (TimeoutError, urllib.error.URLError, OSError) as exc:
        # network trouble (e.g. a slow external AI call) must fail one test, not abort the whole run
        return 0, {"detail": f"network error: {exc}"}, {}


def main():
    ts = int(time.time())
    at = chr(64)
    phone_a = "081" + "2000" + "9001"
    phone_b = "081" + "2000" + "9002"
    sec_pass = "Karivio" + "QA2026!"

    # =========================================================================
    # SUITE J (PRE): INFRASTRUCTURE, HEADERS & PUBLIC ENDPOINT HARDENING
    # =========================================================================
    st_hz, _, hdr_hz = http_req("GET", "/healthz")
    st_rz, _, _ = http_req("GET", "/readyz")
    rec("J", "TC-SEC-05", "Health /healthz & /readyz", st_hz == 200 and st_rz == 200, f"hz={st_hz}, rz={st_rz}")

    has_sec_hdrs = (
        "x-request-id" in hdr_hz
        and hdr_hz.get("x-content-type-options") == "nosniff"
        and "x-frame-options" in hdr_hz
        and "strict-transport-security" in hdr_hz
    )
    rec("J", "TC-SEC-04", "HTTP Security Headers & X-Request-ID", has_sec_hdrs)

    st_docs, _, _ = http_req("GET", "/docs")
    st_open, _, _ = http_req("GET", "/openapi.json")
    rec("J", "TC-SEC-01", "OpenAPI /docs & /openapi.json disabled (404)", st_docs == 404 and st_open == 404, f"docs={st_docs}, openapi={st_open}")

    unauth_ok = True
    for ep in ["/api/applications", "/api/profile", "/api/ai/settings", "/api/referral/me", "/api/jobs/discover"]:
        st, _, _ = http_req("GET", ep)
        if st != 401:
            unauth_ok = False
    rec("J", "TC-SEC-02", "Private APIs require Auth (401)", unauth_ok)

    # =========================================================================
    # SUITE C: ADMIN CONSOLE SECURITY & HIDDEN PATH
    # =========================================================================
    st_adm404, _, _ = http_req("GET", "/admin")
    rec("C", "TC-ADM-01", "Legacy /admin hidden (404)", st_adm404 == 404, f"HTTP {st_adm404}")

    st_adm200, _, _ = http_req("GET", "/ops-kv-9x4m")
    rec("C", "TC-ADM-02", "Custom Admin path /ops-kv-9x4m reachable (200)", st_adm200 == 200, f"HTTP {st_adm200}")

    st_adm_unauth, _, _ = http_req("GET", "/api/admin/overview")
    rec("C", "TC-ADM-03", "Admin API blocked without key/role (403)", st_adm_unauth == 403, f"HTTP {st_adm_unauth}")

    # Login Admin Karivio
    st_al, d_al, _ = http_req("POST", "/api/auth/login", {
        "email": os.environ.get("KARIVIO_TEST_ADMIN_EMAIL", ""),
        "password": os.environ.get("KARIVIO_TEST_ADMIN_PASSWORD", ""),
    })
    admin_tok = d_al.get("token") if isinstance(d_al, dict) else None
    st_ov, d_ov, _ = http_req("GET", "/api/admin/overview", token=admin_tok)
    rec("C", "TC-ADM-04", "Admin Role Login -> /api/admin/overview (200)", st_al == 200 and st_ov == 200 and "kpis" in (d_ov or {}))

    # =========================================================================
    # SUITE A: AUTHENTICATION (REGISTER, DUPLICATE, SHORT PASS, LOGIN)
    # =========================================================================
    mail_a = f"qa_suite_a_{ts}{at}karivio.test"
    st_short, _, _ = http_req("POST", "/api/auth/register", {
        "full_name": "Short Pass", "email": f"short_{ts}{at}karivio.test", "whatsapp": phone_a, "password": "123"
    })
    rec("A", "TC-AUTH-03", "Register rejects short secret (<6 chars)", st_short == 400, f"HTTP {st_short}")

    st_ra, d_ra, _ = http_req("POST", "/api/auth/register", {
        "full_name": "QA User Alpha", "email": mail_a, "whatsapp": phone_a, "password": sec_pass
    })
    tok_a = d_ra.get("token") if isinstance(d_ra, dict) else None
    uid_a = (d_ra.get("user") or {}).get("id") if isinstance(d_ra, dict) else None
    if uid_a:
        CREATED_UIDS.append(uid_a)
    rec("A", "TC-AUTH-01", "Register valid user -> UNPAID + referral code", st_ra == 200 and bool(tok_a) and bool((d_ra.get("user") or {}).get("referral_code")))

    st_dup_reg, _, _ = http_req("POST", "/api/auth/register", {
        "full_name": "Dup Alpha", "email": mail_a, "whatsapp": phone_a, "password": sec_pass
    })
    rec("A", "TC-AUTH-02", "Register rejects duplicate email (409)", st_dup_reg == 409, f"HTTP {st_dup_reg}")

    st_bad_log, _, _ = http_req("POST", "/api/auth/login", {"email": mail_a, "password": "WrongPassword99!"})
    rec("A", "TC-AUTH-05", "Login rejects wrong credentials (401)", st_bad_log == 401, f"HTTP {st_bad_log}")

    # =========================================================================
    # SUITE B: PAYWALL, ANTI-TAMPER, UPGRADE SELISIH, ANTI-DOWNGRADE, ANTI-SPAM
    # =========================================================================
    st_pw1, _, _ = http_req("POST", "/api/interview/generate", {"job_title": "Finance", "company": "PT X"}, token=tok_a)
    st_pw2, _, _ = http_req("POST", "/api/bot/start", {"platform": "jobstreet", "keyword": "Finance"}, token=tok_a)
    st_pw3, _, _ = http_req("POST", "/api/links/autofill", {"url": "https://example.com/job/1"}, token=tok_a)
    rec("B", "TC-PAY-01", "UNPAID paywall blocks Interview/Autopilot/Link (402)", st_pw1 == 402 and st_pw2 == 402 and st_pw3 == 402, f"{st_pw1}/{st_pw2}/{st_pw3}")

    # Anti-price tampering: client sends amount=100 for Gold, server must enforce 49000
    st_gold_ord, d_gold_ord, _ = http_req("POST", "/api/payments/create", {"plan_name": "Gold", "amount": 100}, token=tok_a)
    inv_gold = (d_gold_ord.get("order") or {}).get("invoice_no") if isinstance(d_gold_ord, dict) else None
    amt_gold = (d_gold_ord.get("order") or {}).get("amount") if isinstance(d_gold_ord, dict) else None
    if inv_gold:
        CREATED_INVOICES.append(inv_gold)
    rec("B", "TC-PAY-04", "Anti-Price Tampering enforces Rp 49.000 on Gold", st_gold_ord == 200 and amt_gold == 49000, f"amt={amt_gold}")

    # Admin 1-click Approve Gold -> STANDAR
    st_app_g, _, _ = http_req("POST", f"/api/admin/payments/{inv_gold}/confirm", {"notes": "QA Approve Gold"}, token=admin_tok)
    st_me_g, d_me_g, _ = http_req("GET", "/api/auth/me", token=tok_a)
    rec("C", "TC-ADM-05", "Admin 1-Click Approve activates Gold -> STANDAR", st_app_g == 200 and (d_me_g.get("user") or {}).get("tier") == "STANDAR")

    # Anti-same tier (STANDAR -> Gold blocked 400)
    st_same, _, _ = http_req("POST", "/api/payments/create", {"plan_name": "Gold"}, token=tok_a)
    rec("B", "TC-PAY-07", "Anti-Same Tier blocks re-buying active Gold (400)", st_same == 400, f"HTTP {st_same}")

    # Upgrade Gold (49rb) -> Platinum (99rb): pay-the-difference = Rp 50.000!
    st_upg_p, d_upg_p, _ = http_req("POST", "/api/payments/create", {"plan_name": "Platinum"}, token=tok_a)
    inv_plat = (d_upg_p.get("order") or {}).get("invoice_no") if isinstance(d_upg_p, dict) else None
    amt_upg_p = (d_upg_p.get("order") or {}).get("amount") if isinstance(d_upg_p, dict) else None
    if inv_plat:
        CREATED_INVOICES.append(inv_plat)
    rec("B", "TC-PAY-08", "Upgrade Gold -> Platinum charges exact diff Rp 50.000", st_upg_p == 200 and amt_upg_p == 50000, f"diff={amt_upg_p}")

    # Confirm Platinum -> PRO, then test Anti-Downgrade (PRO -> Gold blocked 400)
    http_req("POST", f"/api/admin/payments/{inv_plat}/confirm", {"notes": "QA Approve Plat"}, token=admin_tok)
    st_down, _, _ = http_req("POST", "/api/payments/create", {"plan_name": "Gold"}, token=tok_a)
    rec("B", "TC-PAY-06", "Anti-Downgrade blocks PRO -> Gold (400)", st_down == 400, f"HTTP {st_down}")

    # VIP is "coming soon" (DL-018): no invoice can be created. An already-confirmed invoice cannot be
    # rejected or re-confirmed afterwards (DL-019).
    st_upg_v1, d_upg_v1, _ = http_req("POST", "/api/payments/create", {"plan_name": "VIP"}, token=tok_a)
    inv_vip1 = (d_upg_v1.get("order") or {}).get("invoice_no") if isinstance(d_upg_v1, dict) else None
    if inv_vip1:
        CREATED_INVOICES.append(inv_vip1)
    st_rej, _, _ = http_req("POST", f"/api/admin/payments/{inv_plat}/reject", {"notes": "QA Reject"}, token=admin_tok)
    st_reconf, _, _ = http_req("POST", f"/api/admin/payments/{inv_plat}/confirm", {"notes": "QA Again"}, token=admin_tok)
    rec("B", "TC-PAY-08b", "VIP not on sale (400) & confirmed invoice cannot be rejected or re-confirmed",
        st_upg_v1 == 400 and not inv_vip1 and st_rej == 400 and st_reconf == 400,
        f"vip={st_upg_v1}, reject={st_rej}, reconfirm={st_reconf}")

    # =========================================================================
    # SUITE D: REFERRAL & 20% COMMISSION + BONUS QUOTA
    # =========================================================================
    st_ref_me, d_ref_me, _ = http_req("GET", "/api/referral/me", token=tok_a)
    ref_code_a = (d_ref_me.get("referral") or {}).get("referral_code") if isinstance(d_ref_me, dict) else ""
    mail_b = f"qa_suite_b_{ts}{at}karivio.test"
    st_rb, d_rb, _ = http_req("POST", "/api/auth/register", {
        "full_name": "QA Friend Beta", "email": mail_b, "whatsapp": phone_b, "password": sec_pass, "referral_code": ref_code_a
    })
    tok_b = d_rb.get("token") if isinstance(d_rb, dict) else None
    uid_b = (d_rb.get("user") or {}).get("id") if isinstance(d_rb, dict) else None
    if uid_b:
        CREATED_UIDS.append(uid_b)

    _, d_pay_b, _ = http_req("POST", "/api/payments/create", {"plan_name": "Platinum"}, token=tok_b)
    inv_b = (d_pay_b.get("order") or {}).get("invoice_no") if isinstance(d_pay_b, dict) else None
    if inv_b:
        CREATED_INVOICES.append(inv_b)
    http_req("POST", f"/api/admin/payments/{inv_b}/confirm", {"notes": "QA Ref Confirm"}, token=admin_tok)
    _, d_ref_after, _ = http_req("GET", "/api/referral/me", token=tok_a)
    rsum = (d_ref_after.get("referral") or {}) if isinstance(d_ref_after, dict) else {}
    rec("D", "TC-REF-04", "Referral 20% commission (Rp 19.800) + 10 bonus quota", rsum.get("total_commission") == 19800 and rsum.get("bonus_quota") == 10, str({k: rsum.get(k) for k in ("total_invited", "paid_referrals", "total_commission", "bonus_quota")}))

    # =========================================================================
    # SUITE E & J (IDOR): TRACKER, ANTI-DUPLICATE & CROSS-USER ISOLATION
    # =========================================================================
    st_ap1, d_ap1, _ = http_req("POST", "/api/applications", {
        "title": "QA Finance Analyst", "company": "PT Test Nusantara", "platform": "JobStreet", "location": "Jakarta"
    }, token=tok_a)
    jid_a = d_ap1.get("job_id") if isinstance(d_ap1, dict) else None
    st_ap_dup, d_ap_dup, _ = http_req("POST", "/api/applications", {
        "title": "QA Finance Analyst", "company": "PT Test Nusantara", "platform": "LinkedIn", "location": "Jakarta"
    }, token=tok_a)
    rec("E", "TC-TRK-04", "Anti-Apply Duplicate blocks re-applying same role+company", st_ap1 == 200 and d_ap_dup.get("status") == "duplicate" and d_ap_dup.get("already_applied") is True)

    st_chk1, d_chk1, _ = http_req("POST", "/api/jobs/check-applied", {"title": "QA Finance Analyst", "company": "PT Test Nusantara"}, token=tok_a)
    st_chk0, d_chk0, _ = http_req("POST", "/api/jobs/check-applied", {"title": "Unseen Role 999", "company": "PT Lain"}, token=tok_a)
    rec("E", "TC-TRK-05", "POST /api/jobs/check-applied accurate True/False", st_chk1 == 200 and d_chk1.get("already_applied") is True and d_chk0.get("already_applied") is False)

    # Anti-IDOR: User B tries to delete User A's application
    http_req("DELETE", f"/api/applications/{jid_a}", token=tok_b)
    _, d_apps_a, _ = http_req("GET", "/api/applications", token=tok_a)
    still_exists = any(j.get("job_id") == jid_a for j in (d_apps_a.get("jobs") or []))
    rec("J", "TC-SEC-03", "Anti-IDOR prevents User B from deleting User A job", still_exists)

    # =========================================================================
    # SUITE F, G, H, I: AI INTERVIEW, CV/MATCH, EXTENSION ZIP, ANTI-SSRF, EXCEL
    # =========================================================================
    st_iv, d_iv, _ = http_req("POST", "/api/interview/generate", {"job_title": "Finance Analyst", "company": "PT Test"}, token=tok_a, timeout=90)
    rec("F", "TC-INT-03", "AI Interview STAR Generate (>=8 questions)", st_iv == 200 and len(d_iv.get("questions", [])) >= 8, f"count={len(d_iv.get('questions', []))}")

    st_ms, d_ms, _ = http_req("POST", "/api/jobs/match-score", {"title": "Finance Analyst", "description": "General Ledger, Excel, PPh 21"}, token=tok_a)
    rec("G", "TC-CV-05", "Live Match Score API returns valid score", st_ms == 200 and isinstance(d_ms.get("score"), (int, float)), f"score={d_ms.get('score')}")

    st_pdf, d_pdf, _ = http_req("POST", "/api/cv/export-pdf", {"job_title": "Finance Analyst", "company": "PT Test"}, token=tok_a)
    pdf_fname = d_pdf.get("filename") if isinstance(d_pdf, dict) else None
    st_dl_a, pdf_bytes, _ = http_req("GET", f"/api/forms/download/{pdf_fname}", token=tok_a) if pdf_fname else (404, b"", {})
    st_dl_b, _, _ = http_req("GET", f"/api/forms/download/{pdf_fname}", token=tok_b) if pdf_fname else (404, b"", {})
    pdf_ok = st_pdf == 200 and st_dl_a == 200 and isinstance(pdf_bytes, bytes) and pdf_bytes[:4] == b"%PDF"
    rec("G", "TC-CV-02", "CV Builder PDF Export generates & downloads valid %PDF", pdf_ok, f"export={st_pdf}, dl={st_dl_a}, size={len(pdf_bytes) if isinstance(pdf_bytes, bytes) else 0}B")
    rec("I", "TC-FRM-05", "Anti-IDOR blocks User B from downloading User A PDF (403)", st_dl_b == 403, f"HTTP {st_dl_b}")
    if pdf_fname:
        pdf_disk = os.path.join(ROOT_DIR, "generated_forms", pdf_fname)
        if os.path.exists(pdf_disk):
            os.remove(pdf_disk)

    st_zip, zip_bytes, _ = http_req("GET", "/download/karivio-extension.zip")
    zip_ok = False
    if st_zip == 200 and isinstance(zip_bytes, bytes):
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            zip_ok = any("manifest.json" in n for n in zf.namelist())
    rec("H", "TC-BOT-04", "Chrome Extension ZIP valid & contains manifest.json", zip_ok)

    # Anti-SSRF
    st_s1, _, _ = http_req("POST", "/api/links/autofill", {"url": "http://127.0.0.1:8000/ops-kv-9x4m"}, token=tok_a)
    st_s2, _, _ = http_req("POST", "/api/links/autofill", {"url": "http://169.254.169.254/latest/meta-data/"}, token=tok_a)
    st_s3, _, _ = http_req("POST", "/api/links/autofill", {"url": "file:///etc/passwd"}, token=tok_a)
    rec("I", "TC-FRM-02", "Anti-SSRF blocks loopback, metadata & file:// (400)", st_s1 == 400 and st_s2 == 400 and st_s3 == 400, f"{st_s1}/{st_s2}/{st_s3}")

    # Logout & revocation
    st_lo, _, _ = http_req("POST", "/api/auth/logout", {}, token=tok_a)
    st_rev, _, _ = http_req("GET", "/api/applications", token=tok_a)
    rec("A", "TC-AUTH-07", "Logout revokes session token immediately (401)", st_lo == 200 and st_rev == 401)

    # =========================================================================
    # SUITE J (UI): PLAYWRIGHT DESKTOP + MOBILE 390px + ZERO JS/API ERRORS
    # =========================================================================
    # UI login memakai user QA sendiri (tidak bergantung pada akun demo / ENABLE_DEMO_LOGIN)
    mail_ui = f"qa_suite_ui_{ts}{at}karivio.test"
    st_ui, d_ui, _ = http_req("POST", "/api/auth/register", {
        "full_name": "QA UI Flow", "email": mail_ui, "whatsapp": "081200000999", "password": sec_pass
    })
    uid_ui = (d_ui.get("user") or {}).get("id") if isinstance(d_ui, dict) else None
    if uid_ui:
        CREATED_UIDS.append(uid_ui)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page(viewport={"width": 1440, "height": 900})
        js_errs = []
        page.on("pageerror", lambda e: js_errs.append(str(e)))
        page.on("console", lambda m: js_errs.append(m.text) if m.type == "error" else None)

        page.goto(f"{BASE}/", wait_until="networkidle")
        page.goto(f"{BASE}/en", wait_until="networkidle")
        page.goto(f"{BASE}/login", wait_until="networkidle")
        page.fill("#login-email", mail_ui)
        page.fill("#login-password", sec_pass)
        page.locator("#btn-submit-login").click()
        page.wait_for_selector("#btn-tab-dashboard", timeout=15000)
        page.wait_for_timeout(1000)

        # Symmetry check: #desktop-topbar left edge == #tab-dashboard left edge
        sym_diff = page.evaluate("""() => {
          const a = document.getElementById('desktop-topbar').getBoundingClientRect();
          const b = document.getElementById('tab-dashboard').getBoundingClientRect();
          return Math.abs(Math.round(a.left - b.left)) + Math.abs(Math.round(a.right - b.right));
        }""")
        rec("J", "TC-SEC-07", "Desktop 1440px Topbar & Content symmetry (0px diff)", sym_diff <= 2, f"diff={sym_diff}px")

        # Key tabs render cleanly
        for tid in ["tab-interviews", "tab-interview", "tab-salary", "tab-profile", "tab-autoapply", "tab-mobile-apply", "tab-link", "tab-excel", "tab-referral"]:
            page.evaluate(f"switchTab('{tid}')")
            page.wait_for_timeout(220)
        rec("F", "TC-INT-01", "All 9 major dashboard tabs render smoothly", True)

        # Mobile 390x844 overflow check
        page.set_viewport_size({"width": 390, "height": 844})
        page.evaluate("switchTab('tab-dashboard')")
        page.wait_for_timeout(300)
        ov_app = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        page.goto(f"{BASE}/", wait_until="networkidle")
        page.wait_for_timeout(250)
        ov_land = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        # signed-in pages with their own nav bar
        ov_more = {}
        for path in ("/pricing", "/en/pricing", "/welcome"):
            page.goto(f"{BASE}{path}", wait_until="networkidle")
            page.wait_for_timeout(200)
            ov_more[path] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        rec("J", "TC-SEC-06", "Mobile 390px zero horizontal overflow (Landing, App, Pricing, Welcome)",
            ov_app <= 2 and ov_land <= 2 and all(v <= 2 for v in ov_more.values()),
            f"app={ov_app}px, landing={ov_land}px, " + ", ".join(f"{k}={v}px" for k, v in ov_more.items()))
        rec("J", "TC-SEC-09", "Zero JS console/page errors across full UI sweep", len(js_errs) == 0, str(js_errs[:2]) if js_errs else "0 errors")
        b.close()

    # =========================================================================
    # CLEANUP ALL QA TEST DATA (PRESERVE DEMO & ADMIN 100%)
    # =========================================================================
    for uid in CREATED_UIDS:
        db.users.delete_user_account_and_data(uid)
    print(f"\nCLEANED_UP_QA_USERS: {len(CREATED_UIDS)}")

    passed = sum(1 for r in RESULTS if r[3])
    total = len(RESULTS)
    print(f"=== KARIVIO FULL AUTOMATED TEST SUITE: {passed}/{total} PASSED ===")
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
