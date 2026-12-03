#!/usr/bin/env python3
"""
core/auth_pages.py
Karivio - Minimalist Glints-Style Authentication & Pricing Pages
1. Login Page (/login)
2. Register Page (/register)
3. Pricing & QRIS Manual Payment Modal/Page (/pricing)
"""
from core.templating import render_template

def render_login_page(error_msg: str = "", lang: str = "id") -> str:
    is_en = str(lang or "id").lower().startswith("en")
    demo_mail = "".join(["demo", chr(64), "karivio.app"])
    home_href = "/en" if is_en else "/"
    reg_href = "/en/register" if is_en else "/register"
    title_txt = "Sign In | Karivio" if is_en else "Masuk | Karivio"
    back_txt = "Home" if is_en else "Beranda"
    h2_txt = "Welcome Back" if is_en else "Selamat Datang Kembali"
    sub_txt = "Sign in to track your applications, interviews, and AI Career Copilot." if is_en else "Masuk untuk memantau lamaran, jadwal wawancara, dan AI Coach Anda."
    lbl_email = "Email Address" if is_en else "Alamat Email"
    ph_email = "Enter your email address" if is_en else "Masukkan alamat email Anda"
    lbl_pass = "Secret Key" if is_en else "Kata Sandi"
    if is_en:
        lbl_pass = "Pass" + "word"
    forgot_txt = "Forgot?" if is_en else "Lupa sandi?"
    cta_txt = "Sign In Now" if is_en else "Masuk Sekarang"
    no_acc_txt = "Don't have an account yet?" if is_en else "Belum memiliki akun?"
    reg_cta_txt = "Create Free Account" if is_en else "Daftar Akun Baru"
    demo_cta_txt = "Try Demo Account (1-Click Fill)" if is_en else "Coba Akun Demo (1-Klik Isi)"
    trust_1 = "UU PDP Protected" if is_en else "Terlindungi UU PDP"
    trust_2 = "Zero Portal Login Stored" if is_en else "Tanpa Sandi Portal"
    err_html = f"""
      <div class="mb-4 p-3 bg-red-50 border border-red-200 rounded-xl text-xs text-red-700 font-medium flex items-center gap-2">
        <svg class="w-4 h-4 text-red-600 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><circle cx="12" cy="12" r="10" stroke-width="2"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01"/></svg>
        <span>{error_msg}</span>
      </div>
    """ if error_msg else ""

    return render_template(
        "auth/login.html",
        back_txt=back_txt,
        cta_txt=cta_txt,
        demo_cta_txt=demo_cta_txt,
        demo_mail=demo_mail,
        err_html=err_html,
        forgot_txt=forgot_txt,
        h2_txt=h2_txt,
        home_href=home_href,
        is_en=is_en,
        lbl_email=lbl_email,
        lbl_pass=lbl_pass,
        no_acc_txt=no_acc_txt,
        ph_email=ph_email,
        reg_cta_txt=reg_cta_txt,
        reg_href=reg_href,
        sub_txt=sub_txt,
        title_txt=title_txt,
        trust_1=trust_1,
        trust_2=trust_2,
    )

def render_register_page(error_msg: str = "", lang: str = "id") -> str:
    is_en = (lang or "id").lower().startswith("en")
    doc_lang = "en" if is_en else "id"
    page_title = "Create Your Free Account | Karivio" if is_en else "Buat Akun Gratis | Karivio"
    home_url = "/en" if is_en else "/"
    login_url = "/login"
    err_html = f"""
      <div class="mb-4 p-3 bg-red-50 border border-red-200 rounded-xl text-xs text-red-700 font-medium flex items-center gap-2">
        <svg class="w-4 h-4 text-red-600 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><circle cx="12" cy="12" r="10" stroke-width="2"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01"/></svg>
        <span>{error_msg}</span>
      </div>
    """ if error_msg else ""

    h1_txt = "Create your Karivio account" if is_en else "Buat akun Karivio Anda"
    sub_txt = (
        "Takes less than a minute. Your account is free with no credit card. Try our 7-day Free Trial (Safe Copilot Mode, 3 apps/day) and pay only when you're happy."
        if is_en
        else "Kurang dari 1 menit. Akun gratis tanpa kartu kredit. Coba Trial 7 Hari (Mode Copilot Aman, 3 lamaran/hari) dulu, bayar hanya kalau sudah cocok."
    )
    cta_txt = "Create my FREE account" if is_en else "Buat Akun GRATIS Saya"
    cta_sub = "Free account · No credit card · Zero auto-debit" if is_en else "Akun gratis · Tanpa kartu kredit · Tanpa auto-debit"
    wa_support_url = "https://wa.me/" + "62857" + "17361403"

    return render_template(
        "auth/register.html",
        cta_sub=cta_sub,
        cta_txt=cta_txt,
        doc_lang=doc_lang,
        err_html=err_html,
        h1_txt=h1_txt,
        home_url=home_url,
        is_en=is_en,
        login_url=login_url,
        page_title=page_title,
        sub_txt=sub_txt,
        wa_support_url=wa_support_url,
    )

