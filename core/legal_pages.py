#!/usr/bin/env python3
"""
core/legal_pages.py
Kebijakan Privasi (Privacy Policy) & Ketentuan Layanan (Terms of Service)
Sesuai standar Google Chrome Web Store, UU ITE No. 1/2024, dan UU PDP No. 27/2022.
Desain World-Class Agency-Level: 2-Column Asymmetrical Layout, Sticky Navigation Sidebar,
Double-Bezel Trust Cards, dan Cohesive Global Glass Header & Footer.
"""

def _get_shared_styles() -> str:
    return """
:root {
  --blue: #5B4DFB;
  --blue-dark: #4A3CE8;
  --blue-soft: #F3F2FF;
  --blue-border: #DDD6FE;
  --ink: #0F172A;
  --ink-soft: #334155;
  --muted: #64748B;
  --bg: #FFFFFF;
  --bg-subtle: #F8FAFC;
  --card: #FFFFFF;
  --line: #E2E8F0;
  --line-strong: #CBD5E1;
  --emerald: #059669;
  --emerald-soft: #ECFDF5;
  --font: 'Inter', 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --mono: 'JetBrains Mono', monospace;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }
body {
  font-family: var(--font);
  color: var(--ink);
  background: var(--bg);
  line-height: 1.75;
  -webkit-font-smoothing: antialiased;
}
.wrap { max-width: 1180px; margin: 0 auto; padding: 0 24px; }

/* Floating Capsule Island Navbar */
.nav-island-container {
  position: sticky;
  top: 14px;
  z-index: 100;
  padding: 0 16px;
  width: 100%;
}
.nav {
  max-width: 1060px;
  margin: 0 auto;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1.5px solid rgba(226, 232, 240, 0.9);
  border-radius: 9999px;
  box-shadow: 0 10px 30px -10px rgba(15, 23, 42, 0.08), 0 0 1px rgba(15, 23, 42, 0.05);
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}
.nav-in {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 14px 0 20px;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 800;
  font-size: 1.25rem;
  text-decoration: none;
  color: var(--ink);
  letter-spacing: -0.03em;
}
.brand-mark {
  width: 32px;
  height: 32px;
  background: var(--blue);
  border-radius: 9px;
  color: #fff;
  display: grid;
  place-items: center;
  font-size: 0.88rem;
  font-weight: 800;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
}
.brand-mark span { color: #FFFFFF; }
.nav-links { display: flex; align-items: center; gap: 4px; }
.nav-link {
  padding: 7px 12px;
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--ink-soft);
  text-decoration: none;
  transition: all 0.15s;
}
.nav-link:hover, .nav-link.active { color: var(--blue); background: var(--blue-soft); }
.nav-actions { display: flex; align-items: center; gap: 8px; }
.lang-switch {
  display: inline-flex;
  align-items: center;
  background: #F1F5F9;
  border: 1px solid var(--line);
  padding: 3px 5px;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 800;
  margin-right: 4px;
}
.lang-btn {
  padding: 2px 7px;
  border-radius: 999px;
  text-decoration: none;
  color: var(--muted);
  transition: all 0.15s;
}
.lang-btn.active {
  background: #FFFFFF;
  color: var(--ink);
  box-shadow: 0 1px 2px rgba(0,0,0,0.06);
}
.lang-sep { color: #CBD5E1; font-size: 0.7rem; }
.mobile-toggle {
  display: none;
  background: transparent;
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 6px;
  cursor: pointer;
  color: var(--ink);
}
.mobile-nav-dropdown {
  display: none;
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(20px);
  border: 1.5px solid var(--line);
  border-radius: 20px;
  margin-top: 8px;
  box-shadow: 0 16px 36px -8px rgba(15, 23, 42, 0.12);
  overflow: hidden;
}
.mobile-nav-dropdown.open { display: block; }
@media (max-width: 900px) {
  .nav-links { display: none; }
  .mobile-toggle { display: inline-flex; align-items: center; justify-content: center; }
  .nav { border-radius: 20px; }
}
@media (max-width: 520px) {
  .nav-actions .btn.ghost { display: none; }
  .nav-in { padding: 0 10px 0 14px; }
}
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-family: inherit;
  font-weight: 700;
  font-size: 0.88rem;
  padding: 8px 18px;
  border-radius: 9999px;
  cursor: pointer;
  text-decoration: none;
  transition: all 0.2s;
  white-space: nowrap;
}
.btn.primary { background: var(--blue); color: #fff; box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25); }
.btn.primary:hover { background: var(--blue-dark); transform: translateY(-1px); }
.btn.ghost { background: #fff; border: 1px solid var(--line); color: var(--ink-soft); }
.btn.ghost:hover { border-color: var(--ink); color: var(--ink); background: var(--bg-subtle); }

/* Header Hero */
.legal-header {
  padding: 56px 0 36px;
  background: radial-gradient(circle at 50% 0%, rgba(37, 99, 235, 0.06) 0%, transparent 65%);
  border-bottom: 1px solid var(--line);
}
.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--muted);
  margin-bottom: 16px;
}
.breadcrumb a { color: var(--muted); text-decoration: none; }
.breadcrumb a:hover { color: var(--blue); }
.badge-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.72rem;
  font-weight: 800;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--blue-soft);
  color: var(--blue);
  border: 1px solid var(--blue-border);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 14px;
}
h1 {
  font-size: clamp(2rem, 3.8vw, 2.75rem);
  font-weight: 800;
  letter-spacing: -0.035em;
  color: var(--ink);
  line-height: 1.25;
  margin-bottom: 10px;
}
.legal-subtitle {
  font-size: 1.05rem;
  color: var(--muted);
  max-width: 720px;
  margin-bottom: 20px;
}
.legal-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 0.82rem;
  color: var(--muted);
  flex-wrap: wrap;
}
.legal-meta-item { display: flex; align-items: center; gap: 6px; }

/* 2-Column Asymmetric Layout */
.legal-layout {
  display: flex;
  flex-direction: column;
  gap: 48px;
  padding: 48px 0 88px;
}
@media (min-width: 960px) {
  .legal-layout {
    flex-direction: row;
    align-items: flex-start;
  }
}

/* Sticky Sidebar */
.legal-sidebar {
  width: 100%;
}
@media (min-width: 960px) {
  .legal-sidebar {
    width: 290px;
    flex-shrink: 0;
    position: sticky;
    top: 90px;
  }
}
.sidebar-card {
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 22px;
  margin-bottom: 20px;
}
.sidebar-title {
  font-size: 0.75rem;
  font-weight: 800;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 14px;
}
.toc-list { list-style: none; padding: 0; margin: 0; }
.toc-item { margin-bottom: 6px; }
.toc-link {
  display: block;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--ink-soft);
  text-decoration: none;
  padding: 6px 10px;
  border-radius: 8px;
  transition: all 0.15s;
  line-height: 1.4;
}
.toc-link:hover, .toc-link.active {
  color: var(--blue);
  background: var(--blue-soft);
  font-weight: 700;
}

/* Compliance Card */
.compliance-badge-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.comp-badge {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  font-size: 0.8rem;
  color: var(--ink-soft);
  line-height: 1.4;
}
.comp-icon {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
  margin-top: 2px;
  color: var(--emerald);
}

/* Main Content Column */
.legal-content {
  flex: 1;
  min-width: 0;
}

/* Double-Bezel Card & Callouts */
.hero-callout {
  background: linear-gradient(135deg, #F3F2FF 0%, #FFFFFF 100%);
  border: 1.5px solid var(--blue-border);
  box-shadow: 0 4px 18px -4px rgba(37, 99, 235, 0.08);
  border-radius: 20px;
  padding: 28px;
  margin-bottom: 40px;
}
.hero-callout-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 1.05rem;
  font-weight: 800;
  color: #1E40AF;
  margin-bottom: 10px;
}
.hero-callout p {
  color: #1E3A8A;
  font-size: 0.95rem;
  margin: 0;
  line-height: 1.65;
}

.legal-section {
  margin-bottom: 44px;
  scroll-margin-top: 96px;
}
.legal-section h2 {
  font-size: 1.35rem;
  font-weight: 800;
  color: var(--ink);
  letter-spacing: -0.025em;
  margin-bottom: 14px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--line);
  display: flex;
  align-items: center;
  gap: 10px;
}
.sec-num {
  font-family: var(--mono);
  font-size: 0.85rem;
  font-weight: 800;
  color: var(--blue);
  background: var(--blue-soft);
  padding: 2px 8px;
  border-radius: 6px;
}
.legal-section h3 {
  font-size: 1.05rem;
  font-weight: 800;
  color: var(--ink-soft);
  margin: 20px 0 8px;
}
.legal-section p {
  color: #334155;
  font-size: 0.98rem;
  margin-bottom: 16px;
  line-height: 1.75;
}
.legal-section ul, .legal-section ol {
  margin-bottom: 20px;
  padding-left: 24px;
  color: #334155;
}
.legal-section li {
  margin-bottom: 8px;
  line-height: 1.7;
}
.legal-section strong {
  color: var(--ink);
}
.legal-section code {
  font-family: var(--mono);
  font-size: 0.85em;
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  padding: 2px 6px;
  border-radius: 4px;
  color: var(--blue);
}

.info-box {
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  border-left: 4px solid var(--blue);
  border-radius: 0 14px 14px 0;
  padding: 18px 22px;
  margin: 20px 0;
  font-size: 0.94rem;
  color: #334155;
}
.info-box strong { color: var(--ink); }

/* Quick Action Box */
.action-box {
  background: #0F172A;
  color: #fff;
  border-radius: 18px;
  padding: 28px;
  margin-top: 48px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  box-shadow: 0 16px 32px -8px rgba(15, 23, 42, 0.2);
}
@media (min-width: 640px) {
  .action-box {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
}
.action-box h4 { font-size: 1.15rem; font-weight: 800; margin-bottom: 4px; }
.action-box p { font-size: 0.88rem; color: #94A3B8; margin: 0; }

/* Global Cohesive Footer */
.foot {
  background: #FFFFFF;
  border-top: 1px solid var(--line);
  padding: 48px 0 32px;
  color: var(--muted);
  font-size: 0.88rem;
}
.foot-top {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid var(--line);
}
@media(min-width: 768px) {
  .foot-top {
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
  }
}
.foot-brand { display: flex; align-items: center; gap: 12px; }
.foot-links { display: flex; flex-wrap: wrap; gap: 18px; }
.foot-links a { color: var(--ink-soft); text-decoration: none; font-weight: 600; font-size: 0.85rem; }
.foot-links a:hover { color: var(--blue); }
.foot-bottom {
  display: flex;
  flex-direction: column;
  gap: 12px;
  font-size: 0.82rem;
}
@media(min-width: 768px) {
  .foot-bottom {
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
  }
}
.chrome-store-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #F1F5F9;
  border: 1px solid #E2E8F0;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  color: #334155;
}
"""

