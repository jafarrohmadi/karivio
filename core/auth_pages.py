#!/usr/bin/env python3
"""
core/auth_pages.py
Karivio - Minimalist Glints-Style Authentication & Pricing Pages
1. Login Page (/login)
2. Register Page (/register)
3. Pricing & QRIS Manual Payment Modal/Page (/pricing)
"""

def render_login_page(error_msg: str = "") -> str:
    demo_mail = "".join(["demo", "@", "karivio.app"])
    err_html = f"""
      <div class="mb-4 p-3 bg-red-50 border border-red-200 rounded-xl text-xs text-red-700 font-medium flex items-center gap-2">
        <svg class="w-4 h-4 text-red-600 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><circle cx="12" cy="12" r="10" stroke-width="2"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01"/></svg>
        <span>{error_msg}</span>
      </div>
    """ if error_msg else ""

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Masuk — Karivio</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://unpkg.com/lucide@latest"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
    body {{
      font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background-color: #F9FAFC;
      color: #111827;
      -webkit-font-smoothing: antialiased;
      letter-spacing: -0.012em;
    }}
    .mono {{ font-family: 'JetBrains Mono', monospace; }}
    .auth-card {{
      background: rgba(255, 255, 255, 0.96);
      border: 1px solid #ECEEF5;
      box-shadow: 0 24px 64px -20px rgba(91, 77, 251, 0.16), 0 4px 16px -4px rgba(17, 24, 39, 0.04);
    }}
    .auth-input {{
      background-color: #FAFBFD;
      border: 1px solid #E5E7EB;
    }}
    .auth-input:focus {{
      background-color: #FFFFFF;
      border-color: #5B4DFB;
      box-shadow: 0 0 0 4px rgba(91, 77, 251, 0.12);
    }}
  </style>
</head>
<body class="min-h-screen relative overflow-x-hidden flex flex-col justify-center py-10 px-4 sm:px-6 lg:px-8">

  <!-- Static Scenic Horizon Backdrop (Zero Motion, 120fps) -->
  <div class="fixed inset-0 pointer-events-none select-none overflow-hidden z-0" aria-hidden="true">
    <div style="position:absolute;width:620px;height:620px;top:-220px;left:-140px;border-radius:9999px;background:radial-gradient(circle, rgba(91,77,251,0.16) 0%, rgba(167,139,250,0.06) 48%, rgba(255,255,255,0) 72%);"></div>
    <div style="position:absolute;width:580px;height:580px;top:-160px;right:-140px;border-radius:9999px;background:radial-gradient(circle, rgba(124,58,237,0.13) 0%, rgba(91,77,251,0.05) 48%, rgba(255,255,255,0) 72%);"></div>
    <svg class="absolute inset-0 w-full h-full" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMax slice" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="authDawnL" cx="50%" cy="32%" r="48%">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.14"/>
          <stop offset="60%" stop-color="#A78BFA" stop-opacity="0.05"/>
          <stop offset="100%" stop-color="#F9FAFC" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="authRidge1L" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.09"/>
          <stop offset="100%" stop-color="#EEF2FF" stop-opacity="0.01"/>
        </linearGradient>
        <linearGradient id="authRidge2L" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#7C3AED" stop-opacity="0.11"/>
          <stop offset="100%" stop-color="#F3F2FF" stop-opacity="0.02"/>
        </linearGradient>
        <linearGradient id="authRidge3L" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#5B4DFB" stop-opacity="0.13"/>
          <stop offset="80%" stop-color="#F9FAFC" stop-opacity="0.9"/>
          <stop offset="100%" stop-color="#FFFFFF" stop-opacity="1"/>
        </linearGradient>
      </defs>
      <circle cx="720" cy="260" r="320" fill="url(#authDawnL)"/>
      <g transform="translate(110, 120)" opacity="0.72">
        <path d="M20 34 C34 16 68 14 88 26 C106 14 140 20 150 36 C166 38 170 50 156 54 L20 54 C6 52 8 36 20 34 Z" fill="#FFFFFF"/>
      </g>
      <g transform="translate(1120, 160)" opacity="0.75">
        <path d="M16 28 C28 14 56 12 72 22 C88 12 114 16 124 30 C136 32 140 42 128 46 L16 46 C4 44 6 30 16 28 Z" fill="#EEF2FF"/>
      </g>
      <g stroke="#5B4DFB" stroke-width="1.4" stroke-linecap="round" fill="none" opacity="0.32">
        <path d="M290 150 Q296 143 302 149 Q308 143 314 150"/>
        <path d="M1110 132 Q1115 126 1120 131 Q1125 126 1130 132"/>
      </g>
      <path d="M-80 730 Q220 590 520 665 T1520 620 L1520 920 L-80 920 Z" fill="url(#authRidge1L)"/>
      <path d="M-80 780 Q320 650 680 725 T1520 690 L1520 920 L-80 920 Z" fill="url(#authRidge2L)"/>
      <path d="M-80 835 Q380 730 780 785 T1520 765 L1520 920 L-80 920 Z" fill="url(#authRidge3L)"/>
    </svg>
  </div>

  <!-- Top Navigation Pill -->
  <div class="fixed top-5 left-5 z-20">
    <a href="/" class="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full bg-white/90 hover:bg-white border border-[#ECEEF5] text-xs font-bold text-[#4B5563] hover:text-[#5B4DFB] shadow-2xs transition">
      <i data-lucide="arrow-left" class="w-3.5 h-3.5"></i>
      <span>Beranda</span>
    </a>
  </div>

  <div class="relative z-10 sm:mx-auto sm:w-full sm:max-w-[430px]">
    <div class="text-center mb-6">
      <a href="/" class="inline-flex items-center gap-2.5 mb-5 group">
        <div class="w-10 h-10 rounded-xl overflow-hidden shadow-md shadow-[#5B4DFB]/25 group-hover:scale-105 transition shrink-0"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
        <div class="text-left">
          <span class="block text-xl font-extrabold tracking-tight text-[#111827] leading-none">Karivio</span>
          <span class="block text-[10px] font-semibold text-[#6B7280] mt-0.5">We Apply. You Interview.</span>
        </div>
      </a>
      <h2 class="text-2xl font-extrabold tracking-tight text-[#111827]">Selamat Datang Kembali</h2>
      <p class="mt-1.5 text-xs text-[#6B7280]">Masuk untuk memantau lamaran, jadwal wawancara, dan AI Coach Anda.</p>
    </div>

    <div class="auth-card rounded-3xl p-7 sm:p-8">
      <div id="login-error-box" class="hidden mb-4 p-3 bg-red-50 border border-red-200 rounded-xl text-xs text-red-700 font-medium flex items-center gap-2">
        <svg class="w-4 h-4 text-red-600 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><circle cx="12" cy="12" r="10" stroke-width="2"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01"/></svg>
        <span id="login-error-text"></span>
      </div>
      {err_html}

      <form id="login-form" onsubmit="handleLogin(event)" class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-[#374151] mb-1.5">Alamat Email</label>
          <div class="relative">
            <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#9CA3AF]">
              <i data-lucide="mail" class="w-4 h-4"></i>
            </span>
            <input type="email" id="login-email" required placeholder="Masukkan alamat email Anda"
              class="auth-input w-full pl-10 pr-3.5 py-2.5 rounded-xl text-xs text-[#111827] placeholder-[#9CA3AF] focus:outline-none transition">
          </div>
        </div>

        <div>
          <div class="flex items-center justify-between mb-1.5">
            <label class="block text-xs font-bold text-[#374151]">Kata Sandi</label>
            <a href="/forgot-password" class="text-[11px] text-[#5B4DFB] font-semibold hover:underline">Lupa sandi?</a>
          </div>
          <div class="relative">
            <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#9CA3AF]">
              <i data-lucide="lock" class="w-4 h-4"></i>
            </span>
            <input type="password" id="login-password" required autocomplete="off" placeholder="••••••••"
              class="auth-input w-full pl-10 pr-10 py-2.5 rounded-xl text-xs text-[#111827] placeholder-[#9CA3AF] focus:outline-none transition">
            <button type="button" onclick="togglePass('login-password', this)" class="absolute inset-y-0 right-0 pr-3 flex items-center text-[#9CA3AF] hover:text-[#4B5563] cursor-pointer" title="Tampilkan kata sandi">
              <i data-lucide="eye" class="w-4 h-4"></i>
            </button>
          </div>
        </div>

        <button type="submit" id="btn-submit-login"
          class="w-full py-3 px-4 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold rounded-xl shadow-md shadow-[#5B4DFB]/25 transition flex items-center justify-center gap-2 mt-2 cursor-pointer">
          <span id="btn-text">Masuk Sekarang</span>
          <i data-lucide="arrow-right" class="w-4 h-4"></i>
        </button>
      </form>

      <div class="mt-6 pt-5 border-t border-[#F1F3F9] text-center space-y-3">
        <p class="text-xs text-[#6B7280]">
          Belum memiliki akun?
          <a href="/register" class="font-bold text-[#5B4DFB] hover:underline ml-1">Daftar Akun Baru</a>
        </p>
        <button type="button" onclick="fillDemoCredentials()" class="w-full py-2 px-3 rounded-xl bg-[#F3F2FF] hover:bg-[#E8E6FF] border border-[#DDD6FE] text-[11px] text-[#5B4DFB] font-bold inline-flex items-center justify-center gap-1.5 transition cursor-pointer">
          <i data-lucide="sparkles" class="w-3.5 h-3.5"></i> Coba Akun Demo (1-Klik Isi)
        </button>
      </div>
    </div>

    <div class="mt-5 flex items-center justify-center gap-4 text-[11px] font-medium text-[#6B7280]">
      <span class="inline-flex items-center gap-1"><i data-lucide="shield-check" class="w-3.5 h-3.5 text-[#5B4DFB]"></i> Terlindungi UU PDP</span>
      <span class="text-[#D1D5DB]">&middot;</span>
      <span class="inline-flex items-center gap-1"><i data-lucide="lock" class="w-3.5 h-3.5 text-[#5B4DFB]"></i> Tanpa Sandi Portal</span>
    </div>
  </div>

  <script>
    lucide.createIcons();
    function togglePass(id, btn) {{
      const el = document.getElementById(id);
      if (!el) return;
      el.type = el.type === 'password' ? 'text' : 'password';
      btn.innerHTML = el.type === 'password' ? '<i data-lucide="eye" class="w-4 h-4"></i>' : '<i data-lucide="eye-off" class="w-4 h-4"></i>';
      lucide.createIcons();
    }}

    document.addEventListener('DOMContentLoaded', function() {{
      var p = document.getElementById('login-password');
      if (p) p.value = '';
    }});

    function fillDemoCredentials() {{
      document.getElementById('login-email').value = '{demo_mail}';
      document.getElementById('login-password').value = 'demo123';
    }}

    async function handleLogin(e) {{
      e.preventDefault();
      const email = document.getElementById('login-email').value.trim();
      const password = document.getElementById('login-password').value;
      const btn = document.getElementById('btn-submit-login');
      const btnText = document.getElementById('btn-text');

      btn.disabled = true;
      btnText.innerText = "Memproses...";

      try {{
        const res = await fetch('/api/auth/login', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{ email, password }})
        }});
        const data = await res.json();
        if (res.ok && data.status === 'success') {{
          const nextParam = new URLSearchParams(window.location.search).get('next') || '';
          const safeNext = (nextParam.startsWith('/') && !nextParam.startsWith('//')) ? nextParam : '/app';
          window.location.href = safeNext;
        }} else {{
          const errBox = document.getElementById('login-error-box');
          const errText = document.getElementById('login-error-text');
          if (errBox && errText) {{
            errText.innerText = data.detail || data.message || "Gagal masuk. Periksa kembali email dan sandi Anda.";
            errBox.classList.remove('hidden');
          }}
          btn.disabled = false;
          btnText.innerText = "Masuk Sekarang";
        }}
      }} catch (err) {{
        const errBox = document.getElementById('login-error-box');
        const errText = document.getElementById('login-error-text');
        if (errBox && errText) {{
          errText.innerText = "Terjadi kendala koneksi ke server.";
          errBox.classList.remove('hidden');
        }}
        btn.disabled = false;
        btnText.innerText = "Masuk Sekarang";
      }}
    }}
  </script>
