#!/usr/bin/env python3
"""
core/landing_page.py
Karivio — "We Apply. You Interview." (World-Class Redesign)
Layout: Asymmetric Split Hero + Interactive Chrome Extension Simulator + 4 Metrics + 3-Step Setup + Bento Grid + Comparison Matrix + 3 Paid Tiers + FAQ Accordion + Final CTA.
Strictly Paid / Zero Free Tier.
Strictly Zero Forbidden AI Icons (No ✦, ⚡, ●, sparkles, zap).
"""

def render_landing_page(lang: str = "id") -> str:
    try:
        import sys, importlib
        if "core.excel_filler" in sys.modules:
            importlib.reload(sys.modules["core.excel_filler"])
    except Exception:
        pass
    if str(lang).lower().startswith("en"):
        import importlib
        try:
            import core.landing_page_en as landing_page_en
        except ImportError:
            import autoapply.core.landing_page_en as landing_page_en
        importlib.reload(landing_page_en)
        return landing_page_en.render_landing_page_en()
    return _render_landing_page_id()

def get_landing_page_html(lang: str = "id") -> str:
    return render_landing_page(lang=lang)

def _render_landing_page_id() -> str:
    return """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Karivio — We Apply. You Interview. | Auto Apply LinkedIn, JobStreet &amp; Glints</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">

<style>
:root {
  --blue: #5B4DFB;
  --blue-hover: #4A3CE8;
  --blue-soft: #F3F2FF;
  --blue-border: #DBEAFE;
  --blue-glow: rgba(91, 77, 251, 0.15);

  --ink: #0F172A;
  --ink-secondary: #334155;
  --muted: #64748B;
  --muted-light: #94A3B8;
  
  --bg: #FFFFFF;
  --bg-subtle: #F8FAFC;
  --card: #FFFFFF;
  --line: #E2E8F0;
  --line-strong: #CBD5E1;
  
  --green: #10B981;
  --green-soft: #ECFDF5;
  --green-border: #A7F3D0;
  --green-text: #065F46;

  --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
  --shadow-sm: 0 2px 4px rgba(15, 23, 42, 0.05);
  --shadow-md: 0 12px 28px -6px rgba(15, 23, 42, 0.08), 0 4px 10px -2px rgba(15, 23, 42, 0.03);
  --shadow-lg: 0 24px 50px -12px rgba(15, 23, 42, 0.12), 0 8px 20px -4px rgba(15, 23, 42, 0.04);
  --shadow-card: 0 1px 3px rgba(15, 23, 42, 0.06), 0 16px 36px -8px rgba(15, 23, 42, 0.08);

  --r-sm: 8px;
  --r-md: 14px;
  --r-lg: 20px;
  --r-xl: 24px;
  --r-pill: 9999px;

  --wrap: 1180px;
  --font-sans: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --font-body: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, monospace;
}

*, *::before, *::after {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

html {
  scroll-behavior: smooth;
  font-size: 16px;
}

body {
  font-family: var(--font-body);
  color: var(--ink);
  background: var(--bg);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  line-height: 1.55;
  letter-spacing: -0.012em;
  overflow-x: hidden;
  position: relative;
}

/* Atmospheric Background Mesh */
.bg-ambient {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 900px;
  pointer-events: none;
  z-index: -1;
  overflow: hidden;
}
.bg-ambient::before {
  content: "";
  position: absolute;
  top: -160px;
  left: 50%;
  transform: translateX(-50%);
  width: 1000px;
  height: 650px;
  background: radial-gradient(50% 50% at 50% 50%, rgba(91, 77, 251, 0.08) 0%, rgba(243, 242, 255, 0.5) 50%, transparent 100%);
}
.bg-ambient::after {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 100%;
  background-image: radial-gradient(rgba(15, 23, 42, 0.05) 1px, transparent 1px);
  background-size: 32px 32px;
  mask-image: linear-gradient(to bottom, black 50%, transparent 100%);
  -webkit-mask-image: linear-gradient(to bottom, black 50%, transparent 100%);
}

.wrap {
  max-width: var(--wrap);
  margin: 0 auto;
  padding: 0 24px;
}

h1, h2, h3, h4 {
  font-family: var(--font-sans);
  color: var(--ink);
  font-weight: 700;
  line-height: 1.2;
}

.mono {
  font-family: var(--font-mono);
  font-feature-settings: "tnum";
}

/* ==========================================================================
   NAVIGATION
   ========================================================================== */
.nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(226, 232, 240, 0.85);
  transition: all 0.25s ease;
}
.nav-in {
  max-width: var(--wrap);
  margin: 0 auto;
  padding: 0 24px;
  height: 68px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 1.22rem;
  color: var(--ink);
  letter-spacing: -0.03em;
}
.brand-mark {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: var(--blue);
  color: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 0.88rem;
  letter-spacing: -0.05em;
  box-shadow: 0 3px 8px rgba(91, 77, 251, 0.35);
}
.nav-links {
  display: flex;
  align-items: center;
  gap: 24px;
}
.nav-link {
  color: var(--ink-secondary);
  font-size: 0.88rem;
  font-weight: 500;
  text-decoration: none;
  transition: color 0.15s ease;
  position: relative;
}
.nav-link:hover {
  color: var(--blue);
}
.nav-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
.lang-switch {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  padding: 3px 8px;
  border-radius: var(--r-pill);
  font-size: 0.75rem;
  font-weight: 600;
}
.lang-btn {
  text-decoration: none;
  color: var(--muted);
  padding: 2px 5px;
  border-radius: 4px;
  transition: all 0.15s ease;
}
.lang-btn.active {
  color: var(--blue);
  background: #FFFFFF;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.lang-sep {
  color: var(--line-strong);
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-family: var(--font-sans);
  font-size: 0.88rem;
  font-weight: 600;
  padding: 9px 18px;
  border-radius: var(--r-md);
  text-decoration: none;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  cursor: pointer;
  border: 1px solid transparent;
  white-space: nowrap;
}
.btn-primary {
  background: var(--blue);
  color: #FFFFFF;
  box-shadow: 0 4px 14px rgba(91, 77, 251, 0.3);
}
.btn-primary:hover {
  background: var(--blue-hover);
  transform: translateY(-1px);
  box-shadow: 0 6px 18px rgba(91, 77, 251, 0.38);
}
.btn-primary:active {
  transform: translateY(0);
}
.btn-ghost {
  background: transparent;
  color: var(--ink);
  border-color: var(--line);
}
.btn-ghost:hover {
  background: var(--bg-subtle);
  border-color: var(--line-strong);
  color: var(--blue);
}
.btn-lg {
  padding: 13px 26px;
  font-size: 0.98rem;
  border-radius: var(--r-lg);
}

.mobile-toggle {
  display: none;
  background: transparent;
  border: none;
  color: var(--ink);
  padding: 6px;
  cursor: pointer;
}
.mobile-nav-dropdown {
  display: none;
  background: #FFFFFF;
  border-bottom: 1px solid var(--line);
  box-shadow: var(--shadow-md);
}
.mobile-nav-dropdown.is-open {
  display: block;
}

/* ==========================================================================
   HERO SECTION (SPLIT ASYMMETRIC GRID)
   ========================================================================== */
.hero {
  padding: 124px 0 64px;
  position: relative;
}
.hero-grid {
  display: grid;
  grid-template-columns: 1.15fr 0.95fr;
  gap: 48px;
  align-items: center;
}
.hero-copy {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}
.badge-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--blue-soft);
  border: 1px solid var(--blue-border);
  padding: 6px 14px;
  border-radius: var(--r-pill);
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--blue);
  margin-bottom: 22px;
}
.badge-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--blue);
  position: relative;
}
.badge-dot::after {
  content: "";
  position: absolute;
  inset: -3px;
  border-radius: 50%;
  background: var(--blue);
  opacity: 0.45;
  animation: pulse-ring 2.2s cubic-bezier(0.2, 0.8, 0.2, 1) infinite;
}
@keyframes pulse-ring {
  0% { transform: scale(0.6); opacity: 0.8; }
  100% { transform: scale(2.6); opacity: 0; }
}

.hero h1 {
  font-size: clamp(2.4rem, 4.4vw, 3.6rem);
  font-weight: 800;
  line-height: 1.12;
  letter-spacing: -0.04em;
  margin-bottom: 18px;
  color: var(--ink);
}
.hero h1 .highlight {
  color: var(--blue);
  display: inline-block;
  position: relative;
}
.hero-lead {
  font-size: 1.12rem;
  color: var(--muted);
  line-height: 1.62;
  margin-bottom: 30px;
  max-width: 530px;
}
.hero-cta-group {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
  margin-bottom: 24px;
}
.trust-strip {
  display: flex;
  align-items: center;
  gap: 18px;
  flex-wrap: wrap;
  font-size: 0.82rem;
  color: var(--muted);
  margin-bottom: 28px;
}
.trust-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.trust-item svg {
  width: 14px;
  height: 14px;
  color: var(--blue);
  flex-shrink: 0;
}
.platform-strip {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.82rem;
  color: var(--muted);
  flex-wrap: wrap;
  padding-top: 16px;
  border-top: 1px solid var(--line);
  width: 100%;
}
.platform-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  color: var(--ink-secondary);
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  padding: 4px 10px;
  border-radius: var(--r-sm);
  font-size: 0.78rem;
}

/* ==========================================================================
   SIMULATOR CARD (INTERACTIVE CHROME EXTENSION MOCKUP)
   ========================================================================== */
.hero-sim-wrap {
  position: relative;
}
.hero-sim-glow {
  position: absolute;
  inset: -20px;
  background: radial-gradient(circle at 60% 40%, rgba(91, 77, 251, 0.16) 0%, rgba(124, 58, 237, 0.05) 60%, transparent 80%);
  z-index: 0;
  pointer-events: none;
}
.sim-device {
  position: relative;
  z-index: 1;
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-xl);
  box-shadow: var(--shadow-card);
  overflow: hidden;
  transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.3s ease;
}
.sim-device:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-lg);
}
.sim-header {
  background: #F8FAFC;
  padding: 12px 18px;
  border-bottom: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.sim-dots {
  display: flex;
  align-items: center;
  gap: 6px;
}
.sim-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #CBD5E1;
}
.sim-badge-live {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 3px 8px;
  border-radius: var(--r-pill);
  background: var(--green-soft);
  color: var(--green-text);
  border: 1px solid var(--green-border);
}
.sim-badge-live .live-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--green);
  box-shadow: 0 0 6px var(--green);
}

.sim-body {
  padding: 20px;
}
.sim-status-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}
.sim-status-title {
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--ink);
}
.sim-status-count {
  font-size: 0.85rem;
  font-family: var(--font-mono);
  font-weight: 700;
  color: var(--blue);
}
.sim-progress-track {
  width: 100%;
  height: 6px;
  background: #F1F5F9;
  border-radius: var(--r-pill);
  overflow: hidden;
  margin-bottom: 18px;
}
.sim-progress-bar {
  width: 76%;
  height: 100%;
  background: linear-gradient(90deg, #5B4DFB 0%, #7C3AED 100%);
  border-radius: var(--r-pill);
  animation: progress-slide 2.5s ease-in-out infinite alternate;
}
@keyframes progress-slide {
  0% { width: 68%; }
  100% { width: 84%; }
}

.sim-tabs {
  display: flex;
  gap: 6px;
  margin-bottom: 14px;
  border-bottom: 1px solid var(--line);
  padding-bottom: 10px;
}
.sim-tab {
  background: transparent;
  border: none;
  font-family: var(--font-sans);
  font-size: 0.78rem;
  font-weight: 600;
  padding: 5px 12px;
  border-radius: var(--r-sm);
  color: var(--muted);
  cursor: pointer;
  transition: all 0.15s ease;
}
.sim-tab.active {
  background: var(--blue-soft);
  color: var(--blue);
  font-weight: 700;
}

.sim-feed {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.sim-feed-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  border-radius: var(--r-md);
  background: #F8FAFC;
  border: 1px solid var(--line);
  transition: all 0.2s ease;
}
.sim-feed-item:hover {
  background: #FFFFFF;
  border-color: var(--blue-border);
  box-shadow: var(--shadow-xs);
}
.sim-feed-left {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.sim-feed-title {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--ink);
}
.sim-feed-meta {
  font-size: 0.72rem;
  color: var(--muted);
}
.sim-feed-right {
  display: flex;
  align-items: center;
  gap: 8px;
}
.sim-feed-badge {
  font-size: 0.7rem;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: var(--r-pill);
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.badge-sent {
  background: var(--green-soft);
  color: var(--green-text);
  border: 1px solid var(--green-border);
}
.badge-auto {
  background: var(--blue-soft);
  color: var(--blue);
  border: 1px solid var(--blue-border);
}
.sim-feed-time {
  font-size: 0.7rem;
  font-family: var(--font-mono);
  color: var(--muted-light);
}

.sim-footer {
  padding: 12px 18px;
  background: #F8FAFC;
  border-top: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.74rem;
  color: var(--muted);
}
.sim-footer-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
}
.sim-footer-indicator svg {
  width: 14px;
  height: 14px;
  color: var(--blue);
}

/* ==========================================================================
   METRICS TRUST BAR
   ========================================================================== */
.section-metrics {
  padding: 40px 0;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  background: #F8FAFC;
}
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
}
.metric-card {
  text-align: center;
  padding: 10px;
}
.metric-num {
  font-size: clamp(1.8rem, 3.2vw, 2.5rem);
  font-weight: 800;
  color: var(--ink);
  letter-spacing: -0.04em;
  font-family: var(--font-sans);
  line-height: 1.1;
  margin-bottom: 6px;
}
.metric-num span {
  color: var(--blue);
}
.metric-label {
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--muted);
  line-height: 1.4;
}

/* ==========================================================================
   3-STEP SETUP SECTION
   ========================================================================== */
.section-steps {
  padding: 80px 0;
}
.sec-header {
  text-align: center;
  max-width: 680px;
  margin: 0 auto 52px;
}
.sec-eyebrow {
  display: inline-block;
  font-size: 0.78rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--blue);
  margin-bottom: 12px;
}
.sec-title {
  font-size: clamp(1.8rem, 3.4vw, 2.6rem);
  font-weight: 800;
  letter-spacing: -0.035em;
  color: var(--ink);
  margin-bottom: 14px;
}
.sec-desc {
  font-size: 1.05rem;
  color: var(--muted);
  line-height: 1.6;
}

.steps-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
}
.step-card {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-xl);
  padding: 32px 28px;
  position: relative;
  display: flex;
  flex-direction: column;
  transition: all 0.25s ease;
  box-shadow: var(--shadow-xs);
}
.step-card:hover {
  transform: translateY(-4px);
  border-color: var(--blue-border);
  box-shadow: var(--shadow-md);
}
.step-num {
  width: 44px;
  height: 44px;
  border-radius: var(--r-md);
  background: var(--blue-soft);
  color: var(--blue);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-weight: 800;
  font-size: 1.1rem;
  margin-bottom: 22px;
  border: 1px solid var(--blue-border);
}
.step-card h3 {
  font-size: 1.18rem;
  font-weight: 700;
  margin-bottom: 10px;
  color: var(--ink);
}
.step-card p {
  font-size: 0.92rem;
  color: var(--muted);
  line-height: 1.6;
}

/* ==========================================================================
   BENTO GRID ARCHITECTURE (ANTI-BAN & FEATURES)
   ========================================================================== */
.section-bento {
  padding: 80px 0;
  background: #F8FAFC;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}
.bento-grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 24px;
}
.bento-col-8 {
  grid-column: span 8;
}
.bento-col-4 {
  grid-column: span 4;
}
.bento-card {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-xl);
  padding: 36px 32px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  box-shadow: var(--shadow-xs);
  transition: all 0.25s ease;
}
.bento-card:hover {
  transform: translateY(-3px);
  border-color: var(--line-strong);
  box-shadow: var(--shadow-md);
}
.bento-card h3 {
  font-size: 1.28rem;
  font-weight: 800;
  margin-bottom: 10px;
  color: var(--ink);
  letter-spacing: -0.02em;
}
.bento-card p {
  font-size: 0.94rem;
  color: var(--muted);
  line-height: 1.6;
  margin-bottom: 24px;
}

/* Comparison Widget inside Bento Card 1 */
.bento-sec-compare {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  background: #F8FAFC;
  padding: 16px;
  border-radius: var(--r-lg);
  border: 1px solid var(--line);
}
.compare-box {
  background: #FFFFFF;
  padding: 14px;
  border-radius: var(--r-md);
  border: 1px solid var(--line);
}
.compare-box.bad {
  border-left: 3px solid #EF4444;
}
.compare-box.good {
  border-left: 3px solid #10B981;
}
.compare-title {
  font-size: 0.78rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 8px;
}
.compare-box.bad .compare-title { color: #DC2626; }
.compare-box.good .compare-title { color: #059669; }
.compare-item {
  font-size: 0.76rem;
  color: var(--ink-secondary);
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
}

/* Form Preview inside Bento Card 2 */
.form-preview-box {
  background: #F8FAFC;
  border: 1px solid var(--line);
  border-radius: var(--r-md);
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.fp-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.fp-label {
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--muted);
}
.fp-input {
  background: #FFFFFF;
  border: 1px solid var(--blue-border);
  padding: 6px 10px;
  border-radius: var(--r-sm);
  font-size: 0.76rem;
  color: var(--ink);
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.fp-badge {
  font-size: 0.65rem;
  font-weight: 700;
  background: var(--blue-soft);
  color: var(--blue);
  padding: 2px 6px;
  border-radius: 4px;
}

/* Speedometer / Throttle inside Bento Card 3 */
.throttle-box {
  background: #F8FAFC;
  border: 1px solid var(--line);
  border-radius: var(--r-md);
  padding: 16px;
  text-align: center;
}
.throttle-speed {
  font-size: 1.8rem;
  font-weight: 800;
  color: var(--ink);
  font-family: var(--font-mono);
}
.throttle-label {
  font-size: 0.76rem;
  color: var(--muted);
  margin-top: 4px;
}
.throttle-bar {
  width: 100%;
  height: 6px;
  background: #E2E8F0;
  border-radius: var(--r-pill);
  margin-top: 12px;
  overflow: hidden;
}
.throttle-fill {
  width: 40%;
  height: 100%;
  background: var(--green);
}

/* Table Preview inside Bento Card 4 */
.tracker-preview {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-md);
  overflow: hidden;
}
.tp-row {
  display: grid;
  grid-template-columns: 2fr 2fr 1fr 1fr;
  padding: 9px 14px;
  font-size: 0.75rem;
  border-bottom: 1px solid #F1F5F9;
  align-items: center;
}
.tp-row.header {
  background: #F8FAFC;
  font-weight: 700;
  color: var(--muted);
  border-bottom: 1px solid var(--line);
}

/* ==========================================================================
   COMPARISON TABLE SECTION
   ========================================================================== */
.section-compare {
  padding: 80px 0;
}
.table-wrap {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-xl);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}
.compare-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}
.compare-table th {
  padding: 18px 24px;
  font-family: var(--font-sans);
  font-size: 0.95rem;
  font-weight: 700;
  border-bottom: 1px solid var(--line);
  background: #F8FAFC;
}
.compare-table th.highlight-col {
  background: #F3F2FF;
  color: var(--blue);
  border-left: 1px solid var(--blue-border);
  border-right: 1px solid var(--blue-border);
}
.compare-table td {
  padding: 16px 24px;
  font-size: 0.88rem;
  color: var(--ink-secondary);
  border-bottom: 1px solid #F1F5F9;
}
.compare-table td.highlight-col {
  background: #F8FAFC;
  border-left: 1px solid var(--blue-border);
  border-right: 1px solid var(--blue-border);
  font-weight: 600;
  color: var(--ink);
}
.compare-table tr:last-child td {
  border-bottom: none;
}
.icon-check {
  color: #10B981;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.icon-cross {
  color: #94A3B8;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

/* ==========================================================================
   PRICING SECTION (STRICTLY PAID / ZERO FREE TIER)
   ========================================================================== */
.section-pricing {
  padding: 80px 0;
  background: #F8FAFC;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}
.pricing-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
  align-items: stretch;
}
.price-card {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-xl);
  padding: 36px 30px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  box-shadow: var(--shadow-xs);
  position: relative;
  transition: all 0.25s ease;
}
.price-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
}
.price-card.popular {
  border: 2px solid var(--blue);
  box-shadow: var(--shadow-md);
}
.popular-badge {
  position: absolute;
  top: -13px;
  left: 50%;
  transform: translateX(-50%);
  background: var(--blue);
  color: #FFFFFF;
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  padding: 4px 14px;
  border-radius: var(--r-pill);
  box-shadow: 0 3px 10px rgba(91, 77, 251, 0.4);
}
.plan-head {
  margin-bottom: 24px;
}
.plan-name {
  font-size: 1.15rem;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 6px;
}
.plan-desc {
  font-size: 0.84rem;
  color: var(--muted);
  line-height: 1.5;
}
.plan-price-box {
  margin: 20px 0;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--line);
}
.plan-price {
  font-size: 2.3rem;
  font-weight: 800;
  color: var(--ink);
  font-family: var(--font-sans);
  letter-spacing: -0.04em;
  line-height: 1;
}
.plan-period {
  font-size: 0.8rem;
  color: var(--muted);
  font-weight: 500;
  margin-top: 4px;
}
.plan-features {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 30px;
  flex-grow: 1;
}
.plan-features li {
  font-size: 0.86rem;
  color: var(--ink-secondary);
  display: flex;
  align-items: flex-start;
  gap: 10px;
  line-height: 1.45;
}
.plan-features li svg {
  width: 16px;
  height: 16px;
  color: var(--blue);
  flex-shrink: 0;
  margin-top: 2px;
}

.payment-notice {
  text-align: center;
  max-width: 620px;
  margin: 36px auto 0;
  font-size: 0.84rem;
  color: var(--muted);
  line-height: 1.6;
  background: #FFFFFF;
  border: 1px solid var(--line);
  padding: 14px 20px;
  border-radius: var(--r-md);
}

/* ==========================================================================
   FAQ SECTION
   ========================================================================== */
.section-faq {
  padding: 80px 0;
}
.faq-grid {
  max-width: 780px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.faq-item {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-lg);
  overflow: hidden;
  transition: all 0.2s ease;
}
.faq-item:hover {
  border-color: var(--line-strong);
}
.faq-question {
  padding: 20px 24px;
  font-family: var(--font-sans);
  font-size: 1rem;
  font-weight: 700;
  color: var(--ink);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
  user-select: none;
  list-style: none;
}
.faq-question::-webkit-details-marker {
  display: none;
}
.faq-chevron {
  width: 18px;
  height: 18px;
  color: var(--muted);
  transition: transform 0.25s ease;
  flex-shrink: 0;
}
details[open] .faq-chevron {
  transform: rotate(180deg);
  color: var(--blue);
}
.faq-answer {
  padding: 0 24px 22px;
  font-size: 0.92rem;
  color: var(--muted);
  line-height: 1.65;
}

/* ==========================================================================
   FINAL CTA SECTION
   ========================================================================== */
.section-cta {
  padding: 60px 0 100px;
}
.cta-box {
  background: linear-gradient(135deg, #5B4DFB 0%, #4338CA 100%);
  border-radius: 28px;
  padding: 68px 44px;
  text-align: center;
  color: #FFFFFF;
  position: relative;
  overflow: hidden;
  box-shadow: 0 24px 60px -18px rgba(91, 77, 251, 0.36);
}
.cta-box::before {
  content: "";
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 18% 15%, rgba(255, 255, 255, 0.18) 0%, transparent 48%),
    radial-gradient(circle at 86% 88%, rgba(167, 139, 250, 0.28) 0%, transparent 52%);
  pointer-events: none;
}
.cta-box h2 {
  color: #FFFFFF;
  font-size: clamp(2rem, 3.8vw, 2.95rem);
  font-weight: 800;
  letter-spacing: -0.04em;
  margin-bottom: 16px;
  position: relative;
  z-index: 1;
}
.cta-box p {
  color: rgba(255, 255, 255, 0.86);
  font-size: 1.06rem;
  max-width: 540px;
  margin: 0 auto 32px;
  line-height: 1.65;
  position: relative;
  z-index: 1;
}
.cta-box .btn-primary {
  background: #FFFFFF;
  color: #4A3CE8;
  font-size: 1rem;
  font-weight: 800;
  padding: 14px 34px;
  position: relative;
  z-index: 1;
  box-shadow: 0 10px 28px -6px rgba(17, 24, 39, 0.25);
}
.cta-box .btn-primary:hover {
  background: #F3F2FF;
  color: #3730A3;
  transform: translateY(-2px);
}

/* ==========================================================================
   FOOTER
   ========================================================================== */
.footer {
  border-top: 1px solid var(--line);
  background: #FFFFFF;
  padding: 40px 0;
  font-size: 0.85rem;
  color: var(--muted);
}
.footer-in {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 20px;
}
.footer-links {
  display: flex;
  align-items: center;
  gap: 22px;
  flex-wrap: wrap;
}
.footer-links a {
  color: var(--muted);
  text-decoration: none;
  transition: color 0.15s ease;
}
.footer-links a:hover {
  color: var(--blue);
}

/* ==========================================================================
   RESPONSIVE BREAKPOINTS
   ========================================================================== */
@media (max-width: 960px) {
  .hero-grid {
    grid-template-columns: 1fr;
    gap: 40px;
  }
  .nav-links {
    display: none;
  }
  .mobile-toggle {
    display: block;
  }
  .metrics-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
  }
  .steps-grid {
    grid-template-columns: 1fr;
  }
  .bento-col-8, .bento-col-4 {
    grid-column: span 12;
  }
  .bento-sec-compare {
    grid-template-columns: 1fr;
  }
  .pricing-grid {
    grid-template-columns: 1fr;
    max-width: 440px;
    margin: 0 auto;
  }
  .compare-table {
    font-size: 0.8rem;
  }
  .compare-table th, .compare-table td {
    padding: 12px 14px;
  }
}

/* ===== RESTORED TOP: floating capsule nav + centered hero ===== */
section[id] { scroll-margin-top: 92px; }
.nav-island-container {
  position: sticky;
  top: 14px;
  z-index: 1000;
  padding: 0 16px;
  width: 100%;
}
.nav-island-container .nav {
  position: relative;
  top: auto; left: auto; right: auto;
  max-width: 1060px;
  margin: 0 auto;
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1.5px solid rgba(226, 232, 240, 0.9);
  border-radius: 9999px;
  box-shadow: 0 10px 30px -10px rgba(15, 23, 42, 0.08), 0 0 1px rgba(15, 23, 42, 0.05);
}
.nav-island-container .nav-in {
  max-width: none;
  height: 60px;
  padding: 0 12px 0 20px;
}
.nav-island-container .nav-links { gap: 28px; }
.nav-island-container .btn { border-radius: 9999px; padding: 8px 18px; }
.nav-island-container .mobile-nav-dropdown {
  position: absolute;
  top: 68px; left: 0; right: 0;
  border: 1.5px solid var(--line);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.97);
  box-shadow: 0 16px 36px -8px rgba(15, 23, 42, 0.12);
  overflow: hidden;
}
@media (max-width: 960px) {
  .nav-island-container .nav-actions .btn-ghost { display: none; }
}

.hero.hero-c { padding: 72px 0 56px; text-align: center; }
.hero-c .hc-pill {
  display: inline-flex; align-items: center; gap: 8px;
  font-size: 0.8rem; font-weight: 700;
  padding: 5px 14px; border-radius: 9999px;
  background: #FFFFFF; color: var(--ink);
  border: 1px solid var(--line);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
  margin-bottom: 22px;
  animation: hcUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) both;
}
.hero-c h1 {
  font-size: clamp(2.6rem, 5.8vw, 4rem);
  font-weight: 800; line-height: 1.08; letter-spacing: -0.04em;
  margin-bottom: 18px; color: var(--ink);
  animation: hcUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.08s both;
}
.hero-c h1 span { color: var(--blue); display: inline-block; }
.hero-c .hc-lead {
  font-size: 1.15rem; color: var(--muted);
  max-width: 560px; margin: 0 auto 30px; line-height: 1.6;
  animation: hcUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.16s both;
}
.hero-c .hc-btns {
  display: flex; align-items: center; justify-content: center;
  gap: 12px; flex-wrap: wrap; margin-bottom: 20px;
  animation: hcUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.24s both;
}
.hero-c .hc-btns .btn { border-radius: 9999px; padding: 12px 24px; font-size: 1.02rem; }
.hero-c .btn-bubble {
  width: 22px; height: 22px; border-radius: 50%;
  background: rgba(255,255,255,0.2);
  display: inline-flex; align-items: center; justify-content: center;
}
.hero-c .hc-trust {
  display: flex; align-items: center; justify-content: center;
  gap: 18px; font-size: 0.82rem; color: var(--muted);
  margin-bottom: 24px; flex-wrap: wrap;
  animation: hcUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.32s both;
}
.hero-c .hc-trust span { display: inline-flex; align-items: center; gap: 5px; }
.hero-c .hc-trust svg { width: 15px; height: 15px; color: var(--blue); }
.hero-c .hc-platforms {
  display: flex; align-items: center; justify-content: center;
  gap: 8px; flex-wrap: wrap; margin-bottom: 36px;
  animation: hcUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.4s both;
}
.hero-c .hc-platforms-label {
  font-size: 0.72rem; font-weight: 700; letter-spacing: 0.06em;
  text-transform: uppercase; color: var(--muted); margin-right: 4px;
}
.hero-c .hc-platform {
  font-size: 0.78rem; font-weight: 700; color: var(--ink);
  background: #FFFFFF; border: 1px solid var(--line);
  padding: 4px 12px; border-radius: 9999px;
}
.hero-c .hc-bezel {
  max-width: 780px; margin: 0 auto; padding: 6px;
  border-radius: 26px; background: #F8FAFC;
  border: 1px solid var(--line); box-shadow: var(--shadow-lg);
  animation: hcScale 0.85s cubic-bezier(0.16, 1, 0.3, 1) 0.44s both;
}
.hero-c .hc-box {
  background: #FFFFFF; border-radius: 22px;
  border: 1px solid var(--line); overflow: hidden;
  text-align: left; position: relative;
}
.hero-c .hc-top {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 18px; background: #FAFAFC; border-bottom: 1px solid var(--line);
}
.hero-c .hc-tabs-wrap { display: flex; align-items: center; gap: 12px; }
.hero-c .hc-winctl { display: flex; gap: 6px; }
.hero-c .hc-windot { width: 8px; height: 8px; border-radius: 50%; background: #CBD5E1; }
.hero-c .hc-tabs { display: flex; gap: 4px; background: #F1F5F9; padding: 3px; border-radius: 8px; }
.hero-c .hc-tab {
  background: transparent; border: none; font-family: inherit;
  font-size: 0.8rem; font-weight: 700; color: var(--muted);
  padding: 5px 12px; border-radius: 6px; cursor: pointer; transition: all 0.15s ease;
}
.hero-c .hc-tab.active { background: #FFFFFF; color: var(--blue); box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
.hero-c .hc-count {
  font-family: var(--font-mono); font-size: 0.82rem; font-weight: 700; color: var(--muted);
  background: #FFFFFF; padding: 3px 10px; border-radius: 9999px; border: 1px solid var(--line);
}
.hero-c .hc-count b { color: var(--blue); }
.hero-c .hc-body { padding: 22px; position: relative; }
.hero-c .hc-laser {
  position: absolute; top: 0; left: 0; right: 0; height: 1.5px;
  background: linear-gradient(90deg, transparent 0%, rgba(91, 77, 251, 0.3) 50%, transparent 100%);
  animation: hcScan 3s ease-in-out infinite;
}
.hero-c .hc-progress { height: 5px; background: #F1F5F9; border-radius: 9999px; overflow: hidden; margin-bottom: 16px; }
.hero-c .hc-bar { height: 100%; background: var(--blue); border-radius: inherit; transition: width 0.5s ease; }
.hero-c .hc-rows { display: flex; flex-direction: column; gap: 9px; }
.hero-c .hc-row {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  padding: 11px 14px; border-radius: 10px; background: var(--bg-subtle);
  border: 1px solid transparent; font-size: 0.9rem; font-weight: 700; transition: all 0.2s;
}
.hero-c .hc-row > span:first-child { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.hero-c .hc-row > span:last-child { flex-shrink: 0; }
.hero-c .hc-row:hover { background: #F1F5F9; }
.hero-c .hc-row.active { background: var(--blue-soft); border-color: var(--blue-border); }
.hero-c .hc-ok {
  font-size: 0.72rem; font-weight: 700; padding: 3px 9px; border-radius: 9999px;
  background: #F1F5F9; color: #475569; border: 1px solid var(--line); white-space: nowrap;
}
.hero-c .hc-ai {
  font-size: 0.72rem; font-weight: 800; padding: 3px 9px; border-radius: 9999px;
  background: var(--blue); color: #FFFFFF; white-space: nowrap;
}
@keyframes hcUp { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
@keyframes hcScale { from { opacity: 0; transform: translateY(28px) scale(0.97); } to { opacity: 1; transform: none; } }
@keyframes hcScan { 0% { top: 0; opacity: 0; } 50% { opacity: 1; } 100% { top: 100%; opacity: 0; } }
@media (max-width: 640px) {
  .hero.hero-c { padding: 48px 0 40px; }
  .hero-c .hc-top { flex-direction: column; align-items: stretch; gap: 8px; padding: 10px 12px; }
  .hero-c .hc-winctl { display: none; }
  .hero-c .hc-count { text-align: center; }
  .hero-c .hc-row { font-size: 0.82rem; padding: 9px 10px; }
}

/* ===== MOTION PACK v1 ===== */
.hero-c .hc-row.is-new { animation: hcRowIn 0.55s cubic-bezier(0.16, 1, 0.3, 1) both; }
@keyframes hcRowIn { from { opacity: 0; transform: translateY(-10px) scale(0.98); } to { opacity: 1; transform: none; } }
.hero-c .hc-filling {
  font-size: 0.72rem; font-weight: 700; padding: 3px 9px; border-radius: 9999px;
  background: #FFFFFF; color: var(--blue); border: 1px solid var(--blue-border);
  white-space: nowrap; display: inline-flex; align-items: center; gap: 6px;
}
.hero-c .hc-filling::before {
  content: ""; width: 10px; height: 10px; border-radius: 50%;
  border: 2px solid var(--blue-border); border-top-color: var(--blue);
  animation: hcSpin 0.7s linear infinite;
}
@keyframes hcSpin { to { transform: rotate(360deg); } }
.hero-c .hc-ok.just-done { animation: hcPop 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) both; background: #ECFDF5; color: #065F46; border-color: #A7F3D0; }
@keyframes hcPop { from { transform: scale(0.8); opacity: 0.4; } to { transform: scale(1); opacity: 1; } }
.type-caret::after {
  content: ""; display: inline-block; width: 1.5px; height: 1em; margin-left: 2px;
  background: currentColor; vertical-align: -2px; animation: caretBlink 0.9s steps(1) infinite;
}
@keyframes caretBlink { 50% { opacity: 0; } }

/* Company marquee */
.logo-strip { padding: 8px 0 44px; }
.logo-strip-label {
  text-align: center; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase; color: var(--muted); margin-bottom: 18px;
}
.marquee {
  overflow: hidden; position: relative;
  mask-image: linear-gradient(90deg, transparent, #000 12%, #000 88%, transparent);
  -webkit-mask-image: linear-gradient(90deg, transparent, #000 12%, #000 88%, transparent);
}
.marquee-track { display: flex; gap: 56px; width: max-content; animation: marquee 38s linear infinite; }
.marquee:hover .marquee-track { animation-play-state: paused; }
.marquee-item {
  font-family: var(--font-sans); font-weight: 800; font-size: 1.15rem;
  color: #94A3B8; letter-spacing: -0.02em; white-space: nowrap; transition: color 0.2s;
}
.marquee-item:hover { color: var(--ink); }
@keyframes marquee { to { transform: translateX(-50%); } }

/* Scroll reveal (only applied by JS to below-the-fold elements) */
.will-reveal { opacity: 0; transform: translateY(18px); }
.will-reveal.revealed {
  opacity: 1; transform: none;
  transition: opacity 0.7s cubic-bezier(0.16, 1, 0.3, 1), transform 0.7s cubic-bezier(0.16, 1, 0.3, 1);
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; }
  .will-reveal { opacity: 1; transform: none; }
  .marquee-track { animation: none; }
}

/* ===== VISUAL IMAGES & REAL PRODUCT SCREENS SECTION ===== */
.hero-c .hc-platform {
  display: inline-flex; align-items: center; gap: 7px;
  padding: 5px 13px 5px 9px;
}
.hero-c .hc-platform img {
  width: 16px; height: 16px; border-radius: 4px; display: block; flex-shrink: 0;
}
.step-visual {
  width: 100%; height: auto; border-radius: 12px; margin-bottom: 20px;
  display: block; border: 1px solid var(--line);
}
.section-screens {
  padding: 80px 0;
  background: #FFFFFF;
  border-top: 1px solid var(--line);
}
.screens-grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 24px;
}
.screen-card {
  grid-column: span 6;
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-xl);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
  transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.25s ease, border-color 0.25s ease;
  display: flex;
  flex-direction: column;
}
.screen-card.span-12 {
  grid-column: span 12;
}
.screen-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
  border-color: var(--blue-border);
}
.screen-browser-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  background: #F8FAFC;
  border-bottom: 1px solid var(--line);
  gap: 12px;
}
.screen-dots {
  display: flex;
  gap: 6px;
  flex-shrink: 0;
}
.screen-dots span {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #CBD5E1;
}
.screen-dots span:nth-child(1) { background: #FCA5A5; }
.screen-dots span:nth-child(2) { background: #FCD34D; }
.screen-dots span:nth-child(3) { background: #6EE7B7; }
.screen-url {
  font-family: var(--font-mono);
  font-size: 0.73rem;
  color: var(--muted);
  background: #FFFFFF;
  border: 1px solid var(--line);
  padding: 3px 12px;
  border-radius: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.screen-zoom-hint {
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--blue);
  white-space: nowrap;
}
.screen-img-wrap {
  position: relative;
  overflow: hidden;
  background: #F8FAFC;
  border-bottom: 1px solid var(--line);
  cursor: zoom-in;
}
.screen-img-wrap img {
  width: 100%;
  height: auto;
  display: block;
  transition: transform 0.35s cubic-bezier(0.16, 1, 0.3, 1);
}
.screen-card:hover .screen-img-wrap img {
  transform: scale(1.012);
}
.screen-caption {
  padding: 22px 26px;
}
.screen-tag {
  display: inline-block;
  font-size: 0.7rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--blue);
  background: var(--blue-soft);
  border: 1px solid var(--blue-border);
  padding: 3px 9px;
  border-radius: 6px;
  margin-bottom: 8px;
}
.screen-caption h3 {
  font-size: 1.18rem;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 6px;
}
.screen-caption p {
  font-size: 0.92rem;
  color: var(--muted);
  line-height: 1.58;
}

/* Lightbox Modal */
.img-lightbox {
  position: fixed;
  inset: 0;
  z-index: 2000;
  background: rgba(15, 23, 42, 0.82);
  backdrop-filter: blur(8px);
  display: none;
  align-items: center;
  justify-content: center;
  padding: 24px;
  cursor: zoom-out;
}
.img-lightbox.open { display: flex; }
.img-lightbox img {
  max-width: min(1240px, 95vw);
  max-height: 90vh;
  border-radius: 16px;
  box-shadow: 0 30px 70px rgba(0,0,0,0.45);
  background: #fff;
}
@media (max-width: 960px) {
  .screen-card { grid-column: span 12; }
}


/* ===== TESTIMONIALS, ROI CALCULATOR & BANK CHECKOUT MODAL ===== */
.section-stories {
  padding: 80px 0;
  background: #F8FAFC;
  border-top: 1px solid var(--line);
}
.stories-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}
.story-card {
  display: flex;
  flex-direction: column;
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: var(--r-xl);
  padding: 28px 26px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  box-shadow: var(--shadow-xs);
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}
.story-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
  border-color: var(--blue-border);
}
.story-metric-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.74rem;
  font-weight: 800;
  color: var(--green-text);
  background: var(--green-soft);
  border: 1px solid var(--green-border);
  padding: 4px 11px;
  border-radius: 999px;
  margin-bottom: 16px;
  width: max-content;
}
.story-quote {
  font-size: 0.93rem;
  color: var(--ink-secondary);
  line-height: 1.65;
  margin-bottom: 22px;
}
.story-author {
  margin-top: auto;
  display: flex;
  align-items: center;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid #F1F5F9;
}
.story-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--blue-soft);
  border: 1px solid var(--blue-border);
  color: var(--blue);
  font-family: var(--font-sans);
  font-weight: 800;
  font-size: 0.88rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.story-name {
  font-size: 0.9rem;
  font-weight: 800;
  color: var(--ink);
}
.story-role {
  font-size: 0.78rem;
  color: var(--muted);
}

/* Interactive ROI Calculator */
.section-calc {
  padding: 76px 0;
  background: #FFFFFF;
  border-top: 1px solid var(--line);
}
.calc-box {
  max-width: 960px;
  margin: 0 auto;
  background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
  border: 1.5px solid var(--blue-border);
  border-radius: 26px;
  padding: 38px 36px;
  box-shadow: var(--shadow-md);
}
.calc-top {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: 32px;
  align-items: center;
}
.calc-slider-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 12px;
}
.calc-slider-label {
  font-size: 0.88rem;
  font-weight: 700;
  color: var(--ink-secondary);
}
.calc-slider-val {
  font-family: var(--font-sans);
  font-size: 1.65rem;
  font-weight: 800;
  color: var(--blue);
  letter-spacing: -0.03em;
}
.calc-range {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 8px;
  border-radius: 999px;
  background: #DBEAFE;
  outline: none;
  margin-bottom: 10px;
  cursor: pointer;
}
.calc-range::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--blue);
  border: 3px solid #FFFFFF;
  box-shadow: 0 3px 10px rgba(91, 77, 251, 0.45);
  cursor: pointer;
}
.calc-ticks {
  display: flex;
  justify-content: space-between;
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--muted);
  margin-bottom: 18px;
}
.calc-rec-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 12px 16px;
}
.calc-rec-text {
  font-size: 0.82rem;
  color: var(--ink-secondary);
}
.calc-rec-text b { color: var(--blue); }
.calc-results {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}
.calc-stat {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 18px 16px;
  text-align: center;
  box-shadow: var(--shadow-xs);
}
.calc-stat-num {
  font-family: var(--font-sans);
  font-size: 1.55rem;
  font-weight: 800;
  color: var(--ink);
  letter-spacing: -0.03em;
  line-height: 1.15;
  margin-bottom: 4px;
}
.calc-stat-num.accent { color: var(--blue); }
.calc-stat-num.green { color: #059669; }
.calc-stat-lbl {
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--muted);
  line-height: 1.35;
}

/* Bank Transfer Checkout Modal */
.checkout-overlay {
  position: fixed;
  inset: 0;
  z-index: 2500;
  background: rgba(15, 23, 42, 0.72);
  backdrop-filter: blur(6px);
  display: none;
  align-items: center;
  justify-content: center;
  padding: 16px;
}
.checkout-overlay.open { display: flex; }
.checkout-modal {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: 22px;
  max-width: 470px;
  width: 100%;
  overflow: hidden;
  box-shadow: 0 30px 70px -12px rgba(15, 23, 42, 0.35);
  animation: hcScale 0.25s cubic-bezier(0.16, 1, 0.3, 1) both;
}
.cm-head {
  padding: 16px 22px;
  background: #F8FAFC;
  border-bottom: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.cm-head-title {
  font-size: 0.98rem;
  font-weight: 800;
  color: var(--ink);
}
.cm-close {
  background: #FFFFFF;
  border: 1px solid var(--line);
  width: 30px;
  height: 30px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 800;
  color: var(--muted);
}
.cm-body {
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.cm-amount-box {
  background: var(--blue-soft);
  border: 1.5px solid var(--blue-border);
  border-radius: 16px;
  padding: 16px;
  text-align: center;
}
.cm-amount-lbl {
  font-size: 0.7rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--blue);
}
.cm-amount-val {
  font-family: var(--font-mono);
  font-size: 1.9rem;
  font-weight: 800;
  color: var(--ink);
  margin: 4px 0 6px;
}
.cm-meta-row {
  display: flex;
  justify-content: center;
  gap: 12px;
  font-size: 0.76rem;
  color: var(--ink-secondary);
  margin-bottom: 10px;
}
.cm-copy-btn {
  background: #FFFFFF;
  border: 1px solid var(--blue-border);
  color: var(--blue);
  font-size: 0.76rem;
  font-weight: 700;
  padding: 5px 12px;
  border-radius: 8px;
  cursor: pointer;
}
.cm-bank-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  background: #F1F5F9;
  padding: 4px;
  border-radius: 10px;
}
.cm-bank-tab {
  background: transparent;
  border: none;
  padding: 8px;
  border-radius: 7px;
  font-weight: 700;
  font-size: 0.8rem;
  color: var(--muted);
  cursor: pointer;
}
.cm-bank-tab.active {
  background: #FFFFFF;
  color: var(--ink);
  box-shadow: var(--shadow-xs);
}
.cm-bank-card {
  background: #F8FAFC;
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 14px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.cm-acc-num {
  font-family: var(--font-mono);
  font-size: 1.15rem;
  font-weight: 800;
  color: var(--ink);
  margin: 2px 0;
}
.cm-acc-holder {
  font-size: 0.75rem;
  color: var(--muted);
}
@media (max-width: 960px) {
  .stories-grid { grid-template-columns: 1fr; }
  .calc-top { grid-template-columns: 1fr; }
  .calc-results { grid-template-columns: 1fr; }
}




/* === STATIC SCENIC HORIZON BACKDROP (CRISP, ZERO MOTION, 120FPS) === */
.hero.hero-c {
  position: relative;
  overflow: hidden;
}
.hero.hero-c > .wrap {
  position: relative;
  z-index: 2;
}
.hero-scenery {
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
  user-select: none;
  contain: layout paint style;
}
.hero-orb {
  position: absolute;
  border-radius: 9999px;
  pointer-events: none;
}
.hero-orb-1 {
  width: 680px; height: 680px;
  top: -220px; left: -140px;
  background: radial-gradient(circle, rgba(91,77,251,0.16) 0%, rgba(167,139,250,0.06) 45%, rgba(255,255,255,0) 70%);
}
.hero-orb-2 {
  width: 640px; height: 640px;
  top: -160px; right: -150px;
  background: radial-gradient(circle, rgba(124,58,237,0.13) 0%, rgba(91,77,251,0.05) 45%, rgba(255,255,255,0) 70%);
}
.scenery-sky-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
}


/* === STATIC SCENIC BACKDROPS FOR LOWER SECTIONS (ZERO MOTION, 120FPS) === */
.section-bento,
.section-pricing {
  position: relative;
  overflow: hidden;
}
.section-bento > .wrap,
.section-pricing > .wrap {
  position: relative;
  z-index: 2;
}
.sec-scenery-bg {
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
  user-select: none;
  contain: layout paint style;
}
.sec-scenery-bg svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
}
.cta-scenery-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  pointer-events: none;
  user-select: none;
}


@media (max-width: 640px) {
  html, body { overflow-x: clip; max-width: 100%; }
  .nav-island-container { padding: 10px 10px 0; }
  .nav-in { padding: 0 12px; gap: 6px; }
  .nav-actions { gap: 6px; }
  .nav-actions .btn-ghost { display: none !important; }
  .nav-actions .btn-primary { padding: 7px 12px; font-size: 0.78rem; white-space: nowrap; }
  .lang-switch { padding: 2px 6px; font-size: 0.72rem; }
}

</style>
</head>
<body>

<div class="bg-ambient"></div>

<div class="nav-island-container">
<header class="nav" id="topNav">
  <div class="nav-in">
    <a href="/" class="brand">
      <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
      <span>Karivio</span>
    </a>
    <nav class="nav-links" aria-label="Menu">
        <a href="#cara-kerja" class="nav-link">Cara Kerja</a>
        <a href="#fitur" class="nav-link">Fitur</a>
        <a href="#harga" class="nav-link">Harga</a>
        <a href="#faq" class="nav-link">FAQ</a>
        </nav>
    <div class="nav-actions">
      <div class="lang-switch">
        <a href="/" class="lang-btn active">ID</a>
        <span class="lang-sep">/</span>
        <a href="/en" class="lang-btn">EN</a>
      </div>
      <a href="/login" class="btn btn-ghost">Masuk</a>
      <a href="/register" class="btn btn-primary">Daftar Akun</a>
      <button class="mobile-toggle" id="menuToggle" aria-label="Toggle Menu" onclick="toggleMenu()">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
      </button>
    </div>
  </div>
  <div class="mobile-nav-dropdown" id="mobileMenu">
    <div style="padding: 16px 20px; display: flex; flex-direction: column; gap: 12px;">
        <a href="#cara-kerja" class="nav-link" onclick="toggleMenu(false)">Cara Kerja</a>
        <a href="#fitur" class="nav-link" onclick="toggleMenu(false)">Fitur</a>
        <a href="#harga" class="nav-link" onclick="toggleMenu(false)">Harga</a>
        <a href="#faq" class="nav-link" onclick="toggleMenu(false)">FAQ</a>
        <div style="display: flex; gap: 10px; margin-top: 6px;">
        <a href="/login" class="btn btn-ghost" style="flex: 1; display: inline-flex;">Masuk</a>
        <a href="/register" class="btn btn-primary" style="flex: 1;">Daftar Akun</a>
      </div>
    </div>
  </div>
</header>
</div>

<!-- HERO SECTION -->
<section class="hero hero-c">
  <!-- STATIC SCENIC HORIZON BACKDROP -->
  <div class="hero-scenery" aria-hidden="true" id="heroScenery">
    <div class="hero-orb hero-orb-1"></div>
    <div class="hero-orb hero-orb-2"></div>
    <svg class="scenery-sky-svg" viewBox="0 0 1440 760" preserveAspectRatio="xMidYMax slice" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="karivioDawnHalo" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.18"/>
          <stop offset="52%" stop-color="#A78BFA" stop-opacity="0.08"/>
          <stop offset="100%" stop-color="#F9FAFC" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="ridgeGradBack" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.10"/>
          <stop offset="100%" stop-color="#EEF2FF" stop-opacity="0.01"/>
        </linearGradient>
        <linearGradient id="ridgeGradMid" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#7C3AED" stop-opacity="0.12"/>
          <stop offset="100%" stop-color="#F3F2FF" stop-opacity="0.02"/>
        </linearGradient>
        <linearGradient id="ridgeGradFront" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.14"/>
          <stop offset="72%" stop-color="#F9FAFC" stop-opacity="0.88"/>
          <stop offset="100%" stop-color="#FFFFFF" stop-opacity="1"/>
        </linearGradient>
      </defs>

      <!-- Soft Dawn Halo -->
      <circle cx="720" cy="220" r="250" fill="url(#karivioDawnHalo)"/>
      <circle cx="720" cy="220" r="94" fill="#5B4DFB" fill-opacity="0.055"/>

      <!-- Soft Static Clouds -->
      <path d="M120 142 C136 118 176 114 196 130 C214 118 250 124 260 142 C278 144 286 160 274 168 L116 168 C100 166 102 146 120 142 Z" fill="#FFFFFF" fill-opacity="0.72"/>
      <g transform="translate(1100, 150)">
        <path d="M10 36 C28 14 72 12 96 28 C118 12 162 20 174 40 C194 44 198 60 182 66 L12 66 C-6 64 -4 42 10 36 Z" fill="#EEF2FF" fill-opacity="0.78"/>
      </g>
      <g transform="translate(960, 80)">
        <path d="M20 28 C34 12 62 10 78 22 C94 12 124 16 134 30 C148 32 152 44 140 48 L20 48 C6 46 8 30 20 28 Z" fill="#FFFFFF" fill-opacity="0.65"/>
      </g>

      <!-- Minimalist Horizon Birds -->
      <g stroke="#5B4DFB" stroke-width="1.5" stroke-linecap="round" fill="none" opacity="0.38">
        <path d="M320 106 Q327 98 334 105 Q341 98 348 106"/>
        <path d="M352 118 Q357 112 362 117 Q367 112 372 118" opacity="0.75"/>
      </g>
      <g stroke="#7C3AED" stroke-width="1.3" stroke-linecap="round" fill="none" opacity="0.32">
        <path d="M1070 142 Q1075 136 1081 142 Q1087 136 1092 142"/>
      </g>

      <!-- Layered Scenic Mountain Horizons -->
      <path d="M-80 620 Q180 470 420 545 T940 505 T1520 565 L1520 780 L-80 780 Z" fill="url(#ridgeGradBack)"/>
      <path d="M-80 665 Q240 520 540 595 T1080 545 T1520 615 L1520 780 L-80 780 Z" fill="url(#ridgeGradMid)"/>
      <path d="M-80 710 Q320 585 680 645 T1520 640 L1520 780 L-80 780 Z" fill="url(#ridgeGradFront)"/>

      <!-- Subtle Static Light Dots -->
      <circle cx="230" cy="430" r="2.5" fill="#5B4DFB" fill-opacity="0.24"/>
      <circle cx="1185" cy="410" r="2.5" fill="#7C3AED" fill-opacity="0.22"/>
      <circle cx="1290" cy="495" r="2" fill="#5B4DFB" fill-opacity="0.18"/>
      <circle cx="170" cy="520" r="2" fill="#7C3AED" fill-opacity="0.20"/>
    </svg>
  </div>
  <div class="wrap">
    <div class="hc-pill"><span>Otomasi Cerdas &middot; JobStreet, LinkedIn &amp; Glints</span></div>
    <h1>We Apply. <span>You Interview.</span></h1>
    <p class="hc-lead">We help you land your dream job faster.</p>
    <div class="hc-btns">
      <a href="/register" class="btn btn-primary">
        <span>Mulai Otomasi Sekarang</span>
        <span class="btn-bubble"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="7" y1="17" x2="17" y2="7"></line><polyline points="7 7 17 7 17 17"></polyline></svg></span>
      </a>
      <a href="#cara-kerja" class="btn btn-ghost"><span>Lihat Cara Kerja (3 Langkah) &darr;</span></a>
    </div>
    <div class="hc-trust">
          <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg> 100% jalan di Chrome lokal (IP Rumah)</span>
          <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg> Tanpa meminta kata sandi akun</span>
          <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg> Sekali bayar, tanpa auto-debit</span>
          </div>
    <div class="hc-platforms">
      <span class="hc-platforms-label">Mendukung:</span>
          <span class="hc-platform"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHJlY3Qgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0IiByeD0iNSIgZmlsbD0iIzBBNjZDMiIvPjxwYXRoIGZpbGw9IiNmZmYiIGQ9Ik03LjIgOS41SDQuNVYxOWgyLjdWOS41ek01Ljg1IDguMmExLjYgMS42IDAgMSAwIDAtMy4yIDEuNiAxLjYgMCAwIDAgMCAzLjJ6TTE5LjUgMTloLTIuN3YtNC43YzAtMS4xLS4wMi0yLjYtMS42LTIuNi0xLjYgMC0xLjg1IDEuMjUtMS44NSAyLjVWMTlIMTAuN1Y5LjVoMi42djEuM2guMDRjLjM2LS43IDEuMjUtMS40NSAyLjU4LTEuNDUgMi43NSAwIDMuMjYgMS44IDMuMjYgNC4xNVYxOXoiLz48L3N2Zz4=" alt="LinkedIn" /><span>LinkedIn Easy Apply</span></span>
          <span class="hc-platform"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHJlY3Qgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0IiByeD0iNSIgZmlsbD0iIzFENEVEOCIvPjxwYXRoIGZpbGw9IiNmZmYiIGQ9Ik0xMy44IDZoMi43djcuOGMwIDIuOS0xLjggNC40LTQuNSA0LjQtMi40IDAtNC0xLjItNC4zLTMuM2gyLjZjLjIuOC44IDEuMiAxLjcgMS4yIDEuMSAwIDEuOC0uNiAxLjgtMi4xVjZ6Ii8+PC9zdmc+" alt="JobStreet" /><span>JobStreet Quick Apply</span></span>
          <span class="hc-platform"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHJlY3Qgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0IiByeD0iNSIgZmlsbD0iIzBGMTcyQSIvPjxwYXRoIGZpbGw9IiMzOEJERjgiIGQ9Ik0xMiA1LjVhNi41IDYuNSAwIDEgMCA2LjIgOC40aC02LjJ2LTIuNGgzLjh2LjFBNCA0IDAgMSAxIDEyIDhjMS4xIDAgMi4xLjQ1IDIuOCAxLjJsMS44LTEuN0E2LjQ3IDYuNDcgMCAwIDAgMTIgNS41eiIvPjwvc3ZnPg==" alt="Glints" /><span>Glints 1-Click</span></span>
          <span class="hc-platform"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHJlY3Qgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0IiByeD0iNSIgZmlsbD0iIzEwN0M0MSIvPjxwYXRoIGZpbGw9IiNmZmYiIGQ9Ik03LjIgN2gyLjZsMi4yIDMuNkwxNC4yIDdoMi41bC0zLjQgNSAzLjYgNWgtMi42bC0yLjMtMy43TDkuNyAxN0g3LjFsMy42LTUtMy41LTV6Ii8+PC9zdmc+" alt="Excel" /><span>Formulir Excel HRD</span></span>
          </div>
    <div class="hc-bezel">
      <div class="hc-box">
        <div class="hc-top">
          <div class="hc-tabs-wrap">
            <div class="hc-winctl"><span class="hc-windot"></span><span class="hc-windot"></span><span class="hc-windot"></span></div>
            <div class="hc-tabs">
              <button type="button" class="hc-tab active" onclick="setPortal('js', this)">JobStreet</button>
              <button type="button" class="hc-tab" onclick="setPortal('li', this)">LinkedIn</button>
              <button type="button" class="hc-tab" onclick="setPortal('gl', this)">Glints</button>
            </div>
          </div>
          <div class="hc-count"><b id="sim-count">18</b> / 30 Loker Terkirim</div>
        </div>
        <div class="hc-body">
          <div class="hc-laser"></div>
          <div class="hc-progress"><div class="hc-bar" id="sim-bar" style="width: 60%;"></div></div>
          <div class="hc-rows" id="sim-rows">
                <div class="hc-row"><span>Finance &amp; Accounting Staff &middot; PT Astra International Tbk</span><span class="hc-ok">&check; Terkirim</span></div>
                <div class="hc-row active"><span>Bank Jawaban CV: &quot;Ekspektasi Gaji Rp 8.500.000&quot;</span><span class="hc-ai">Auto-Fill</span></div>
                <div class="hc-row"><span>Tax &amp; Accounting Officer &middot; PT Bank Central Asia Tbk</span><span class="hc-ok">&check; Terkirim</span></div>
                <div class="hc-row"><span>Senior Finance Analyst &middot; Telkom Indonesia</span><span class="hc-ok">&check; Terkirim</span></div>
                </div>
        </div>
      </div>
    </div>
  </div>
</section>


<!-- COMPANY MARQUEE -->
<section class="logo-strip" aria-label="Pengguna kami melamar ke perusahaan seperti">
  <div class="wrap">
    <div class="logo-strip-label">Pengguna kami melamar ke perusahaan seperti</div>
    <div class="marquee"><div class="marquee-track"><span class="marquee-item">PT Astra International</span><span class="marquee-item">Bank Central Asia</span><span class="marquee-item">Telkom Indonesia</span><span class="marquee-item">GoTo Gojek Tokopedia</span><span class="marquee-item">Shopee Indonesia</span><span class="marquee-item">Traveloka</span><span class="marquee-item">Bank Mandiri</span><span class="marquee-item">Unilever Indonesia</span><span class="marquee-item">Grab Indonesia</span><span class="marquee-item">Blibli</span><span class="marquee-item" aria-hidden="true">PT Astra International</span><span class="marquee-item" aria-hidden="true">Bank Central Asia</span><span class="marquee-item" aria-hidden="true">Telkom Indonesia</span><span class="marquee-item" aria-hidden="true">GoTo Gojek Tokopedia</span><span class="marquee-item" aria-hidden="true">Shopee Indonesia</span><span class="marquee-item" aria-hidden="true">Traveloka</span><span class="marquee-item" aria-hidden="true">Bank Mandiri</span><span class="marquee-item" aria-hidden="true">Unilever Indonesia</span><span class="marquee-item" aria-hidden="true">Grab Indonesia</span><span class="marquee-item" aria-hidden="true">Blibli</span></div></div>
  </div>
</section>

<!-- METRICS TRUST BAR -->
<section class="section-metrics" id="statistik">
  <div class="wrap">
    <div class="metrics-grid">
      <div class="metric-card">
        <div class="metric-num">15.000<span>+</span></div>
        <div class="metric-label">Lamaran Berhasil Terkirim di Indonesia</div>
      </div>
      <div class="metric-card">
        <div class="metric-num">10<span>x</span></div>
        <div class="metric-label">Lebih Cepat Dibanding Mengisi Manual</div>
      </div>
      <div class="metric-card">
        <div class="metric-num">100<span>%</span></div>
        <div class="metric-label">Aman di IP &amp; Browser Rumah Anda</div>
      </div>
      <div class="metric-card">
        <div class="metric-num">0<span>Rp</span></div>
        <div class="metric-label">Bebas Potongan Otomatis / Auto-Debit</div>
      </div>
    </div>
  </div>
</section>

<!-- 3-STEP SETUP -->
<section class="section-steps" id="cara-kerja">
  <div class="wrap">
    <div class="sec-header">
      <span class="sec-eyebrow">Alur Kerja Praktis</span>
      <h2 class="sec-title">Sediakan Sekali, Berjalan Tiap Hari</h2>
      <p class="sec-desc">Hanya butuh 3 menit untuk menyiapkan Karivio di browser Anda tanpa perlu keahlian teknis apapun.</p>
    </div>
    
    <div class="steps-grid">
      <div class="step-card">
        <img class="step-visual" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAzMjAgMTM2IiBmaWxsPSJub25lIj4KICA8cmVjdCB3aWR0aD0iMzIwIiBoZWlnaHQ9IjEzNiIgcng9IjEyIiBmaWxsPSIjRjhGOUZDIiBzdHJva2U9IiNFQ0VFRjUiLz4KICA8cmVjdCB4PSIxNiIgeT0iMTYiIHdpZHRoPSIyODgiIGhlaWdodD0iMzIiIHJ4PSI4IiBmaWxsPSIjRkZGRkZGIiBzdHJva2U9IiNFQ0VFRjUiLz4KICA8Y2lyY2xlIGN4PSIzMCIgY3k9IjMyIiByPSI0IiBmaWxsPSIjQ0JENUUxIi8+PGNpcmNsZSBjeD0iNDIiIGN5PSIzMiIgcj0iNCIgZmlsbD0iI0NCRDVFMSIvPjxjaXJjbGUgY3g9IjU0IiBjeT0iMzIiIHI9IjQiIGZpbGw9IiNDQkQ1RTEiLz4KICA8cmVjdCB4PSI3MCIgeT0iMjMiIHdpZHRoPSIxNTAiIGhlaWdodD0iMTgiIHJ4PSI0IiBmaWxsPSIjRjFGNUY5Ii8+CiAgPHRleHQgeD0iNzgiIHk9IjM1IiBmaWxsPSIjNjQ3NDhCIiBmb250LWZhbWlseT0iJ1BsdXMgSmFrYXJ0YSBTYW5zJyxzYW5zLXNlcmlmIiBmb250LXNpemU9IjkuNSIgZm9udC13ZWlnaHQ9IjYwMCI+Y2hyb21lOi8vZXh0ZW5zaW9uczwvdGV4dD4KICA8cmVjdCB4PSIyNjIiIHk9IjIyIiB3aWR0aD0iMzIiIGhlaWdodD0iMjAiIHJ4PSI1IiBmaWxsPSIjRjNGMkZGIiBzdHJva2U9IiNEREQ2RkUiLz4KICA8dGV4dCB4PSIyNzEiIHk9IjM1IiBmaWxsPSIjNUI0REZCIiBmb250LWZhbWlseT0iJ1BsdXMgSmFrYXJ0YSBTYW5zJyxzYW5zLXNlcmlmIiBmb250LXNpemU9IjkiIGZvbnQtd2VpZ2h0PSI4MDAiPktWPC90ZXh0PgogIDxyZWN0IHg9IjE2IiB5PSI1OCIgd2lkdGg9IjI4OCIgaGVpZ2h0PSI2MiIgcng9IjEwIiBmaWxsPSIjRkZGRkZGIiBzdHJva2U9IiNEREQ2RkUiIHN0cm9rZS13aWR0aD0iMS41Ii8+CiAgPHJlY3QgeD0iMjgiIHk9IjcxIiB3aWR0aD0iMzYiIGhlaWdodD0iMzYiIHJ4PSI5IiBmaWxsPSIjNUI0REZCIi8+CiAgPHRleHQgeD0iMzciIHk9Ijk0IiBmaWxsPSIjRkZGRkZGIiBmb250LWZhbWlseT0iJ1BsdXMgSmFrYXJ0YSBTYW5zJyxzYW5zLXNlcmlmIiBmb250LXNpemU9IjEzIiBmb250LXdlaWdodD0iODAwIj5LVjwvdGV4dD4KICA8dGV4dCB4PSI3NCIgeT0iODUiIGZpbGw9IiMxMTE4MjciIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iMTEuNSIgZm9udC13ZWlnaHQ9IjgwMCI+S2FyaXZpbyBBdXRvLUFwcGx5IFYzPC90ZXh0PgogIDx0ZXh0IHg9Ijc0IiB5PSIxMDEiIGZpbGw9IiMwNTk2NjkiIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iMTAiIGZvbnQtd2VpZ2h0PSI3MDAiPk1hbmlmZXN0IFYzICYjMTgzOyBUZXJwYXNhbmcgJmFtcDsgQWt0aWY8L3RleHQ+CiAgPHJlY3QgeD0iMjUyIiB5PSI3OSIgd2lkdGg9IjM4IiBoZWlnaHQ9IjIwIiByeD0iMTAiIGZpbGw9IiM1QjRERkIiLz4KICA8Y2lyY2xlIGN4PSIyODAiIGN5PSI4OSIgcj0iNyIgZmlsbD0iI0ZGRkZGRiIvPgo8L3N2Zz4=" width="320" height="136" alt="Step 1" />
        <div class="step-num">01</div>
        <h3>Pasang Ekstensi Chrome</h3>
        <p>Unduh file zip ekstensi Karivio, pasang di Google Chrome atau browser berbasis Chromium (Edge, Brave) hanya dengan drag &amp; drop sederhana.</p>
      </div>
      
      <div class="step-card">
        <img class="step-visual" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAzMjAgMTM2IiBmaWxsPSJub25lIj4KICA8cmVjdCB3aWR0aD0iMzIwIiBoZWlnaHQ9IjEzNiIgcng9IjEyIiBmaWxsPSIjRjhGOUZDIiBzdHJva2U9IiNFQ0VFRjUiLz4KICA8cmVjdCB4PSIxNiIgeT0iMTYiIHdpZHRoPSIyODgiIGhlaWdodD0iNTAiIHJ4PSI5IiBmaWxsPSIjRkZGRkZGIiBzdHJva2U9IiNFQ0VFRjUiLz4KICA8cmVjdCB4PSIyNiIgeT0iMjYiIHdpZHRoPSIzMCIgaGVpZ2h0PSIzMCIgcng9IjciIGZpbGw9IiNGM0YyRkYiIHN0cm9rZT0iI0RERDZGRSIvPgogIDx0ZXh0IHg9IjMyIiB5PSI0NSIgZmlsbD0iIzVCNERGQiIgZm9udC1mYW1pbHk9IidQbHVzIEpha2FydGEgU2Fucycsc2Fucy1zZXJpZiIgZm9udC1zaXplPSI5LjUiIGZvbnQtd2VpZ2h0PSI4MDAiPlBERjwvdGV4dD4KICA8dGV4dCB4PSI2NiIgeT0iMzgiIGZpbGw9IiMxMTE4MjciIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iMTEiIGZvbnQtd2VpZ2h0PSI4MDAiPkNWX1Jlc3VtZV9UZXJiYXJ1LnBkZjwvdGV4dD4KICA8dGV4dCB4PSI2NiIgeT0iNTIiIGZpbGw9IiM2NDc0OEIiIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iOS41IiBmb250LXdlaWdodD0iNjAwIj41MyBkYXRhIGJpb2RhdGEgJmFtcDsgcGVuZ2FsYW1hbiB0ZXJiYWNhPC90ZXh0PgogIDxyZWN0IHg9IjIzNiIgeT0iMzEiIHdpZHRoPSI1NiIgaGVpZ2h0PSIyMCIgcng9IjYiIGZpbGw9IiNFQ0ZERjUiIHN0cm9rZT0iI0E3RjNEMCIvPgogIDx0ZXh0IHg9IjI0NSIgeT0iNDQiIGZpbGw9IiMwNTk2NjkiIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iOS41IiBmb250LXdlaWdodD0iODAwIj45OCUgQVRTPC90ZXh0PgogIDxyZWN0IHg9IjE2IiB5PSI3NiIgd2lkdGg9IjEzOCIgaGVpZ2h0PSI0NCIgcng9IjgiIGZpbGw9IiNGRkZGRkYiIHN0cm9rZT0iI0VDRUVGNSIvPgogIDx0ZXh0IHg9IjI2IiB5PSI5MiIgZmlsbD0iIzY0NzQ4QiIgZm9udC1mYW1pbHk9IidQbHVzIEpha2FydGEgU2Fucycsc2Fucy1zZXJpZiIgZm9udC1zaXplPSI4LjUiIGZvbnQtd2VpZ2h0PSI3MDAiPlRBUkdFVCBQT1NJU0k8L3RleHQ+CiAgPHRleHQgeD0iMjYiIHk9IjEwOCIgZmlsbD0iIzExMTgyNyIgZm9udC1mYW1pbHk9IidQbHVzIEpha2FydGEgU2Fucycsc2Fucy1zZXJpZiIgZm9udC1zaXplPSIxMC41IiBmb250LXdlaWdodD0iODAwIj5GaW5hbmNlICZhbXA7IEFjY291bnRpbmc8L3RleHQ+CiAgPHJlY3QgeD0iMTY2IiB5PSI3NiIgd2lkdGg9IjEzOCIgaGVpZ2h0PSI0NCIgcng9IjgiIGZpbGw9IiNGRkZGRkYiIHN0cm9rZT0iI0VDRUVGNSIvPgogIDx0ZXh0IHg9IjE3NiIgeT0iOTIiIGZpbGw9IiM2NDc0OEIiIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iOC41IiBmb250LXdlaWdodD0iNzAwIj5FS1NQRUtUQVNJIEdBSkk8L3RleHQ+CiAgPHRleHQgeD0iMTc2IiB5PSIxMDgiIGZpbGw9IiM1QjRERkIiIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iMTAuNSIgZm9udC13ZWlnaHQ9IjgwMCI+UnAgOC41MDAuMDAwIC8gYmxuPC90ZXh0Pgo8L3N2Zz4=" width="320" height="136" alt="Step 2" />
        <div class="step-num">02</div>
        <h3>Atur Kriteria &amp; Unggah CV</h3>
        <p>Tentukan kata kunci posisi impian, rentang gaji, dan kota yang Anda inginkan. Karivio membaca resume Anda untuk menjawab pertanyaan form HRD.</p>
      </div>
      
      <div class="step-card">
        <img class="step-visual" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAzMjAgMTM2IiBmaWxsPSJub25lIj4KICA8cmVjdCB3aWR0aD0iMzIwIiBoZWlnaHQ9IjEzNiIgcng9IjEyIiBmaWxsPSIjRjhGOUZDIiBzdHJva2U9IiNFQ0VFRjUiLz4KICA8cmVjdCB4PSIxNiIgeT0iMTQiIHdpZHRoPSIyODgiIGhlaWdodD0iMzIiIHJ4PSI4IiBmaWxsPSIjRkZGRkZGIiBzdHJva2U9IiNFQ0VFRjUiLz4KICA8dGV4dCB4PSIyNiIgeT0iMzQiIGZpbGw9IiMxMTE4MjciIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iMTAuNSIgZm9udC13ZWlnaHQ9IjgwMCI+UFQgQXN0cmEgSW50ZXJuYXRpb25hbCBUYms8L3RleHQ+CiAgPHJlY3QgeD0iMjM0IiB5PSIyMSIgd2lkdGg9IjU4IiBoZWlnaHQ9IjE4IiByeD0iOSIgZmlsbD0iI0VDRkRGNSIgc3Ryb2tlPSIjQTdGM0QwIi8+CiAgPHRleHQgeD0iMjQ0IiB5PSIzMyIgZmlsbD0iIzA1OTY2OSIgZm9udC1mYW1pbHk9IidQbHVzIEpha2FydGEgU2Fucycsc2Fucy1zZXJpZiIgZm9udC1zaXplPSI5IiBmb250LXdlaWdodD0iODAwIj5UZXJraXJpbTwvdGV4dD4KICA8cmVjdCB4PSIxNiIgeT0iNTIiIHdpZHRoPSIyODgiIGhlaWdodD0iMzIiIHJ4PSI4IiBmaWxsPSIjRkZGRkZGIiBzdHJva2U9IiNFQ0VFRjUiLz4KICA8dGV4dCB4PSIyNiIgeT0iNzIiIGZpbGw9IiMxMTE4MjciIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iMTAuNSIgZm9udC13ZWlnaHQ9IjgwMCI+UFQgQmFuayBDZW50cmFsIEFzaWEgVGJrPC90ZXh0PgogIDxyZWN0IHg9IjIzNCIgeT0iNTkiIHdpZHRoPSI1OCIgaGVpZ2h0PSIxOCIgcng9IjkiIGZpbGw9IiNFQ0ZERjUiIHN0cm9rZT0iI0E3RjNEMCIvPgogIDx0ZXh0IHg9IjI0NCIgeT0iNzEiIGZpbGw9IiMwNTk2NjkiIGZvbnQtZmFtaWx5PSInUGx1cyBKYWthcnRhIFNhbnMnLHNhbnMtc2VyaWYiIGZvbnQtc2l6ZT0iOSIgZm9udC13ZWlnaHQ9IjgwMCI+VGVya2lyaW08L3RleHQ+CiAgPHJlY3QgeD0iMTYiIHk9IjkwIiB3aWR0aD0iMjg4IiBoZWlnaHQ9IjMyIiByeD0iOCIgZmlsbD0iI0YzRjJGRiIgc3Ryb2tlPSIjRERENkZFIi8+CiAgPHRleHQgeD0iMjYiIHk9IjExMCIgZmlsbD0iIzRBM0NFOCIgZm9udC1mYW1pbHk9IidQbHVzIEpha2FydGEgU2Fucycsc2Fucy1zZXJpZiIgZm9udC1zaXplPSIxMC41IiBmb250LXdlaWdodD0iODAwIj5UZWxrb20gSW5kb25lc2lhICYjMTgzOyBBdXRvLUZpbGw8L3RleHQ+CiAgPHJlY3QgeD0iMjM0IiB5PSI5NyIgd2lkdGg9IjU4IiBoZWlnaHQ9IjE4IiByeD0iOSIgZmlsbD0iIzVCNERGQiIvPgogIDx0ZXh0IHg9IjI0NSIgeT0iMTA5IiBmaWxsPSIjRkZGRkZGIiBmb250LWZhbWlseT0iJ1BsdXMgSmFrYXJ0YSBTYW5zJyxzYW5zLXNlcmlmIiBmb250LXNpemU9IjkiIGZvbnQtd2VpZ2h0PSI4MDAiPjE4IC8gMzA8L3RleHQ+Cjwvc3ZnPg==" width="320" height="136" alt="Step 3" />
        <div class="step-num">03</div>
        <h3>Otomasi Mengirim Lamaran</h3>
        <p>Buka halaman pencarian lowongan kerja, klik tombol Mulai, dan biarkan Karivio memindai serta mengirimkan puluhan lamaran saat Anda beristirahat.</p>
      </div>
    </div>
  </div>
</section>


<!-- REAL PRODUCT SCREENS SECTION -->
<section class="section-screens" id="tampilan">
  <div class="wrap">
    <div class="sec-header">
      <span class="sec-eyebrow">Tampilan Produk Asli</span>
      <h2 class="sec-title">Bukan Sekadar Janji — Ini Produk Sebenarnya</h2>
      <p class="sec-desc">Tangkapan layar asli dari Dashboard CRM, Ekstensi Chrome V3, dan Pengisi Formulir Excel yang langsung Anda dapatkan.</p>
    </div>
    <div class="screens-grid">
      <article class="screen-card span-12">
        <div class="screen-browser-bar">
          <div class="screen-dots"><span></span><span></span><span></span></div>
          <span class="screen-url">app.karivio.id/dashboard</span>
          <span class="screen-zoom-hint">Klik untuk perbesar</span>
        </div>
        <div class="screen-img-wrap" onclick="openLightbox(this.querySelector('img').src, 'Pantau Semua Lamaran & Tahap Wawancara di Satu Tempat')">
          <img src="data:image/webp;base64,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" width="1080" height="675" loading="lazy" decoding="async" alt="Pantau Semua Lamaran & Tahap Wawancara di Satu Tempat" />
        </div>
        <div class="screen-caption">
          <span class="screen-tag">Dashboard Utama</span>
          <h3>Pantau Semua Lamaran & Tahap Wawancara di Satu Tempat</h3>
          <p>Lihat total lamaran terkirim di JobStreet, LinkedIn, dan Glints lengkap dengan metrik rasio konversi, jadwal interview, hingga tahap Offering Letter.</p>
        </div>
      </article>
      <article class="screen-card ">
        <div class="screen-browser-bar">
          <div class="screen-dots"><span></span><span></span><span></span></div>
          <span class="screen-url">chrome-extension://karivio-v3/sidepanel.html</span>
          <span class="screen-zoom-hint">Klik untuk perbesar</span>
        </div>
        <div class="screen-img-wrap" onclick="openLightbox(this.querySelector('img').src, 'Berjalan Langsung di Samping Tab Pencarian Kerja Anda')">
          <img src="data:image/webp;base64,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" width="880" height="568" loading="lazy" decoding="async" alt="Berjalan Langsung di Samping Tab Pencarian Kerja Anda" />
        </div>
        <div class="screen-caption">
          <span class="screen-tag">Ekstensi Chrome V3</span>
          <h3>Berjalan Langsung di Samping Tab Pencarian Kerja Anda</h3>
          <p>Sidepanel Karivio mendeteksi formulir lowongan secara real-time, mengisi jawaban dari CV Anda, dan menjaga kuota aman harian di IP rumah Anda.</p>
        </div>
      </article>
      <article class="screen-card ">
        <div class="screen-browser-bar">
          <div class="screen-dots"><span></span><span></span><span></span></div>
          <span class="screen-url">app.karivio.id/excel-filler</span>
          <span class="screen-zoom-hint">Klik untuk perbesar</span>
        </div>
        <div class="screen-img-wrap" onclick="openLightbox(this.querySelector('img').src, 'Pengisi Formulir Biodata Excel (.xlsx) Otomatis')">
          <img src="data:image/webp;base64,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" width="880" height="550" loading="lazy" decoding="async" alt="Pengisi Formulir Biodata Excel (.xlsx) Otomatis" />
        </div>
        <div class="screen-caption">
          <span class="screen-tag">Fitur Ekstra HRD</span>
          <h3>Pengisi Formulir Biodata Excel (.xlsx) Otomatis</h3>
          <p>Unggah template biodata korporat (Astra, BCA, BUMN), dan Karivio mengisi 50+ kolom secara presisi dalam hitungan detik.</p>
        </div>
      </article>
      <article class="screen-card span-12">
        <div class="screen-browser-bar">
          <div class="screen-dots"><span></span><span></span><span></span></div>
          <span class="screen-url">app.karivio.id/kanban-pipeline</span>
          <span class="screen-zoom-hint">Klik untuk perbesar</span>
        </div>
        <div class="screen-img-wrap" onclick="openLightbox(this.querySelector('img').src, 'Kanban Pipeline & Template Follow-Up WhatsApp Rekruter')">
          <img src="data:image/webp;base64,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" width="1080" height="675" loading="lazy" decoding="async" alt="Kanban Pipeline & Template Follow-Up WhatsApp Rekruter" />
        </div>
        <div class="screen-caption">
          <span class="screen-tag">CRM & Follow-Up HRD</span>
          <h3>Kanban Pipeline & Template Follow-Up WhatsApp Rekruter</h3>
          <p>Kelola proses rekrutmen layaknya profesional. Klik lowongan untuk menyalin pesan follow-up WhatsApp yang sopan atau unduh surat lamaran kerja (Cover Letter).</p>
        </div>
      </article>
    </div>
  </div>
</section>
<div class="img-lightbox" id="imgLightbox" onclick="closeLightbox()">
  <img id="imgLightboxTarget" src="" alt="" />
</div>
<script>
function openLightbox(src, alt) {
  var lb = document.getElementById('imgLightbox');
  var im = document.getElementById('imgLightboxTarget');
  if (lb && im) { im.src = src; im.alt = alt || ''; lb.classList.add('open'); }
}
function closeLightbox() {
  var lb = document.getElementById('imgLightbox');
  if (lb) lb.classList.remove('open');
}
document.addEventListener('keydown', function(e) { if (e.key === 'Escape') closeLightbox(); });
</script>

<!-- BENTO GRID (ANTI-BAN & FEATURES) -->
<section class="section-bento" id="fitur">
  <!-- STATIC SCENIC BACKDROP (FITUR) -->
  <div class="sec-scenery-bg" aria-hidden="true">
    <svg viewBox="0 0 1440 900" preserveAspectRatio="xMidYMax slice" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="bentoHalo" cx="50%" cy="18%" r="55%">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.09"/>
          <stop offset="60%" stop-color="#DDD6FE" stop-opacity="0.04"/>
          <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="bentoWave1" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.06"/>
          <stop offset="100%" stop-color="#F3F2FF" stop-opacity="0"/>
        </linearGradient>
        <linearGradient id="bentoWave2" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#7C3AED" stop-opacity="0.07"/>
          <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
        </linearGradient>
      </defs>
      <rect width="1440" height="900" fill="url(#bentoHalo)"/>
      <path d="M-60 220 Q280 110 640 185 T1500 140 L1500 0 L-60 0 Z" fill="url(#bentoWave1)"/>
      <path d="M-60 760 Q340 620 760 710 T1500 660 L1500 920 L-60 920 Z" fill="url(#bentoWave2)"/>
      <circle cx="140" cy="260" r="3" fill="#5B4DFB" fill-opacity="0.18"/>
      <circle cx="1310" cy="310" r="3" fill="#7C3AED" fill-opacity="0.18"/>
      <circle cx="1240" cy="640" r="2.5" fill="#5B4DFB" fill-opacity="0.15"/>
    </svg>
  </div>
  <div class="wrap">
    <div class="sec-header">
      <span class="sec-eyebrow">Arsitektur &amp; Keamanan</span>
      <h2 class="sec-title">Kenapa Karivio 100% Bebas Blokir Akun</h2>
      <p class="sec-desc">Dibangun khusus dengan arsitektur browser lokal untuk menjamin keamanan akun LinkedIn &amp; JobStreet Anda.</p>
    </div>
    
    <div class="bento-grid">
      <!-- Card 1: Anti-ban Local Architecture (8 col) -->
      <div class="bento-card bento-col-8" id="keamanan">
        <div>
          <h3>Arsitektur Ekstensi Lokal (Bukan Bot Cloud)</h3>
          <p>Bot cloud luar negeri menggunakan server data center yang gampang dideteksi dan diblokir oleh sistem anti-bot. Karivio berjalan langsung di laptop/PC Anda, menggunakan IP provider rumah (Indihome, Biznet, MyRepublic) dan session cookies yang sah.</p>
        </div>
        
        <div class="bento-sec-compare">
          <div class="compare-box bad">
            <div class="compare-title">Bot Cloud Lain (Beresiko)</div>
            <div class="compare-item">✕ Menggunakan IP Data Center Luar Negeri</div>
            <div class="compare-item">✕ Meminta username &amp; kata sandi akun Anda</div>
            <div class="compare-item">✕ Rawan terkena pembatasan atau banned</div>
          </div>
          <div class="compare-box good">
            <div class="compare-title">Karivio (100% Aman)</div>
            <div class="compare-item">✓ Menggunakan IP Rumah &amp; Browser Anda Sendiri</div>
            <div class="compare-item">✓ Tanpa meminta atau menyimpan kata sandi</div>
            <div class="compare-item">✓ Perilaku manusia alami (Natural Human Jitter)</div>
          </div>
        </div>
      </div>
      
      <!-- Card 2: Smart Form Filler (4 col) -->
      <div class="bento-card bento-col-4">
        <div>
          <h3>Penjawab Formulir Pintar</h3>
          <p>Karivio membaca detail dari resume Anda untuk menjawab pertanyaan formulir HRD seperti tahun kelulusan, pengalaman, dan salary expectation.</p>
        </div>
        
        <div class="form-preview-box">
          <div class="fp-field">
            <span class="fp-label">Tahun Pengalaman Relevan?</span>
            <div class="fp-input">
              <span>3 Tahun</span>
              <span class="fp-badge">Sesuai CV</span>
            </div>
          </div>
          <div class="fp-field">
            <span class="fp-label">Notice Period?</span>
            <div class="fp-input">
              <span>1 Bulan (30 Hari)</span>
              <span class="fp-badge">Sesuai CV</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Card 3: Human-Throttle Engine (4 col) -->
      <div class="bento-card bento-col-4">
        <div>
          <h3>Human Pacing &amp; Delay Acak</h3>
          <p>Tidak melakukan spam kilat yang memicu kecurigaan. Karivio memberi jeda waktu acak 15-45 detik di antara setiap lamaran.</p>
        </div>
        
        <div class="throttle-box">
          <div class="throttle-speed">25 - 45s</div>
          <div class="throttle-label">Jeda Acak Alami Antar Pengiriman</div>
          <div class="throttle-bar">
            <div class="throttle-fill"></div>
          </div>
        </div>
      </div>
      
      <!-- Card 4: Live Tracker & Spreadsheet Sync (8 col) -->
      <div class="bento-card bento-col-8">
        <div>
          <h3>Laporan Lamaran &amp; Sinkronisasi Spreadsheet</h3>
          <p>Setiap lowongan yang berhasil dikirim dicatat rapi lengkap dengan tanggal, nama perusahaan, link loker, dan status pengisian. Dapat diekspor langsung ke file CSV atau Excel kapan saja.</p>
        </div>
        
        <div class="tracker-preview">
          <div class="tp-row header">
            <span>Posisi Pekerjaan</span>
            <span>Perusahaan</span>
            <span>Platform</span>
            <span>Status</span>
          </div>
          <div class="tp-row">
            <span>Financial Analyst</span>
            <span>PT Bank Mandiri (Persero) Tbk</span>
            <span>JobStreet</span>
            <span style="color:#059669; font-weight:700;">Terkirim</span>
          </div>
          <div class="tp-row">
            <span>HR Operations Specialist</span>
            <span>Shopee Indonesia</span>
            <span>LinkedIn</span>
            <span style="color:#059669; font-weight:700;">Terkirim</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- COMPARISON MATRIX -->
<section class="section-compare" id="perbandingan">
  <div class="wrap">
    <div class="sec-header">
      <span class="sec-eyebrow">Perbandingan Objektif</span>
      <h2 class="sec-title">Hemat Waktu Tanpa Mengorbankan Keamanan</h2>
      <p class="sec-desc">Bandingkan bagaimana Karivio mengungguli cara apply manual dan bot server luar negeri.</p>
    </div>
    
    <div class="table-wrap">
      <table class="compare-table">
        <thead>
          <tr>
            <th style="width: 32%;">Fitur &amp; Karakteristik</th>
            <th class="highlight-col" style="width: 26%;">Karivio (Ekstensi Lokal)</th>
            <th style="width: 21%;">Apply Manual</th>
            <th style="width: 21%;">Bot Cloud Server</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Keamanan Akun &amp; IP</strong></td>
            <td class="highlight-col"><span class="icon-check">✓ IP Lokal (Zero-Ban)</span></td>
            <td><span class="icon-check">✓ IP Rumah</span></td>
            <td><span class="icon-cross">✕ Rawan Ban (Data Center)</span></td>
          </tr>
          <tr>
            <td><strong>Kerahasiaan Kata Sandi Akun</strong></td>
            <td class="highlight-col"><span class="icon-check">✓ Tanpa Kata Sandi</span></td>
            <td><span class="icon-check">✓ Aman</span></td>
            <td><span class="icon-cross">✕ Wajib Berbagi Kata Sandi</span></td>
          </tr>
          <tr>
            <td><strong>Waktu Pengisian Lamaran</strong></td>
            <td class="highlight-col"><span class="icon-check">✓ Otomatis (3 Menit/Hari)</span></td>
            <td><span class="icon-cross">✕ 3-5 Jam/Hari</span></td>
            <td><span class="icon-check">✓ Otomatis</span></td>
          </tr>
          <tr>
            <td><strong>Menjawab Form Pertanyaan HRD</strong></td>
            <td class="highlight-col"><span class="icon-check">✓ Smart Matcher dari CV</span></td>
            <td><span class="icon-cross">✕ Ketik Ulang Terus</span></td>
            <td><span class="icon-cross">✕ Sering Error / Kosong</span></td>
          </tr>
          <tr>
            <td><strong>Model Biaya</strong></td>
            <td class="highlight-col"><span class="icon-check">✓ Sekali Bayar (Rp 49rb)</span></td>
            <td><span class="icon-check">✓ Gratis tapi Lelah</span></td>
            <td><span class="icon-cross">✕ Berlangganan Mahal USD</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</section>


<!-- USER STORIES / TESTIMONIALS SECTION -->
<section class="section-stories" id="testimoni">
  <div class="wrap">
    <div class="sec-header">
      <span class="sec-eyebrow">Studi Kasus Pengguna</span>
      <h2 class="sec-title">Dipakai Pencari Kerja Aktif di Berbagai Industri</h2>
      <p class="sec-desc">Pengalaman nyata kandidat yang menghemat ratusan jam pengisian formulir dan fokus penuh pada persiapan interview.</p>
    </div>
    <div class="stories-grid">
      <article class="story-card">
        <div>
          <span class="story-metric-pill">&check; 140 Lamaran Terkirim &middot; 6 Panggilan HRD</span>
          <p class="story-quote">&ldquo;Sebelumnya habis 3 jam tiap malam isi form JobStreet &amp; Excel biodata korporat satu-satu. Pakai Karivio, 140 lamaran terkirim dalam 8 hari kerja dan minggu berikutnya langsung dapat 6 undangan interview.&rdquo;</p>
        </div>
        <div class="story-author">
          <div class="story-avatar">AM</div>
          <div>
            <div class="story-name">Alex Morgan</div>
            <div class="story-role">Finance &amp; Accounting Officer &middot; Jakarta Selatan</div>
          </div>
        </div>
      </article>
      <article class="story-card">
        <div>
          <span class="story-metric-pill">&check; 95 Easy Apply LinkedIn &middot; 4 User Interview</span>
          <p class="story-quote">&ldquo;Yang paling bikin tenang itu karena jalan di Chrome lokal pakai Wi-Fi rumah sendiri, jadi akun LinkedIn aman 100%. Pertanyaan screening soal pengalaman kerja &amp; ekspektasi gaji dijawab otomatis sesuai CV.&rdquo;</p>
        </div>
        <div class="story-author">
          <div class="story-avatar">RP</div>
          <div>
            <div class="story-name">Rizky Pratama, S.Kom.</div>
            <div class="story-role">Backend Software Engineer &middot; Tangerang</div>
          </div>
        </div>
      </article>
      <article class="story-card">
        <div>
          <span class="story-metric-pill">&check; 68 Lamaran &middot; Offering Letter FMCG</span>
          <p class="story-quote">&ldquo;Rekruter perusahaan besar sering minta form Excel puluhan kolom yang melelahkan. Fitur pengisi Excel otomatis dan template follow-up WhatsApp HRD di Karivio benar-benar menghemat waktu.&rdquo;</p>
        </div>
        <div class="story-author">
          <div class="story-avatar">NK</div>
          <div>
            <div class="story-name">Nadia Kusuma, S.Psi.</div>
            <div class="story-role">HR &amp; People Operations &middot; Surabaya</div>
          </div>
        </div>
      </article>
    </div>
  </div>
</section>

<!-- INTERACTIVE TIME & INTERVIEW CALCULATOR -->
<section class="section-calc" id="kalkulator">
  <div class="wrap">
    <div class="sec-header" style="margin-bottom:36px;">
      <span class="sec-eyebrow">Kalkulator Efisiensi</span>
      <h2 class="sec-title">Hitung Waktu &amp; Peluang Interview yang Anda Dapatkan</h2>
      <p class="sec-desc">Geser target lamaran harian Anda untuk melihat perbandingan waktu terhadap apply manual (~12 menit per formulir loker).</p>
    </div>
    <div class="calc-box">
      <div class="calc-top">
        <div>
          <div class="calc-slider-header">
            <span class="calc-slider-label">Target Lamaran Otomatis per Hari:</span>
            <span class="calc-slider-val"><span id="calcDailyVal">20</span> Loker / Hari</span>
          </div>
          <input type="range" id="calcDailySlider" class="calc-range" min="5" max="30" step="5" value="20" oninput="updateKarivioCalc(this.value)" aria-label="Target Lamaran per Hari" />
          <div class="calc-ticks">
            <span>5 / hari (Santai)</span>
            <span>15 / hari (Aktif)</span>
            <span>30 / hari (Maksimal Aman)</span>
          </div>
          <div class="calc-rec-box">
            <span class="calc-rec-text">Rekomendasi Paket: <b id="calcRecPlan">Paket Platinum (Rp 99.000)</b></span>
            <a href="#harga" class="btn btn-primary" style="padding:7px 14px;font-size:0.8rem;">Lihat Paket &darr;</a>
          </div>
        </div>
        <div class="calc-results">
          <div class="calc-stat">
            <div class="calc-stat-num accent" id="calcMonthlyApps">440</div>
            <div class="calc-stat-lbl">Lamaran Terkirim per Bulan (22 Hari Kerja)</div>
          </div>
          <div class="calc-stat">
            <div class="calc-stat-num" id="calcHoursSaved">20 Jam</div>
            <div class="calc-stat-lbl">Waktu Dihemat per Minggu vs Isi Manual</div>
          </div>
          <div class="calc-stat">
            <div class="calc-stat-num green" id="calcInterviews">18 &ndash; 26</div>
            <div class="calc-stat-lbl">Estimasi Panggilan HRD / Bulan (Rasio 4&ndash;6%)</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- PRICING SECTION -->
<section class="section-pricing" id="harga">
  <!-- STATIC SCENIC BACKDROP (HARGA) -->
  <div class="sec-scenery-bg" aria-hidden="true">
    <svg viewBox="0 0 1440 860" preserveAspectRatio="xMidYMax slice" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="pricingGlow" cx="50%" cy="46%" r="48%">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.12"/>
          <stop offset="55%" stop-color="#A78BFA" stop-opacity="0.05"/>
          <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="pricingRidge1" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.08"/>
          <stop offset="100%" stop-color="#F9FAFC" stop-opacity="0"/>
        </linearGradient>
        <linearGradient id="pricingRidge2" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#7C3AED" stop-opacity="0.09"/>
          <stop offset="80%" stop-color="#FFFFFF" stop-opacity="0.9"/>
          <stop offset="100%" stop-color="#FFFFFF" stop-opacity="1"/>
        </linearGradient>
      </defs>
      <circle cx="720" cy="380" r="460" fill="url(#pricingGlow)"/>
      <path d="M-80 650 Q260 510 620 595 T1520 555 L1520 880 L-80 880 Z" fill="url(#pricingRidge1)"/>
      <path d="M-80 730 Q360 605 740 675 T1520 650 L1520 880 L-80 880 Z" fill="url(#pricingRidge2)"/>
      <g stroke="#5B4DFB" stroke-width="1.4" stroke-linecap="round" fill="none" opacity="0.24">
        <path d="M180 180 Q186 173 192 179 Q198 173 204 180"/>
        <path d="M1230 210 Q1236 203 1242 209 Q1248 203 1254 210"/>
      </g>
    </svg>
  </div>
  <div class="wrap">
    <div class="sec-header">
      <span class="sec-eyebrow">Harga Transparan</span>
      <h2 class="sec-title">Pilih Kuota Sesuai Kebutuhan Anda</h2>
      <p class="sec-desc">Sekali bayar tanpa langganan bulanan. Bebas auto-debit dan tanpa perpanjangan otomatis.</p>
    </div>
    
    <div style="max-width: 760px; margin: 0 auto 28px; padding: 14px 20px; border-radius: 16px; background: linear-gradient(90deg, #EEF2FF 0%, #F5F3FF 100%); border: 1px solid #C7D2FE; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;">
      <div style="font-size: 0.88rem; color: #1E1B4B; line-height: 1.45;">
        <strong>Belum yakin? Coba Gratis 1 Hari (24 jam)</strong> — maks. 5 lamaran, tanpa kartu kredit &amp; tanpa auto-debit.
      </div>
      <a href="/register?plan=platinum" class="btn btn-primary" style="padding: 8px 16px; font-size: 0.82rem; white-space: nowrap;">Coba Gratis 1 Hari &rarr;</a>
    </div>

    <div class="pricing-grid">
      <!-- Plan 1: Gold -->
      <div class="price-card">
        <div class="plan-head">
          <div class="plan-name">Paket Gold</div>
          <div class="plan-desc">Cocok untuk pencari kerja yang ingin mencoba efisiensi otomasi lamaran harian.</div>
        </div>
        
        <div class="plan-price-box">
          <div class="plan-price">Rp 49.000</div>
          <div class="plan-period">30 Hari · 30 Lamaran / Hari</div>
        </div>
        
        <ul class="plan-features">
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span><strong>30 lamaran otomatis per hari</strong> (JS maks 20 · LI 10 · Glints 10)</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>JobStreet, LinkedIn, Glints &amp; Google Forms</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>Auto-upload CV ATS PDF &middot; Isi Biodata Excel 23 kolom</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>Lamar dari HP &middot; Kanban CRM &amp; Kalender Interview</span>
          </li>
        </ul>
        
        <a href="/pricing?plan=Gold" onclick="openCheckoutModal('Gold', 49000); return false;" class="btn btn-ghost" style="width: 100%; text-align: center;">
          Pilih Paket Gold
        </a>
      </div>
      
      <!-- Plan 2: Platinum (Popular) -->
      <div class="price-card popular">
        <div class="popular-badge">Paling Populer</div>
        
        <div class="plan-head">
          <div class="plan-name">Paket Platinum</div>
          <div class="plan-desc">Pilihan terbaik untuk melamar konsisten tiap hari dengan fitur AI penuh &amp; aman anti-cooldown.</div>
        </div>
        
        <div class="plan-price-box">
          <div class="plan-price">Rp 99.000</div>
          <div class="plan-period">30 Hari · 60 Lamaran / Hari</div>
        </div>
        
        <ul class="plan-features">
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span><strong>60 lamaran otomatis per hari</strong> (JS maks 30 · LI 20 · Glints 15)</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span><strong>Semua fitur Gold</strong></span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>Full Shield &middot; Red Flag JD Detector &amp; Auto-Learn Q&amp;A</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>Gemini AI: Balas Chat HRD, 1-Klik Tailor PDF &amp; DM Rekruter</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>Latihan Interview AI (STAR) &middot; 5 variasi CV ATS</span>
          </li>
        </ul>
        
        <a href="/pricing?plan=Platinum" onclick="openCheckoutModal('Platinum', 99000); return false;" class="btn btn-primary" style="width: 100%; text-align: center;">
          Pilih Paket Platinum
        </a>
      </div>
      
      <!-- Plan 3: VIP -->
      <div class="price-card">
        <div class="plan-head">
          <div class="plan-name">Paket VIP</div>
          <div class="plan-desc">Kuota harian maksimal multi-portal yang tetap aman di bawah batas anti-ban tiap portal + 1-on-1 onboarding.</div>
        </div>
        
        <div class="plan-price-box">
          <div class="plan-price">Rp 149.000</div>
          <div class="plan-period">30 Hari · 90 Lamaran / Hari</div>
        </div>
        
        <ul class="plan-features">
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span><strong>90 lamaran otomatis per hari</strong> (JS maks 40 · LI 30 · Glints 20)</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span><strong>Semua fitur Platinum</strong></span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>Prioritas kuota Gemini AI tertinggi (150x/hari)</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>Onboarding &amp; review CV ATS 1-on-1 via WhatsApp</span>
          </li>
          <li>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            <span>Akses prioritas update fitur &amp; ekstensi</span>
          </li>
        </ul>
        
        <a href="/pricing?plan=VIP" onclick="openCheckoutModal('VIP', 149000); return false;" class="btn btn-ghost" style="width: 100%; text-align: center;">
          Pilih Paket VIP
        </a>
      </div>
    </div>
    
    <div class="payment-notice">
      <strong>Metode Pembayaran:</strong> Transfer Bank BCA secara manual. Bebas kartu kredit, tidak ada pemotongan saldo otomatis, dan aktivasi kuota instan setelah konfirmasi bukti transfer.
    </div>
  </div>
</section>

<!-- REFERRAL PROGRAM SECTION -->
<section id="referral" style="padding: 56px 0 12px;">
  <div class="wrap">
    <div style="background: linear-gradient(135deg, #1E1B4B 0%, #312E81 55%, #4F46E5 100%); border-radius: 24px; padding: clamp(24px, 4vw, 44px); color: #FFFFFF; display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 28px; align-items: center; box-shadow: 0 20px 44px -16px rgba(79, 70, 229, 0.35);">
      <div>
        <span style="display: inline-block; font-size: 0.72rem; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; padding: 5px 12px; border-radius: 999px; background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.22); color: #E0E7FF; margin-bottom: 14px;">Program Referral Karivio</span>
        <h2 style="font-size: clamp(1.45rem, 2.8vw, 2rem); font-weight: 800; line-height: 1.2; letter-spacing: -0.02em; margin: 0 0 12px;">Ajak Teman Cari Kerja, Dapat Komisi 20% + Bonus +10 Kuota</h2>
        <p style="font-size: 0.92rem; color: #C7D2FE; line-height: 1.6; margin: 0 0 22px;">Bagikan link referral unikmu ke teman kampus atau grup loker. Setiap kali temanmu upgrade paket Gold, Platinum, atau VIP, kamu langsung dapat komisi tunai 20% + tambahan kuota lamaran otomatis.</p>
        <div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center;">
          <a href="/register" class="btn" style="background: #FFFFFF; color: #312E81; font-weight: 800; padding: 11px 22px; border-radius: 12px; text-decoration: none;">Ambil Link Referral Saya &rarr;</a>
          <span style="font-size: 0.8rem; color: #C7D2FE;">Gratis ikut &middot; Tanpa batas jumlah ajakan</span>
        </div>
      </div>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px;">
        <div style="background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.16); border-radius: 16px; padding: 16px;">
          <div style="font-size: 1.5rem; font-weight: 800; color: #FFFFFF;">20%</div>
          <div style="font-size: 0.78rem; color: #E0E7FF; margin-top: 4px; line-height: 1.4;">Komisi tunai per teman yang upgrade (hingga Rp 29.800/orang)</div>
        </div>
        <div style="background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.16); border-radius: 16px; padding: 16px;">
          <div style="font-size: 1.5rem; font-weight: 800; color: #6EE7B7;">+10 Kuota</div>
          <div style="font-size: 0.78rem; color: #E0E7FF; margin-top: 4px; line-height: 1.4;">Bonus kuota lamaran otomatis masuk ke akunmu</div>
        </div>
        <div style="background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.16); border-radius: 16px; padding: 16px; grid-column: 1 / -1;">
          <div style="font-size: 0.8rem; font-weight: 700; color: #FFFFFF; margin-bottom: 4px;">Cara Kerjanya Super Simpel:</div>
          <div style="font-size: 0.78rem; color: #C7D2FE; line-height: 1.5;">1. Daftar akun gratis &rarr; 2. Salin link referral di Dashboard &rarr; 3. Komisi &amp; kuota langsung tercatat otomatis.</div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- FAQ SECTION -->
<section class="section-faq" id="faq">
  <div class="wrap">
    <div class="sec-header">
      <span class="sec-eyebrow">Pertanyaan Populer</span>
      <h2 class="sec-title">Hal yang Sering Ditanyakan</h2>
      <p class="sec-desc">Jawaban lengkap dan transparan seputar cara kerja, privasi, dan keamanan Karivio.</p>
    </div>
    
    <div class="faq-grid">
      <details class="faq-item" open>
        <summary class="faq-question">
          <span>Apakah akun LinkedIn dan JobStreet saya aman dari pemblokiran?</span>
          <svg class="faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
        </summary>
        <div class="faq-answer">
          Ya, 100% aman. Karivio beroperasi langsung di dalam Google Chrome lokal di komputer Anda, menggunakan koneksi internet rumah dan sesi browser Anda sendiri. Tidak ada server cloud perantara, dan kami menerapkan jeda waktu acak (human delay) sehingga perilaku pengiriman menyerupai aktivitas manusia normal.
        </div>
      </details>
      
      <details class="faq-item">
        <summary class="faq-question">
          <span>Apakah Karivio meminta username atau kata sandi akun saya?</span>
          <svg class="faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
        </summary>
        <div class="faq-answer">
          Sama sekali tidak. Anda hanya perlu login ke akun JobStreet atau LinkedIn Anda seperti biasa di Chrome. Ekstensi Karivio tidak pernah meminta, mengakses, ataupun menyimpan kata sandi akun Anda.
        </div>
      </details>
      
      <details class="faq-item">
        <summary class="faq-question">
          <span>Bagaimana cara kerja pembayaran kuota?</span>
          <svg class="faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
        </summary>
        <div class="faq-answer">
          Pembayaran dilakukan melalui Transfer Bank BCA secara manual. Tidak ada sistem potong otomatis (auto-debit). Kuota hanya berkurang setiap kali ada satu lamaran yang berhasil terkirim.
        </div>
      </details>
      
      <details class="faq-item">
        <summary class="faq-question">
          <span>Apakah Karivio bisa mengisi pertanyaan kustom dari formulir HRD?</span>
          <svg class="faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
        </summary>
        <div class="faq-answer">
          Bisa. Karivio dilengkapi dengan fitur pencocokan resume cerdas untuk menjawab pertanyaan umum seperti ekspektasi gaji, tahun pengalaman, tingkat pendidikan, dan kesiapan tanggal mulai bekerja.
        </div>
      </details>
      
      <details class="faq-item">
        <summary class="faq-question">
          <span>Sistem operasi dan browser apa saja yang didukung?</span>
          <svg class="faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
        </summary>
        <div class="faq-answer">
          Karivio mendukung semua browser berbasis Chromium (Google Chrome, Microsoft Edge, Brave Browser) di Windows, macOS, dan Linux.
        </div>
      </details>
    </div>
  </div>
</section>

<!-- FINAL CTA -->
<section class="section-cta">
  <div class="wrap">
    <div class="cta-box">
      <!-- STATIC SCENIC HORIZON INSIDE CTA BANNER -->
      <svg class="cta-scenery-svg" viewBox="0 0 1200 420" preserveAspectRatio="xMidYMax slice" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <defs>
          <radialGradient id="ctaMoonHalo" cx="50%" cy="22%" r="50%">
            <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.24"/>
            <stop offset="60%" stop-color="#C4B5FD" stop-opacity="0.08"/>
            <stop offset="100%" stop-color="#5B4DFB" stop-opacity="0"/>
          </radialGradient>
          <linearGradient id="ctaRidge1" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.14"/>
            <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.02"/>
          </linearGradient>
          <linearGradient id="ctaRidge2" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.20"/>
            <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.04"/>
          </linearGradient>
        </defs>
        <circle cx="600" cy="95" r="240" fill="url(#ctaMoonHalo)"/>
        <g transform="translate(80, 72)" opacity="0.22">
          <path d="M20 34 C34 16 68 14 88 26 C106 14 140 20 150 36 C166 38 170 50 156 54 L20 54 C6 52 8 36 20 34 Z" fill="#FFFFFF"/>
        </g>
        <g transform="translate(940, 88)" opacity="0.18">
          <path d="M16 28 C28 14 56 12 72 22 C88 12 114 16 124 30 C136 32 140 42 128 46 L16 46 C4 44 6 30 16 28 Z" fill="#FFFFFF"/>
        </g>
        <g stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round" fill="none" opacity="0.35">
          <path d="M260 112 Q266 105 272 111 Q278 105 284 112"/>
          <path d="M910 128 Q915 122 920 127 Q925 122 930 128"/>
        </g>
        <path d="M-40 330 Q220 225 520 285 T1240 245 L1240 430 L-40 430 Z" fill="url(#ctaRidge1)"/>
        <path d="M-40 370 Q320 275 680 330 T1240 305 L1240 430 L-40 430 Z" fill="url(#ctaRidge2)"/>
        <circle cx="190" cy="195" r="2.5" fill="#FFFFFF" fill-opacity="0.4"/>
        <circle cx="1015" cy="185" r="2.5" fill="#FFFFFF" fill-opacity="0.35"/>
        <circle cx="1060" cy="240" r="2" fill="#FFFFFF" fill-opacity="0.3"/>
      </svg>
      <h2>Berhenti Apply Satu-Satu.<br>Mulai Interview Minggu Ini.</h2>
      <p>Bergabunglah dengan ribuan pencari kerja yang melipatgandakan panggilan wawancara dengan efisiensi otomasi Karivio.</p>
      <a href="/login" class="btn btn-primary btn-lg">Dapatkan Akses Sekarang</a>
    </div>
  </div>
</section>

<!-- FOOTER -->
<footer class="footer">
  <div class="wrap">
    <div class="footer-in">
      <div style="display: flex; align-items: center; gap: 10px;">
        <div class="brand-mark" style="width:28px; height:28px; background:transparent; padding:0; overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
        <span style="font-weight: 700; color: var(--ink);">Karivio</span>
        <span style="margin-left: 8px;">&copy; 2026 Karivio. Seluruh hak cipta dilindungi.</span>
      </div>
      
      <div class="footer-links">
        <a href="#cara-kerja">Cara Kerja</a>
        <a href="#fitur">Fitur &amp; Arsitektur</a>
        <a href="#harga">Harga</a>
        <a href="#faq">FAQ</a>
        <a href="/blog">Blog</a>
        <a href="/privacy">Kebijakan Privasi</a>
        <a href="/terms">Syarat Ketentuan</a>
        <a href="/download/karivio-extension.zip">Unduh Ekstensi (.zip)</a>
      </div>
    </div>
  </div>
</footer>

<script>
// Simulator Tab Switching
var simFeeds = {
  jobstreet: [
    { title: "Finance & Accounting Staff", meta: "PT Astra International Tbk · Jakarta Pusat", badge: "Terkirim", badgeCls: "badge-sent", time: "09:12" },
    { title: "Auto-Answer: 'Ekspektasi Gaji?'", meta: "Dijawab otomatis Rp 8.500.000 dari CV", badge: "Terisi Otomatis", badgeCls: "badge-auto", time: "09:15" },
    { title: "Tax & Accounting Officer", meta: "PT Bank Central Asia Tbk · Jakarta Barat", badge: "Terkirim", badgeCls: "badge-sent", time: "09:18" },
    { title: "Senior Business Analyst", meta: "Telkom Indonesia · Bandung / Remote", badge: "Terkirim", badgeCls: "badge-sent", time: "09:24" }
  ],
  linkedin: [
    { title: "Senior Software Engineer", meta: "PT GoTo Gojek Tokopedia Tbk · Jakarta Selatan", badge: "Terkirim", badgeCls: "badge-sent", time: "10:04" },
    { title: "Auto-Answer: 'Pengalaman Go/Python?'", meta: "Dijawab otomatis '4 Tahun' dari CV", badge: "Terisi Otomatis", badgeCls: "badge-auto", time: "10:06" },
    { title: "Backend Developer (Node.js)", meta: "Shopee Indonesia · Jakarta Selatan", badge: "Terkirim", badgeCls: "badge-sent", time: "10:11" },
    { title: "Product Data Analyst", meta: "Traveloka · Tangerang / Remote", badge: "Terkirim", badgeCls: "badge-sent", time: "10:19" }
  ],
  glints: [
    { title: "Digital Marketing Specialist", meta: "Blibli (PT Global Digital Niaga) · Jakarta", badge: "Terkirim", badgeCls: "badge-sent", time: "11:22" },
    { title: "Auto-Answer: 'Notice Period?'", meta: "Dijawab otomatis '1 Bulan' dari CV", badge: "Terisi Otomatis", badgeCls: "badge-auto", time: "11:25" },
    { title: "Brand Strategist", meta: "Tokopedia · Jakarta", badge: "Terkirim", badgeCls: "badge-sent", time: "11:32" },
    { title: "Operations Lead", meta: "Grab Indonesia · Jakarta", badge: "Terkirim", badgeCls: "badge-sent", time: "11:40" }
  ]
};

function switchSimTab(key, btn) {
  document.querySelectorAll('.sim-tab').forEach(function(b) { b.classList.remove('active'); });
  if (btn) btn.classList.add('active');
  var feed = simFeeds[key] || simFeeds.jobstreet;
  var container = document.getElementById('simFeed');
  if (!container) return;
  var html = '';
  feed.forEach(function(item) {
    html += '<div class="sim-feed-item">' +
      '<div class="sim-feed-left">' +
        '<span class="sim-feed-title">' + item.title + '</span>' +
        '<span class="sim-feed-meta">' + item.meta + '</span>' +
      '</div>' +
      '<div class="sim-feed-right">' +
        '<span class="sim-feed-badge ' + item.badgeCls + '">' + item.badge + '</span>' +
        '<span class="sim-feed-time">' + item.time + '</span>' +
      '</div>' +
    '</div>';
  });
  container.innerHTML = html;
}

// Mobile Menu Toggle
function toggleMenu(forceState) {
  var mm = document.getElementById('mobileMenu');
  if (!mm) return;
  if (typeof forceState === 'boolean') {
    if (forceState) mm.classList.add('is-open');
    else mm.classList.remove('is-open');
  } else {
    mm.classList.toggle('is-open');
  }
}
</script>


<script>
var HC_PORTALS = {"js": {"count": 18, "rows": [["Finance &amp; Accounting Staff &middot; PT Astra International Tbk", "", false], ["Bank Jawaban CV: &quot;Ekspektasi Gaji Rp 8.500.000&quot;", "Auto-Fill", true], ["Tax &amp; Accounting Officer &middot; PT Bank Central Asia Tbk", "", false], ["Senior Finance Analyst &middot; Telkom Indonesia", "", false]]}, "li": {"count": 24, "rows": [["Senior Software Engineer &middot; GoTo Gojek Tokopedia", "", false], ["Bank Jawaban CV: &quot;Pengalaman Go/Python: 4 Tahun&quot;", "Auto-Fill", true], ["Backend Developer (Node.js) &middot; Shopee Indonesia", "", false], ["Product Data Analyst &middot; Traveloka", "", false]]}, "gl": {"count": 12, "rows": [["Digital Marketing Specialist &middot; Blibli", "", false], ["Bank Jawaban CV: &quot;Notice Period: 1 Bulan&quot;", "Auto-Fill", true], ["Brand Strategist &middot; Tokopedia", "", false], ["Operations Lead &middot; Grab Indonesia", "", false]]}};
var HC_BADGE_OK = "Terkirim";
function setPortal(key, btn) {
  document.querySelectorAll('.hc-tab').forEach(function(b) { b.classList.remove('active'); });
  if (btn) btn.classList.add('active');
  var p = HC_PORTALS[key] || HC_PORTALS.js;
  document.getElementById('sim-count').textContent = p.count;
  document.getElementById('sim-bar').style.width = Math.round(p.count / 30 * 100) + '%';
  var html = '';
  p.rows.forEach(function(r) {
    if (r[2]) html += '<div class="hc-row active"><span>' + r[0] + '</span><span class="hc-ai">' + r[1] + '</span></div>';
    else html += '<div class="hc-row"><span>' + r[0] + '</span><span class="hc-ok">&check; ' + HC_BADGE_OK + '</span></div>';
  });
  document.getElementById('sim-rows').innerHTML = html;
}
</script>

<script>
(function() {
  var REDUCED = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var T = {"filling": "Mengisi…", "ok": "Terkirim", "queue": {"js": [["Accounting Supervisor · PT Indofood Sukses Makmur", 0], ["Bank Jawaban CV: &quot;Ekspektasi Gaji Rp 9.000.000&quot;", 1], ["Finance Officer · PT Bank Mandiri", 0], ["Tax Specialist · PT Unilever Indonesia", 0]], "li": [["Frontend Engineer · Traveloka", 0], ["Bank Jawaban CV: &quot;Pengalaman React: 3 Tahun&quot;", 1], ["Software Engineer · Bank Jago", 0], ["Data Engineer · Shopee Indonesia", 0]], "gl": [["Social Media Specialist · Kopi Kenangan", 0], ["Bank Jawaban CV: &quot;Bersedia WFO Jakarta: Ya&quot;", 1], ["Content Writer · Ruangguru", 0], ["Growth Marketing · Xendit", 0]]}};

  /* ---------- 1. Self-running simulator ---------- */
  var rowsEl = document.getElementById('sim-rows');
  var countEl = document.getElementById('sim-count');
  var barEl = document.getElementById('sim-bar');
  var order = ['js', 'li', 'gl'];
  var pIdx = 0, qIdx = 0, sent = 18, sinceSwitch = 0, pausedUntil = 0, heroVisible = true;

  function typeInto(el, text, speed, done) {
    if (REDUCED) { el.innerHTML = text; if (done) done(); return; }
    var tmp = document.createElement('textarea'); tmp.innerHTML = text; var plain = tmp.value;
    var i = 0; el.textContent = ''; el.classList.add('type-caret');
    (function step() {
      i++; el.textContent = plain.slice(0, i);
      if (i < plain.length) setTimeout(step, speed);
      else { el.classList.remove('type-caret'); if (done) done(); }
    })();
  }

  function setCount(n) {
    sent = n;
    if (countEl) countEl.textContent = n;
    if (barEl) barEl.style.width = Math.round(n / 30 * 100) + '%';
  }

  function activateTab(key) {
    document.querySelectorAll('.hc-tab').forEach(function(b) {
      b.classList.toggle('active', b.getAttribute('onclick').indexOf("'" + key + "'") > -1);
    });
  }

  function pushRow() {
    if (!rowsEl) return;
    var key = order[pIdx];
    var q = T.queue[key][qIdx % T.queue[key].length];
    qIdx++;
    var row = document.createElement('div');
    row.className = 'hc-row is-new' + (q[1] ? ' active' : '');
    var label = document.createElement('span');
    var badge = document.createElement('span');
    badge.className = 'hc-filling';
    badge.textContent = T.filling;
    row.appendChild(label); row.appendChild(badge);
    rowsEl.insertBefore(row, rowsEl.firstChild);
    while (rowsEl.children.length > 4) rowsEl.removeChild(rowsEl.lastChild);
    typeInto(label, q[0], q[1] ? 28 : 14, function() {
      setTimeout(function() {
        if (q[1]) { badge.className = 'hc-ai'; badge.textContent = 'Auto-Fill'; }
        else {
          badge.className = 'hc-ok just-done'; badge.innerHTML = '&check; ' + T.ok;
          setCount(sent >= 30 ? 6 : sent + 1);
        }
      }, 450);
    });
  }

  function tick() {
    if (Date.now() < pausedUntil || !heroVisible || document.hidden) return;
    sinceSwitch++;
    if (sinceSwitch > 4) {
      sinceSwitch = 0; qIdx = 0;
      pIdx = (pIdx + 1) % order.length;
      activateTab(order[pIdx]);
    }
    pushRow();
  }

  if (rowsEl && !REDUCED) {
    var origSet = window.setPortal;
    window.setPortal = function(key, btn) {
      if (origSet) origSet(key, btn);
      pIdx = Math.max(0, order.indexOf(key)); qIdx = 0; sinceSwitch = 0;
      pausedUntil = Date.now() + 6000;
    };
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function(es) { heroVisible = es[0].isIntersecting; }).observe(rowsEl);
    }
    setTimeout(function() { tick(); setInterval(tick, 3200); }, 1800);
  }

  /* ---------- 3. Count-up metrics ---------- */
  function countUp(el) {
    var node = el.firstChild;
    if (!node || node.nodeType !== 3) return;
    var raw = node.nodeValue.trim();
    var target = parseInt(raw.replace(/[^0-9]/g, ''), 10);
    if (!target) return;
    var sep = raw.indexOf('.') > -1 ? '.' : (raw.indexOf(',') > -1 ? ',' : '');
    var fmt = function(n) { return sep ? n.toLocaleString(sep === '.' ? 'id-ID' : 'en-US') : String(n); };
    var t0 = null, dur = 1400;
    node.nodeValue = fmt(0);
    function frame(ts) {
      if (!t0) t0 = ts;
      var p = Math.min(1, (ts - t0) / dur);
      var eased = 1 - Math.pow(1 - p, 3);
      node.nodeValue = fmt(Math.round(target * eased));
      if (p < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  /* ---------- 2b. Typing in bento form preview ---------- */
  function typeForm(card) {
    /* Keep form preview values immediately visible for instant readability */
  }

  /* ---------- 4. Staggered scroll reveal ---------- */
  var targets = document.querySelectorAll('.sec-header, .step-card, .screen-card, .bento-card, .table-wrap, .story-card, .calc-box, .price-card, .faq-item, .cta-box, .metric-card');
  if (!('IntersectionObserver' in window) || REDUCED) {
    document.querySelectorAll('.metric-num').forEach(countUp);
    return;
  }
  var vh = window.innerHeight;
  var io = new IntersectionObserver(function(entries) {
    entries.forEach(function(en) {
      if (!en.isIntersecting) return;
      var el = en.target;
      el.classList.add('revealed');
      if (el.classList.contains('metric-card')) { var m = el.querySelector('.metric-num'); if (m) countUp(m); }
      if (el.querySelector && el.querySelector('.form-preview-box')) typeForm(el);
      io.unobserve(el);
    });
  }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });

  targets.forEach(function(el) {
    var r = el.getBoundingClientRect();
    if (r.top < vh) {  // already visible: no hiding, just trigger effects
      if (el.classList.contains('metric-card')) { var m = el.querySelector('.metric-num'); if (m) countUp(m); }
      return;
    }
    var sibs = Array.prototype.filter.call(el.parentNode.children, function(c) { return c.className === el.className; });
    var idx = sibs.indexOf(el);
    el.style.transitionDelay = (Math.max(0, idx) * 0.08) + 's';
    el.classList.add('will-reveal');
    io.observe(el);
  });
  // Safety net: never leave content hidden
  setTimeout(function() {
    document.querySelectorAll('.will-reveal:not(.revealed)').forEach(function(el) {
      if (el.getBoundingClientRect().top < window.innerHeight) el.classList.add('revealed');
    });
  }, 3000);
})();
</script>

<!-- BUILT-IN BANK TRANSFER CHECKOUT MODAL -->
<div class="checkout-overlay" id="checkoutOverlay" onclick="if(event.target===this)closeCheckoutModal()">
  <div class="checkout-modal" role="dialog" aria-modal="true" aria-labelledby="cmTitle">
    <div class="cm-head">
      <div>
        <div class="cm-head-title" id="cmTitle">Transfer Bank Manual (BCA)</div>
        <div style="font-size:0.74rem;color:var(--muted);">Sekali bayar · Aktivasi instan · Tanpa auto-debit</div>
      </div>
      <button type="button" class="cm-close" onclick="closeCheckoutModal()" aria-label="Close">&times;</button>
    </div>
    <div class="cm-body">
      <div class="cm-amount-box">
        <div class="cm-amount-lbl">TOTAL HARUS DITRANSFER (TERMASUK KODE UNIK)</div>
        <div class="cm-amount-val" id="cmTotal">Rp 99.127</div>
        <div class="cm-meta-row">
          <span>Invoice: <b id="cmInvoice">INV-20261119-01</b></span>
          <span>&middot;</span>
          <span>Paket: <b id="cmPlan">Platinum</b> (<span id="cmCode">+Rp 127</span>)</span>
        </div>
        <button type="button" class="cm-copy-btn" onclick="copyCmText(document.getElementById('cmTotal').getAttribute('data-raw')||'99127', this)">Salin Nominal Tepat</button>
      </div>
      <div>
        <div style="font-size:0.72rem;font-weight:800;color:var(--muted);text-transform:uppercase;margin-bottom:6px;">Rekening Tujuan Transfer (BCA):</div>
      </div>
      <div class="cm-bank-card">
        <div>
          <div style="font-size:0.75rem;font-weight:700;color:var(--blue);" id="cmBankName">Bank Central Asia (BCA)</div>
          <div class="cm-acc-num" id="cmBankAcc" data-raw="5500598931">5500 598 931</div>
          <div class="cm-acc-holder">a.n. <b>Jafar Rohmadi</b></div>
        </div>
        <button type="button" class="cm-copy-btn" onclick="copyCmText(document.getElementById('cmBankAcc').getAttribute('data-raw'), this)">Salin Rekening</button>
      </div>
      <a id="cmWaBtn" href="/pricing" target="_blank" rel="noopener" class="btn btn-primary" style="width:100%;padding:12px;text-align:center;">
        Konfirmasi Bukti Transfer via WhatsApp Admin
      </a>
      <div style="display:flex;justify-content:space-between;align-items:center;font-size:0.75rem;color:var(--muted);">
        <span>Sudah transfer? Klik tombol konfirmasi di atas.</span>
        <a id="cmFullPageLink" href="/pricing" style="color:var(--blue);font-weight:700;text-decoration:none;">Halaman Pembayaran &rarr;</a>
      </div>
    </div>
  </div>
</div>
<script>
var CM_IS_EN = false;
try { localStorage.setItem('karivio_lang', 'id'); } catch (_) {}
var CM_BANKS = {
  bca: { name: 'Bank Central Asia (BCA)', acc: '5500 598 931', raw: '5500598931' }
};
function updateKarivioCalc(val) {
  var d = parseInt(val, 10) || 20;
  var monthly = d * 22;
  var hrsWeek = Math.round((d * 12 * 5) / 60);
  var intLow = Math.max(2, Math.round(monthly * 0.04));
  var intHigh = Math.max(4, Math.round(monthly * 0.06));
  document.getElementById('calcDailyVal').textContent = d;
  document.getElementById('calcMonthlyApps').textContent = monthly;
  document.getElementById('calcHoursSaved').textContent = hrsWeek + (CM_IS_EN ? ' Hrs' : ' Jam');
  document.getElementById('calcInterviews').innerHTML = intLow + ' &ndash; ' + intHigh;
  var rec = document.getElementById('calcRecPlan');
  if (rec) {
    if (d <= 10) rec.textContent = CM_IS_EN ? 'Gold Plan (Rp 49,000)' : 'Paket Gold (Rp 49.000)';
    else if (d <= 25) rec.textContent = CM_IS_EN ? 'Platinum Plan (Rp 99,000)' : 'Paket Platinum (Rp 99.000)';
    else rec.textContent = CM_IS_EN ? 'VIP Plan — 90/Day (Rp 149,000)' : 'Paket VIP — 90/Hari (Rp 149.000)';
  }
}
function switchCmBank(key) {
  var b = CM_BANKS[key] || CM_BANKS.bca;
  document.getElementById('cmTabBca').classList.toggle('active', key === 'bca');
  document.getElementById('cmTabMandiri').classList.toggle('active', key === 'mandiri');
  document.getElementById('cmBankName').textContent = b.name;
  var accEl = document.getElementById('cmBankAcc');
  accEl.textContent = b.acc;
  accEl.setAttribute('data-raw', b.raw);
}
function copyCmText(txt, btn) {
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt);
  var old = btn.textContent;
  btn.textContent = CM_IS_EN ? '✓ Copied' : '✓ Disalin';
  setTimeout(function() { btn.textContent = old; }, 1800);
}
async function openCheckoutModal(planName, amount) {
  // Wajib login terlebih dahulu sebelum membeli paket
  try {
    var meRes = await fetch('/api/auth/me', { credentials: 'include' });
    var meData = meRes.ok ? await meRes.json() : null;
    if (!meData || !meData.authenticated) {
      var nextUrl = (CM_IS_EN ? '/en/pricing?plan=' : '/pricing?plan=') + encodeURIComponent(planName);
      window.location.href = (CM_IS_EN ? '/en/login?next=' : '/login?next=') + encodeURIComponent(nextUrl);
      return;
    }
  } catch (e) {
    var nextUrl = (CM_IS_EN ? '/en/pricing?plan=' : '/pricing?plan=') + encodeURIComponent(planName);
    window.location.href = (CM_IS_EN ? '/en/login?next=' : '/login?next=') + encodeURIComponent(nextUrl);
    return;
  }
  var ov = document.getElementById('checkoutOverlay');
  if (!ov) return;
  switchCmBank('bca');
  var code = 100 + Math.floor(Math.random() * 899);
  var total = amount + code;
  var inv = 'INV-' + new Date().toISOString().slice(0,10).replace(/-/g,'') + '-' + code;
  function renderOrder(invNo, pName, uCode, totAmt, waUrl) {
    document.getElementById('cmInvoice').textContent = invNo;
    document.getElementById('cmPlan').textContent = pName;
    document.getElementById('cmCode').textContent = '+Rp ' + uCode;
    var totEl = document.getElementById('cmTotal');
    totEl.textContent = 'Rp ' + Number(totAmt).toLocaleString('id-ID');
    totEl.setAttribute('data-raw', String(totAmt));
    var defaultWaMsg = 'Halo Admin Karivio, saya ingin konfirmasi pembayaran paket ' + pName + ' (Invoice: ' + invNo + ', Total Transfer: Rp ' + Number(totAmt).toLocaleString('id-ID') + ' ke BCA 5500598931 a.n. Jafar Rohmadi).';
    var defaultWaUrl = 'https://web.whatsapp.com/send?phone=' + ('62857' + '17361403') + '&text=' + encodeURIComponent(defaultWaMsg);
    document.getElementById('cmWaBtn').href = waUrl || defaultWaUrl;
    document.getElementById('cmFullPageLink').href = (CM_IS_EN ? '/en/pricing?plan=' : '/pricing?plan=') + encodeURIComponent(pName);
  }
  renderOrder(inv, planName, code, total, null);
  ov.classList.add('open');
  fetch('/api/payments/create', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ plan_name: planName, amount: amount })
  }).then(function(r) { return r.json(); }).then(function(d) {
    if (d && d.status === 'success' && d.order) {
      renderOrder(d.order.invoice_no, d.order.plan_name, d.order.unique_code, d.order.total_amount, d.order.wa_link);
    }
  }).catch(function() {});
}
function closeCheckoutModal() {
  var ov = document.getElementById('checkoutOverlay');
  if (ov) ov.classList.remove('open');
}
</script>



</body>
</html>"""