def _render_legal_nav(current_page: str = "terms", lang: str = "id") -> str:
    lang = (lang or "id").lower()
    is_en = lang.startswith("en")

    home_url = "/en" if is_en else "/"
    how_url = "/en#how-it-works" if is_en else "/#cara-kerja"
    features_url = "/en#features" if is_en else "/#fitur"
    pricing_url = "/en/pricing" if is_en else "/pricing"
    faq_url = "/en#faq" if is_en else "/#faq"

    id_url = "/terms" if current_page == "terms" else "/privacy"
    en_url = "/en/terms" if current_page == "terms" else "/en/privacy"

    how_label = "How It Works" if is_en else "Cara Kerja"
    features_label = "Features" if is_en else "Fitur"
    pricing_label = "Pricing" if is_en else "Harga"
    faq_label = "FAQ"
    signin_label = "Sign In" if is_en else "Masuk"
    signup_label = "Get Started" if is_en else "Daftar Akun"
    lang_title = "Language" if is_en else "Bahasa / Language"

    return f"""  <!-- FLOATING CAPSULE ISLAND NAVBAR -->
  <div class="nav-island-container">
    <header class="nav">
      <div class="nav-in">
        <a href="{home_url}" class="brand">
          <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
          <span>Karivio</span>
        </a>
        <nav class="nav-links" aria-label="{'Main Menu' if is_en else 'Menu Utama'}">
          <a href="{how_url}" class="nav-link">{how_label}</a>
          <a href="{features_url}" class="nav-link">{features_label}</a>
          <a href="{pricing_url}" class="nav-link">{pricing_label}</a>
          <a href="{faq_url}" class="nav-link">{faq_label}</a>
        </nav>
        <div class="nav-actions">
          <div class="lang-switch">
            <a href="{id_url}" class="lang-btn {'active' if not is_en else ''}">ID</a>
            <span class="lang-sep">/</span>
            <a href="{en_url}" class="lang-btn {'active' if is_en else ''}">EN</a>
          </div>
          <a href="/login" class="btn ghost">{signin_label}</a>
          <a href="/register" class="btn primary">{signup_label}</a>
          <button id="mobileMenuBtn" class="mobile-toggle" aria-label="Toggle Menu" onclick="toggleLandingMenu()">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
          </button>
        </div>
      </div>
      <!-- Mobile Navigation Dropdown -->
      <div id="mobileNavDropdown" class="mobile-nav-dropdown">
        <div style="padding: 14px 20px; display: flex; flex-direction: column; gap: 8px;">
          <div style="display:flex; justify-content:space-between; align-items:center; padding-bottom: 8px; border-bottom: 1px solid var(--line); margin-bottom: 4px;">
            <span style="font-size:0.75rem; font-weight:700; color:var(--muted); text-transform:uppercase;">{lang_title}</span>
            <div class="lang-switch">
              <a href="{id_url}" class="lang-btn {'active' if not is_en else ''}">ID</a>
              <span class="lang-sep">/</span>
              <a href="{en_url}" class="lang-btn {'active' if is_en else ''}">EN</a>
            </div>
          </div>
          <a href="{how_url}" class="nav-link" onclick="toggleLandingMenu(false)">{how_label}</a>
          <a href="{features_url}" class="nav-link" onclick="toggleLandingMenu(false)">{features_label}</a>
          <a href="{pricing_url}" class="nav-link" onclick="toggleLandingMenu(false)">{pricing_label}</a>
          <a href="{faq_url}" class="nav-link" onclick="toggleLandingMenu(false)">{faq_label}</a>
          <div style="display:flex; gap:8px; padding-top:8px; border-top:1px solid var(--line); margin-top:4px;">
            <a href="/login" class="btn ghost" style="flex:1; text-align:center;">{signin_label}</a>
            <a href="/register" class="btn primary" style="flex:1; text-align:center;">{signup_label}</a>
          </div>
        </div>
      </div>
    </header>
  </div>"""