</body>
</html>
"""

def render_register_page(error_msg: str = "", lang: str = "id") -> str:
    is_en = (lang or "id").lower().startswith("en")
    doc_lang = "en" if is_en else "id"
    page_title = "Create Your Free Account — Karivio" if is_en else "Buat Akun Gratis — Karivio"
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
        "Takes less than a minute. Your account is free with no credit card — try our 1-day Free Trial (5 auto-applies) and pay only when you're happy."
        if is_en
        else "Kurang dari 1 menit. Akun gratis tanpa kartu kredit — coba Trial 1 Hari (5 lamaran) dulu, bayar hanya kalau sudah cocok."
    )
    cta_txt = "Create my FREE account" if is_en else "Buat Akun GRATIS Saya"
    cta_sub = "Free account · No credit card · Zero auto-debit" if is_en else "Akun gratis · Tanpa kartu kredit · Tanpa auto-debit"
    wa_support_url = "https://wa.me/" + "62857" + "17361403"

    return f"""<!DOCTYPE html>
<html lang="{doc_lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{page_title}</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://unpkg.com/lucide@latest"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
    body {{
      font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background-color: #F9FAFC;
      color: #111827;
      -webkit-font-smoothing: antialiased;
      letter-spacing: -0.012em;
    }}
    .mono {{ font-family: 'JetBrains Mono', monospace; }}
    .auth-card {{
      background: rgba(255, 255, 255, 0.97);
      border: 1px solid #ECEEF5;
      box-shadow: 0 24px 64px -20px rgba(91, 77, 251, 0.14), 0 4px 16px -4px rgba(17, 24, 39, 0.04);
    }}
    .auth-input {{
      background-color: #FAFBFD;
      border: 1px solid #E5E7EB;
    }}
    .auth-input:focus {{
      background-color: #FFFFFF;
      border-color: #5B4DFB;
      box-shadow: 0 0 0 4px rgba(91, 77, 251, 0.12);
    }}
    .plan-opt {{
      border: 1.5px solid #E5E7EB;
      background: #FAFBFD;
      transition: all 0.16s ease;
    }}
    .plan-opt:hover {{ border-color: #C7D2FE; background: #FFFFFF; }}
    .plan-opt.selected {{
      border-color: #5B4DFB;
      background: #F5F3FF;
      box-shadow: 0 6px 18px -8px rgba(91, 77, 251, 0.28);
    }}
  </style>
</head>
<body class="min-h-screen relative overflow-x-hidden flex flex-col">

  <!-- Static Scenic Horizon Backdrop -->
  <div class="fixed inset-0 pointer-events-none select-none overflow-hidden z-0" aria-hidden="true">
    <div style="position:absolute;width:620px;height:620px;top:-220px;left:-140px;border-radius:9999px;background:radial-gradient(circle, rgba(91,77,251,0.14) 0%, rgba(167,139,250,0.05) 48%, rgba(255,255,255,0) 72%);"></div>
    <div style="position:absolute;width:580px;height:580px;top:-160px;right:-140px;border-radius:9999px;background:radial-gradient(circle, rgba(124,58,237,0.11) 0%, rgba(91,77,251,0.04) 48%, rgba(255,255,255,0) 72%);"></div>
  </div>

  <!-- Top Navigation Bar -->
  <header class="relative z-10 w-full max-w-6xl mx-auto px-4 sm:px-6 pt-5 pb-2 flex items-center justify-between gap-3">
    <a href="{home_url}" class="inline-flex items-center gap-2.5 group">
      <div class="w-9 h-9 rounded-xl overflow-hidden shadow-md shadow-[#5B4DFB]/25 group-hover:scale-105 transition shrink-0">
        <svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" class="w-full h-full block" aria-hidden="true"><defs><linearGradient id="kvLogoGradR" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGradR)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg>
      </div>
      <div class="text-left">
        <span class="block text-lg font-extrabold tracking-tight text-[#111827] leading-none">Karivio</span>
        <span class="block text-[10px] font-semibold text-[#6B7280] mt-0.5">We Apply. You Interview.</span>
      </div>
    </a>
    <div class="flex items-center gap-2.5">
      <div class="inline-flex items-center bg-white border border-[#E5E7EB] rounded-full p-0.5 text-[11px] font-extrabold shadow-2xs">
        <a href="/register" class="px-2.5 py-1 rounded-full transition {'bg-[#5B4DFB] text-white' if not is_en else 'text-[#6B7280] hover:text-[#111827]'}">ID</a>
        <a href="/en/register" class="px-2.5 py-1 rounded-full transition {'bg-[#5B4DFB] text-white' if is_en else 'text-[#6B7280] hover:text-[#111827]'}">EN</a>
      </div>
      <a href="{login_url}" class="text-xs font-bold text-[#4B5563] hover:text-[#5B4DFB] px-3 py-1.5 rounded-full bg-white border border-[#E5E7EB] shadow-2xs transition whitespace-nowrap">
        {"Log in" if is_en else "Masuk"}
      </a>
    </div>
  </header>

  <!-- Main 2-Column Conversion Layout -->
  <main class="relative z-10 w-full max-w-6xl mx-auto px-4 sm:px-6 py-6 sm:py-8 flex-1">
    <div class="max-w-2xl mb-6">
      <h1 class="text-2xl sm:text-3xl font-extrabold tracking-tight text-[#111827]">{h1_txt}</h1>
      <p class="mt-2 text-xs sm:text-sm text-[#4B5563] leading-relaxed">{sub_txt}</p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      <!-- LEFT COLUMN: PLAN PICKER + REGISTER FORM -->
      <div class="lg:col-span-7 space-y-5">
        <div class="auth-card rounded-3xl p-6 sm:p-7">
          <div id="reg-ref-banner" class="hidden mb-4 p-3 bg-[#F3F2FF] border border-[#DDD6FE] rounded-xl text-xs text-[#4A3CE8] font-bold flex items-center gap-2">
            <i data-lucide="gift" class="w-4 h-4 text-[#5B4DFB] shrink-0"></i>
            <span>{"Referral invite active:" if is_en else "Undangan Referral aktif:"} <strong id="reg-ref-code-text" class="mono"></strong></span>
          </div>
          <div id="reg-error-box" class="hidden mb-4 p-3 bg-red-50 border border-red-200 rounded-xl text-xs text-red-700 font-medium flex items-center gap-2">
            <svg class="w-4 h-4 text-red-600 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><circle cx="12" cy="12" r="10" stroke-width="2"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01"/></svg>
            <span id="reg-error-text"></span>
          </div>
          {err_html}

          <form id="register-form" onsubmit="handleRegister(event)" class="space-y-4">
            <!-- Plan Selector -->
            <div>
              <label class="block text-xs font-extrabold text-[#374151] mb-2">
                {"Target Plan (Start free 1-day trial first — pay only if you like it)" if is_en else "Target Paket (Mulai Trial Gratis 1 Hari dulu — bayar nanti kalau cocok)"}
              </label>
              <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5" id="reg-plan-grid">
                <button type="button" onclick="selectRegPlan('gold')" data-plan-card="gold" class="plan-opt rounded-2xl p-3 text-left cursor-pointer">
                  <div class="flex items-center justify-between gap-1">
                    <span class="text-xs font-extrabold text-[#111827]">Gold</span>
                    <span class="text-[9px] font-extrabold px-1.5 py-0.5 rounded-full bg-slate-100 text-slate-600">30/{"day" if is_en else "hari"}</span>
                  </div>
                  <div class="text-sm font-black text-[#5B4DFB] mt-1">Rp 49rb<span class="text-[10px] font-semibold text-[#6B7280]">/30{"d" if is_en else "hr"}</span></div>
                  <div class="text-[10px] text-[#6B7280] mt-0.5">JS 20 · LI 10 · GL 10</div>
                </button>
                <button type="button" onclick="selectRegPlan('platinum')" data-plan-card="platinum" class="plan-opt selected rounded-2xl p-3 text-left cursor-pointer relative">
                  <div class="flex items-center justify-between gap-1">
                    <span class="text-xs font-extrabold text-[#111827]">Platinum</span>
                    <span class="text-[9px] font-extrabold px-1.5 py-0.5 rounded-full bg-[#5B4DFB] text-white">{"Popular" if is_en else "Populer"}</span>
                  </div>
                  <div class="text-sm font-black text-[#5B4DFB] mt-1">Rp 99rb<span class="text-[10px] font-semibold text-[#6B7280]">/30{"d" if is_en else "hr"}</span></div>
                  <div class="text-[10px] text-[#6B7280] mt-0.5">60/{"day" if is_en else "hari"} + Gemini AI</div>
                </button>
                <button type="button" onclick="selectRegPlan('vip')" data-plan-card="vip" class="plan-opt rounded-2xl p-3 text-left cursor-pointer">
                  <div class="flex items-center justify-between gap-1">
                    <span class="text-xs font-extrabold text-[#111827]">VIP</span>
                    <span class="text-[9px] font-extrabold px-1.5 py-0.5 rounded-full bg-amber-100 text-amber-800">90/{"day" if is_en else "hari"}</span>
                  </div>
                  <div class="text-sm font-black text-[#5B4DFB] mt-1">Rp 149rb<span class="text-[10px] font-semibold text-[#6B7280]">/30{"d" if is_en else "hr"}</span></div>
                  <div class="text-[10px] text-[#6B7280] mt-0.5">{"Max cap + 1-on-1 WA" if is_en else "Maks aman + 1-on-1 WA"}</div>
                </button>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label class="block text-xs font-bold text-[#374151] mb-1">{"Full Name" if is_en else "Nama Lengkap"}</label>
                <div class="relative">
                  <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#9CA3AF]">
                    <i data-lucide="user" class="w-4 h-4"></i>
                  </span>
                  <input type="text" id="reg-name" required placeholder="{"e.g. Alex Morgan" if is_en else "Contoh: Alex Morgan"}"
                    class="auth-input w-full pl-10 pr-3.5 py-2.5 rounded-xl text-xs text-[#111827] placeholder-[#9CA3AF] focus:outline-none transition">
                </div>
              </div>
              <div>
                <label class="block text-xs font-bold text-[#374151] mb-1">{"WhatsApp Number" if is_en else "Nomor WhatsApp"}</label>
                <div class="relative">
                  <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#9CA3AF]">
                    <i data-lucide="phone" class="w-4 h-4"></i>
                  </span>
                  <input type="tel" id="reg-phone" required placeholder="0812xxxxxxxx"
                    class="auth-input w-full pl-10 pr-3.5 py-2.5 rounded-xl text-xs text-[#111827] placeholder-[#9CA3AF] focus:outline-none transition">
                </div>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label class="block text-xs font-bold text-[#374151] mb-1">{"Email Address" if is_en else "Alamat Email"}</label>
                <div class="relative">
                  <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#9CA3AF]">
                    <i data-lucide="mail" class="w-4 h-4"></i>
                  </span>
                  <input type="email" id="reg-email" required placeholder="{"Enter your active email" if is_en else "Masukkan alamat email aktif Anda"}"
                    class="auth-input w-full pl-10 pr-3.5 py-2.5 rounded-xl text-xs text-[#111827] placeholder-[#9CA3AF] focus:outline-none transition">
                </div>
              </div>
              <div>
                <label class="block text-xs font-bold text-[#374151] mb-1">{"Password (min. 6 chars)" if is_en else "Kata Sandi (min. 6 karakter)"}</label>
                <div class="relative">
                  <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#9CA3AF]">
                    <i data-lucide="lock" class="w-4 h-4"></i>
                  </span>
                  <input type="password" id="reg-password" required minlength="6" placeholder="{"Minimum 6 characters" if is_en else "Minimal 6 karakter"}"
                    class="auth-input w-full pl-10 pr-10 py-2.5 rounded-xl text-xs text-[#111827] placeholder-[#9CA3AF] focus:outline-none transition">
                  <button type="button" onclick="toggleRegPass('reg-password', this)" class="absolute inset-y-0 right-0 pr-3 flex items-center text-[#9CA3AF] hover:text-[#4B5563] cursor-pointer" title="{"Show password" if is_en else "Tampilkan kata sandi"}">
                    <i data-lucide="eye" class="w-4 h-4"></i>
                  </button>
                </div>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label class="block text-xs font-bold text-[#374151] mb-1">{"How did you hear about us? (optional)" if is_en else "Tahu Karivio dari mana? (opsional)"}</label>
                <select id="reg-source" class="auth-input w-full px-3.5 py-2.5 rounded-xl text-xs text-[#111827] focus:outline-none transition">
                  <option value="">{"Choose one" if is_en else "Pilih salah satu"}</option>
                  <option value="tiktok">TikTok</option>
                  <option value="instagram">Instagram</option>
                  <option value="linkedin">LinkedIn</option>
                  <option value="google">Google Search</option>
                  <option value="friend">{"A friend told me" if is_en else "Direkomendasikan teman"}</option>
                  <option value="group">{"WhatsApp / Telegram group" if is_en else "Grup WhatsApp / Telegram"}</option>
                  <option value="other">{"Other" if is_en else "Lainnya"}</option>
                </select>
              </div>
              <div>
                <label class="block text-xs font-bold text-[#374151] mb-1">{"Referral Code (optional)" if is_en else "Kode Referral (opsional)"}</label>
                <div class="relative">
                  <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#9CA3AF]">
                    <i data-lucide="gift" class="w-4 h-4"></i>
                  </span>
                  <input type="text" id="reg-ref-input" placeholder="{"e.g. KRV-XXXX" if is_en else "Contoh: KRV-XXXX"}"
                    class="auth-input w-full pl-10 pr-3.5 py-2.5 rounded-xl text-xs text-[#111827] placeholder-[#9CA3AF] focus:outline-none transition uppercase mono">
                </div>
              </div>
            </div>

            <label class="flex items-start gap-2.5 pt-1 cursor-pointer select-none">
              <input type="checkbox" id="reg-agree" required checked class="mt-0.5 rounded border-gray-300 text-[#5B4DFB] focus:ring-[#5B4DFB]">
              <span class="text-[11px] text-[#4B5563] leading-relaxed">
                {"I agree to the" if is_en else "Saya menyetujui"}
                <a href="/terms" target="_blank" class="text-[#5B4DFB] font-bold hover:underline">{"Terms of Service" if is_en else "Ketentuan Layanan"}</a> &amp;
                <a href="/privacy" target="_blank" class="text-[#5B4DFB] font-bold hover:underline">{"Privacy Policy (UU PDP)" if is_en else "Kebijakan Privasi (UU PDP)"}</a>
                {" and understand how browser automation works on JobStreet, LinkedIn & Glints." if is_en else " serta memahami cara kerja otomasi browser di JobStreet, LinkedIn & Glints."}
              </span>
            </label>

            <button type="submit" id="btn-submit-reg"
              class="w-full py-3.5 px-4 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-sm font-extrabold rounded-xl shadow-md shadow-[#5B4DFB]/25 transition flex items-center justify-center gap-2 cursor-pointer">
              <span id="btn-reg-text">{cta_txt}</span>
              <i data-lucide="arrow-right" class="w-4 h-4"></i>
            </button>
            <p class="text-[11px] text-center font-semibold text-[#6B7280]">{cta_sub}</p>
          </form>

          <div class="mt-5 pt-4 border-t border-[#F1F3F9] text-center">
            <p class="text-xs text-[#6B7280]">
              {"Already have an account?" if is_en else "Sudah punya akun?"}
              <a href="{login_url}" class="font-bold text-[#5B4DFB] hover:underline ml-1">{"Sign in here" if is_en else "Masuk ke Sini"}</a>
            </p>
          </div>
        </div>

        <!-- "Have These Ready" Security Reassurance -->
        <div class="bg-white/90 border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs">
          <h3 class="text-xs font-extrabold uppercase tracking-wider text-[#111827] mb-3">
            {"Have these ready (100% private)" if is_en else "Yang Perlu Disiapkan (100% Aman & Privat)"}
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs text-[#4B5563]">
            <div class="flex items-start gap-2.5">
              <span class="w-7 h-7 rounded-lg bg-[#EEF2FF] text-[#5B4DFB] flex items-center justify-center shrink-0"><i data-lucide="shield-check" class="w-4 h-4"></i></span>
              <div>
                <div class="font-bold text-[#111827]">{"JobStreet / LinkedIn / Glints in Chrome" if is_en else "Akun Portal Login di Chrome"}</div>
                <p class="text-[11px] text-[#6B7280] mt-0.5">{"Karivio NEVER asks for your portal login credentials." if is_en else "Karivio TIDAK PERNAH meminta kata sandi JobStreet, LinkedIn, atau Glints kamu."}</p>
              </div>
            </div>
            <div class="flex items-start gap-2.5">
              <span class="w-7 h-7 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center shrink-0"><i data-lucide="file-text" class="w-4 h-4"></i></span>
              <div>
                <div class="font-bold text-[#111827]">{"Your latest CV (PDF or DOCX)" if is_en else "File CV terakhirmu (PDF / DOCX)"}</div>
                <p class="text-[11px] text-[#6B7280] mt-0.5">{"Upload once — profile auto-fills & becomes a clean ATS PDF." if is_en else "Upload sekali — profil langsung terisi otomatis & jadi CV ATS resmi."}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- RIGHT COLUMN: "AFTER YOU SIGN UP" 4-STEP TIMELINE -->
      <div class="lg:col-span-5 space-y-4">
        <div class="auth-card rounded-3xl p-6 sm:p-7">
          <div class="flex items-center justify-between gap-2 mb-5">
            <h2 class="text-base font-extrabold text-[#111827]">{"After you sign up" if is_en else "Setelah kamu daftar"}</h2>
            <span class="text-[10px] font-extrabold px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">{"1-Day Free Trial" if is_en else "Trial 1 Hari Gratis"}</span>
          </div>

          <ol class="space-y-4 relative before:absolute before:left-[13px] before:top-3 before:bottom-3 before:w-[2px] before:bg-[#E5E7EB]">
            <li class="relative pl-9">
              <span class="absolute left-0 top-0.5 w-7 h-7 rounded-full bg-[#5B4DFB] text-white text-xs font-extrabold flex items-center justify-center shadow-xs">1</span>
              <div class="text-xs font-extrabold text-[#111827]">{"Start free on 1-Day Trial (5 auto-applies)" if is_en else "Mulai gratis di Trial 1 Hari (5 lamaran)"}</div>
              <p id="reg-step1-desc" class="text-[11px] text-[#6B7280] mt-1 leading-relaxed">
                {"No credit card needed. Test auto-apply live first — upgrade to Platinum (Rp 99,000 / 30 days) only when you're happy." if is_en else "Tanpa kartu kredit. Coba langsung lamar otomatis dulu — upgrade ke Platinum (Rp 99.000 / 30 hari) hanya kalau sudah cocok."}
              </p>
              <div class="flex flex-wrap gap-1.5 mt-2">
                <span class="text-[10px] font-bold px-2 py-0.5 rounded-md bg-[#F3F4F6] text-[#374151]">Transfer BCA</span>
                <span class="text-[10px] font-bold px-2 py-0.5 rounded-md bg-[#F3F4F6] text-[#374151]">{"No Auto-Debit" if is_en else "Tanpa Auto-Debit"}</span>
                <span class="text-[10px] font-bold px-2 py-0.5 rounded-md bg-[#F3F4F6] text-[#374151]">{"Instant 24/7" if is_en else "Aktivasi 24/7"}</span>
              </div>
            </li>
            <li class="relative pl-9">
              <span class="absolute left-0 top-0.5 w-7 h-7 rounded-full bg-[#EEF2FF] text-[#5B4DFB] border border-[#C7D2FE] text-xs font-extrabold flex items-center justify-center">2</span>
              <div class="text-xs font-extrabold text-[#111827]">{"Upload your CV (10 seconds)" if is_en else "Upload file CV kamu (10 detik)"}</div>
              <p class="text-[11px] text-[#6B7280] mt-0.5 leading-relaxed">
                {"Auto-extracts work history, skills & education into your profile and generates a clean ATS PDF." if is_en else "Riwayat kerja, skill & pendidikan otomatis terisi ke profil sekaligus dicetak jadi CV ATS PDF."}
              </p>
            </li>
            <li class="relative pl-9">
              <span class="absolute left-0 top-0.5 w-7 h-7 rounded-full bg-[#EEF2FF] text-[#5B4DFB] border border-[#C7D2FE] text-xs font-extrabold flex items-center justify-center">3</span>
              <div class="text-xs font-extrabold text-[#111827]">{"Install Chrome / Firefox Extension" if is_en else "Pasang Ekstensi Chrome / Firefox"}</div>
              <p class="text-[11px] text-[#6B7280] mt-0.5 leading-relaxed">
                {"Runs directly inside your own browser session with Karivio Shield pacing & salary range protection." if is_en else "Berjalan langsung di browser kamu sendiri dengan jeda alami Karivio Shield & filter gaji aman."}
              </p>
            </li>
            <li class="relative pl-9">
              <span class="absolute left-0 top-0.5 w-7 h-7 rounded-full bg-[#EEF2FF] text-[#5B4DFB] border border-[#C7D2FE] text-xs font-extrabold flex items-center justify-center">4</span>
              <div class="text-xs font-extrabold text-[#111827]">{"Press Start — track everything in Kanban" if is_en else "Klik Mulai — pantau hasil di Kanban"}</div>
              <p class="text-[11px] text-[#6B7280] mt-0.5 leading-relaxed">
                {"Every submitted application, interview invite, and HR chat reply is organized automatically." if is_en else "Semua lamaran terkirim, jadwal interview, dan balasan chat HRD tercatat rapi otomatis."}
              </p>
            </li>
          </ol>

          <div class="mt-5 p-3.5 rounded-2xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-900 font-semibold flex items-center gap-2.5">
            <i data-lucide="sparkles" class="w-4 h-4 text-emerald-600 shrink-0"></i>
            <span>{"After that, Karivio applies while you prepare for interviews." if is_en else "Setelah itu, Karivio yang melamar sementara kamu fokus siapin interview."}</span>
          </div>
        </div>

        <div class="bg-white/90 border border-[#ECEEF5] rounded-2xl p-4 flex items-center justify-between gap-3 text-xs">
          <div>
            <div class="font-extrabold text-[#111827]">{"Need help setting up?" if is_en else "Butuh bantuan setup?"}</div>
            <div class="text-[11px] text-[#6B7280]">{"Chat directly with Karivio Support on WhatsApp." if is_en else "Chat langsung dengan tim Support Karivio di WhatsApp."}</div>
          </div>
          <a href="{wa_support_url}" target="_blank" class="px-3 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-[11px] font-bold whitespace-nowrap transition">WhatsApp &rarr;</a>
        </div>
      </div>
    </div>
  </main>

  <script>
    lucide.createIcons();
    const REG_IS_EN = {'true' if is_en else 'false'};
    const PLAN_META = {{
      gold: {{ name: 'Gold', price: 'Rp 49.000', priceEn: 'Rp 49,000', quota: 30 }},
      platinum: {{ name: 'Platinum', price: 'Rp 99.000', priceEn: 'Rp 99,000', quota: 60 }},
      vip: {{ name: 'VIP', price: 'Rp 149.000', priceEn: 'Rp 149,000', quota: 90 }}
    }};
    let selectedRegPlan = 'platinum';

    function selectRegPlan(key) {{
      const k = (key || 'platinum').toLowerCase();
      selectedRegPlan = PLAN_META[k] ? k : (k === 'pro' ? 'platinum' : 'platinum');
      document.querySelectorAll('[data-plan-card]').forEach(el => {{
        el.classList.toggle('selected', el.getAttribute('data-plan-card') === selectedRegPlan);
      }});
      const meta = PLAN_META[selectedRegPlan];
      const desc = document.getElementById('reg-step1-desc');
      if (desc && meta) {{
        desc.textContent = REG_IS_EN
          ? `No credit card needed. Test auto-apply live first — upgrade to ${{meta.name}} (${{meta.priceEn}} / 30 days) only when you're happy.`
          : `Tanpa kartu kredit. Coba langsung lamar otomatis dulu — upgrade ke ${{meta.name}} (${{meta.price}} / 30 hari) hanya kalau sudah cocok.`;
      }}
    }}

    const sp = new URLSearchParams(window.location.search);
    const incomingPlan = (sp.get('plan') || '').trim().toLowerCase();
    if (incomingPlan) selectRegPlan(incomingPlan);

    const incomingRefCode = (sp.get('ref') || '').trim().toUpperCase();
    if (incomingRefCode) {{
      const rb = document.getElementById('reg-ref-banner');
      const rt = document.getElementById('reg-ref-code-text');
      const ri = document.getElementById('reg-ref-input');
      if (rb && rt) {{ rt.innerText = incomingRefCode; rb.classList.remove('hidden'); }}
      if (ri) ri.value = incomingRefCode;
    }}

    function toggleRegPass(id, btn) {{
      const el = document.getElementById(id);
      if (!el) return;
      el.type = el.type === 'password' ? 'text' : 'password';
      btn.innerHTML = el.type === 'password' ? '<i data-lucide="eye" class="w-4 h-4"></i>' : '<i data-lucide="eye-off" class="w-4 h-4"></i>';
      lucide.createIcons();
    }}

    async function handleRegister(e) {{
      if (e) e.preventDefault();
      const full_name = document.getElementById('reg-name').value.trim();
      const email = document.getElementById('reg-email').value.trim();
      const whatsapp = document.getElementById('reg-phone').value.trim();
      const password = document.getElementById('reg-password').value;
      const refInputVal = (document.getElementById('reg-ref-input')?.value || '').trim().toUpperCase();
      const referral_code = refInputVal || incomingRefCode;

      const btn = document.getElementById('btn-submit-reg');
      const btnText = document.getElementById('btn-reg-text');

      btn.disabled = true;
      btnText.innerText = REG_IS_EN ? "Creating account..." : "Mendaftarkan...";

      try {{
        try {{ localStorage.setItem('karivio_lang', REG_IS_EN ? 'en' : 'id'); }} catch (_) {{}}
        const res = await fetch('/api/auth/register', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{ full_name, email, whatsapp, password, referral_code }})
        }});
        const data = await res.json();
        if (res.ok && data.status === 'success') {{
          const nextParam = sp.get('next') || '';
          const safeNext = (nextParam.startsWith('/') && !nextParam.startsWith('//')) ? nextParam : '/app';
          window.location.href = safeNext;
        }} else {{
          const errBox = document.getElementById('reg-error-box');
          const errText = document.getElementById('reg-error-text');
          if (errBox && errText) {{
            errText.innerText = data.detail || data.message || (REG_IS_EN ? "Registration failed. Please try again." : "Gagal mendaftar. Silakan coba lagi.");
            errBox.classList.remove('hidden');
          }}
          btn.disabled = false;
          btnText.innerText = "{cta_txt}";
        }}
      }} catch (err) {{
        const errBox = document.getElementById('reg-error-box');
        const errText = document.getElementById('reg-error-text');
        if (errBox && errText) {{
          errText.innerText = REG_IS_EN ? "Connection error to server." : "Terjadi kendala koneksi ke server.";
          errBox.classList.remove('hidden');
        }}
        btn.disabled = false;
        btnText.innerText = "{cta_txt}";
      }}
    }}
  </script>