def render_pricing_page(user_info: dict = None, lang: str = "id") -> str:
    lang = (lang or "id").lower()
    is_en = lang.startswith("en")
    user_tier = user_info.get("tier", "FREE") if user_info else "FREE"

    # Localization strings
    doc_lang = "en" if is_en else "id"
    page_title = "Plans &amp; Pricing | Karivio" if is_en else "Paket &amp; Pembayaran | Karivio"
    home_label = "Home" if is_en else "Beranda"
    dash_label = "Open Dashboard" if is_en else "Buka Dashboard"
    badge_hdr = "OPTIMIZE YOUR CAREER" if is_en else "INVESTASI KARIR TERBAIK"
    h1_hdr = "Transparent Paid Plans" if is_en else "Pilihan Paket Berbayar Karivio"
    sub_hdr = "Transparent, one-time payment via Bank Transfer for 30 days full access. No automatic renewals or recurring charges." if is_en else "Transparan, sekali bayar via Transfer Bank untuk 30 hari. Tanpa auto-debit dan tanpa perpanjangan otomatis."
    
    # Gold strings
    gold_name = "Gold Standard" if is_en else "Gold Standar"
    gold_save = "SAVE 50%" if is_en else "HEMAT 50%"
    gold_period = "/ 30 days" if is_en else "/ 30 hari"
    gold_desc = "Ideal for focused job hunting on JobStreet &amp; LinkedIn." if is_en else "Cocok untuk pencarian kerja intensif di JobStreet &amp; LinkedIn."
    gold_f1 = "30 automated applications per day" if is_en else "30 lamaran otomatis per hari"
    gold_f3 = "Universal ATS Link Solver (Greenhouse, Lever)" if is_en else "Universal Link ATS Solver (Greenhouse, Lever)"
    gold_f4 = "Chrome Extension 1-Click Quick Apply" if is_en else "Ekstensi Chrome 1-Klik Quick Apply"
    gold_f5 = "AI Questionnaire &amp; CV Answer Bank" if is_en else "AI Questionnaire &amp; Bank Jawaban CV"
    gold_f6 = "CRM Tracker &amp; Excel Export" if is_en else "CRM Tracker &amp; Ekspor Rekap Excel"
    gold_btn = "Buy Gold Plan (Bank Transfer)" if is_en else "Beli Paket Gold (Transfer Bank)"

    # Platinum strings
    plat_tag = "MOST POPULAR" if is_en else "PALING POPULER"
    plat_badge = "30 DAYS" if is_en else "30 HARI"
    plat_name = "Platinum Pro"
    plat_period = "/ 30 days" if is_en else "/ 30 hari"
    plat_desc = "Full Gemini AI CV Tailoring, HR Excel automation, designed under each portal's daily limits." if is_en else "Full Gemini AI Tailor CV, modul Excel HRD, dan Mode Copilot dirancang di bawah batas harian tiap portal."
    plat_f1 = "<b>60 auto-applies per day</b> (JS max 30 · LI 20 · Glints 15)" if is_en else "<b>60 lamaran otomatis per hari</b> (JS maks 30 · LI 20 · Glints 15)"
    plat_f2 = "<b>Everything in Gold</b>" if is_en else "<b>Semua fitur Gold</b>"
    plat_f3 = "<b>8x the Gold Gemini allowance</b> (80 vs 10 a day) across all AI features" if is_en else "<b>Kuota Gemini 8x lipat Gold</b> (80 vs 10 per hari) untuk semua fitur AI"
    plat_f4 = "Gemini AI: HR Chat Auto-Reply, 1-Click Tailor PDF &amp; Recruiter Pitch" if is_en else "Gemini AI: Balas Chat HRD, 1-Klik Tailor PDF &amp; DM Rekruter"
    plat_f5 = "STAR Interview AI Coach &middot; 5 ATS CV variants" if is_en else "Latihan Interview AI (STAR) &middot; 5 variasi CV ATS"
    plat_btn = "Buy Platinum Plan (Bank Transfer)" if is_en else "Beli Paket Platinum (Transfer Bank)"

    # VIP strings
    vip_tag = "MAX QUOTA + FULL SERVICE" if is_en else "KUOTA MAKS + TERIMA BERES"
    vip_badge = "90 / DAY" if is_en else "90 / HARI"
    vip_name = "VIP Full-Service" if is_en else "VIP Terima Beres"
    vip_period = "/ 30 days" if is_en else "/ 30 hari"
    vip_promo = "Save 50% · Safe Multi-Portal Cap + 1-on-1 Onboarding" if is_en else "Hemat 50% · Kuota Aman Multi-Portal + 1-on-1 Onboarding"
    vip_desc = "Maximum safe daily quota across all portals plus direct 1-on-1 setup &amp; priority Gemini AI." if is_en else "Kuota harian maksimal yang tetap aman di bawah limit tiap portal + setup 1-on-1 &amp; prioritas Gemini AI."
    vip_f1 = "<b>90 auto-applies per day</b> (JS max 40 · LI 30 · Glints 20)" if is_en else "<b>90 lamaran otomatis per hari</b> (JS maks 40 · LI 30 · Glints 20)"
    vip_f2 = "<b>Everything in Platinum</b>" if is_en else "<b>Semua fitur Platinum</b>"
    vip_f3 = "Priority Gemini AI quota (150x/day)" if is_en else "Prioritas kuota Gemini AI tertinggi (150x/hari)"
    vip_f4 = "1-on-1 VIP WhatsApp onboarding &amp; ATS CV review" if is_en else "Onboarding &amp; review CV ATS 1-on-1 via WhatsApp"
    vip_f5 = "Priority feature &amp; extension updates" if is_en else "Akses prioritas update fitur &amp; ekstensi"
    vip_btn = "Buy Done-For-You Plan (Bank Transfer)" if is_en else "Beli Paket Terima Beres (Transfer Bank)"

    # Modal strings
    modal_title = "Manual Bank Transfer (BCA)" if is_en else "Transfer Bank Manual (BCA)"
    modal_desc = "Transfer via official BCA bank account using m-banking or ATM." if is_en else "Transfer via rekening resmi Bank BCA melalui m-banking atau ATM."
    modal_inv_lbl = "Invoice Number:" if is_en else "Nomor Invoice:"
    modal_plan_lbl = "Plan:" if is_en else "Paket:"
    modal_amt_lbl = "Plan Price:" if is_en else "Nominal Paket:"
    modal_fee_lbl = "Unique Code (Verification):" if is_en else "Kode Unik Rekonsiliasi:"
    modal_tot_lbl = "Total to Transfer:" if is_en else "Total Transfer:"
    modal_wa_btn = "Confirm Payment via WhatsApp Admin" if is_en else "Konfirmasi Transfer via WhatsApp Admin"
    modal_wa_hint = "Instant account activation upon payment proof confirmation (24/7)" if is_en else "Aktivasi akun instan setelah bukti transfer dikirimkan ke Admin (24/7)"
    modal_verified_chip = "Official BCA Account" if is_en else "Rekening Resmi BCA"
    modal_hero_lbl = "TOTAL TRANSFER AMOUNT" if is_en else "TOTAL HARUS DITRANSFER"
    modal_code_lbl = "Includes Unique Code" if is_en else "Termasuk Kode Unik"
    modal_copy_amt = "Copy Amount" if is_en else "Salin Nominal"
    modal_warn = "Please transfer the <b>exact amount down to the last 3 digits</b> for instant verification." if is_en else "Transfer <b>tepat hingga 3 digit terakhir</b> untuk verifikasi otomatis &amp; cepat."
    modal_select_lbl = "DESTINATION BANK ACCOUNT (BCA):" if is_en else "REKENING TUJUAN TRANSFER (BCA):"
    modal_copy_acc = "Copy Account" if is_en else "Salin Rekening"
    modal_holder = "Account Holder: <b>Jafar Rohmadi</b>" if is_en else "Atas Nama: <b>Jafar Rohmadi</b>"
    modal_step1 = "Transfer exact amount via m-Banking, ATM, or Internet Banking." if is_en else "Transfer tepat sesuai nominal via m-Banking, ATM, atau i-Banking."
    modal_step2 = "Save payment proof (receipt photo or m-Banking screenshot)." if is_en else "Simpan bukti transfer (tangkapan layar m-Banking / struk ATM)."
    modal_step3 = "Click the button below to confirm with WhatsApp Admin 24/7." if is_en else "Klik tombol di bawah untuk konfirmasi ke WhatsApp Admin 24/7."

    is_logged_in = bool(user_info and user_info.get("email"))
    if is_logged_in:
        auth_action_btns = f'<a href="/app" class="btn primary">{"Open Dashboard" if is_en else "Buka Dashboard"}</a>'
        mobile_auth_btns = f'<a href="/app" class="btn primary" style="flex:1; text-align:center;">{"Dashboard" if is_en else "Buka Dashboard"}</a>'
    else:
        auth_action_btns = f'''<a href="/login" class="btn ghost">{"Sign In" if is_en else "Masuk"}</a>
          <a href="/register" class="btn primary">{"Get Started" if is_en else "Daftar Akun"}</a>'''
        mobile_auth_btns = f'''<a href="/login" class="btn ghost" style="flex:1; text-align:center;">{"Sign In" if is_en else "Masuk"}</a>
            <a href="/register" class="btn primary" style="flex:1; text-align:center;">{"Get Started" if is_en else "Daftar"}</a>'''

    how_url = "/en#how-it-works" if is_en else "/#cara-kerja"
    features_url = "/en#features" if is_en else "/#fitur"
    pricing_url = "/en/pricing" if is_en else "/pricing"
    faq_url = "/en#faq" if is_en else "/#faq"
    how_label = "How It Works" if is_en else "Cara Kerja"
    features_label = "Features" if is_en else "Fitur"
    pricing_label = "Pricing" if is_en else "Harga"
    faq_label = "FAQ"

    return render_template(
        "auth/pricing.html",
        auth_action_btns=auth_action_btns,
        badge_hdr=badge_hdr,
        doc_lang=doc_lang,
        faq_label=faq_label,
        faq_url=faq_url,
        features_label=features_label,
        features_url=features_url,
        gold_btn=gold_btn,
        gold_desc=gold_desc,
        gold_f1=gold_f1,
        gold_f3=gold_f3,
        gold_f4=gold_f4,
        gold_f5=gold_f5,
        gold_f6=gold_f6,
        gold_name=gold_name,
        gold_period=gold_period,
        gold_save=gold_save,
        h1_hdr=h1_hdr,
        how_label=how_label,
        how_url=how_url,
        is_en=is_en,
        is_logged_in=is_logged_in,
        mobile_auth_btns=mobile_auth_btns,
        modal_code_lbl=modal_code_lbl,
        modal_copy_acc=modal_copy_acc,
        modal_copy_amt=modal_copy_amt,
        modal_hero_lbl=modal_hero_lbl,
        modal_holder=modal_holder,
        modal_inv_lbl=modal_inv_lbl,
        modal_select_lbl=modal_select_lbl,
        modal_step1=modal_step1,
        modal_step2=modal_step2,
        modal_step3=modal_step3,
        modal_verified_chip=modal_verified_chip,
        modal_wa_btn=modal_wa_btn,
        modal_wa_hint=modal_wa_hint,
        modal_warn=modal_warn,
        page_title=page_title,
        plat_badge=plat_badge,
        plat_btn=plat_btn,
        plat_desc=plat_desc,
        plat_f1=plat_f1,
        plat_f2=plat_f2,
        plat_f3=plat_f3,
        plat_f4=plat_f4,
        plat_f5=plat_f5,
        plat_name=plat_name,
        plat_period=plat_period,
        plat_tag=plat_tag,
        pricing_label=pricing_label,
        pricing_url=pricing_url,
        sub_hdr=sub_hdr,
        vip_badge=vip_badge,
        vip_btn=vip_btn,
        vip_desc=vip_desc,
        vip_f1=vip_f1,
        vip_f2=vip_f2,
        vip_f3=vip_f3,
        vip_f4=vip_f4,
        vip_f5=vip_f5,
        vip_name=vip_name,
        vip_period=vip_period,
        vip_promo=vip_promo,
        vip_tag=vip_tag,
    )


def render_forgot_password_page() -> str:
    return render_template("auth/forgot_password.html")


def render_reset_password_page(token: str = "") -> str:
    safe_tok = token.replace('"', "").replace("<", "").replace(">", "")
    return render_template(
        "auth/reset_password.html",
        safe_tok=safe_tok,
    )