def render_privacy_policy_page(lang: str = "id") -> str:
    styles = _get_shared_styles()
    nav_html = _render_legal_nav("privacy", lang=lang)
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kebijakan Privasi (Privacy Policy) — Karivio</title>
<meta name="description" content="Kebijakan Privasi resmi Karivio. Transparan, aman, dan patuh pada UU Pelindungan Data Pribadi (UU PDP No. 27/2022) serta Kebijakan Pengembang Google Chrome Web Store.">
<link rel="canonical" href="http://localhost:8000/privacy">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
{styles}
</style>
</head>
<body>

{nav_html}

  <!-- Legal Header Hero -->
  <section class="legal-header">
    <div class="wrap">
      <div class="breadcrumb">
        <a href="/">Beranda</a> &rsaquo;
        <a href="/privacy">Legalitas</a> &rsaquo;
        <span>Kebijakan Privasi</span>
      </div>
      <div class="badge-pill">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        <span>UU PDP No. 27/2022 &amp; Chrome Web Store Compliant</span>
      </div>
      <h1>Kebijakan Privasi (Privacy Policy)</h1>
      <p class="legal-subtitle">
        Transparansi penuh atas pemrosesan data, arsitektur ekstensi lokal tanpa server perantara, dan perlindungan privasi mutlak bagi pencari kerja di Indonesia.
      </p>
      <div class="legal-meta">
        <div class="legal-meta-item">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          <span>Terakhir Diperbarui: 16 November 2026</span>
        </div>
        <div class="legal-meta-item">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
          <span>Dikelola oleh Tim Kepatuhan Data Karivio</span>
        </div>
      </div>
    </div>
  </section>

  <!-- Main 2-Column Section -->
  <main class="wrap legal-layout">
    
    <!-- Left Sticky Sidebar -->
    <aside class="legal-sidebar">
      <div class="sidebar-card">
        <div class="sidebar-title">Daftar Bagian Privasi</div>
        <ul class="toc-list">
          <li class="toc-item"><a href="#tujuan-tunggal" class="toc-link">1. Kebijakan Tujuan Tunggal</a></li>
          <li class="toc-item"><a href="#data-diakses" class="toc-link">2. Data yang Diakses &amp; Penggunaan</a></li>
          <li class="toc-item"><a href="#kepatuhan-chrome" class="toc-link">3. Kepatuhan Chrome Web Store</a></li>
          <li class="toc-item"><a href="#uu-pdp" class="toc-link">4. Kepatuhan UU PDP No. 27/2022</a></li>
          <li class="toc-item"><a href="#keamanan-retensi" class="toc-link">5. Keamanan &amp; Retensi Data</a></li>
          <li class="toc-item"><a href="#hak-subjek" class="toc-link">6. Hak Subjek Data &amp; Penghapusan</a></li>
          <li class="toc-item"><a href="#kontak-privasi" class="toc-link">7. Kontak &amp; Permohonan Privasi</a></li>
        </ul>
      </div>

      <div class="sidebar-card">
        <div class="sidebar-title">Verifikasi Keamanan</div>
        <div class="compliance-badge-row">
          <div class="comp-badge">
            <svg class="comp-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Zero Data Broker:</strong> Data resume tidak pernah dijual ke pihak ketiga atau pengiklan.</div>
          </div>
          <div class="comp-badge">
            <svg class="comp-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Client-Side Local:</strong> Form diisi langsung di peramban Anda dengan IP lokal.</div>
          </div>
          <div class="comp-badge">
            <svg class="comp-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Right to be Forgotten:</strong> Hapus seluruh akun &amp; data kapan saja secara permanen.</div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Right Main Column -->
    <article class="legal-content">
      
      <!-- Double-Bezel Summary Box -->
      <div class="hero-callout">
        <div class="hero-callout-title">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
          <span>Komitmen Privasi Utama Karivio</span>
        </div>
        <p>
          Karivio adalah platform produktivitas pencari kerja dan ekstensi peramban mandiri. Kami <strong>tidak pernah menjual, menyewakan, meminjamkan, atau mentransfer data resume maupun kuesioner Anda</strong> kepada pengiklan, pihak ketiga, maupun pialang data (<em>data brokers</em>). Seluruh proses deteksi dan pengisian formulir dieksekusi secara lokal di dalam peramban Anda menggunakan sesi login Anda yang sah.
        </p>
      </div>

      <!-- Section 1 -->
      <section class="legal-section" id="tujuan-tunggal">
        <h2><span class="sec-num">01</span> Kebijakan Tujuan Tunggal (Single-Purpose Policy)</h2>
        <p>
          Ekstensi Karivio beroperasi dengan satu tujuan spesifik: <strong>Membantu pencari kerja mengotomatiskan pengisian formulir lamaran kerja di portal lowongan resmi (JobStreet, LinkedIn Easy Apply, dan Glints)</strong> berdasarkan informasi yang disediakan secara sadar oleh pengguna melalui profil lokal atau resume ATS.
        </p>
        <p>
          Ekstensi ini tidak menyediakan fungsi tersembunyi, penambangan data kripto, perayapan riwayat penelusuran di luar portal lowongan kerja, injeksi iklan, atau manipulasi tautan rujukan (affiliate injection).
        </p>
      </section>

      <!-- Section 2 -->
      <section class="legal-section" id="data-diakses">
        <h2><span class="sec-num">02</span> Data yang Diakses dan Cara Penggunaannya</h2>
        <p>Berikut adalah rincian data yang diproses oleh Karivio demi menjalankan fungsi otomasi lamaran:</p>
        <ul>
          <li><strong>Data Resume &amp; Profil:</strong> Informasi riwayat pekerjaan, latar belakang pendidikan, nomor kontak WhatsApp/telepon, ekspektasi gaji, domisili, dan portofolio yang Anda simpan. Data ini digunakan secara eksklusif untuk mencocokkan dan mengisi kolom pertanyaan formulir lamaran secara otomatis.</li>
          <li><strong>Izin Domain Terbatas (Host Permissions):</strong> Ekstensi hanya memiliki izin aktif pada domain portal kerja yang didukung resmi (<code>linkedin.com</code>, <code>jobstreet.co.id</code>, <code>jobstreet.com</code>, <code>glints.com</code>) guna mendeteksi elemen input formulir. Kami <u>tidak pernah</u> mengakses, membaca, atau memantau tab peramban di luar portal lowongan tersebut.</li>
          <li><strong>Kredensial Akun:</strong> Karivio <u>tidak pernah</u> meminta, membaca, maupun menyimpan kata sandi akun portal kerja Anda. Ekstensi bekerja menggunakan sesi login yang telah aktif secara mandiri di peramban Chrome Anda.</li>
        </ul>
      </section>

      <!-- Section 3 -->
      <section class="legal-section" id="kepatuhan-chrome">
        <h2><span class="sec-num">03</span> Kepatuhan Kebijakan Pengembang Google Chrome Web Store</h2>
        <p>
          Penggunaan informasi yang diterima dari API Ekstensi Google Chrome oleh Karivio mematuhi sepenuhnya ketentuan <strong>Kebijakan Program Pengembang Chrome Web Store</strong>, termasuk persyaratan <em>Limited Use</em>:
        </p>
        <ul>
          <li>Data pengguna tidak digunakan atau ditransfer untuk melayani iklan bertarget atau retargeting komersial.</li>
          <li>Data pengguna tidak digunakan untuk penentuan kelayakan kredit, pinjaman, atau tujuan pemeringkatan finansial.</li>
          <li>Manusia tidak membaca data mentah profil Anda, kecuali atas izin eksplisit Anda untuk keperluan investigasi bug teknis.</li>
        </ul>
        <div class="info-box">
          <strong>Pernyataan Manifest V3:</strong> Karivio dirancang sesuai standar Google Chrome Manifest V3 modern, memanfaatkan Service Worker tanpa kode yang dieksekusi secara dinamis dari remote server <em>(no remotely hosted code)</em>.
        </div>
      </section>

      <!-- Section 4 -->
      <section class="legal-section" id="uu-pdp">
        <h2><span class="sec-num">04</span> Kepatuhan UU Pelindungan Data Pribadi (UU PDP No. 27/2022)</h2>
        <p>
          Sebagai Penyelenggara Sistem Elektronik, Karivio tunduk pada Undang-Undang Republik Indonesia No. 27 Tahun 2022 tentang Pelindungan Data Pribadi. Kami menerapkan prinsip-prinsip pemrosesan data:
        </p>
        <ul>
          <li><strong>Dasar Pemrosesan yang Sah:</strong> Pemrosesan data pribadi Anda dilakukan atas dasar persetujuan eksplisit <em>(explicit consent)</em> Anda untuk keperluan pemenuhan layanan otomasi lamaran kerja.</li>
          <li><strong>Minimisasi Data:</strong> Kami hanya mengumpulkan data yang relevan dan dibutuhkan untuk menjawab kuesioner rekrutmen perusahaan sasaran Anda.</li>
          <li><strong>Akurasi Data:</strong> Anda memegang kendali penuh untuk memperbarui atau mengoreksi data profil Anda setiap saat.</li>
        </ul>
      </section>

      <!-- Section 5 -->
      <section class="legal-section" id="keamanan-retensi">
        <h2><span class="sec-num">05</span> Keamanan &amp; Retensi Data</h2>
        <p>
          Kami menerapkan langkah-langkah keamanan teknis dan organisasional yang ketat:
        </p>
        <ul>
          <li><strong>Enkripsi Komunikasi:</strong> Seluruh pertukaran data antara ekstensi dan server lokal/cloud dilindungi protokol TLS/HTTPS berstandar industri dengan cipher suite modern.</li>
          <li><strong>Pemisahan Multi-Tenant yang Ketat:</strong> Setiap catatan profil, lamaran, dan bank jawaban pengguna diisolasi secara logis menggunakan identitas pengguna yang terotentikasi. Tidak ada pengguna lain yang dapat mengakses basis data resume Anda.</li>
          <li><strong>Retensi Terbatas:</strong> Data riwayat lamaran dan log aktivitas disimpan selama akun Anda berstatus aktif dan akan segera dimusnahkan secara permanen apabila Anda menghapus akun.</li>
        </ul>
      </section>

      <!-- Section 6 -->
      <section class="legal-section" id="hak-subjek">
        <h2><span class="sec-num">06</span> Hak Subjek Data &amp; Hak untuk Dihapus (Right to be Forgotten)</h2>
        <p>
          Sesuai Pasal 5 hingga Pasal 13 UU PDP No. 27/2022, Anda memiliki hak-hak yang kami fasilitasi secara mandiri di dalam sistem:
        </p>
        <ul>
          <li><strong>Hak Akses &amp; Salinan Data:</strong> Anda dapat memeriksa seluruh riwayat lamaran, jawaban screening, dan biodata yang tersimpan kapan saja melalui dasbor aplikasi.</li>
          <li><strong>Hak Koreksi:</strong> Anda berhak mengubah setiap detail CV, jawaban pertanyaan, atau ekspektasi gaji di menu Profil &amp; CV.</li>
          <li><strong>Hak Penghapusan Tuntas (Right to be Forgotten):</strong> Anda dapat menghapus akun beserta seluruh data pribadi secara tuntas dan permanen melalui tombol <em>Hapus Akun &amp; Seluruh Data</em> di aplikasi. Setelah dikonfirmasi dengan kata sandi, seluruh rekaman profil, lamaran, Q&amp;A, dan sesi akan segera dihapus tanpa sisa dari database.</li>
        </ul>
      </section>

      <!-- Section 7 -->
      <section class="legal-section" id="kontak-privasi">
        <h2><span class="sec-num">07</span> Kontak Petugas Perlindungan Data (DPO) &amp; Permohonan Privasi</h2>
        <p>
          Apabila Anda memiliki pertanyaan, keberatan, atau ingin mengajukan permohonan pemenuhan hak subjek data terkait kebijakan privasi ini, silakan hubungi kami melalui saluran resmi berikut:
        </p>
        <div class="info-box">
          <strong>Petugas Perlindungan Data (Data Protection Officer):</strong> Tim Kepatuhan Legal Karivio<br>
          <strong>Situs Resmi:</strong> <a href="http://localhost:8000" style="color:var(--blue);font-weight:700;">http://localhost:8000</a><br>
          <strong>Waktu Tanggap:</strong> Maksimal 3 x 24 jam kerja untuk seluruh permohonan hak subjek data.
        </div>
      </section>

      <!-- Quick Action Box -->
      <div class="action-box">
        <div>
          <h4>Siap Mempercepat Karir Anda Secara Aman?</h4>
          <p>Mulai lamar 30–60 lowongan kerja setiap hari dengan perlindungan privasi penuh.</p>
        </div>
        <a href="/register" class="btn primary" style="padding:10px 22px;">Daftar Akun Karivio &rarr;</a>
      </div>

    </article>
  </main>

  <!-- Global Footer -->
  <footer class="foot">
    <div class="wrap foot-wrap">
      <div class="foot-top">
        <div class="foot-brand">
          <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
          <div style="text-align:left;">
            <div style="font-weight:800; color:var(--ink); font-size:1.05rem;">Karivio</div>
            <div style="font-size:0.8rem; color:var(--muted);">We Apply. You Interview.</div>
          </div>
        </div>
        <div class="foot-links">
          <a href="/blog">Blog &amp; Panduan</a>
          <a href="/pricing">Paket Harga</a>
          <a href="/privacy">Kebijakan Privasi</a>
          <a href="/terms">Ketentuan Layanan</a>
          <a href="/download/karivio-extension.zip">Unduh Ekstensi (.zip)</a>
          <a href="/app">Buka Dashboard</a>
        </div>
      </div>
      <div class="foot-bottom">
        <div>&copy; 2026 Karivio. Hak Cipta Dilindungi. Sesuai Standar Google Chrome Web Store &amp; UU PDP No. 27/2022.</div>
        <div class="chrome-store-pill">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="21.17" y1="8" x2="12" y2="8"/><line x1="3.95" y1="6.06" x2="8.54" y2="14"/><line x1="10.88" y1="21.94" x2="15.46" y2="14"/></svg>
          <span>Chrome Web Store Compliant</span>
        </div>
      </div>
    </div>
  </footer>

  <script>
    function toggleLandingMenu(force) {{
      const d = document.getElementById('mobileNavDropdown');
      if (!d) return;
      if (typeof force === 'boolean') {{
        if (force) d.classList.add('open');
        else d.classList.remove('open');
      }} else {{
        d.classList.toggle('open');
      }}
    }}
  </script>