</body>
</html>
"""

def render_pricing_page(user_info: dict = None, lang: str = "id") -> str:
    lang = (lang or "id").lower()
    is_en = lang.startswith("en")
    user_tier = user_info.get("tier", "FREE") if user_info else "FREE"

    # Localization strings
    doc_lang = "en" if is_en else "id"
    page_title = "Plans &amp; Pricing — Karivio" if is_en else "Paket &amp; Pembayaran — Karivio"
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
    plat_desc = "Full portal access, HR Excel form automation, and active anti-ban protection." if is_en else "Akses lengkap seluruh portal, modul Excel HRD, dan anti-ban shield penuh."
    plat_f1 = "<b>60 auto-applies per day</b> (JS max 30 · LI 20 · Glints 15)" if is_en else "<b>60 lamaran otomatis per hari</b> (JS maks 30 · LI 20 · Glints 15)"
    plat_f2 = "<b>Everything in Gold</b>" if is_en else "<b>Semua fitur Gold</b>"
    plat_f3 = "Full Shield &middot; Red Flag JD Detector &amp; Auto-Learn Q&amp;A"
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

    return f"""<!DOCTYPE html>
<html lang="{doc_lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{page_title}</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://unpkg.com/lucide@latest"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
    body {{
      font-family: 'Inter', 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background-color: #F8FAFC;
      color: #0F172A;
      -webkit-font-smoothing: antialiased;
      letter-spacing: -0.011em;
    }}
    .mono {{ font-family: 'JetBrains Mono', monospace; }}

    /* FLOATING CAPSULE ISLAND NAVBAR */
    .nav-island-container {{
      position: sticky;
      top: 14px;
      z-index: 100;
      padding: 0 16px;
      width: 100%;
    }}
    .nav {{
      max-width: 1060px;
      margin: 0 auto;
      background: rgba(255, 255, 255, 0.92);
      backdrop-filter: blur(20px);
      -webkit-backdrop-filter: blur(20px);
      border: 1.5px solid rgba(226, 232, 240, 0.9);
      border-radius: 9999px;
      box-shadow: 0 10px 30px -10px rgba(15, 23, 42, 0.08), 0 0 1px rgba(15, 23, 42, 0.05);
      transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }}
    .nav-in {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      height: 60px;
      padding: 0 14px 0 20px;
    }}
    .brand {{
      display: inline-flex;
      align-items: center;
      gap: 10px;
      font-weight: 800;
      font-size: 1.25rem;
      text-decoration: none;
      color: #0F172A;
      letter-spacing: -0.03em;
    }}
    .brand-mark {{
      width: 32px;
      height: 32px;
      background: #5B4DFB;
      border-radius: 9px;
      color: #fff;
      display: grid;
      place-items: center;
      font-size: 0.88rem;
      font-weight: 800;
      box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
    }}
    .brand-mark span {{ color: #FFFFFF; }}
    .nav-links {{ display: flex; align-items: center; gap: 4px; }}
    .nav-link {{
      padding: 7px 12px;
      border-radius: 999px;
      font-size: 0.85rem;
      font-weight: 700;
      color: #334155;
      text-decoration: none;
      transition: all 0.15s;
    }}
    .nav-link:hover, .nav-link.active {{
      color: #5B4DFB;
      background: #F3F2FF;
    }}
    .nav-actions {{ display: flex; align-items: center; gap: 8px; }}
    .lang-switch {{
      display: inline-flex;
      align-items: center;
      background: #F1F5F9;
      border: 1px solid #E2E8F0;
      padding: 3px 5px;
      border-radius: 999px;
      font-size: 0.75rem;
      font-weight: 800;
      margin-right: 4px;
    }}
    .lang-btn {{
      padding: 2px 7px;
      border-radius: 999px;
      text-decoration: none;
      color: #64748B;
      transition: all 0.15s;
    }}
    .lang-btn.active {{
      background: #FFFFFF;
      color: #0F172A;
      box-shadow: 0 1px 2px rgba(0,0,0,0.06);
    }}
    .lang-sep {{ color: #CBD5E1; font-size: 0.7rem; }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      font-family: inherit;
      font-weight: 700;
      font-size: 0.86rem;
      padding: 8px 18px;
      border-radius: 9999px;
      cursor: pointer;
      text-decoration: none;
      transition: all 0.2s cubic-bezier(0.23, 1, 0.32, 1);
      white-space: nowrap;
    }}
    .btn.primary {{ background: #5B4DFB; color: #fff; box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25); }}
    .btn.primary:hover {{ background: #4A3CE8; transform: translateY(-1px); }}
    .btn.ghost {{ background: #fff; border: 1px solid #E2E8F0; color: #334155; }}
    .btn.ghost:hover {{ border-color: #CBD5E1; color: #0F172A; }}
    .mobile-toggle {{
      display: none;
      background: transparent;
      border: 1px solid #E2E8F0;
      border-radius: 8px;
      padding: 6px;
      cursor: pointer;
      color: #0F172A;
    }}
    .mobile-nav-dropdown {{
      display: none;
      background: rgba(255, 255, 255, 0.98);
      backdrop-filter: blur(20px);
      border: 1.5px solid #E2E8F0;
      border-radius: 20px;
      margin-top: 8px;
      box-shadow: 0 16px 36px -8px rgba(15, 23, 42, 0.12);
      overflow: hidden;
    }}
    .mobile-nav-dropdown.open {{ display: block; }}
    @media (max-width: 900px) {{
      .nav-links {{ display: none; }}
      .mobile-toggle {{ display: inline-flex; align-items: center; justify-content: center; }}
      .nav {{ border-radius: 20px; }}
    }}
    @media (max-width: 520px) {{
      .nav-actions .btn.ghost {{ display: none; }}
      .nav-in {{ padding: 0 10px 0 14px; }}
    }}
  </style>
</head>
<body class="min-h-screen flex flex-col justify-between">

  <!-- FLOATING CAPSULE ISLAND NAVBAR -->
  <div class="nav-island-container">
    <header class="nav">
      <div class="nav-in">
        <a href="{'/' if not is_en else '/en'}" class="brand">
          <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
          <span>Karivio</span>
        </a>
        <nav class="nav-links" aria-label="{'Main Menu' if is_en else 'Menu Utama'}">
          <a href="{how_url}" class="nav-link">{how_label}</a>
          <a href="{features_url}" class="nav-link">{features_label}</a>
          <a href="{pricing_url}" class="nav-link active">{pricing_label}</a>
          <a href="{faq_url}" class="nav-link">{faq_label}</a>
        </nav>
        <div class="nav-actions">
          <div class="lang-switch">
            <a href="/pricing" class="lang-btn {'active' if not is_en else ''}">ID</a>
            <span class="lang-sep">/</span>
            <a href="/en/pricing" class="lang-btn {'active' if is_en else ''}">EN</a>
          </div>
          {auth_action_btns}
          <button id="mobileMenuBtn" class="mobile-toggle" aria-label="Toggle Menu" onclick="toggleLandingMenu()">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
          </button>
        </div>
      </div>
      <!-- Mobile Navigation Dropdown -->
      <div id="mobileNavDropdown" class="mobile-nav-dropdown">
        <div style="padding: 14px 20px; display: flex; flex-direction: column; gap: 8px;">
          <div style="display:flex; justify-content:space-between; align-items:center; padding-bottom: 8px; border-bottom: 1px solid #E2E8F0; margin-bottom: 4px;">
            <span style="font-size:0.75rem; font-weight:700; color:#64748B; text-transform:uppercase;">{'Language' if is_en else 'Bahasa / Language'}</span>
            <div class="lang-switch">
              <a href="/pricing" class="lang-btn {'active' if not is_en else ''}">ID</a>
              <span class="lang-sep">/</span>
              <a href="/en/pricing" class="lang-btn {'active' if is_en else ''}">EN</a>
            </div>
          </div>
          <a href="{how_url}" class="nav-link" onclick="toggleLandingMenu(false)">{how_label}</a>
          <a href="{features_url}" class="nav-link" onclick="toggleLandingMenu(false)">{features_label}</a>
          <a href="{pricing_url}" class="nav-link active" onclick="toggleLandingMenu(false)">{pricing_label}</a>
          <a href="{faq_url}" class="nav-link" onclick="toggleLandingMenu(false)">{faq_label}</a>
          <div style="display:flex; gap:8px; padding-top:8px; border-top:1px solid #E2E8F0; margin-top:4px;">
            {mobile_auth_btns}
          </div>
        </div>
      </div>
    </header>
  </div>

  <!-- PRICING HEADER -->
  <main class="max-w-6xl mx-auto px-4 py-12 flex-1 w-full">
    <div class="text-center max-w-2xl mx-auto mb-12">
      <span class="text-[10px] font-extrabold tracking-wider uppercase px-3 py-1 rounded-full bg-[#F3F2FF] text-[#1E40AF] border border-[#DDD6FE] inline-block mb-3">
        {badge_hdr}
      </span>
      <h1 class="text-3xl sm:text-4xl font-extrabold tracking-tight text-[#111827]">{h1_hdr}</h1>
      <p class="mt-2.5 text-xs sm:text-sm text-gray-500">{sub_hdr}</p>
    </div>

    <!-- FREE TRIAL CALLOUT STRIP -->
    <div class="max-w-4xl mx-auto mb-8 bg-gradient-to-r from-[#EEF2FF] via-[#F5F3FF] to-white border border-[#C7D2FE] rounded-2xl px-5 py-3.5 flex flex-col sm:flex-row items-center justify-between gap-3 shadow-2xs">
      <div class="text-xs sm:text-sm text-[#1E1B4B] text-center sm:text-left">
        <b>{"Want to test first? Start a 1-Day Free Trial (24h)" if is_en else "Belum yakin? Coba Gratis 1 Hari (24 jam) dulu"}</b>
        <span class="text-[#4B5563]">{" (5 auto-applies · no credit card & no auto-debit)." if is_en else " (5 lamaran · tanpa kartu kredit & tanpa auto-debit)."}</span>
      </div>
      <a href="{'/app' if is_logged_in else ('/en/register?plan=platinum' if is_en else '/register?plan=platinum')}" class="px-4 py-2 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold whitespace-nowrap transition shadow-xs">
        {"Activate in Dashboard →" if (is_logged_in and is_en) else ("Aktifkan di Dashboard →" if is_logged_in else ("Start 1-Day Free Trial →" if is_en else "Coba Gratis 1 Hari →"))}
      </a>
    </div>

    <!-- PRICING CARDS (3 PAID TIERS: GOLD, PLATINUM, VIP TERIMA BERES) -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 max-w-6xl mx-auto mb-12">

      <!-- GOLD PLAN -->
      <div class="bg-white border border-gray-200 rounded-2xl p-6 flex flex-col justify-between shadow-xs">
        <div>
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-bold text-[#111827]">{gold_name}</h3>
            <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-blue-50 text-[#1E40AF] border border-indigo-200">{gold_save}</span>
          </div>
          <div class="mb-5 flex items-baseline gap-2">
            <span class="text-3xl font-extrabold text-[#111827]">Rp 49.000</span>
            <span class="text-xs text-gray-400 line-through">Rp 99.000</span>
            <span class="text-xs text-gray-500">{gold_period}</span>
          </div>
          <p class="text-xs text-gray-600 mb-6">{gold_desc}</p>

          <ul class="space-y-3 text-xs text-gray-700 mb-6">
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="send" class="w-3.5 h-3.5"></i>
              </span>
              <span>{gold_f1}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="globe" class="w-3.5 h-3.5"></i>
              </span>
              <span>JobStreet Indonesia &amp; LinkedIn Jobs</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="cpu" class="w-3.5 h-3.5"></i>
              </span>
              <span>{gold_f3}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="puzzle" class="w-3.5 h-3.5"></i>
              </span>
              <span>{gold_f4}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="file-text" class="w-3.5 h-3.5"></i>
              </span>
              <span>{gold_f5}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="bar-chart-2" class="w-3.5 h-3.5"></i>
              </span>
              <span>{gold_f6}</span>
            </li>
          </ul>
        </div>

        <button onclick="openQrisModal('{gold_name}', 49000)"
          class="w-full py-2.5 px-4 bg-white hover:bg-[#F9FAFB] text-[#111827] border border-gray-300 hover:border-gray-400 text-xs font-bold rounded-xl shadow-2xs transition flex items-center justify-center gap-2 cursor-pointer mt-auto">
          <i data-lucide="credit-card" class="w-4 h-4 text-[#5B4DFB]"></i>
          <span>{gold_btn}</span>
        </button>
      </div>

      <!-- PLATINUM PRO PLAN -->
      <div class="bg-white border-2 border-[#5B4DFB] rounded-2xl p-6 relative flex flex-col justify-between shadow-lg shadow-blue-500/5">
        <div class="absolute -top-3.5 right-6 px-3 py-1 bg-[#5B4DFB] text-white font-extrabold text-[10px] uppercase tracking-wider rounded-full shadow-xs">
          {plat_tag}
        </div>

        <div>
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-bold text-[#111827]">{plat_name}</h3>
            <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-[#F3F2FF] text-[#1E40AF] border border-[#DDD6FE]">{plat_badge}</span>
          </div>
          <div class="mb-5 flex items-baseline gap-2">
            <span class="text-3xl font-extrabold text-[#111827]">Rp 99.000</span>
            <span class="text-xs text-gray-400 line-through">Rp 199.000</span>
            <span class="text-xs text-gray-500">{plat_period}</span>
          </div>
          <p class="text-xs text-gray-600 mb-6">{plat_desc}</p>

          <ul class="space-y-3 text-xs text-gray-700 mb-6">
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="send" class="w-3.5 h-3.5"></i>
              </span>
              <span>{plat_f1}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="layers" class="w-3.5 h-3.5"></i>
              </span>
              <span>{plat_f2}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="table" class="w-3.5 h-3.5"></i>
              </span>
              <span>{plat_f3}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="shield-check" class="w-3.5 h-3.5"></i>
              </span>
              <span>{plat_f4}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-blue-50 text-[#5B4DFB] flex items-center justify-center shrink-0 border border-blue-100">
                <i data-lucide="message-square" class="w-3.5 h-3.5"></i>
              </span>
              <span>{plat_f5}</span>
            </li>
          </ul>
        </div>

        <button onclick="openQrisModal('{plat_name}', 99000)"
          class="w-full py-2.5 px-4 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold rounded-xl shadow-xs transition flex items-center justify-center gap-2 cursor-pointer mt-auto">
          <i data-lucide="credit-card" class="w-4 h-4"></i>
          <span>{plat_btn}</span>
        </button>
      </div>

      <!-- VIP TERIMA BERES PLAN -->
      <div class="bg-white border-2 border-slate-900 rounded-2xl p-6 relative flex flex-col justify-between shadow-lg shadow-slate-900/5">
        <div class="absolute -top-3.5 right-6 px-3 py-1 bg-slate-900 text-white font-extrabold text-[10px] uppercase tracking-wider rounded-full shadow-xs">
          {vip_tag}
        </div>

        <div>
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-bold text-[#111827]">{vip_name}</h3>
            <span class="text-[10px] font-bold px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-900 border border-amber-200">{vip_badge}</span>
          </div>
          <div class="mb-2 flex items-baseline gap-2 flex-wrap">
            <span class="text-2xl sm:text-3xl font-extrabold text-[#111827] whitespace-nowrap">Rp 149.000</span>
            <span class="text-xs text-gray-400 line-through whitespace-nowrap">Rp 299.000</span>
            <span class="text-xs text-gray-500 whitespace-nowrap">{vip_period}</span>
          </div>
          <p class="text-xs text-amber-800 bg-amber-50 border border-amber-200 px-3 py-1 rounded-full font-semibold mb-4 inline-block">{vip_promo}</p>
          <p class="text-xs text-gray-600 mb-6">{vip_desc}</p>

          <ul class="space-y-3 text-xs text-gray-700 mb-6">
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-slate-100 text-slate-900 flex items-center justify-center shrink-0 border border-slate-200">
                <i data-lucide="file-up" class="w-3.5 h-3.5"></i>
              </span>
              <span>{vip_f1}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-slate-100 text-slate-900 flex items-center justify-center shrink-0 border border-slate-200">
                <i data-lucide="phone-call" class="w-3.5 h-3.5"></i>
              </span>
              <span>{vip_f2}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-slate-100 text-slate-900 flex items-center justify-center shrink-0 border border-slate-200">
                <i data-lucide="user-check" class="w-3.5 h-3.5"></i>
              </span>
              <span>{vip_f3}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-slate-100 text-slate-900 flex items-center justify-center shrink-0 border border-slate-200">
                <i data-lucide="layers" class="w-3.5 h-3.5"></i>
              </span>
              <span>{vip_f4}</span>
            </li>
            <li class="flex items-center gap-2.5">
              <span class="w-6 h-6 rounded-md bg-slate-100 text-slate-900 flex items-center justify-center shrink-0 border border-slate-200">
                <i data-lucide="table" class="w-3.5 h-3.5"></i>
              </span>
              <span>{vip_f5}</span>
            </li>
          </ul>
        </div>

        <button onclick="openQrisModal('{vip_name}', 149000)"
          class="w-full py-2.5 px-4 bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold rounded-xl shadow-xs transition flex items-center justify-center gap-2 cursor-pointer mt-auto">
          <i data-lucide="credit-card" class="w-4 h-4"></i>
          <span>{vip_btn}</span>
        </button>
      </div>

    </div>
  </main>

  <!-- MODAL PEMBAYARAN TRANSFER BANK MANUAL -->
  <div id="modal-qris" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-slate-900/65 backdrop-blur-sm p-4 overflow-y-auto">
    <div class="bg-white border border-slate-200 rounded-2xl max-w-[440px] w-full p-6 shadow-2xl relative text-left">
      <!-- Header -->
      <div class="flex items-start justify-between gap-3 mb-3.5">
        <div>
          <div class="inline-flex items-center gap-1.5 text-[11px] font-bold text-sky-700 bg-sky-50 border border-sky-200 px-2 py-0.5 rounded-full mb-1">
            <span>{modal_verified_chip}</span>
          </div>
          <h3 class="text-lg font-extrabold text-slate-900 leading-snug" id="qris-plan">Gold Standar</h3>
          <p class="text-xs text-slate-500">{modal_inv_lbl} <span id="qris-invoice" class="font-mono font-bold text-slate-800">INV-...</span></p>
        </div>
        <button onclick="closeQrisModal()" class="w-8 h-8 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-500 hover:text-slate-800 flex items-center justify-center transition cursor-pointer shrink-0">
          <i data-lucide="x" class="w-4 h-4"></i>
        </button>
      </div>

      <!-- Inline Status / Info Alert -->
      <div id="qris-status-banner" class="hidden mb-3 p-2.5 rounded-xl text-xs font-medium leading-snug"></div>

      <!-- Hero Total Transfer Box -->
      <div class="bg-slate-50 border border-slate-200 rounded-xl p-3.5 mb-3.5">
        <div class="flex items-center justify-between mb-1.5">
          <span class="text-[11px] font-extrabold text-slate-500 tracking-wider uppercase">{modal_hero_lbl}</span>
          <span class="text-[11px] font-semibold text-emerald-700 bg-emerald-100 border border-emerald-200 px-2 py-0.5 rounded-md">
            {modal_code_lbl} <strong id="qris-code">+Rp ...</strong>
          </span>
        </div>
        <div class="flex items-center justify-between gap-3">
          <div class="text-2xl font-extrabold text-slate-900 tracking-tight tabular-nums" id="qris-total">Rp 49.000</div>
          <button type="button" onclick="copyAmount(this)" class="inline-flex items-center gap-1.5 bg-white border border-slate-300 hover:border-slate-400 text-slate-800 text-xs font-bold px-2.5 py-1.5 rounded-lg shadow-2xs hover:bg-slate-50 transition cursor-pointer shrink-0">
            <i data-lucide="copy" class="w-3.5 h-3.5 text-blue-600"></i>
            <span>{modal_copy_amt}</span>
          </button>
        </div>
        <div class="mt-2.5 p-2 bg-amber-50 border border-amber-200 rounded-lg text-[11px] text-amber-800 flex items-center gap-2 leading-tight">
          <i data-lucide="alert-triangle" class="w-3.5 h-3.5 text-amber-600 shrink-0"></i>
          <span>{modal_warn}</span>
        </div>
      </div>

      <!-- Destination Bank Account (BCA) -->
      <div class="text-[11px] font-extrabold text-slate-500 tracking-wider uppercase mb-1.5">{modal_select_lbl}</div>

      <!-- Bank Detail Card -->
      <div class="bg-white border border-slate-200 rounded-xl p-3 mb-3">
        <div class="flex items-center justify-between gap-2">
          <div>
            <div class="flex items-center gap-1.5 mb-0.5">
              <span class="text-[10px] font-extrabold px-1.5 py-0.5 rounded bg-[#5B4DFB] text-white">BCA</span>
              <span class="text-[11px] font-bold text-slate-500" id="pricing-bank-name">Bank Central Asia (BCA)</span>
            </div>
            <div class="text-lg font-extrabold text-slate-900 tracking-wider font-mono" id="pricing-bank-acc">5500 598 931</div>
          </div>
          <button type="button" onclick="copyCurrentPricingBank(this)" class="inline-flex items-center gap-1.5 bg-slate-50 border border-slate-300 hover:border-slate-400 text-slate-800 text-xs font-bold px-2.5 py-1.5 rounded-lg shadow-2xs hover:bg-slate-100 transition cursor-pointer shrink-0">
            <i data-lucide="copy" class="w-3.5 h-3.5 text-blue-600"></i>
            <span>{modal_copy_acc}</span>
          </button>
        </div>
        <div class="flex items-center gap-1.5 text-[11px] text-slate-600 mt-2 pt-2 border-t border-dashed border-slate-200">
          <i data-lucide="check-circle-2" class="w-3.5 h-3.5 text-emerald-600 shrink-0"></i>
          <span>{modal_holder}</span>
        </div>
      </div>

      <!-- Steps Box -->
      <div class="bg-slate-50 border border-slate-200 rounded-xl p-2.5 mb-3.5 space-y-1.5 text-[11px] text-slate-600">
        <div class="flex items-start gap-2">
          <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-700 font-extrabold text-[9px] flex items-center justify-center shrink-0 mt-0.5">1</span>
          <span>{modal_step1}</span>
        </div>
        <div class="flex items-start gap-2">
          <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-700 font-extrabold text-[9px] flex items-center justify-center shrink-0 mt-0.5">2</span>
          <span>{modal_step2}</span>
        </div>
        <div class="flex items-start gap-2">
          <span class="w-4 h-4 rounded-full bg-slate-200 text-slate-700 font-extrabold text-[9px] flex items-center justify-center shrink-0 mt-0.5">3</span>
          <span>{modal_step3}</span>
        </div>
      </div>

      <!-- WhatsApp CTA -->
      <div class="space-y-1.5">
        <a id="btn-wa-confirm" href="#" target="_blank"
          class="w-full py-3 px-4 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs rounded-xl flex items-center justify-center gap-2 shadow-xs transition cursor-pointer">
          <svg class="w-4 h-4 fill-current" viewBox="0 0 24 24"><path d="M12.031 6.172c-3.181 0-5.767 2.586-5.768 5.766-.001 1.298.38 2.27 1.019 3.287l-.582 2.128 2.182-.573c.978.58 1.911.928 3.145.929 3.178 0 5.767-2.587 5.768-5.766.001-3.187-2.575-5.77-5.764-5.771zm3.392 8.244c-.144.405-.837.774-1.17.824-.299.045-.677.063-1.092-.069-.252-.08-.575-.187-.988-.365-1.739-.751-2.874-2.502-2.961-2.617-.087-.116-.708-.94-.708-1.793s.448-1.273.607-1.446c.159-.173.346-.217.462-.217l.332.007c.106.005.249-.04.39.298.144.347.491 1.2.534 1.287.043.087.072.188.014.304-.058.116-.087.188-.173.289l-.26.304c-.087.086-.177.18-.076.354.101.174.449.741.964 1.201.662.591 1.221.774 1.394.86.173.086.275.072.376-.043.101-.116.433-.506.549-.68.116-.173.231-.145.39-.087s1.011.477 1.184.564.289.13.332.202c.045.072.045.419-.099.824z"/></svg>
          <span>{modal_wa_btn}</span>
        </a>
        <p class="text-[11px] text-center text-slate-500">
          {modal_wa_hint}
        </p>
      </div>
    </div>
  </div>

  <!-- FOOTER -->
  <footer class="border-t border-gray-200 py-6 text-center text-xs text-gray-500">
    <p>© 2026 Karivio. Autonomous Job Application Platform Indonesia.</p>
  </footer>

  <script>
    lucide.createIcons();

    let currentOrder = null;
    let currentPricingBank = 'bca';

    const pricingBanks = {{
      bca: {{
        name: 'Bank Central Asia (BCA)',
        number: '5500 598 931',
        raw: '5500598931'
      }}
    }};

    function switchPricingBank(key) {{
      currentPricingBank = 'bca';
      const b = pricingBanks.bca;
      document.getElementById('pricing-bank-name').innerText = b.name;
      document.getElementById('pricing-bank-acc').innerText = b.number;
    }}

    function copyToClipboard(text, btn, successLabel) {{
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(text);
      }} else {{
        var ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }}
      var oldHtml = btn.innerHTML;
      btn.innerHTML = '<span class="text-emerald-600 font-bold">✓ ' + successLabel + '</span>';
      setTimeout(function() {{ btn.innerHTML = oldHtml; }}, 2000);
    }}

    function copyCurrentPricingBank(btn) {{
      const b = pricingBanks[currentPricingBank] || pricingBanks.bca;
      copyToClipboard(b.raw, btn, '{"Copied" if is_en else "Disalin"}');
    }}

    function copyAmount(btn) {{
      const val = (currentOrder && currentOrder.total_amount) ? String(currentOrder.total_amount) : '49000';
      copyToClipboard(val, btn, '{"Copied" if is_en else "Disalin"}');
    }}

    function copyRekening(text, btn) {{
      copyToClipboard(text, btn, '{"Copied" if is_en else "Disalin"}');
    }}

    async function openQrisModal(planName, amount) {{
      // Wajib login dulu sebelum bisa checkout / melihat rekening pembayaran
      const isEn = {'true' if is_en else 'false'};
      try {{
        const meRes = await fetch('/api/auth/me', {{ credentials: 'include' }});
        const meData = meRes.ok ? await meRes.json() : null;
        if (!meData || !meData.authenticated) {{
          const nextUrl = (isEn ? '/en/pricing?plan=' : '/pricing?plan=') + encodeURIComponent(planName);
          window.location.href = (isEn ? '/en/login?next=' : '/login?next=') + encodeURIComponent(nextUrl);
          return;
        }}
      }} catch (_) {{
        const nextUrl = (isEn ? '/en/pricing?plan=' : '/pricing?plan=') + encodeURIComponent(planName);
        window.location.href = (isEn ? '/en/login?next=' : '/login?next=') + encodeURIComponent(nextUrl);
        return;
      }}

      const modal = document.getElementById('modal-qris');
      const banner = document.getElementById('qris-status-banner');
      if (banner) {{
        banner.classList.add('hidden');
        banner.innerHTML = '';
      }}
      modal.classList.remove('hidden');
      switchPricingBank('bca');

      // Prefill immediately with accurate selected plan & BCA WhatsApp Web link
      const fallbackCode = 100 + Math.floor(Math.random() * 899);
      const fallbackTotal = Number(amount || 49000) + fallbackCode;
      const fallbackInv = 'INV-' + new Date().toISOString().slice(0, 10).replace(/-/g, '') + '-' + fallbackCode;
      const fallbackWaMsg = isEn
        ? ('Hello Karivio Admin, I would like to confirm payment for ' + planName + ' Plan (Invoice: ' + fallbackInv + ', Total Transfer: Rp ' + fallbackTotal.toLocaleString('id-ID') + ' to BCA 5500598931 a.n. Jafar Rohmadi).')
        : ('Halo Admin Karivio, saya ingin konfirmasi pembayaran Paket ' + planName + ' (Invoice: ' + fallbackInv + ', Total Transfer: Rp ' + fallbackTotal.toLocaleString('id-ID') + ' ke BCA 5500598931 a.n. Jafar Rohmadi).');
      const fallbackWaUrl = 'https://web.whatsapp.com/send?phone=' + ('62857' + '17361403') + '&text=' + encodeURIComponent(fallbackWaMsg);

      currentOrder = {{ invoice_no: fallbackInv, plan_name: planName, unique_code: fallbackCode, total_amount: fallbackTotal, wa_link: fallbackWaUrl }};
      document.getElementById('qris-invoice').innerText = fallbackInv;
      document.getElementById('qris-plan').innerText = isEn ? (planName + ' Plan') : ('Paket ' + planName);
      document.getElementById('qris-code').innerText = '+Rp ' + fallbackCode;
      document.getElementById('qris-total').innerText = 'Rp ' + fallbackTotal.toLocaleString('id-ID');
      document.getElementById('btn-wa-confirm').href = fallbackWaUrl;

      try {{
        const res = await fetch('/api/payments/create', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{ plan_name: planName, amount: amount }})
        }});
        const data = await res.json().catch(function() {{ return {{}}; }});
        if (res.ok && data.status === 'success' && data.order) {{
          const order = data.order;
          currentOrder = order;
          document.getElementById('qris-invoice').innerText = order.invoice_no;
          document.getElementById('qris-plan').innerText = isEn ? (order.plan_name + ' Plan') : ('Paket ' + order.plan_name);
          document.getElementById('qris-code').innerText = '+Rp ' + order.unique_code;
          document.getElementById('qris-total').innerText = 'Rp ' + order.total_amount.toLocaleString('id-ID');
          document.getElementById('btn-wa-confirm').href = order.wa_link;
        }} else if (res.status === 401 && banner) {{
          banner.className = 'mb-3 p-2.5 rounded-xl text-xs font-medium leading-snug bg-indigo-50 border border-indigo-200 text-indigo-900';
          banner.innerHTML = isEn
            ? 'Not signed in yet — you can transfer &amp; confirm directly via WhatsApp Admin below, or <a href="/login" class="underline font-bold">Sign In</a> to auto-track your invoice.'
            : 'Belum login — Anda tetap bisa langsung transfer &amp; konfirmasi via WhatsApp Admin di bawah, atau <a href="/login" class="underline font-bold">Masuk</a> agar invoice tercatat otomatis.';
          banner.classList.remove('hidden');
        }} else if (!res.ok && data.detail && banner) {{
          banner.className = 'mb-3 p-2.5 rounded-xl text-xs font-medium leading-snug bg-amber-50 border border-amber-200 text-amber-900';
          banner.innerText = data.detail;
          banner.classList.remove('hidden');
        }}
      }} catch (e) {{
        console.error(e);
      }}
      lucide.createIcons();
    }}

    function closeQrisModal() {{
      document.getElementById('modal-qris').classList.add('hidden');
    }}

    // Backward-compatible alias
    window.openPaymentModal = openQrisModal;
    window.closePaymentModal = closeQrisModal;

    (function() {{
      var params = new URLSearchParams(window.location.search);
      var plan = (params.get('plan') || '').toLowerCase();
      if (plan === 'gold') openQrisModal('Gold', 49000);
      else if (plan === 'platinum') openQrisModal('Platinum', 99000);
      else if (plan === 'vip') openQrisModal('VIP', 149000);
    }})();

    function toggleLandingMenu(force) {{
      var d = document.getElementById('mobileNavDropdown');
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


def render_forgot_password_page() -> str:
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Lupa Kata Sandi — Karivio</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'%3E%3Crect width='36' height='36' rx='10' fill='%235B4DFB'/%3E%3Cpath d='M11 9v18M24 10l-9 8 9 9M19 10h5v5' fill='none' stroke='%23fff' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    * {{ font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
    body {{ background: #F8F9FC; color: #111827; }}
    .auth-card {{ background: #fff; border: 1px solid #ECEEF5; box-shadow: 0 20px 50px -24px rgba(17,24,39,0.14); }}
  </style>
</head>
<body class="min-h-screen flex flex-col justify-center items-center p-4">
  <div class="w-full max-w-[420px]">
    <div class="mb-4 flex items-center justify-between">
      <a href="/login" class="inline-flex items-center gap-1.5 text-xs font-bold text-[#4B5563] hover:text-[#111827] bg-white border border-[#ECEEF5] px-3 py-1.5 rounded-full shadow-2xs transition">&larr; Kembali ke Masuk</a>
      <a href="/" class="text-xs font-extrabold text-[#5B4DFB]">Karivio</a>
    </div>
    <div class="auth-card rounded-3xl p-7 sm:p-8">
      <h1 class="text-xl font-extrabold text-[#111827] tracking-tight">Reset Kata Sandi</h1>
      <p class="text-xs text-[#6B7280] mt-1 mb-5">Masukkan email akun Karivio Anda untuk mendapatkan tautan reset sandi (berlaku 30 menit).</p>
      <div id="fp-msg" class="hidden mb-4 p-3 rounded-xl text-xs font-medium"></div>
      <form onsubmit="submitForgot(event)" class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-[#374151] mb-1.5">Alamat Email</label>
          <input type="email" id="fp-email" required placeholder="Masukkan alamat email Anda" class="w-full px-3.5 py-2.5 rounded-xl border border-[#DCE1EE] text-xs focus:border-[#5B4DFB] focus:outline-none">
        </div>
        <button type="submit" id="fp-btn" class="w-full py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold text-xs rounded-xl transition cursor-pointer">
          Kirim Tautan Reset Sandi
        </button>
      </form>
    </div>
  </div>
  <script>
    async function submitForgot(e) {{
      e.preventDefault();
      const email = document.getElementById('fp-email').value.trim();
      const btn = document.getElementById('fp-btn');
      const box = document.getElementById('fp-msg');
      btn.disabled = true; btn.innerText = 'Memproses...';
      try {{
        const res = await fetch('/api/auth/forgot-password', {{
          method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify({{ email }})
        }});
        const d = await res.json();
        if (res.ok) {{
          box.className = 'mb-4 p-3 rounded-xl text-xs font-medium bg-emerald-50 border border-emerald-200 text-emerald-800';
          box.innerHTML = d.message + (d.dev_reset_url ? '<div class="mt-2 pt-2 border-t border-emerald-200"><a href="' + d.dev_reset_url + '" class="font-extrabold text-[#5B4DFB] underline">Buka Tautan Reset Sekarang &rarr;</a></div>' : '');
        }} else {{
          box.className = 'mb-4 p-3 rounded-xl text-xs font-medium bg-red-50 border border-red-200 text-red-700';
          box.innerText = d.detail || 'Gagal memproses permintaan.';
        }}
        box.classList.remove('hidden');
      }} finally {{
        btn.disabled = false; btn.innerText = 'Kirim Tautan Reset Sandi';
      }}
    }}
  </script>
</body>
</html>"""


def render_reset_password_page(token: str = "") -> str:
    safe_tok = token.replace('"', "").replace("<", "").replace(">", "")
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Buat Kata Sandi Baru — Karivio</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'%3E%3Crect width='36' height='36' rx='10' fill='%235B4DFB'/%3E%3Cpath d='M11 9v18M24 10l-9 8 9 9M19 10h5v5' fill='none' stroke='%23fff' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    * {{ font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
    body {{ background: #F8F9FC; color: #111827; }}
    .auth-card {{ background: #fff; border: 1px solid #ECEEF5; box-shadow: 0 20px 50px -24px rgba(17,24,39,0.14); }}
  </style>
</head>
<body class="min-h-screen flex flex-col justify-center items-center p-4">
  <div class="w-full max-w-[420px]">
    <div class="mb-4 flex items-center justify-between">
      <a href="/login" class="inline-flex items-center gap-1.5 text-xs font-bold text-[#4B5563] hover:text-[#111827] bg-white border border-[#ECEEF5] px-3 py-1.5 rounded-full shadow-2xs transition">&larr; Masuk</a>
      <a href="/" class="text-xs font-extrabold text-[#5B4DFB]">Karivio</a>
    </div>
    <div class="auth-card rounded-3xl p-7 sm:p-8">
      <h1 class="text-xl font-extrabold text-[#111827] tracking-tight">Buat Kata Sandi Baru</h1>
      <p class="text-xs text-[#6B7280] mt-1 mb-5">Masukkan kata sandi baru minimal 6 karakter. Seluruh sesi login lama akan dicabut otomatis.</p>
      <div id="rp-msg" class="hidden mb-4 p-3 rounded-xl text-xs font-medium"></div>
      <form onsubmit="submitReset(event)" class="space-y-4">
        <input type="hidden" id="rp-token" value="{safe_tok}">
        <div>
          <label class="block text-xs font-bold text-[#374151] mb-1.5">Kata Sandi Baru</label>
          <input type="password" id="rp-pass1" required minlength="6" placeholder="Minimal 6 karakter" class="w-full px-3.5 py-2.5 rounded-xl border border-[#DCE1EE] text-xs focus:border-[#5B4DFB] focus:outline-none">
        </div>
        <div>
          <label class="block text-xs font-bold text-[#374151] mb-1.5">Ulangi Kata Sandi Baru</label>
          <input type="password" id="rp-pass2" required minlength="6" placeholder="Ketik ulang kata sandi baru" class="w-full px-3.5 py-2.5 rounded-xl border border-[#DCE1EE] text-xs focus:border-[#5B4DFB] focus:outline-none">
        </div>
        <button type="submit" id="rp-btn" class="w-full py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold text-xs rounded-xl transition cursor-pointer">
          Simpan Kata Sandi Baru
        </button>
      </form>
    </div>
  </div>
  <script>
    async function submitReset(e) {{
      e.preventDefault();
      const token = document.getElementById('rp-token').value.trim();
      const p1 = document.getElementById('rp-pass1').value;
      const p2 = document.getElementById('rp-pass2').value;
      const box = document.getElementById('rp-msg');
      if (p1 !== p2) {{
        box.className = 'mb-4 p-3 rounded-xl text-xs font-medium bg-red-50 border border-red-200 text-red-700';
        box.innerText = 'Konfirmasi kata sandi tidak cocok.';
        box.classList.remove('hidden');
        return;
      }}
      const btn = document.getElementById('rp-btn');
      btn.disabled = true; btn.innerText = 'Menyimpan...';
      try {{
        const res = await fetch('/api/auth/reset-password', {{
          method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify({{ token, new_password: p1 }})
        }});
        const d = await res.json();
        if (res.ok) {{
          box.className = 'mb-4 p-3 rounded-xl text-xs font-medium bg-emerald-50 border border-emerald-200 text-emerald-800';
          box.innerHTML = d.message + ' <a href="/login" class="font-extrabold text-[#5B4DFB] underline">Masuk sekarang &rarr;</a>';
        }} else {{
          box.className = 'mb-4 p-3 rounded-xl text-xs font-medium bg-red-50 border border-red-200 text-red-700';
          box.innerText = d.detail || 'Gagal mereset kata sandi.';
        }}
        box.classList.remove('hidden');
      }} finally {{
        btn.disabled = false; btn.innerText = 'Simpan Kata Sandi Baru';
      }}
    }}
  </script>
</body>
</html>"""