</body>
</html>
"""

def render_terms_of_service_page(lang: str = "id") -> str:
    styles = _get_shared_styles()
    nav_html = _render_legal_nav("terms", lang=lang)
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ketentuan Layanan (Terms of Service) — Karivio</title>
<meta name="description" content="Syarat dan Ketentuan Layanan penggunaan platform dan ekstensi Karivio. Transparan, patuh UU ITE No. 1/2024 dan UU Pelindungan Data Pribadi (UU PDP No. 27/2022).">
<link rel="canonical" href="http://localhost:8000/terms">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
{styles}
</style>
</head>
<body>

{nav_html}

  <!-- Legal Header Hero -->
  <section class="legal-header">
    <div class="wrap">
      <div class="breadcrumb">
        <a href="/">Beranda</a> &rsaquo;
        <a href="/terms">Legalitas</a> &rsaquo;
        <span>Ketentuan Layanan</span>
      </div>
      <div class="badge-pill">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>
        <span>UU ITE No. 1/2024 &amp; Hukum Republik Indonesia</span>
      </div>
      <h1>Ketentuan Layanan (Terms of Service)</h1>
      <p class="legal-subtitle">
        Perjanjian mengikat antara pengguna dan Karivio mengenai hak, kewajiban, batasan penggunaan yang wajar, serta transparansi tarif berlangganan.
      </p>
      <div class="legal-meta">
        <div class="legal-meta-item">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          <span>Terakhir Diperbarui: 16 November 2026</span>
        </div>
        <div class="legal-meta-item">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
          <span>Berlaku Penuh untuk Ekstensi &amp; Platform Web</span>
        </div>
      </div>
    </div>
  </section>

  <!-- Main 2-Column Section -->
  <main class="wrap legal-layout">
    
    <!-- Left Sticky Sidebar -->
    <aside class="legal-sidebar">
      <div class="sidebar-card">
        <div class="sidebar-title">Daftar Pasal Layanan</div>
        <ul class="toc-list">
          <li class="toc-item"><a href="#pasal-1" class="toc-link">Pasal 1: Definisi &amp; Ruang Lingkup</a></li>
          <li class="toc-item"><a href="#pasal-2" class="toc-link">Pasal 2: Akun &amp; Kredensial</a></li>
          <li class="toc-item"><a href="#pasal-3" class="toc-link">Pasal 3: Paket Berlangganan &amp; Transfer Bank</a></li>
          <li class="toc-item"><a href="#pasal-4" class="toc-link">Pasal 4: Kebijakan Batas Wajar (FUP)</a></li>
          <li class="toc-item"><a href="#pasal-5" class="toc-link">Pasal 5: Disclaimer Portal Lowongan</a></li>
          <li class="toc-item"><a href="#pasal-6" class="toc-link">Pasal 6: Hak Kekayaan Intelektual</a></li>
          <li class="toc-item"><a href="#pasal-7" class="toc-link">Pasal 7: Batasan Tanggung Jawab</a></li>
          <li class="toc-item"><a href="#pasal-8" class="toc-link">Pasal 8: Pengakhiran &amp; Hapus Akun</a></li>
          <li class="toc-item"><a href="#pasal-9" class="toc-link">Pasal 9: Perubahan Ketentuan</a></li>
          <li class="toc-item"><a href="#pasal-10" class="toc-link">Pasal 10: Hukum yang Berlaku</a></li>
        </ul>
      </div>

      <div class="sidebar-card">
        <div class="sidebar-title">Ringkasan Utama</div>
        <div class="compliance-badge-row">
          <div class="comp-badge">
            <svg class="comp-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Tanpa Biaya Tersembunyi:</strong> Akses penuh via paket Standar Rp 49k atau Pro Rp 99k.</div>
          </div>
          <div class="comp-badge">
            <svg class="comp-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Shield Anti-Ban:</strong> Jeda acak alami melindungi integritas akun Anda di portal.</div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Right Main Column -->
    <article class="legal-content">
      
      <div class="hero-callout">
        <div class="hero-callout-title">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/></svg>
          <span>Prinsip Kemitraan Adil Karivio</span>
        </div>
        <p>
          Dengan membuat akun atau mengunduh ekstensi peramban Karivio, Anda menyetujui Ketentuan Layanan ini. Ketentuan ini disusun secara transparan untuk melindungi privasi Anda sekaligus menjaga integritas operasional platform karir modern di Indonesia.
        </p>
      </div>

      <!-- Pasal 1 -->
      <section class="legal-section" id="pasal-1">
        <h2><span class="sec-num">01</span> Pasal 1: Definisi &amp; Ruang Lingkup Layanan</h2>
        <p>
          Dalam Ketentuan Layanan ini, istilah-istilah berikut memiliki makna sebagaimana ditentukan di bawah:
        </p>
        <ul>
          <li><strong>"Karivio"</strong> merujuk pada platform perangkat lunak manajemen karir dan ekstensi Google Chrome yang dioperasikan untuk memfasilitasi pengisian formulir lamaran kerja secara otomatis.</li>
          <li><strong>"Pengguna"</strong> merujuk pada individu pencari kerja yang mendaftar, mengakses, atau menggunakan layanan Karivio.</li>
          <li><strong>"Portal Lowongan Kerja"</strong> merujuk pada situs web dan portal pencari kerja pihak ketiga independen, termasuk namun tidak terbatas pada LinkedIn, JobStreet (SEEK Asia), dan Glints.</li>
          <li><strong>"Ekstensi"</strong> merujuk pada paket ekstensi peramban Google Chrome berbasis Manifest V3 yang dipasang secara lokal pada perangkat Pengguna.</li>
        </ul>
      </section>

      <!-- Pasal 2 -->
      <section class="legal-section" id="pasal-2">
        <h2><span class="sec-num">02</span> Pasal 2: Akun, Keamanan Kredensial &amp; Tanggung Jawab</h2>
        <p>
          Untuk mengakses fitur otomasi dan pelacakan lamaran, Pengguna diwajibkan membuat akun resmi dengan memberikan alamat email aktif dan kata sandi yang aman.
        </p>
        <ul>
          <li>Pengguna bertanggung jawab penuh atas kerahasiaan kata sandi akun Karivio miliknya.</li>
          <li>Karivio <strong>tidak pernah meminta atau menyimpan kata sandi</strong> akun portal kerja pihak ketiga milik Pengguna (LinkedIn, JobStreet, atau Glints). Segala aktivitas otomasi dijalankan melalui sesi peramban lokal yang sudah terotentikasi secara mandiri oleh Pengguna.</li>
          <li>Pengguna menjamin bahwa seluruh biodata, riwayat pekerjaan, dan kualifikasi yang dicantumkan dalam profil maupun CV adalah akurat, benar, dan tidak memuat informasi palsu atau menyesatkan.</li>
        </ul>
      </section>

      <!-- Pasal 3 -->
      <section class="legal-section" id="pasal-3">
        <h2><span class="sec-num">03</span> Pasal 3: Paket Berlangganan, Tarif &amp; Transfer Bank</h2>
        <p>
          Karivio menyediakan model layanan berbayar yang transparan untuk menjaga keandalan infrastruktur dan keberlanjutan produk tanpa menjual data pengguna ke pihak ketiga:
        </p>
        <ul>
          <li><strong>Paket Gold Standar:</strong> Rp 49.000 / 30 hari kalender, mencakup kuota hingga 30 lamaran per hari (pembagian aman: JobStreet maks 20, LinkedIn maks 10, Glints maks 10), bank jawaban CV otomatis, dan CRM pelacak lamaran.</li>
          <li><strong>Paket Platinum Pro:</strong> Rp 99.000 / 30 hari kalender, mencakup kuota hingga 60 lamaran per hari (pembagian aman: JobStreet maks 30, LinkedIn maks 20, Glints maks 15), Gemini AI Tailor CV, otomasi pengisian formulir Excel HRD 50+ kolom, dan prioritas dukungan teknis.</li>
          <li><strong>Paket VIP (90/Hari):</strong> Rp 149.000 / 30 hari kalender, mencakup kuota maksimal aman hingga 90 lamaran per hari (pembagian aman: JobStreet maks 40, LinkedIn maks 30, Glints maks 20), seluruh fitur Platinum &amp; kuota AI Gemini tertinggi, variasi CV &amp; Cover Letter kustom, serta dukungan VIP 1-on-1 via WhatsApp Admin.</li>
          <li><strong>Metode Pembayaran:</strong> Pembayaran diproses melalui Transfer Bank BCA (No. Rekening 5500598931 a.n. Jafar Rohmadi) dengan sistem verifikasi kode unik otomatis dan konfirmasi instan via WhatsApp Admin.</li>
          <li><strong>Kebijakan Pengembalian Dana:</strong> Mengingat kuota, konsultasi karir, dan lisensi perangkat lunak langsung aktif segera setelah konfirmasi pembayaran, biaya yang telah dibayarkan bersifat final dan tidak dapat dikembalikan <em>(non-refundable)</em>, kecuali terjadi kegagalan sistem permanen dari pihak Karivio.</li>
        </ul>
      </section>

      <!-- Pasal 4 -->
      <section class="legal-section" id="pasal-4">
        <h2><span class="sec-num">04</span> Pasal 4: Kebijakan Batas Wajar (Fair Usage Policy) &amp; Shield Anti-Ban</h2>
        <p>
          Guna mencegah penyalahgunaan sistem dan melindungi akun portal Pengguna dari pemblokiran otomatis oleh pihak ketiga:
        </p>
        <ul>
          <li>Karivio menerapkan <strong>Shield Anti-Ban Cerdas</strong> dengan menyisipkan jeda acak natural (15–45 detik) antar-pengisian formulir guna meniru perilaku manusia yang wajar.</li>
          <li>Pengguna dilarang memanipulasi kode ekstensi untuk menghilangkan jeda acak atau mengirimkan ratusan lamaran dalam hitungan menit secara abnormal.</li>
          <li>Setiap upaya <em>reverse engineering</em>, injeksi kode berbahaya, atau peretasan terhadap server Karivio akan berakibat pada penutupan akun permanen tanpa kompensasi.</li>
        </ul>
      </section>

      <!-- Pasal 5 -->
      <section class="legal-section" id="pasal-5">
        <h2><span class="sec-num">05</span> Pasal 5: Kepatuhan Portal Lowongan Kerja &amp; Batasan Jaminan</h2>
        <p>
          Karivio adalah penyedia alat bantu produktivitas independen dan tidak berafiliasi secara resmi, disponsori, maupun didukung oleh LinkedIn Corporation, SEEK Limited (JobStreet), ataupun Glints Internasional:
        </p>
        <ul>
          <li>Karivio membantu Pengguna mengotomatiskan pengisian formulir administratif yang berulang, namun <strong>tidak menjamin</strong> bahwa Pengguna pasti memperoleh panggilan wawancara atau tawaran kerja, karena keputusan rekrutmen sepenuhnya berada pada pihak perusahaan pemberi kerja.</li>
          <li>Pengguna memahami bahwa portal lowongan kerja pihak ketiga dapat sewaktu-waktu memperbarui struktur formulir web mereka. Karivio berupaya memperbarui skrip parser secara berkala untuk menjaga keakuratan pengisian.</li>
        </ul>
      </section>

      <!-- Pasal 6 -->
      <section class="legal-section" id="pasal-6">
        <h2><span class="sec-num">06</span> Pasal 6: Hak Kekayaan Intelektual</h2>
        <p>
          Seluruh hak cipta, merek dagang, desain antarmuka pengguna, logo "KV", kode sumber ekstensi, dan dokumentasi terkait Karivio adalah hak milik eksklusif Karivio:
        </p>
        <ul>
          <li>Pengguna diberikan lisensi non-eksklusif, tidak dapat dipindahtangankan, dan terbatas untuk menggunakan ekstensi dan platform untuk keperluan pencarian kerja pribadi.</li>
          <li>Data riwayat resume, CV, dan dokumen pendukung yang diunggah oleh Pengguna tetap merupakan hak milik eksklusif Pengguna.</li>
        </ul>
      </section>

      <!-- Pasal 7 -->
      <section class="legal-section" id="pasal-7">
        <h2><span class="sec-num">07</span> Pasal 7: Batasan Tanggung Jawab (Limitation of Liability)</h2>
        <p>
          Sepanjang diperkenankan oleh peraturan perundang-undangan yang berlaku di Republik Indonesia:
        </p>
        <ul>
          <li>Karivio menyediakan platform dengan dasar <em>"as is"</em> dan <em>"as available"</em> tanpa jaminan kelayakan komersial untuk tujuan tertentu di luar spesifikasi fungsionalitas produk.</li>
          <li>Karivio tidak bertanggung jawab atas kerugian tidak langsung, kehilangan peluang kerja, atau tindakan administratif yang diambil oleh portal pihak ketiga akibat kelalaian Pengguna dalam melanggar pedoman etika platform tersebut.</li>
        </ul>
      </section>

      <!-- Pasal 8 -->
      <section class="legal-section" id="pasal-8">
        <h2><span class="sec-num">08</span> Pasal 8: Pengakhiran Layanan &amp; Hak untuk Dihapus</h2>
        <p>
          Pengguna berhak mengakhiri penggunaan layanan Karivio kapan saja:
        </p>
        <ul>
          <li>Pengguna dapat menghapus akun beserta seluruh data pribadi secara tuntas dan permanen melalui tombol <em>Hapus Akun &amp; Seluruh Data</em> di aplikasi. Setelah dikonfirmasi dengan kata sandi, seluruh rekaman profil, lamaran, Q&amp;A, dan sesi akan segera dihapus tanpa sisa dari database.</li>
          <li>Karivio berhak menangguhkan atau menghentikan akses Pengguna jika ditemukan bukti pelanggaran serius terhadap Ketentuan Layanan ini.</li>
        </ul>
      </section>

      <!-- Pasal 9 -->
      <section class="legal-section" id="pasal-9">
        <h2><span class="sec-num">09</span> Pasal 9: Perubahan Ketentuan Layanan</h2>
        <p>
          Karivio berhak memperbarui atau memodifikasi Ketentuan Layanan ini sewaktu-waktu guna menyesuaikan dengan perkembangan regulasi perundang-undangan (termasuk UU ITE dan UU PDP) atau fitur baru sistem.
        </p>
        <p>
          Pemberitahuan perubahan signifikan akan disampaikan melalui pembaruan tanggal di bagian atas dokumen ini serta pengumuman di dasbor aplikasi. Kelanjutan penggunaan layanan setelah tanggal perubahan menandakan persetujuan Anda terhadap ketentuan yang diperbarui.
        </p>
      </section>

      <!-- Pasal 10 -->
      <section class="legal-section" id="pasal-10">
        <h2><span class="sec-num">10</span> Pasal 10: Hukum yang Berlaku &amp; Penyelesaian Sengketa</h2>
        <p>
          Ketentuan Layanan ini diatur oleh dan ditafsirkan sesuai dengan hukum Negara Kesatuan Republik Indonesia, khususnya Undang-Undang No. 1 Tahun 2024 tentang Perubahan Kedua atas UU Informasi dan Transaksi Elektronik (UU ITE) dan UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP).
        </p>
        <p>
          Segala perselisihan yang timbul sehubungan dengan pelaksanaan perjanjian ini akan diselesaikan terlebih dahulu melalui musyawarah mufakat dalam waktu 30 hari kalender. Apabila musyawarah tidak mencapai mufakat, perselisihan akan diselesaikan melalui yurisdiksi Pengadilan Negeri yang berwenang di wilayah hukum domisili operasional Karivio di Indonesia.
        </p>
      </section>

      <!-- Quick Action Box -->
      <div class="action-box">
        <div>
          <h4>Punya Pertanyaan Mengenai Ketentuan Layanan?</h4>
          <p>Tim dukungan hukum kami siap membantu Anda memahami setiap ketentuan.</p>
        </div>
        <a href="/pricing" class="btn primary" style="padding:10px 22px;">Lihat Paket Harga &rarr;</a>
      </div>

    </article>
  </main>

  <!-- Global Footer -->
  <footer class="foot">
    <div class="wrap foot-wrap">
      <div class="foot-top">
        <div class="foot-brand">
          <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
          <div style="text-align:left;">
            <div style="font-weight:800; color:var(--ink); font-size:1.05rem;">Karivio</div>
            <div style="font-size:0.8rem; color:var(--muted);">We Apply. You Interview.</div>
          </div>
        </div>
        <div class="foot-links">
          <a href="/blog">Blog &amp; Panduan</a>
          <a href="/pricing">Paket Harga</a>
          <a href="/privacy">Kebijakan Privasi</a>
          <a href="/terms">Ketentuan Layanan</a>
          <a href="/download/karivio-extension.zip">Unduh Ekstensi (.zip)</a>
          <a href="/app">Buka Dashboard</a>
        </div>
      </div>
      <div class="foot-bottom">
        <div>&copy; 2026 Karivio. Hak Cipta Dilindungi. Sesuai Standar UU ITE No. 1/2024 &amp; UU PDP No. 27/2022.</div>
        <div class="chrome-store-pill">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="21.17" y1="8" x2="12" y2="8"/><line x1="3.95" y1="6.06" x2="8.54" y2="14"/><line x1="10.88" y1="21.94" x2="15.46" y2="14"/></svg>
          <span>Chrome Web Store Compliant</span>
        </div>
      </div>
    </div>
  </footer>

  <script>
    function toggleLandingMenu(force) {{
      const d = document.getElementById('mobileNavDropdown');
      if (!d) return;
      if (typeof force === 'boolean') {{
        if (force) d.classList.add('open');
        else d.classList.remove('open');
      }} else {{
        d.classList.toggle('open');
      }}
    }}
  </script>
</body>
</html>
"""
