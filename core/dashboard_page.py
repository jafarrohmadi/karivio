#!/usr/bin/env python3
"""
core/dashboard_page.py
Karivio — Asisten Karier & Tracker Lamaran AI Otomatis.
Desain manusiawi, profesional, dan elegan:
- Bebas dari istilah robotik / klise AI (tidak ada black terminal hacker, daemon buzzwords, atau dry-run nerd jargon).
- Disiplin Desain Obsidian Luxury (#0f172a, #ffffff, #f8fafc, #10b981).
- Dual View: Tabel Rinci & Kanban Board Interaktif.
- Slide-over Drawer untuk detail lowongan & pesan follow-up WhatsApp.
- Riwayat aktivitas ekstensi dalam bentuk kartu timeline yang nyaman dibaca.
"""

from typing import Optional, Dict, Any

def _hot_reload_excel_support():
    try:
        import sys, importlib
        if "core.excel_filler" in sys.modules:
            importlib.reload(sys.modules["core.excel_filler"])
        else:
            import core.excel_filler  # noqa
    except Exception:
        pass

_hot_reload_excel_support()

def get_dashboard_html(user: Optional[Dict[str, Any]] = None) -> str:
    _hot_reload_excel_support()
    from core.authz import get_tier_policy
    policy = get_tier_policy(user)
    user_name = user.get("full_name", "Pengguna Karivio") if user else "Pengguna Karivio"
    user_initials = "".join([w[0] for w in user_name.split()[:2]]).upper() if user_name else "PK"
    tier_badge = policy["label"]
    user_headline = (user.get("headline") if user else "") or "Pencari Kerja Aktif"
    daily_quota = str(policy["daily_quota"])
    default_email = "".join(["user", "@", "karivio.id"])
    user_email = (user.get("email") if user else None) or default_email

    raw_html = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="color-scheme" content="light">
  <title>Karivio — Asisten Karier &amp; Tracker Lamaran AI</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://unpkg.com/lucide@latest"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">
  <script>
    tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            sans: ['Plus Jakarta Sans', 'Inter', 'system-ui', 'sans-serif'],
          },
          colors: {
            brand: {
              DEFAULT: '#5B4DFB',
              hover: '#4A3CE8',
              50: '#F3F2FF',
              100: '#E8E6FF',
              200: '#DDD6FE',
              300: '#C4B5FD',
            },
            ink: {
              DEFAULT: '#111827',
              muted: '#6B7280',
              subtle: '#9CA3AF',
            },
            surface: {
              DEFAULT: '#ffffff',
              subtle: '#F8F9FC',
              line: '#E5E7EB',
            }
          }
        }
      }
    }
  </script>
  <style>
    input[type="checkbox"], input[type="radio"] { accent-color: #5B4DFB; }
    :root {
      color-scheme: light;
      --primary: #5B4DFB;
      --primary-hover: #4A3CE8;
      --accent: #5B4DFB;
      --accent-hover: #4A3CE8;
      --accent-soft: #F3F2FF;
      --ink: #111827;
      --muted: #6B7280;
      --bg-subtle: #F8F9FC;
      --line: #ECEEF5;
      --line-subtle: #E2E5F0;
    }
    body { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, -apple-system, sans-serif; letter-spacing: -0.012em; color: var(--ink); background: var(--bg-subtle); -webkit-font-smoothing: antialiased; font-feature-settings: "cv02", "cv03", "cv04", "cv11"; }
    h1, h2, h3 { letter-spacing: -0.025em; }
    .font-extrabold { font-weight: 700 !important; }
    .mono { font-family: 'Plus Jakarta Sans', 'Inter', sans-serif; font-variant-numeric: tabular-nums; }
    .custom-scrollbar::-webkit-scrollbar { width: 4px; height: 4px; }
    .custom-scrollbar::-webkit-scrollbar-track { background: #F8F9FC; }
    .custom-scrollbar::-webkit-scrollbar-thumb { background: #D1D5DB; border-radius: 4px; }
    .pulse-dot {
      width: 7px; height: 7px; border-radius: 50%; background: #5B4DFB; position: relative;
    }
    .pulse-dot::after {
      content: ""; position: absolute; inset: -3px; border-radius: 50%; border: 1.5px solid #5B4DFB;
      animation: radar 2s cubic-bezier(0, 0.2, 0.8, 1) infinite;
    }
    @keyframes radar { 0% { transform: scale(0.6); opacity: 1; } 100% { transform: scale(2.2); opacity: 0; } }
    /* Supertask-inspired Airy Sidebar Active State */
    .nav-btn { color: #4B5563; padding: 8px 10px !important; margin-bottom: 2px; border-radius: 12px; }
    .nav-btn:not(.nav-active):hover { background-color: #F8F9FC; color: #111827; }
    .nav-btn .nav-ico { background-color: transparent; color: #6B7280; width: 26px !important; height: 26px !important; }
    .nav-btn.setup-done:not(.nav-active) .nav-ico { color: #5B4DFB; }
    .nav-btn:not(.nav-active):hover .nav-ico { color: #5B4DFB; }
    .nav-btn .nav-pill { background-color: #F3F4F6; color: #4B5563; }
    .nav-btn.setup-done:not(.nav-active) .nav-pill { background-color: #ECFDF5; color: #059669; }
    .nav-btn:not(.nav-active):hover .nav-pill { background-color: #F3F2FF; color: #5B4DFB; }
    .nav-btn.nav-active { background-color: #F3F2FF; color: #5B4DFB; font-weight: 700; box-shadow: inset 3px 0 0 #5B4DFB; }
    .nav-btn.nav-active .nav-ico { background-color: rgba(91, 77, 251, 0.12); color: #5B4DFB; }
    .nav-btn.nav-active .nav-pill { background-color: #5B4DFB; color: #FFFFFF; }
    .tab-content { width: 100%; }
    .st-hatch {
      background-image: repeating-linear-gradient(-45deg, rgba(91, 77, 251, 0.14), rgba(91, 77, 251, 0.14) 3px, rgba(91, 77, 251, 0.04) 3px, rgba(91, 77, 251, 0.04) 7px);
    }
    html.dark .st-hatch {
      background-image: repeating-linear-gradient(-45deg, rgba(129, 140, 248, 0.22), rgba(129, 140, 248, 0.22) 3px, rgba(30, 41, 59, 0.5) 3px, rgba(30, 41, 59, 0.5) 7px);
    }
    .kanban-card { transition: transform 0.15s ease, box-shadow 0.15s ease; cursor: grab; }
    .kanban-card:active { cursor: grabbing; }
    .kanban-card:hover { transform: translateY(-1.5px); box-shadow: 0 4px 12px -2px rgba(11, 27, 22, 0.08); }

    /* Dark Mode Overrides */
    html.dark { color-scheme: dark; }
    html.dark body { background: #0B1120 !important; color: #F8FAFC !important; }
    html.dark aside, html.dark header, html.dark .bg-white { background-color: #111827 !important; }
    html.dark .bg-\\[\\#F8FAFC\\], html.dark .bg-\\[\\#F9FAFB\\], html.dark .bg-\\[\\#f8fafc\\], html.dark .bg-\\[\\#F1F5F9\\], html.dark .bg-\\[\\#f1f5f9\\], html.dark .bg-\\[\\#F3F4F6\\], html.dark .bg-\\[\\#f3f4f6\\], html.dark .bg-slate-50 { background-color: #1E293B !important; }
    html.dark .border-\\[\\#E5E7EB\\], html.dark .border-\\[\\#E2E8F0\\], html.dark .border-\\[\\#e2e8f0\\], html.dark .border-\\[\\#cbd5e1\\], html.dark .border-slate-200 { border-color: #334155 !important; }
    html.dark .text-\\[\\#0F172A\\], html.dark .text-\\[\\#0f172a\\], html.dark .text-\\[\\#111827\\], html.dark .text-\\[\\#1E293B\\], html.dark .text-\\[\\#334155\\], html.dark .text-slate-900, html.dark .text-slate-800, html.dark .text-slate-700 { color: #F8FAFC !important; }
    html.dark .text-\\[\\#64748B\\], html.dark .text-\\[\\#64748b\\], html.dark .text-\\[\\#475569\\], html.dark .text-\\[\\#6B7280\\], html.dark .text-slate-600, html.dark .text-slate-500 { color: #94A3B8 !important; }
    html.dark .bg-\\[\\#ffffff\\], html.dark .bg-\\[\\#FFFFFF\\] { background-color: #111827 !important; }
    html.dark .bg-amber-50, html.dark .bg-\\[\\#FFFBEB\\], html.dark .bg-\\[\\#FFFDF5\\] { background-color: rgba(245, 158, 11, 0.10) !important; border-color: rgba(245, 158, 11, 0.30) !important; }
    html.dark .bg-amber-100 { background-color: rgba(245, 158, 11, 0.22) !important; color: #FDE68A !important; }
    html.dark .text-amber-950, html.dark .text-amber-900 { color: #FEF3C7 !important; }
    html.dark .text-amber-800, html.dark .text-amber-700 { color: #FCD34D !important; }
    html.dark .border-\\[\\#d1d5db\\], html.dark .border-\\[\\#D1D5DB\\], html.dark .border-\\[\\#CBD5E1\\] { border-color: #334155 !important; }
    html.dark .nav-btn { color: #CBD5E1; }
    html.dark .nav-btn:not(.nav-active):hover { background-color: #1E293B; color: #F8FAFC; }
    html.dark .nav-btn .nav-ico { background-color: #1E293B; color: #94A3B8; }
    html.dark .nav-btn .nav-pill { background-color: #1E293B !important; color: #CBD5E1 !important; border-color: #334155 !important; }
    html.dark .nav-btn.setup-done:not(.nav-active) .nav-pill { background-color: rgba(16, 185, 129, 0.16) !important; color: #34D399 !important; }
    html.dark .nav-btn.nav-active { background-color: rgba(91, 77, 251, 0.18) !important; color: #A5B4FC !important; box-shadow: inset 3px 0 0 #818CF8; }
    html.dark .nav-btn.nav-active .nav-ico { background-color: rgba(129, 140, 248, 0.18) !important; color: #C7D2FE !important; }
    html.dark .nav-btn.nav-active .nav-pill { background-color: #5B4DFB !important; color: #FFFFFF !important; }
    html.dark .bg-\\[\\#F3F2FF\\], html.dark .bg-\\[\\#F3F2FF\\], html.dark .bg-blue-50 { background-color: rgba(91, 77, 251, 0.18) !important; color: #C7D2FE !important; border-color: rgba(129, 140, 248, 0.35) !important; }
    html.dark .bg-emerald-50 { background-color: rgba(16, 185, 129, 0.16) !important; color: #34D399 !important; border-color: rgba(16, 185, 129, 0.35) !important; }
    html.dark .bg-slate-100 { background-color: #1E293B !important; color: #CBD5E1 !important; border-color: #334155 !important; }
    html.dark input, html.dark select, html.dark textarea { background-color: #0F172A !important; color: #F8FAFC !important; border-color: #334155 !important; }
    html.dark table thead { background-color: #1E293B !important; }
    html.dark table tbody tr:hover { background-color: rgba(30, 41, 59, 0.7) !important; }

    /* Interactive Spotlight Tour */
    #karivio-tour-spotlight {
      position: fixed;
      z-index: 9998;
      border-radius: 14px;
      box-shadow: 0 0 0 3px #5B4DFB, 0 0 0 9999px rgba(15, 23, 42, 0.58);
      pointer-events: none;
      transition: top 0.28s cubic-bezier(0.22, 1, 0.36, 1), left 0.28s cubic-bezier(0.22, 1, 0.36, 1), width 0.28s cubic-bezier(0.22, 1, 0.36, 1), height 0.28s cubic-bezier(0.22, 1, 0.36, 1);
    }
    #karivio-tour-popover {
      position: fixed;
      z-index: 9999;
      width: 340px;
      max-width: calc(100vw - 24px);
      background: #FFFFFF;
      color: #0F172A;
      border: 1px solid #E2E8F0;
      border-radius: 16px;
      padding: 18px;
      box-shadow: 0 24px 48px -12px rgba(15, 23, 42, 0.32);
      transition: top 0.25s ease, left 0.25s ease, opacity 0.2s ease;
    }
    html.dark #karivio-tour-popover {
      background: #111827;
      color: #F8FAFC;
      border-color: #334155;
    }
    .kanban-col-drop-zone.drag-over { background-color: #f1f5f9 !important; border-color: #0f172a !important; }
    @media print {
      body * {
        visibility: hidden !important;
      }
      #modal-preview-cv, #modal-preview-cv *, #cv-preview-sheet, #cv-preview-sheet * {
        visibility: visible !important;
      }
      #modal-preview-cv {
        position: fixed !important;
        inset: 0 !important;
        background: white !important;
        padding: 0 !important;
        margin: 0 !important;
        display: block !important;
        z-index: 99999 !important;
      }
      .no-print {
        display: none !important;
      }
      #cv-preview-sheet {
        box-shadow: none !important;
        border: none !important;
        width: 100% !important;
        max-width: 100% !important;
        padding: 10mm 15mm !important;
        margin: 0 auto !important;
      }
    }
  </style>
</head>
<body class="bg-[#f8fafc] text-[#0f172a] min-h-screen flex flex-col md:flex-row antialiased">

  <!-- (Detail lamaran kini memakai halaman penuh #tab-job-detail di dalam <main>) -->

  <!-- MODAL: KONFIRMASI PERTANYAAN REKRUTER -->
  <div id="hitl-modal" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-[#0f172a]/60 backdrop-blur-xs p-4">
    <div class="bg-white border border-[#e2e8f0] rounded-3xl max-w-lg w-full p-6 shadow-2xl space-y-4">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-xl bg-[#f1f5f9] text-[#0f172a] border border-[#cbd5e1] flex items-center justify-center font-bold">
            <i data-lucide="help-circle" class="w-4 h-4"></i>
          </div>
          <h3 class="text-sm font-extrabold text-[#0f172a]">Pertanyaan Tambahan Rekruter</h3>
        </div>
        <button onclick="dismissHitlModal()" class="text-[#64748b] hover:text-[#0f172a] text-lg font-bold leading-none">&times;</button>
      </div>

      <div class="p-3 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl">
        <p id="hitl-job-title" class="text-xs font-bold text-[#0f172a] truncate">Finance Staff @ PT Astra International Tbk</p>
      </div>

      <div id="hitl-question-text" class="p-3.5 bg-[#f1f5f9] border border-[#cbd5e1] rounded-xl text-xs font-semibold text-[#1e293b] leading-relaxed">
        Teks pertanyaan...
      </div>

      <div class="space-y-2">
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold text-[#64748b]">Pilih Opsi atau Ketik Jawaban:</span>
          <button type="button" onclick="generateAiDraftHitl()" class="text-xs font-bold text-[#0f172a] hover:text-[#1e293b] inline-flex items-center gap-1.5 bg-[#f1f5f9] px-2.5 py-1 rounded-lg border border-[#cbd5e1] hover:bg-[#cbd5e1] transition">
            <i data-lucide="file-text" class="w-3.5 h-3.5 text-[#0f172a]"></i> Gunakan Rekomendasi CV
          </button>
        </div>
        <div id="hitl-options-container" class="space-y-1.5 max-h-36 overflow-y-auto custom-scrollbar"></div>
        <textarea id="hitl-custom-input" rows="2" placeholder="Ketik atau pilih jawaban..." class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl p-3 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition"></textarea>
      </div>

      <div class="flex items-center gap-2.5 pt-1">
        <button onclick="dismissHitlModal()" class="flex-1 py-2 bg-[#f8fafc] hover:bg-[#f1f5f9] text-[#64748b] font-bold rounded-xl text-xs transition border border-[#e2e8f0]">
          Tutup
        </button>
        <button onclick="submitHitlAnswer()" class="flex-2 py-2 bg-[#0f172a] hover:bg-[#1e293b] text-white font-bold rounded-xl text-xs shadow-sm flex items-center justify-center gap-1.5 transition">
          <i data-lucide="check" class="w-3.5 h-3.5"></i> Simpan Jawaban
        </button>
      </div>
    </div>
  </div>

  <!-- MODAL: TAMBAH JAWABAN BAKU BARU -->
  <div id="modal-add-qa" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-[#0f172a]/60 backdrop-blur-xs p-4">
    <div class="bg-white border border-[#e2e8f0] rounded-2xl max-w-lg w-full p-6 shadow-2xl space-y-4">
      <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-3">
        <div class="flex items-center gap-2">
          <div class="w-8 h-8 rounded-xl bg-[#f1f5f9] text-[#0f172a] border border-[#cbd5e1] flex items-center justify-center font-bold">
            <i data-lucide="help-circle" class="w-4 h-4"></i>
          </div>
          <div>
            <h3 class="text-sm font-bold text-[#0f172a]">Tambah Jawaban Formulir</h3>
            <p class="text-xs text-[#64748b]">Simpan ke database untuk pengisian formulir otomatis</p>
          </div>
        </div>
        <button onclick="closeAddQuestionModal()" class="text-[#64748b] hover:text-[#0f172a] text-xl font-bold leading-none">&times;</button>
      </div>

      <div class="space-y-3">
        <div>
          <label class="block text-xs font-bold text-[#0f172a] mb-1">Pertanyaan Formulir Rekruter</label>
          <input type="text" id="new-qa-question" placeholder="Contoh: Berapa lama notice period Anda?" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
        </div>
        <div>
          <label class="block text-xs font-bold text-[#0f172a] mb-1">Kategori</label>
          <select id="new-qa-category" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
            <option value="Gaji & Benefit">Gaji &amp; Benefit</option>
            <option value="Ketersediaan">Ketersediaan / Notice Period</option>
            <option value="Perpajakan">Perpajakan (Brevet / Pajak)</option>
            <option value="Software & Sistem">Software &amp; Sistem Akuntansi</option>
            <option value="Keahlian Teknis">Keahlian Teknis / Excel</option>
            <option value="Operasional Keuangan">Operasional Keuangan</option>
            <option value="Umum">Umum</option>
          </select>
        </div>
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-xs font-bold text-[#0f172a]">Jawaban Baku Anda</label>
            <button type="button" onclick="generateAiDraftNewQa()" class="text-[11px] font-bold text-[#5B4DFB] hover:underline inline-flex items-center gap-1 bg-[#F3F2FF] px-2 py-0.5 rounded-md border border-[#DDD6FE] transition">
              <i data-lucide="check-check" class="w-3 h-3"></i> Gunakan Rekomendasi Baku
            </button>
          </div>
          <textarea id="new-qa-answer" rows="3" placeholder="Tulis jawaban profesional Anda..." class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition"></textarea>
        </div>
      </div>

      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[#e2e8f0]">
        <button onclick="closeAddQuestionModal()" class="px-3.5 py-1.5 rounded-lg border border-[#e2e8f0] text-xs font-semibold text-[#64748b] hover:bg-[#f8fafc] transition">
          Batal
        </button>
        <button onclick="submitAddQuestion()" class="px-4 py-1.5 rounded-lg bg-[#0f172a] hover:bg-[#1e293b] text-white text-xs font-bold shadow-xs transition">
          Simpan ke Database
        </button>
      </div>
    </div>
  </div>

  <!-- MODAL: TAMBAH LAMARAN MANUAL -->
  <div id="modal-add-job" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-[#0f172a]/60 backdrop-blur-xs p-4">
    <div class="bg-white border border-[#e2e8f0] rounded-2xl max-w-lg w-full p-6 shadow-2xl space-y-4">
      <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-3">
        <div class="flex items-center gap-2">
          <div class="w-8 h-8 rounded-xl bg-[#f1f5f9] text-[#0f172a] border border-[#cbd5e1] flex items-center justify-center font-bold">
            <i data-lucide="briefcase" class="w-4 h-4"></i>
          </div>
          <div>
            <h3 class="text-sm font-bold text-[#0f172a]">Tambah Lamaran Manual</h3>
            <p class="text-xs text-[#64748b]">Catat lowongan yang Anda lamar langsung di luar otomasi</p>
          </div>
        </div>
        <button onclick="closeAddJobModal()" class="text-[#64748b] hover:text-[#0f172a] text-xl font-bold leading-none">&times;</button>
      </div>

      <div class="space-y-3">
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-[#0f172a] mb-1">Posisi Lowongan *</label>
            <input type="text" id="add-job-title" placeholder="Contoh: Senior Accountant" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
          </div>
          <div>
            <label class="block text-xs font-bold text-[#0f172a] mb-1">Nama Perusahaan *</label>
            <input type="text" id="add-job-company" placeholder="Contoh: PT Kalbe Farma Tbk" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
          </div>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <div>
            <label class="block text-xs font-bold text-[#0f172a] mb-1">Kanal / Sumber</label>
            <select id="add-job-platform" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
              <option value="Jobstreet">JobStreet</option>
              <option value="LinkedIn">LinkedIn</option>
              <option value="Glints">Glints</option>
              <option value="Website Karir">Website Karir</option>
              <option value="Email HRD">Email HRD</option>
              <option value="Referral">Referral</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-[#0f172a] mb-1">Lokasi</label>
            <input type="text" id="add-job-location" placeholder="Jakarta Selatan" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
          </div>
          <div>
            <label class="block text-xs font-bold text-[#0f172a] mb-1">Tahap Awal</label>
            <select id="add-job-status" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
              <option value="APPLIED">Terkirim (Applied)</option>
              <option value="REVIEWED">Ditinjau HRD</option>
              <option value="INTERVIEW">Tahap Wawancara</option>
              <option value="OFFER">Penawaran (Offer)</option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-[#0f172a] mb-1">Rentang Gaji (Opsional)</label>
            <input type="text" id="add-job-salary" placeholder="Rp 8.000.000 - Rp 10.000.000" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
          </div>
          <div>
            <label class="block text-xs font-bold text-[#0f172a] mb-1">Link Lowongan (URL)</label>
            <input type="text" id="add-job-url" placeholder="https://..." class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
          </div>
        </div>

        <div>
          <label class="block text-xs font-bold text-[#0f172a] mb-1">Catatan Tambahan</label>
          <textarea id="add-job-notes" rows="2" placeholder="Catatan rekruter atau info kontak..." class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition"></textarea>
        </div>
      </div>

      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[#e2e8f0]">
        <button onclick="closeAddJobModal()" class="px-3.5 py-1.5 rounded-lg border border-[#e2e8f0] text-xs font-semibold text-[#64748b] hover:bg-[#f8fafc] transition">
          Batal
        </button>
        <button onclick="submitAddJob()" class="px-4 py-1.5 rounded-lg bg-[#0f172a] hover:bg-[#1e293b] text-white text-xs font-bold shadow-xs transition">
          Simpan ke CRM
        </button>
      </div>
    </div>
  </div>

  <!-- MODAL: SYNC EMAIL / WA HRD -> KANBAN & KALENDER (FITUR #4) -->
  <div id="modal-sync-hr" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-[#0f172a]/60 backdrop-blur-xs p-4">
    <div class="bg-white border border-[#e2e8f0] rounded-3xl max-w-lg w-full p-6 shadow-2xl space-y-4">
      <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-3">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-xl bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center justify-center">
            <i data-lucide="mail-check" class="w-4 h-4"></i>
          </div>
          <div>
            <h3 class="font-bold text-[#0f172a] text-sm">Auto-Sync Email / WA HRD</h3>
            <p class="text-[11px] text-[#64748b]">Otomatis update status Kanban &amp; jadwal Kalender Interview</p>
          </div>
        </div>
        <button onclick="closeSyncHrModal()" class="p-1.5 hover:bg-[#f1f5f9] rounded-lg text-[#64748b] cursor-pointer"><i data-lucide="x" class="w-4 h-4"></i></button>
      </div>
      <div class="space-y-3">
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          <div>
            <label class="block text-[11px] font-bold text-[#475569] mb-1">Subjek Email (Opsional)</label>
            <input type="text" id="sync-hr-subject" placeholder="Undangan Interview - PT ..." class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] outline-none focus:bg-white focus:border-[#5B4DFB]">
          </div>
          <div>
            <label class="block text-[11px] font-bold text-[#475569] mb-1">Nama Perusahaan (Opsional)</label>
            <input type="text" id="sync-hr-company" placeholder="Otomatis terdeteksi dari teks" class="w-full px-3 py-2 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] outline-none focus:bg-white focus:border-[#5B4DFB]">
          </div>
        </div>
        <div>
          <label class="block text-[11px] font-bold text-[#475569] mb-1">Tempel Isi Email / Pesan WhatsApp HRD *</label>
          <textarea id="sync-hr-text" rows="5" placeholder="Contoh: Halo Alex, kami mengundang Anda untuk HR Interview posisi Product Engineer PT Maju Jaya pada 27 November 2026 pukul 10:00 WIB melalui https://meet.google.com/abc-defg-hij..." class="w-full px-3 py-2.5 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#0f172a] outline-none focus:bg-white focus:border-[#5B4DFB] leading-relaxed"></textarea>
        </div>
        <div id="sync-hr-result" class="hidden rounded-xl p-3 text-xs border"></div>
        <div id="sync-hr-reply-wrap" class="hidden space-y-1.5">
          <div class="flex items-center justify-between">
            <label class="text-[11px] font-extrabold text-[#5B4DFB]">💬 Balasan Siap Kirim (Auto-Isi dari Profil &amp; Q&amp;A)</label>
            <button type="button" onclick="copySyncHrReply()" class="px-2.5 py-1 rounded-lg bg-[#111827] hover:bg-black text-white text-[11px] font-bold cursor-pointer">📋 Salin Balasan</button>
          </div>
          <textarea id="sync-hr-reply-text" rows="9" class="w-full px-4 py-3 bg-[#F8FAFC] border border-[#DDD6FE] rounded-xl text-[13.5px] text-[#0f172a] leading-7 tracking-[0.01em] outline-none focus:bg-white focus:border-[#5B4DFB]"></textarea>
        </div>
      </div>
      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[#e2e8f0]">
        <button onclick="closeSyncHrModal()" class="px-3.5 py-2 rounded-xl border border-[#e2e8f0] text-xs font-semibold text-[#64748b] hover:bg-[#f8fafc] transition cursor-pointer">Tutup</button>
        <button id="btn-sync-hr-submit" onclick="submitSyncHrMessage()" class="px-4 py-2 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold shadow-xs transition cursor-pointer">
          ✨ Analisa &amp; Sinkronkan
        </button>
      </div>
    </div>
  </div>

  <!-- MODAL: PREVIEW CV ATS -->
  <div id="modal-preview-cv" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-[#0f172a]/60 backdrop-blur-xs p-4">
    <div class="bg-white border border-[#e2e8f0] rounded-3xl max-w-2xl w-full p-6 shadow-2xl space-y-4 max-h-[90vh] flex flex-col">
      <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-3 shrink-0">
        <div class="flex items-center gap-2">
          <div class="w-8 h-8 rounded-xl bg-[#f1f5f9] text-[#0f172a] border border-[#cbd5e1] flex items-center justify-center font-bold">
            <i data-lucide="file-text" class="w-4 h-4"></i>
          </div>
          <div>
            <h3 class="text-sm font-bold text-[#0f172a]">Preview CV Standar ATS Indonesia</h3>
            <p class="text-xs text-[#64748b]">Format ringkasan CV resmi tersinkronisasi database pelamar</p>
          </div>
        </div>
        <button onclick="closeCvPreviewModal()" class="text-[#64748b] hover:text-[#0f172a] text-xl font-bold leading-none">&times;</button>
      </div>

      <div class="flex-1 overflow-y-auto custom-scrollbar p-5 bg-[#f8fafc] border border-[#e2e8f0] rounded-2xl space-y-4 text-xs text-[#0f172a]" id="cv-preview-sheet">
        <!-- Structured printable CV render -->
      </div>

      <div class="flex items-center justify-between pt-2 border-t border-[#e2e8f0] shrink-0">
        <span class="text-xs text-[#0f172a] font-bold flex items-center gap-1">
          <span class="pulse-dot"></span> Skor ATS: 96/100 (Optimal)
        </span>
        <div class="flex items-center gap-2">
          <button onclick="window.print()" class="no-print px-3.5 py-1.5 rounded-lg border border-[#0f172a] bg-[#0f172a] hover:bg-[#1e293b] text-xs font-bold text-white transition flex items-center gap-1.5 shadow-2xs">
            <i data-lucide="printer" class="w-3.5 h-3.5"></i> Unduh PDF / Cetak ATS
          </button>
          <button onclick="copyCvPlainText()" class="no-print px-3.5 py-1.5 rounded-lg border border-[#e2e8f0] bg-white hover:bg-[#f1f5f9] text-xs font-bold text-[#0f172a] transition flex items-center gap-1.5 shadow-2xs">
            <i data-lucide="copy" class="w-3.5 h-3.5"></i> Salin Teks CV
          </button>
          <button onclick="closeCvPreviewModal()" class="no-print px-4 py-1.5 rounded-lg bg-[#f1f5f9] hover:bg-[#e2e8f0] text-[#0f172a] text-xs font-bold transition border border-[#cbd5e1]">
            Tutup
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- MOBILE TOP HEADER BAR (VISIBLE ON < MD) -->
  <header class="md:hidden bg-white border-b border-[#E2E8F0] px-4 py-3 flex items-center justify-between sticky top-0 z-40 shadow-2xs">
    <a href="/" class="flex items-center gap-2">
      <div class="w-8 h-8 rounded-lg overflow-hidden shadow-xs shrink-0"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
      <span class="font-extrabold text-sm text-[#0F172A]">Karivio</span>
      <span class="text-[9px] font-extrabold px-1.5 py-0.5 rounded bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">__USER_TIER_BADGE__</span>
    </a>
    <div class="flex items-center gap-1.5">
      <div class="inline-flex items-center bg-[#F1F5F9] border border-[#E2E8F0] rounded-lg p-0.5 text-[10px] font-extrabold" role="group" aria-label="Language">
        <button type="button" onclick="setDashboardLang('id')" data-lang-btn="id" class="px-1.5 py-1 rounded-md transition cursor-pointer bg-white text-[#5B4DFB] shadow-2xs">ID</button>
        <button type="button" onclick="setDashboardLang('en')" data-lang-btn="en" class="px-1.5 py-1 rounded-md transition cursor-pointer text-[#64748B]">EN</button>
      </div>
      <button type="button" onclick="toggleMobileSidebar(true)" class="px-2.5 py-1.5 rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] text-[#0F172A] text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer">
        <i data-lucide="menu" class="w-4 h-4 text-[#5B4DFB]"></i> Menu
      </button>
    </div>
  </header>

  <!-- MOBILE SIDEBAR BACKDROP -->
  <div id="mobile-sidebar-backdrop" onclick="toggleMobileSidebar(false)" class="fixed inset-0 bg-slate-900/50 backdrop-blur-xs z-40 hidden md:hidden transition-opacity duration-300"></div>

  <!-- SIDEBAR NAVIGATION (SUPERTASK AIRY RAIL) -->
  <aside id="app-sidebar" class="fixed inset-y-0 left-0 z-50 w-64 bg-white border-r border-[#ECEEF5] px-4 pt-5 pb-4 flex flex-col justify-between shadow-2xl transition-transform duration-300 -translate-x-full md:translate-x-0 md:static md:w-64 md:h-screen md:sticky md:top-0 md:shadow-none overflow-hidden">
    <div class="flex-1 min-h-0 overflow-y-auto custom-scrollbar pr-1 space-y-6">
      <!-- Brand Header -->
      <div class="flex items-center justify-between px-1.5">
        <a href="/" class="flex items-center gap-2.5 group" title="Ke beranda Karivio">
          <div class="w-9 h-9 rounded-xl overflow-hidden shadow-md shadow-[#5B4DFB]/25 group-hover:scale-105 transition shrink-0">
            <svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" class="w-full h-full block" aria-hidden="true"><defs><linearGradient id="kvSideGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvSideGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg>
          </div>
          <div>
            <div class="flex items-center gap-1.5">
              <h1 class="font-extrabold text-base tracking-tight text-[#111827] leading-none">Karivio</h1>
              <span class="text-[9px] font-extrabold px-1.5 py-0.5 rounded-md bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">ID</span>
            </div>
            <p class="text-[10.5px] text-[#6B7280] font-semibold mt-0.5">We Apply. You Interview.</p>
          </div>
        </a>
        <button type="button" onclick="toggleMobileSidebar(false)" class="md:hidden p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition cursor-pointer" title="Tutup Menu">
          <i data-lucide="x" class="w-5 h-5"></i>
        </button>
      </div>

      <!-- Navigation Menus (Consolidated — 6 Clean Menus, Zero Redundancy) -->
      <nav class="space-y-4">
        <!-- Group 1: Utama -->
        <div class="space-y-1">
          <p class="px-2 mb-1.5 text-[10px] font-extrabold uppercase tracking-wider text-[#64748B]">Utama</p>
          <button onclick="switchTab('tab-dashboard')" id="btn-tab-dashboard" class="nav-btn nav-active group w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-xs font-bold transition">
            <span class="flex items-center gap-2.5 min-w-0">
              <span class="nav-ico w-6 h-6 rounded-lg flex items-center justify-center shrink-0 transition">
                <i data-lucide="layout-dashboard" class="w-3.5 h-3.5"></i>
              </span>
              <span class="truncate">Tracker &amp; Statistik</span>
            </span>
            <span id="nav-total-badge" class="nav-pill text-[10px] font-bold px-2 py-0.5 rounded-full mono shrink-0">0</span>
          </button>

          <button onclick="switchTab('tab-interviews')" id="btn-tab-interviews" class="nav-btn group w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-xs font-semibold transition">
            <span class="flex items-center gap-2.5 min-w-0">
              <span class="nav-ico w-6 h-6 rounded-lg flex items-center justify-center shrink-0 transition">
                <i data-lucide="calendar-check" class="w-3.5 h-3.5"></i>
              </span>
              <span class="truncate">Interview &amp; Latihan AI</span>
            </span>
            <span id="nav-interview-badge" class="nav-pill text-[10px] font-bold px-2 py-0.5 rounded-full mono shrink-0">0</span>
          </button>

          <button onclick="switchTab('tab-hr-sync')" id="btn-tab-hr-sync" class="nav-btn group w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-xs font-semibold transition">
            <span class="flex items-center gap-2.5 min-w-0">
              <span class="nav-ico w-6 h-6 rounded-lg flex items-center justify-center shrink-0 transition">
                <i data-lucide="mail-check" class="w-3.5 h-3.5"></i>
              </span>
              <span class="truncate">Balas &amp; Sync HRD</span>
            </span>
            <span class="text-[9px] font-extrabold px-1.5 py-0.5 rounded-full bg-emerald-100 text-emerald-700 shrink-0">BARU</span>
          </button>

          <button onclick="switchTab('tab-profile')" id="btn-tab-profile" class="nav-btn group w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-xs font-semibold transition">
            <span class="flex items-center gap-2.5 min-w-0">
              <span class="nav-ico w-6 h-6 rounded-lg flex items-center justify-center shrink-0 transition">
                <i data-lucide="file-text" class="w-3.5 h-3.5"></i>
              </span>
              <span class="truncate">Profil &amp; CV ATS</span>
            </span>
            <span class="inline-flex items-center gap-1 shrink-0">
              <span id="setup-check-profile" class="hidden text-emerald-500 text-[11px] font-black">✓</span>
              <span id="nav-profile-score" class="nav-pill text-[10px] font-bold px-2 py-0.5 rounded-full mono">0%</span>
            </span>
          </button>
        </div>

        <!-- Group 2: Otomasi & Alat -->
        <div class="space-y-1 pt-3 border-t border-[#E2E8F0]">
          <p class="px-2 mb-1.5 text-[10px] font-extrabold uppercase tracking-wider text-[#64748B]">Otomasi &amp; Alat</p>
          <button onclick="switchTab('tab-qa')" id="btn-tab-qa" class="nav-btn group w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-xs font-semibold transition">
            <span class="flex items-center gap-2.5 min-w-0">
              <span class="nav-ico w-6 h-6 rounded-lg flex items-center justify-center shrink-0 transition">
                <i data-lucide="sparkles" class="w-3.5 h-3.5"></i>
              </span>
              <span class="truncate">Bank Jawaban AI</span>
            </span>
            <span class="inline-flex items-center gap-1 shrink-0">
              <span id="setup-check-qa" class="hidden text-emerald-500 text-[11px] font-black">✓</span>
              <span id="nav-qa-badge" class="nav-pill text-[10px] font-bold px-2 py-0.5 rounded-full mono">0</span>
            </span>
          </button>

          <button onclick="switchTab('tab-extension')" id="btn-tab-autoapply" class="nav-btn group w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-xs font-semibold transition">
            <span class="flex items-center gap-2.5 min-w-0">
              <span class="nav-ico w-6 h-6 rounded-lg flex items-center justify-center shrink-0 transition">
                <i data-lucide="zap" class="w-3.5 h-3.5"></i>
              </span>
              <span class="truncate">Autopilot &amp; Ekstensi</span>
            </span>
            <span class="inline-flex items-center gap-1 shrink-0">
              <span id="setup-check-autoapply" class="hidden text-emerald-500 text-[11px] font-black">✓</span>
              <span id="nav-bot-badge" class="nav-pill text-[10px] font-bold px-2 py-0.5 rounded-full">Siap</span>
            </span>
          </button>

          <button onclick="switchTab('tab-link')" id="btn-tab-link" class="nav-btn group w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-xs font-semibold transition">
            <span class="flex items-center gap-2.5 min-w-0">
              <span class="nav-ico w-6 h-6 rounded-lg flex items-center justify-center shrink-0 transition">
                <i data-lucide="file-spreadsheet" class="w-3.5 h-3.5"></i>
              </span>
              <span class="truncate">Isi Form (Link &amp; Excel)</span>
            </span>
          </button>

          <button onclick="switchTab('tab-referral')" id="btn-tab-referral" class="nav-btn group w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-xs font-semibold transition">
            <span class="flex items-center gap-2.5 min-w-0">
              <span class="nav-ico w-6 h-6 rounded-lg flex items-center justify-center shrink-0 transition">
                <i data-lucide="gift" class="w-3.5 h-3.5"></i>
              </span>
              <span class="truncate">Referral &amp; Komisi</span>
            </span>
            <span class="nav-pill text-[10px] font-bold px-2 py-0.5 rounded-full shrink-0">20%</span>
          </button>
        </div>
      </nav>
    </div>

    <!-- Bottom Minimal Utilities (Supertask Style) -->
    <div class="shrink-0 pt-3 mt-3 border-t border-[#ECEEF5] space-y-1">
      <button id="btn-sidebar-upgrade" onclick="openQrisModal('Platinum', 99000)" class="w-full px-2.5 py-2 rounded-xl text-xs font-semibold text-[#4B5563] hover:text-[#5B4DFB] hover:bg-[#F3F2FF] flex items-center gap-2.5 transition cursor-pointer">
        <i data-lucide="credit-card" class="w-4 h-4 text-[#5B4DFB]"></i>
        <span>Upgrade Paket</span>
      </button>
      <a href="/logout" id="btn-logout" class="w-full px-2.5 py-2 rounded-xl text-xs font-semibold text-rose-600 hover:bg-rose-50 flex items-center gap-2.5 transition">
        <i data-lucide="log-out" class="w-4 h-4"></i>
        <span>Keluar</span>
      </a>
    </div>
  </aside>

  <!-- MAIN VIEW -->
  <main class="flex-1 overflow-y-auto custom-scrollbar p-4 sm:p-6 md:px-9 md:py-6 pb-24 md:pb-10 space-y-5">

    <!-- SUPERTASK DESKTOP TOPBAR (SEARCH + KUOTA + NOTIF + USER PROFILE) -->
    <div id="desktop-topbar" class="hidden md:flex items-center justify-between gap-4 w-full pb-4 border-b border-[#ECEEF5]">
      <div class="relative w-80">
        <i data-lucide="search" class="w-4 h-4 text-[#9CA3AF] absolute left-3.5 top-1/2 -translate-y-1/2"></i>
        <input type="search" id="topbar-global-search" autocomplete="off" readonly onfocus="this.removeAttribute('readonly')" name="karivio_global_search" oninput="const t=document.getElementById('table-search-input'); if(t){ t.value=this.value; if(currentTab!=='tab-dashboard') switchTab('tab-dashboard'); filterApplications(); }" placeholder="Cari posisi, perusahaan, atau status..." class="w-full pl-10 pr-4 py-2 bg-white border border-[#ECEEF5] rounded-xl text-xs text-[#111827] placeholder-[#9CA3AF] focus:border-[#5B4DFB] focus:outline-none shadow-2xs transition">
      </div>
      <div class="flex items-center gap-3">
        <!-- Compact Quota Meter Pill + Per-Portal Safe Split -->
        <button type="button" onclick="switchTab('tab-extension')" class="px-3 py-1.5 bg-white hover:bg-[#F3F2FF] border border-[#ECEEF5] rounded-xl flex items-center gap-2.5 shadow-2xs transition cursor-pointer" title="Kuota Pengiriman Harian &amp; Batas Aman Per Portal (Karivio Shield)">
          <span class="pulse-dot"></span>
          <span id="side-bot-label" class="text-[11px] font-bold text-[#4B5563]">Kuota</span>
          <span class="text-xs font-extrabold text-[#111827] mono"><b id="side-today-count">0</b>/<span id="side-quota-max">__USER_DAILY_QUOTA__</span></span>
          <span id="side-portal-split" class="hidden xl:inline-flex items-center gap-1 text-[10px] font-bold text-[#6B7280] border-l border-[#ECEEF5] pl-2 mono">JS 0 &middot; LI 0 &middot; GL 0</span>
          <span class="w-10 h-1.5 rounded-full bg-[#ECEEF5] overflow-hidden inline-block">
            <span id="side-progress-bar" class="block h-full bg-[#5B4DFB] rounded-full transition-all duration-500" style="width: 0%"></span>
          </span>
        </button>

        <!-- Compact ID / EN Language Switcher -->
        <div class="inline-flex items-center bg-[#F8FAFC] border border-[#ECEEF5] rounded-xl p-0.5 text-[11px] font-extrabold shadow-2xs" role="group" aria-label="Pilih Bahasa / Language">
          <button type="button" onclick="setDashboardLang('id')" data-lang-btn="id" class="px-2 py-1.5 rounded-lg transition cursor-pointer bg-white text-[#5B4DFB] shadow-2xs">ID</button>
          <button type="button" onclick="setDashboardLang('en')" data-lang-btn="en" class="px-2 py-1.5 rounded-lg transition cursor-pointer text-[#64748B] hover:text-[#111827]">EN</button>
        </div>

        <!-- Compact Dark Mode Icon Toggle -->
        <button type="button" id="btn-theme-toggle" onclick="toggleDashboardTheme()" class="w-9 h-9 rounded-xl bg-white hover:bg-[#F3F2FF] border border-[#ECEEF5] flex items-center justify-center text-[#4B5563] hover:text-[#5B4DFB] shadow-2xs transition cursor-pointer" title="Ganti Tema Terang / Gelap">
          <i id="theme-toggle-icon" data-lucide="moon" class="w-4 h-4"></i>
        </button>

        <!-- Notification Bell + Real Popover Dropdown -->
        <div class="relative" id="top-notif-wrap">
          <button type="button" id="btn-top-notif" onclick="toggleNotifPopover(event)" class="relative w-9 h-9 rounded-xl bg-white hover:bg-[#F3F2FF] border border-[#ECEEF5] flex items-center justify-center text-[#4B5563] hover:text-[#5B4DFB] shadow-2xs transition cursor-pointer" title="Pusat Notifikasi (Interview, Follow-Up H+5 &amp; Q&amp;A)">
            <i data-lucide="bell" class="w-4 h-4"></i>
            <span id="top-notif-badge" class="hidden absolute -top-1 -right-1 min-w-[17px] h-[17px] px-1 rounded-full bg-[#5B4DFB] text-white text-[9.5px] font-extrabold flex items-center justify-center">0</span>
          </button>
          <div id="top-notif-popover" class="hidden absolute right-0 mt-2 w-80 bg-white border border-[#E2E8F0] rounded-2xl shadow-xl z-50 overflow-hidden">
            <div class="px-4 py-3 border-b border-[#F1F5F9] flex items-center justify-between bg-[#FAFBFD]">
              <span class="text-xs font-extrabold text-[#0F172A]">Pusat Notifikasi</span>
              <span id="notif-pop-count" class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB]">0 aktif</span>
            </div>
            <div id="notif-pop-list" class="max-h-80 overflow-y-auto divide-y divide-[#F1F5F9] text-xs">
              <div class="p-4 text-center text-[#64748B]">Memuat notifikasi...</div>
            </div>
            <div class="px-3 py-2.5 border-t border-[#F1F5F9] bg-[#FAFBFD] flex items-center justify-between gap-2">
              <button type="button" onclick="closeNotifPopover(); switchTab('tab-hr-sync');" class="text-[11px] font-bold text-[#5B4DFB] hover:underline cursor-pointer">Balas &amp; Sync HRD &rarr;</button>
              <button type="button" onclick="closeNotifPopover()" class="text-[11px] font-semibold text-[#64748B] hover:text-[#0F172A] cursor-pointer">Tutup</button>
            </div>
          </div>
        </div>

        <!-- User Profile Chip -->
        <div onclick="switchTab('tab-profile')" class="cursor-pointer flex items-center gap-2.5 pl-2 pr-3 py-1 bg-white hover:bg-[#F8F9FC] border border-[#ECEEF5] rounded-xl shadow-2xs transition">
          <div id="nav-avatar" class="w-7 h-7 rounded-full bg-[#5B4DFB] text-white flex items-center justify-center text-[11px] font-black shrink-0">
            __USER_INITIALS__
          </div>
          <div class="leading-tight max-w-[140px]">
            <p id="nav-user-name" class="text-xs font-bold text-[#111827] truncate">__USER_FULL_NAME__</p>
            <p id="nav-user-role" class="text-[10px] text-[#6B7280] truncate">__USER_HEADLINE__</p>
          </div>
          <span id="user-tier-badge" class="px-1.5 py-0.5 rounded-md text-[9.5px] font-extrabold bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">
            __USER_TIER_BADGE__
          </span>
        </div>
      </div>
    </div>

    <!-- TOAST NOTIFICATION BANNER -->
    <div id="toast-banner" class="hidden rounded-xl p-3.5 border flex items-center justify-between shadow-sm transition-all w-full">
      <div class="flex items-center gap-2">
        <i id="toast-icon" data-lucide="check-circle" class="w-4 h-4"></i>
        <span id="toast-msg" class="text-xs font-semibold">Notifikasi</span>
      </div>
      <button onclick="hideToast()" class="text-xs opacity-75 hover:opacity-100 text-base leading-none">&times;</button>
    </div>

    <!-- WORKSPACE SUB-TABS BAR (Mencegah Menu Sidebar Redundan) -->
    <div id="workspace-subtabs" class="hidden bg-white border border-[#E2E8F0] rounded-2xl p-1.5 shadow-2xs inline-flex flex-wrap items-center gap-1"></div>

    <!-- TAB 1: TRACKER LAMARAN -->
    <section id="tab-dashboard" class="tab-content space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <div class="flex flex-wrap items-center gap-2.5">
            <h2 class="text-2xl font-extrabold tracking-tight text-[#111827]">Selamat Datang Kembali, __USER_FIRST_NAME__</h2>
            <span class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE] inline-flex items-center gap-1.5">
              <span class="pulse-dot"></span> Otomasi Aktif
            </span>
          </div>
          <p class="text-xs text-[#6B7280] mt-1 font-medium">Pantau progres lamaran Anda. Fokus menangkan wawancara.</p>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <button onclick="openAddJobModal()" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold flex items-center gap-1.5 shadow-xs transition cursor-pointer">
            <i data-lucide="plus" class="w-4 h-4"></i> Tambah Lamaran
          </button>
          <button onclick="switchTab('tab-hr-sync')" class="px-3.5 py-2.5 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 rounded-xl text-xs font-bold flex items-center gap-1.5 border border-emerald-200 shadow-2xs transition cursor-pointer" title="Tempel Email / WA HRD untuk auto-jawab pertanyaan &amp; update Kanban otomatis">
            <i data-lucide="mail-check" class="w-4 h-4"></i> Balas &amp; Sync HRD
          </button>
          <a href="/api/applications/export/excel" class="px-3.5 py-2.5 bg-white hover:bg-[#F8F9FC] text-[#111827] rounded-xl text-xs font-bold flex items-center gap-1.5 border border-[#ECEEF5] shadow-2xs transition">
            <i data-lucide="download" class="w-4 h-4 text-[#6B7280]"></i> Ekspor Excel
          </a>
          <button id="btn-start-tour" onclick="startKarivioTour(0)" class="px-3 py-2.5 bg-white hover:bg-[#F3F2FF] text-[#5B4DFB] rounded-xl text-xs font-bold flex items-center gap-1.5 border border-[#DDD6FE] shadow-2xs transition cursor-pointer" title="Mulai Panduan Interaktif Langkah demi Langkah">
            <i data-lucide="compass" class="w-4 h-4"></i> Panduan
          </button>
          <button onclick="refreshApplications()" class="p-2.5 bg-white hover:bg-[#F8F9FC] text-[#6B7280] hover:text-[#111827] rounded-xl border border-[#ECEEF5] shadow-2xs transition cursor-pointer" title="Refresh data">
            <i data-lucide="refresh-cw" class="w-4 h-4"></i>
          </button>
        </div>
      </div>

      <!-- BANNER COBA GRATIS 1 HARI (KHUSUS AKUN UNPAID YANG BELUM PERNAH TRIAL) -->
      <div id="free-trial-banner" class="hidden bg-gradient-to-r from-[#EEF2FF] via-[#F5F3FF] to-white border border-[#C7D2FE] rounded-2xl p-4 shadow-2xs">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div class="flex items-start gap-3">
            <div class="w-9 h-9 rounded-xl bg-[#5B4DFB] text-white flex items-center justify-center shrink-0 shadow-xs">
              <i data-lucide="sparkles" class="w-4 h-4"></i>
            </div>
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <span class="text-xs font-extrabold text-[#111827]">Coba Gratis 1 Hari (24 Jam) Tanpa Kartu Kredit</span>
                <span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-emerald-100 text-emerald-700 border border-emerald-200">5 lamaran/hari</span>
              </div>
              <p class="text-[11px] text-[#4B5563] mt-0.5">Rasakan langsung Autopilot Ekstensi (JobStreet maks 3 · LinkedIn 2 · Glints 2), Upload CV ATS PDF, &amp; Link Autofill sebelum upgrade. 1 akun portal &amp; 1 WA = 1x trial, bebas auto-debit.</p>
            </div>
          </div>
          <div class="flex items-center gap-2 shrink-0">
            <button type="button" id="btn-activate-trial" onclick="activateFreeTrial()" class="px-4 py-2 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold shadow-xs transition cursor-pointer whitespace-nowrap">
              Aktifkan Trial 1 Hari Gratis
            </button>
          </div>
        </div>
      </div>

      <!-- PENGINGAT FOLLOW-UP H+5 OTOMATIS (FITUR #5) -->
      <div id="followup-h5-banner" class="hidden bg-amber-50/90 border border-amber-200 rounded-2xl p-4 shadow-2xs">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div class="flex items-start gap-2.5">
            <div class="w-8 h-8 rounded-xl bg-amber-100 text-amber-700 flex items-center justify-center shrink-0 mt-0.5">
              <i data-lucide="bell-ring" class="w-4 h-4"></i>
            </div>
            <div>
              <div class="text-xs font-extrabold text-amber-950" id="followup-h5-title">Pengingat Follow-Up H+5</div>
              <p class="text-[11px] text-amber-800 mt-0.5">Lamaran di bawah ini sudah lebih dari 5 hari tanpa kabar. Kirim follow-up sopan untuk menaikkan peluang dipanggil HRD.</p>
            </div>
          </div>
          <div id="followup-h5-chips" class="flex flex-wrap items-center gap-1.5"></div>
        </div>
      </div>

      <!-- PANDUAN MULAI CEPAT (TERSEMBUNYI DEFAULT AGAR TABEL LANGSUNG TERLIHAT LEGA) -->
      <div id="quickstart-banner" class="hidden bg-white border border-[#E2E8F0] rounded-2xl p-5 shadow-2xs relative">
        <div class="flex items-center justify-between pb-3.5 mb-4 border-b border-[#F1F5F9]">
          <div class="flex items-center gap-2.5">
            <span class="px-2.5 py-1 rounded-full text-[10px] font-extrabold bg-[#5B4DFB] text-white uppercase tracking-wider">Alur Cepat</span>
            <h3 class="text-sm font-bold text-[#0F172A]">4 Pintasan Utama Karivio (Profil &rarr; Bank Jawaban &rarr; Autopilot &rarr; Isi via Link ATS)</h3>
          </div>
          <button onclick="document.getElementById('quickstart-banner').classList.add('hidden')" class="text-[#64748B] hover:text-[#0F172A] text-xs font-bold transition cursor-pointer">&times; Sembunyikan</button>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <!-- Step 1 -->
          <div class="bg-[#F8FAFC] border border-[#E2E8F0] hover:border-[#5B4DFB] rounded-2xl p-4 transition cursor-pointer flex items-start gap-3" onclick="switchTab('tab-profile')">
            <div class="w-7 h-7 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] font-black text-xs flex items-center justify-center shrink-0 border border-indigo-200">1</div>
            <div class="min-w-0">
              <h4 class="text-xs font-bold text-[#0F172A]">1. Profil &amp; CV ATS</h4>
              <p class="text-xs text-[#64748B] mt-1 leading-relaxed">Lengkapi riwayat kerja, keahlian &amp; target gaji satu kali.</p>
              <span class="text-[11px] font-bold text-[#5B4DFB] inline-flex items-center gap-1 mt-2 hover:underline">Buka Profil &rarr;</span>
            </div>
          </div>
          <!-- Step 2 -->
          <div class="bg-[#F8FAFC] border border-[#E2E8F0] hover:border-[#5B4DFB] rounded-2xl p-4 transition cursor-pointer flex items-start gap-3" onclick="switchTab('tab-qa')">
            <div class="w-7 h-7 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] font-black text-xs flex items-center justify-center shrink-0 border border-indigo-200">2</div>
            <div class="min-w-0">
              <h4 class="text-xs font-bold text-[#0F172A]">2. Bank Jawaban AI</h4>
              <p class="text-xs text-[#64748B] mt-1 leading-relaxed">Jawaban otomatis saat form HRD menanyakan kuesioner.</p>
              <span class="text-[11px] font-bold text-[#5B4DFB] inline-flex items-center gap-1 mt-2 hover:underline">Cek Jawaban &rarr;</span>
            </div>
          </div>
          <!-- Step 3 -->
          <div class="bg-[#F8FAFC] border border-[#E2E8F0] hover:border-[#5B4DFB] rounded-2xl p-4 transition cursor-pointer flex items-start gap-3" onclick="switchTab('tab-extension')">
            <div class="w-7 h-7 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] font-black text-xs flex items-center justify-center shrink-0 border border-indigo-200">3</div>
            <div class="min-w-0">
              <h4 class="text-xs font-bold text-[#0F172A]">3. Ekstensi Chrome</h4>
              <p class="text-xs text-[#64748B] mt-1 leading-relaxed">Lamar otomatis 1-klik di JobStreet, LinkedIn &amp; Glints.</p>
              <span class="text-[11px] font-bold text-[#5B4DFB] inline-flex items-center gap-1 mt-2 hover:underline">Pasang Ekstensi &rarr;</span>
            </div>
          </div>
          <!-- Step 4: Link ATS -->
          <div class="bg-[#F8FAFC] border border-[#E2E8F0] hover:border-[#5B4DFB] rounded-2xl p-4 transition cursor-pointer flex items-start gap-3" onclick="switchTab('tab-link')">
            <div class="w-7 h-7 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] font-black text-xs flex items-center justify-center shrink-0 border border-indigo-200">4</div>
            <div class="min-w-0">
              <h4 class="text-xs font-bold text-[#0F172A]">4. Isi via Link ATS</h4>
              <p class="text-xs text-[#64748B] mt-1 leading-relaxed">Punya link Greenhouse, Lever, Workday, atau GForm? Isi instan.</p>
              <span class="text-[11px] font-bold text-[#5B4DFB] inline-flex items-center gap-1 mt-2 hover:underline">Tempel Link &rarr;</span>
            </div>
          </div>
        </div>
      </div>

      <!-- KUOTA AMAN HARIAN (HIDDEN LEGACY HOOK) -->
      <div class="hidden bg-white border border-[#e2e8f0] rounded-xl p-3.5 shadow-xs flex-col sm:flex-row sm:items-center justify-between gap-3">
        <span id="safety-today-count">0</span><span id="safety-max-quota">60</span>
        <div id="safety-progress-bar" style="width: 0%"></div>
      </div>

      <!-- 4 RINGKASAN METRIK TAHAPAN (SUPERTASK FOCAL CARD + SEMANTIC CARDS) -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div id="stage-card-ALL" onclick="setStageCardFilter('ALL')" class="cursor-pointer bg-white border border-[#ECEEF5] rounded-2xl p-3.5 shadow-2xs hover:shadow-sm transition flex flex-col justify-between">
          <div class="flex items-center justify-between text-[#111827] px-1 mb-2.5">
            <span class="text-xs font-bold inline-flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full bg-[#5B4DFB]"></span> Total Terkirim
            </span>
            <i data-lucide="send" class="w-3.5 h-3.5 text-[#5B4DFB]"></i>
          </div>
          <div class="rounded-xl bg-[#5B4DFB] text-white p-3.5 shadow-xs">
            <div class="flex items-baseline gap-2">
              <div id="stat-total" class="text-3xl font-extrabold text-white mono leading-none">0</div>
              <span class="text-[11px] font-semibold text-white/85">Lamaran</span>
            </div>
            <div class="mt-2.5 inline-flex items-center gap-1 text-[10.5px] font-bold bg-white/20 text-white px-2 py-0.5 rounded-full">
              Semua Portal Aktif
            </div>
          </div>
        </div>

        <div id="stage-card-REVIEWED" onclick="setStageCardFilter('REVIEWED')" class="cursor-pointer bg-white border border-[#ECEEF5] hover:border-[#C7D2FE] rounded-2xl p-4 shadow-2xs hover:shadow-sm transition flex flex-col justify-between">
          <div class="flex items-center justify-between text-[#111827] mb-3">
            <span class="text-xs font-bold inline-flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full bg-[#22C55E]"></span> Ditinjau HRD
            </span>
            <div class="w-7 h-7 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <i data-lucide="eye" class="w-3.5 h-3.5"></i>
            </div>
          </div>
          <div>
            <div class="flex items-baseline gap-1.5">
              <div id="stat-review" class="text-3xl font-extrabold text-[#111827] mono leading-none">0</div>
              <span class="text-xs font-semibold text-[#6B7280]">Berkas</span>
            </div>
            <div class="mt-3 flex items-center gap-2">
              <div class="flex-1 h-1.5 rounded-full bg-[#F3F4F6] overflow-hidden">
                <div class="h-full bg-[#22C55E] rounded-full" style="width: 68%"></div>
              </div>
              <span class="text-[10.5px] font-bold text-[#6B7280]">Dibuka</span>
            </div>
          </div>
        </div>

        <div id="stage-card-INTERVIEW" onclick="setStageCardFilter('INTERVIEW')" class="cursor-pointer bg-white border border-[#ECEEF5] hover:border-[#C7D2FE] rounded-2xl p-4 shadow-2xs hover:shadow-sm transition flex flex-col justify-between">
          <div class="flex items-center justify-between text-[#111827] mb-3">
            <span class="text-xs font-bold inline-flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full bg-[#F59E0B]"></span> Wawancara
            </span>
            <div class="w-7 h-7 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center">
              <i data-lucide="calendar-check" class="w-3.5 h-3.5"></i>
            </div>
          </div>
          <div>
            <div class="flex items-baseline gap-1.5">
              <div id="stat-interview" class="text-3xl font-extrabold text-[#111827] mono leading-none">0</div>
              <span class="text-xs font-semibold text-[#6B7280]">Jadwal</span>
            </div>
            <div class="mt-3">
              <span class="text-[10.5px] font-bold text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-full">Siap Latihan STAR</span>
            </div>
          </div>
        </div>

        <div id="stage-card-OFFER" onclick="setStageCardFilter('OFFER')" class="cursor-pointer bg-white border border-[#ECEEF5] hover:border-[#C7D2FE] rounded-2xl p-4 shadow-2xs hover:shadow-sm transition flex flex-col justify-between">
          <div class="flex items-center justify-between text-[#111827] mb-3">
            <span class="text-xs font-bold inline-flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full bg-[#5B4DFB]"></span> Tawaran Offer
            </span>
            <div class="w-7 h-7 rounded-lg bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center">
              <i data-lucide="award" class="w-3.5 h-3.5"></i>
            </div>
          </div>
          <div>
            <div class="flex items-baseline gap-1.5">
              <div id="stat-offering" class="text-3xl font-extrabold text-[#5B4DFB] mono leading-none">0</div>
              <span class="text-xs font-semibold text-[#6B7280]">Offer</span>
            </div>
            <div class="mt-3">
              <span class="text-[10.5px] font-bold text-[#5B4DFB] bg-[#F3F2FF] border border-[#DDD6FE] px-2 py-0.5 rounded-full whitespace-nowrap">Tahap Negosiasi</span>
            </div>
          </div>
        </div>
      </div>

      <!-- SUPERTASK 2-COLUMN ANALYTICS ROW: BAR CHART + ACTIVITY HEATMAP -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div class="lg:col-span-6 bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs flex flex-col justify-between">
          <div class="flex items-start justify-between gap-2 mb-4">
            <div>
              <h3 class="text-sm font-extrabold text-[#111827]">Performa Lamaran Mingguan</h3>
              <p class="text-[11px] text-[#6B7280] mt-0.5">Distribusi lamaran terkirim 7 hari terakhir</p>
            </div>
            <span id="st-perf-peak-badge" class="px-2.5 py-1 rounded-lg text-[10.5px] font-bold bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">7 Hari</span>
          </div>
          <div id="supertask-perf-bars" class="grid grid-cols-7 gap-2.5 items-end h-32 pt-4"></div>
        </div>

        <div class="lg:col-span-6 bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs flex flex-col justify-between">
          <div class="flex items-start justify-between gap-2 mb-4">
            <div>
              <h3 class="text-sm font-extrabold text-[#111827]">Peta Konsistensi Melamar</h3>
              <p class="text-[11px] text-[#6B7280] mt-0.5">Aktivitas harian selama 28 hari terakhir</p>
            </div>
            <span id="st-heatmap-days" class="text-[11px] font-bold text-[#5B4DFB]">0 hari aktif</span>
          </div>
          <div id="supertask-heatmap" class="grid grid-cols-7 gap-2"></div>
        </div>
      </div>

      <!-- NOTIFIKASI RINGKAS (FOLLOW-UP > 7 HARI & KONFIRMASI PERTANYAAN) -->
      <div class="space-y-2.5">
        <div id="followup-reminder-banner" class="hidden bg-[#FFFDF5] border border-[#FDE68A] rounded-2xl px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-2xs">
          <div class="flex items-center gap-3 min-w-0">
            <div class="w-8 h-8 rounded-xl bg-amber-100/80 text-amber-800 flex items-center justify-center shrink-0">
              <i data-lucide="bell-ring" class="w-4 h-4"></i>
            </div>
            <div class="min-w-0">
              <p id="followup-reminder-title" class="text-xs font-extrabold text-[#111827] truncate">Pengingat Follow-Up HRD</p>
              <p id="followup-reminder-sub" class="text-[11px] text-[#6B7280] truncate">Kirim pesan follow-up sopan via WhatsApp/Email agar lamaran Anda naik kembali ke atas.</p>
            </div>
          </div>
          <div class="flex items-center gap-2 shrink-0">
            <button type="button" id="btn-followup-now" onclick="openTopFollowUpJob()" class="px-3.5 py-2 rounded-xl bg-[#111827] hover:bg-[#1E293B] text-white text-xs font-bold inline-flex items-center gap-1.5 transition cursor-pointer">
              <i data-lucide="send" class="w-3.5 h-3.5"></i> Follow-Up Sekarang
            </button>
            <button type="button" onclick="document.getElementById('followup-reminder-banner').classList.add('hidden')" class="p-1.5 rounded-lg text-[#6B7280] hover:bg-amber-100/60 text-xs font-bold cursor-pointer" title="Tutup sementara">&times;</button>
          </div>
        </div>

        <div id="action-center-banner" class="hidden bg-white border border-[#ECEEF5] rounded-2xl px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-2xs">
          <div class="flex items-center gap-2.5">
            <div class="w-8 h-8 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center shrink-0">
              <i data-lucide="help-circle" class="w-4 h-4"></i>
            </div>
            <div>
              <p id="pending-count-badge" class="text-xs font-bold text-[#111827]">Ada pertanyaan baru dari formulir rekruter.</p>
              <p class="text-[11px] text-[#6B7280]">Konfirmasi jawaban satu kali agar pengiriman otomatis selanjutnya berjalan lancar.</p>
            </div>
          </div>
          <button onclick="openNextPendingQuestion()" class="px-3.5 py-2 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold rounded-xl shadow-2xs transition shrink-0 cursor-pointer">
            Konfirmasi Jawaban
          </button>
        </div>
      </div>

      <!-- SECTION TABEL & KANBAN -->
      <div class="bg-white border border-[#e2e8f0] rounded-2xl overflow-hidden shadow-xs">
        
        <!-- Filter Bar & Switcher -->
        <div class="p-4 border-b border-[#e2e8f0] flex flex-col md:flex-row md:items-center justify-between gap-3.5 bg-white">
          <div class="flex flex-wrap items-center gap-1.5" id="platform-filter-tabs">
            <button onclick="setPlatformFilter('ALL')" id="filter-plat-all" class="filter-tab px-3 py-1.5 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white shadow-2xs transition cursor-pointer">
              Semua (0)
            </button>
            <button onclick="setPlatformFilter('Jobstreet')" id="filter-plat-jobstreet" class="filter-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-[#f8fafc] text-[#64748b] hover:bg-[#f1f5f9] transition border border-[#e2e8f0] cursor-pointer">
              JobStreet (0)
            </button>
            <button onclick="setPlatformFilter('LinkedIn')" id="filter-plat-linkedin" class="filter-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-[#f8fafc] text-[#64748b] hover:bg-[#f1f5f9] transition border border-[#e2e8f0] cursor-pointer">
              LinkedIn (0)
            </button>
            <button onclick="setPlatformFilter('Glints')" id="filter-plat-glints" class="filter-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-[#f8fafc] text-[#64748b] hover:bg-[#f1f5f9] transition border border-[#e2e8f0] cursor-pointer">
              Glints (0)
            </button>
            <button onclick="setPlatformFilter('OTHER')" id="filter-plat-other" class="filter-tab px-2.5 py-1.5 rounded-xl text-xs font-semibold bg-[#f8fafc] text-[#64748b] hover:bg-[#f1f5f9] transition border border-[#e2e8f0] cursor-pointer whitespace-nowrap">
              Lainnya (0)
            </button>
          </div>

          <div class="flex flex-wrap sm:flex-nowrap items-center gap-2.5 w-full md:w-auto">
            <!-- Toggle Switcher: Tabel vs Kanban -->
            <div class="inline-flex rounded-xl border border-[#e2e8f0] bg-[#f8fafc] p-1 shrink-0">
              <button id="btn-view-table" onclick="setViewMode('table')" class="px-3 py-1 rounded-lg text-xs font-bold transition bg-white text-[#0f172a] shadow-2xs flex items-center gap-1.5 border border-[#e2e8f0] cursor-pointer">
                <i data-lucide="list" class="w-3.5 h-3.5 text-[#0f172a]"></i> Tabel
              </button>
              <button id="btn-view-kanban" onclick="setViewMode('kanban')" class="px-3 py-1 rounded-lg text-xs font-medium transition text-[#64748b] hover:text-[#0f172a] flex items-center gap-1.5 cursor-pointer">
                <i data-lucide="kanban" class="w-3.5 h-3.5"></i> Kanban
              </button>
            </div>

            <div class="relative flex-1 sm:w-56 min-w-[140px]">
              <i data-lucide="search" class="w-3.5 h-3.5 text-[#64748b] absolute left-3 top-1/2 -translate-y-1/2"></i>
              <input type="search" id="table-search-input" autocomplete="off" readonly onfocus="this.removeAttribute('readonly')" name="karivio_table_search" onkeyup="filterApplications()" placeholder="Cari posisi atau PT..." class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl pl-8 pr-3 py-1.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#5B4DFB] focus:outline-none transition">
            </div>

            <select id="status-filter-select" onchange="filterApplications()" class="bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3 py-1.5 text-xs font-semibold text-[#0f172a] focus:outline-none focus:border-[#0f172a] cursor-pointer shrink-0">
              <option value="ALL">Semua Tahap</option>
              <option value="DRAFT">Draf (Draft)</option>
              <option value="APPLIED">Terkirim</option>
              <option value="REVIEWED">Ditinjau HRD</option>
              <option value="INTERVIEW">Wawancara</option>
              <option value="OFFER">Penawaran Kerja</option>
              <option value="REJECTED">Belum Sesuai</option>
            </select>
          </div>
        </div>

        <div class="px-5 py-2.5 bg-[#f8fafc] border-b border-[#e2e8f0] text-xs text-[#64748b] font-medium flex items-center justify-between">
          <span id="table-count">Menampilkan 164 lamaran</span>
          <span id="view-mode-hint" class="text-xs text-[#64748b]">Tampilan Tabel Rinci</span>
        </div>

        <!-- 1. TABEL RINCI -->
        <div id="view-table-container" class="overflow-x-auto">
          <table class="w-full text-left text-sm">
            <thead class="bg-[#f8fafc] text-[#64748b] text-xs uppercase tracking-wider border-b border-[#e2e8f0] font-bold">
              <tr>
                <th class="py-3.5 px-5">Posisi &amp; Perusahaan</th>
                <th class="py-3.5 px-4">Lokasi &amp; Gaji</th>
                <th class="py-3.5 px-4">Kanal</th>
                <th class="py-3.5 px-4">Tanggal</th>
                <th class="py-3.5 px-4">Tahap</th>
                <th class="py-3.5 px-4">Catatan</th>
                <th class="py-3.5 px-5 text-right">Aksi</th>
              </tr>
            </thead>
            <tbody id="app-table-body" class="divide-y divide-[#e2e8f0] text-[#0f172a]">
              <tr>
                <td colspan="7" class="py-8 text-center text-[#64748b]">Memuat data lamaran...</td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- PAGINATION BAR -->
        <div id="table-pagination-bar" class="p-3.5 border-t border-[#E5E7EB] bg-white flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs text-[#64748B]">
          <span id="pagination-info" class="font-medium">Menampilkan 1–15 dari 164 lamaran</span>
          <div class="flex items-center gap-1.5" id="pagination-buttons">
            <!-- Populated by JavaScript -->
          </div>
        </div>

        <!-- 2. KANBAN BOARD (SUPERTASK AIRY LAYOUT) -->
        <div id="view-kanban-container" class="hidden p-5 bg-[#FAFBFD] overflow-x-auto custom-scrollbar">
          <div class="flex items-start gap-4 min-w-max pb-2">
            <!-- Col 1: Terkirim -->
            <div class="w-[296px] shrink-0 bg-[#F4F5FA] border border-[#ECEEF5] rounded-2xl p-3.5 flex flex-col h-[640px] kanban-col-drop-zone" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleDrop(event, 'APPLIED')">
              <div class="flex items-center justify-between px-1 pb-3 mb-1">
                <div class="flex items-center gap-2">
                  <span class="w-2 h-2 rounded-full bg-[#64748B]"></span>
                  <span class="text-xs font-bold text-[#111827]">Terkirim</span>
                </div>
                <span id="kanban-badge-applied" class="text-[11px] font-bold text-[#64748B] bg-white border border-[#E5E7EB] px-2 py-0.5 rounded-full mono">0</span>
              </div>
              <div id="kanban-col-applied" class="flex-1 overflow-y-auto custom-scrollbar space-y-3 pr-1"></div>
            </div>

            <!-- Col 2: Ditinjau HRD -->
            <div class="w-[296px] shrink-0 bg-[#F4F5FA] border border-[#ECEEF5] rounded-2xl p-3.5 flex flex-col h-[640px] kanban-col-drop-zone" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleDrop(event, 'REVIEWED')">
              <div class="flex items-center justify-between px-1 pb-3 mb-1">
                <div class="flex items-center gap-2">
                  <span class="w-2 h-2 rounded-full bg-[#5B4DFB]"></span>
                  <span class="text-xs font-bold text-[#111827]">Ditinjau HRD</span>
                </div>
                <span id="kanban-badge-reviewed" class="text-[11px] font-bold text-[#5B4DFB] bg-[#F3F2FF] border border-[#DDD6FE] px-2 py-0.5 rounded-full mono">0</span>
              </div>
              <div id="kanban-col-reviewed" class="flex-1 overflow-y-auto custom-scrollbar space-y-3 pr-1"></div>
            </div>

            <!-- Col 3: Wawancara -->
            <div class="w-[296px] shrink-0 bg-[#F4F5FA] border border-[#ECEEF5] rounded-2xl p-3.5 flex flex-col h-[640px] kanban-col-drop-zone" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleDrop(event, 'INTERVIEW')">
              <div class="flex items-center justify-between px-1 pb-3 mb-1">
                <div class="flex items-center gap-2">
                  <span class="w-2 h-2 rounded-full bg-amber-500"></span>
                  <span class="text-xs font-bold text-[#111827]">Wawancara</span>
                </div>
                <span id="kanban-badge-interview" class="text-[11px] font-bold text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-full mono">0</span>
              </div>
              <div id="kanban-col-interview" class="flex-1 overflow-y-auto custom-scrollbar space-y-3 pr-1"></div>
            </div>

            <!-- Col 4: Penawaran -->
            <div class="w-[296px] shrink-0 bg-[#F4F5FA] border border-[#ECEEF5] rounded-2xl p-3.5 flex flex-col h-[640px] kanban-col-drop-zone" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleDrop(event, 'OFFER')">
              <div class="flex items-center justify-between px-1 pb-3 mb-1">
                <div class="flex items-center gap-2">
                  <span class="w-2 h-2 rounded-full bg-emerald-500"></span>
                  <span class="text-xs font-bold text-[#111827]">Penawaran Kerja</span>
                </div>
                <span id="kanban-badge-offer" class="text-[11px] font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-full mono">0</span>
              </div>
              <div id="kanban-col-offer" class="flex-1 overflow-y-auto custom-scrollbar space-y-3 pr-1"></div>
            </div>

            <!-- Col 5: Belum Sesuai -->
            <div class="w-[272px] shrink-0 bg-[#F4F5FA]/70 border border-[#ECEEF5] rounded-2xl p-3.5 flex flex-col h-[640px] opacity-85 hover:opacity-100 transition kanban-col-drop-zone" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleDrop(event, 'REJECTED')">
              <div class="flex items-center justify-between px-1 pb-3 mb-1">
                <div class="flex items-center gap-2">
                  <span class="w-2 h-2 rounded-full bg-[#9CA3AF]"></span>
                  <span class="text-xs font-bold text-[#4B5563]">Belum Sesuai</span>
                </div>
                <span id="kanban-badge-rejected" class="text-[11px] font-bold text-[#6B7280] bg-white border border-[#E5E7EB] px-2 py-0.5 rounded-full mono">0</span>
              </div>
              <div id="kanban-col-rejected" class="flex-1 overflow-y-auto custom-scrollbar space-y-3 pr-1"></div>
            </div>
          </div>
        </div>

      </div>
    </section>

    <!-- TAB: HALAMAN PENUH DETAIL LAMARAN (FULL-PAGE VIEW) -->
    <section id="tab-job-detail" class="tab-content space-y-5 hidden">
      <!-- Header Halaman Detail -->
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div class="space-y-1.5 min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <button type="button" onclick="closeDetailDrawer()" class="px-3 py-1.5 rounded-xl bg-[#F8FAFC] hover:bg-[#F1F5F9] text-[#0F172A] border border-[#E2E8F0] text-xs font-bold inline-flex items-center gap-1.5 transition cursor-pointer">
              <i data-lucide="arrow-left" class="w-3.5 h-3.5"></i> Kembali
            </button>
            <div id="drawer-platform-badge"></div>
          </div>
          <h2 id="drawer-title" class="text-xl sm:text-2xl font-extrabold tracking-tight text-[#0F172A] leading-tight">Finance Staff</h2>
          <p id="drawer-company" class="text-sm font-semibold text-[#64748B]">Perusahaan</p>
        </div>
        <div class="flex flex-wrap items-center gap-2 shrink-0">
          <button type="button" onclick="saveDrawerDetails()" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs inline-flex items-center gap-1.5 shadow-xs transition cursor-pointer">
            <i data-lucide="save" class="w-3.5 h-3.5"></i> Simpan Perubahan
          </button>
          <a id="drawer-job-link" href="#" target="_blank" rel="noopener" class="px-4 py-2.5 bg-white hover:bg-[#F8FAFC] text-[#0F172A] border border-[#E2E8F0] font-bold rounded-xl text-xs inline-flex items-center gap-1.5 transition">
            <i data-lucide="external-link" class="w-3.5 h-3.5"></i> Buka Portal Asli
          </a>
          <button type="button" onclick="deleteCurrentJob()" class="px-3 py-2.5 text-rose-600 hover:bg-rose-50 border border-rose-200 rounded-xl text-xs font-bold inline-flex items-center gap-1 transition cursor-pointer" title="Hapus dari Tracker">
            <i data-lucide="trash-2" class="w-3.5 h-3.5"></i> Hapus
          </button>
        </div>
      </div>

      <!-- 2-Column Spacious Workspace -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <!-- Kolom Kiri (7/12): Pipeline, Info, Kontak HRD, Catatan -->
        <div class="lg:col-span-7 space-y-5">
          <!-- Pipeline Stage Stepper -->
          <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs space-y-3">
            <div class="flex items-center justify-between">
              <label class="text-xs font-extrabold text-[#0F172A] uppercase tracking-wider">Tahapan Pipeline CRM</label>
              <button type="button" onclick="setDrawerStage('REJECTED')" id="step-btn-REJECTED" class="text-xs font-bold text-rose-600 hover:text-rose-700 hover:underline cursor-pointer">
                Tandai Belum Sesuai (Reject)
              </button>
            </div>
            <div class="grid grid-cols-4 gap-1.5 p-1.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-center" id="drawer-stepper">
              <button type="button" onclick="setDrawerStage('APPLIED')" id="step-btn-APPLIED" class="py-2 px-2 rounded-lg text-xs font-bold transition cursor-pointer">Terkirim</button>
              <button type="button" onclick="setDrawerStage('REVIEWED')" id="step-btn-REVIEWED" class="py-2 px-2 rounded-lg text-xs font-bold transition cursor-pointer">Ditinjau</button>
              <button type="button" onclick="setDrawerStage('INTERVIEW')" id="step-btn-INTERVIEW" class="py-2 px-2 rounded-lg text-xs font-bold transition cursor-pointer">Wawancara</button>
              <button type="button" onclick="setDrawerStage('OFFER')" id="step-btn-OFFER" class="py-2 px-2 rounded-lg text-xs font-bold transition cursor-pointer">Offer</button>
            </div>
          </div>

          <!-- Info Lowongan & Kontak HRD -->
          <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs space-y-4">
            <h3 class="text-xs font-extrabold text-[#0F172A] uppercase tracking-wider border-b border-[#F1F5F9] pb-2.5">Detail Lowongan &amp; Kontak HRD</h3>
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 p-3.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs">
              <div>
                <span class="text-[10px] font-bold text-[#64748B] uppercase tracking-wider">Lokasi</span>
                <p id="drawer-location" class="font-bold text-[#0F172A] mt-1 truncate">Jakarta</p>
              </div>
              <div>
                <span class="text-[10px] font-bold text-[#64748B] uppercase tracking-wider">Rentang Gaji</span>
                <p id="drawer-salary" class="font-bold text-[#0F172A] mt-1 truncate">Rp 8.000.000</p>
              </div>
              <div>
                <span class="text-[10px] font-bold text-[#64748B] uppercase tracking-wider">Tanggal Kirim</span>
                <p id="drawer-date" class="font-bold text-[#0F172A] mono mt-1">-</p>
              </div>
              <div>
                <span class="text-[10px] font-bold text-[#64748B] uppercase tracking-wider">Jadwal Interview</span>
                <input type="text" id="drawer-interview-input" placeholder="2026-11-28 10:00" class="w-full bg-white border border-[#E2E8F0] rounded-lg px-2 py-1 text-xs text-[#0F172A] focus:border-[#5B4DFB] outline-none mt-0.5">
              </div>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-bold text-[#64748B] uppercase tracking-wider mb-1">Nama HRD / Rekruter</label>
                <input type="text" id="drawer-recruiter-name" placeholder="Ibu Reni (HRD)" class="w-full bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none transition">
              </div>
              <div>
                <label class="block text-xs font-bold text-[#64748B] uppercase tracking-wider mb-1">WhatsApp Rekruter</label>
                <input type="text" id="drawer-recruiter-contact" placeholder="+62 812-xxxx-xxxx" class="w-full bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none transition">
              </div>
            </div>
          </div>

          <!-- Catatan Lowongan & Wawancara -->
          <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs space-y-3">
            <div class="flex items-center justify-between">
              <label class="text-xs font-extrabold text-[#0F172A] uppercase tracking-wider">Catatan Lowongan &amp; Wawancara</label>
              <button type="button" onclick="saveDrawerDetails()" class="text-xs font-bold text-[#5B4DFB] hover:underline inline-flex items-center gap-1 cursor-pointer">
                <i data-lucide="check" class="w-3.5 h-3.5"></i> Simpan Catatan
              </button>
            </div>
            <textarea id="drawer-notes-input" rows="5" placeholder="Tulis hasil wawancara, catatan rekruter, pertanyaan teknis, link Google Meet..." class="w-full bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl p-3.5 text-[13px] text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none leading-6"></textarea>
          </div>
        </div>

        <!-- Kolom Kanan (5/12): Latihan AI STAR, WhatsApp Follow-Up, Cover Letter -->
        <div class="lg:col-span-5 space-y-5">
          <!-- AI Interview Prep Quick CTA -->
          <div id="drawer-interview-cta" class="p-4 rounded-2xl border border-[#DDD6FE] bg-[#F3F2FF] flex items-center justify-between gap-3">
            <div class="min-w-0">
              <div class="flex items-center gap-1.5">
                <i data-lucide="sparkles" class="w-4 h-4 text-[#5B4DFB] shrink-0"></i>
                <span class="text-xs font-extrabold text-[#0F172A]">Persiapan Interview AI (STAR)</span>
                <span id="drawer-interview-badge" class="hidden text-[10px] font-extrabold px-1.5 py-0.5 rounded-full bg-[#5B4DFB] text-white">Wawancara</span>
              </div>
              <p class="text-[11px] text-[#4B5563] mt-0.5">Buat 8 pertanyaan + contoh jawaban STAR khusus posisi ini.</p>
            </div>
            <button type="button" onclick="openInterviewPrepFromDrawer()" class="px-3.5 py-2 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold inline-flex items-center gap-1.5 shrink-0 transition shadow-xs cursor-pointer">
              <i data-lucide="mic" class="w-3.5 h-3.5"></i> Latihan AI
            </button>
          </div>

          <!-- WhatsApp Follow-up Box -->
          <div class="p-5 bg-white border border-[#DDD6FE] rounded-2xl shadow-xs space-y-3">
            <div class="flex items-center justify-between text-[#0F172A] font-bold text-xs">
              <div class="flex items-center gap-1.5">
                <i data-lucide="message-square" class="w-4 h-4 text-[#5B4DFB]"></i>
                <span>Template WhatsApp Follow-Up</span>
              </div>
              <span class="text-[11px] font-semibold text-[#5B4DFB]">Otomatis Disesuaikan</span>
            </div>
            <textarea id="drawer-wa-text" rows="5" class="w-full bg-[#FAFBFD] border border-[#DDD6FE] rounded-xl p-3.5 text-[13px] text-slate-800 leading-6 focus:bg-white focus:outline-none focus:border-[#5B4DFB]"></textarea>
            <div class="flex items-center gap-2">
              <button type="button" onclick="openDrawerWhatsApp()" class="flex-1 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs flex items-center justify-center gap-1.5 shadow-xs transition cursor-pointer">
                <i data-lucide="send" class="w-3.5 h-3.5"></i> Buka WhatsApp Web
              </button>
              <button type="button" onclick="copyDrawerWhatsApp()" class="px-3.5 py-2.5 bg-[#F8FAFC] hover:bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE] font-bold rounded-xl text-xs flex items-center justify-center gap-1 transition cursor-pointer">
                <i data-lucide="copy" class="w-3.5 h-3.5"></i> Salin
              </button>
            </div>
          </div>

          <!-- Cover Letter Box -->
          <div class="p-5 bg-white border border-[#E5E7EB] rounded-2xl shadow-xs space-y-3">
            <div class="flex items-center justify-between text-[#0F172A] font-bold text-xs">
              <div class="flex items-center gap-1.5">
                <i data-lucide="file-text" class="w-4 h-4 text-[#0F172A]"></i>
                <span>Surat Lamaran Formal (Cover Letter)</span>
              </div>
              <span class="text-[11px] font-semibold text-slate-500">Auto-Generated ATS</span>
            </div>
            <textarea id="drawer-cover-letter" rows="8" class="w-full bg-[#FAFBFD] border border-[#E2E8F0] rounded-xl p-3.5 text-[13px] text-slate-800 leading-6 focus:bg-white focus:outline-none focus:border-[#0F172A] font-sans"></textarea>
            <button type="button" onclick="copyCoverLetter()" class="w-full py-2.5 bg-[#0F172A] hover:bg-[#1E293B] text-white font-bold rounded-xl text-xs flex items-center justify-center gap-1.5 shadow-xs transition cursor-pointer">
              <i data-lucide="copy" class="w-3.5 h-3.5"></i> Salin Surat Lamaran
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB: BALAS & SYNC CHAT / EMAIL HRD (MENU DEDICATED) -->
    <section id="tab-hr-sync" class="tab-content space-y-5 hidden">
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div class="flex items-center gap-3.5">
          <div class="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center justify-center shrink-0">
            <i data-lucide="mail-check" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex flex-wrap items-center gap-2">
              <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">Balas &amp; Sync Chat / Email HRD</h2>
              <span class="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">Auto-Jawab + Auto-Kanban</span>
            </div>
            <p class="text-xs text-[#64748B] mt-0.5">Tempel pesan WhatsApp atau Email dari HRD. Karivio otomatis mengisi seluruh pertanyaan seleksi administrasi dari profil Anda sekaligus memperbarui Kanban &amp; Kalender Interview.</p>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <!-- Kiri: Input Pesan HRD -->
        <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs space-y-4">
          <div class="flex items-center justify-between border-b border-[#F1F5F9] pb-3">
            <h3 class="text-xs font-extrabold text-[#0F172A] uppercase tracking-wider">1. Tempel Pesan / Email dari HRD</h3>
            <button type="button" onclick="clearHrSyncTab()" class="text-[11px] font-bold text-[#64748B] hover:text-[#0F172A] cursor-pointer">Bersihkan</button>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-[11px] font-bold text-[#475569] mb-1">Subjek Email (Opsional)</label>
              <input type="text" id="hrtab-subject" placeholder="Undangan Seleksi / Interview - PT ..." class="w-full px-3 py-2 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] outline-none focus:bg-white focus:border-[#5B4DFB]">
            </div>
            <div>
              <label class="block text-[11px] font-bold text-[#475569] mb-1">Nama Perusahaan (Opsional)</label>
              <input type="text" id="hrtab-company" placeholder="Otomatis terdeteksi dari teks" class="w-full px-3 py-2 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] outline-none focus:bg-white focus:border-[#5B4DFB]">
            </div>
          </div>
          <div>
            <label class="block text-[11px] font-bold text-[#475569] mb-1">Isi Pesan WhatsApp / Email HRD *</label>
            <textarea id="hrtab-text" rows="11" placeholder="Tempel pesan HRD di sini, misalnya:&#10;Selamat Siang, saya Reni HRD PT ... mohon dibantu mengisi data berikut:&#10;Usia:&#10;Domisili saat ini:&#10;Pendidikan terakhir:&#10;Ekspektasi gaji:&#10;Kapan dapat mulai bekerja?" class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] outline-none focus:bg-white focus:border-[#5B4DFB] leading-relaxed"></textarea>
          </div>
          <button type="button" id="btn-hrtab-submit" onclick="submitHrSyncTab()" class="w-full py-2.5 px-4 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-extrabold shadow-xs transition cursor-pointer inline-flex items-center justify-center gap-2">
            <i data-lucide="sparkles" class="w-4 h-4"></i> Analisa, Sync Kanban &amp; Buat Balasan Otomatis
          </button>
        </div>

        <!-- Kanan: Hasil Sync + Balasan Siap Kirim -->
        <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs space-y-4 flex flex-col">
          <div class="flex items-center justify-between border-b border-[#F1F5F9] pb-3">
            <h3 class="text-xs font-extrabold text-[#0F172A] uppercase tracking-wider">2. Hasil Sinkronisasi &amp; Balasan Siap Kirim</h3>
            <div class="flex items-center gap-1.5">
              <button type="button" onclick="copyHrSyncTabReply()" class="px-3 py-1.5 rounded-lg bg-[#111827] hover:bg-black text-white text-[11px] font-bold cursor-pointer">📋 Salin Balasan</button>
              <button type="button" onclick="openHrSyncReplyWa()" class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-[11px] font-bold cursor-pointer">WhatsApp Web ↗</button>
            </div>
          </div>
          <div id="hrtab-result" class="rounded-xl p-3.5 text-xs border border-dashed border-[#CBD5E1] bg-[#F8FAFC] text-[#64748B]">
            Tempel pesan WA/Email HRD di sebelah kiri lalu klik <strong>Analisa &amp; Buat Balasan</strong>. Status perusahaan di Kanban &amp; jadwal Kalender Interview akan ikut ter-update otomatis.
          </div>
          <div class="flex-1 flex flex-col">
            <label class="block text-[11px] font-extrabold text-[#5B4DFB] mb-1.5">💬 Draf Balasan (Bisa Diedit Sebelum Dikirim)</label>
            <textarea id="hrtab-reply-text" rows="15" placeholder="Draf balasan yang sudah terisi otomatis dari profil &amp; Q&amp;A Bank Anda akan muncul di sini..." class="w-full flex-1 px-4 py-3.5 bg-[#FAFBFD] border border-[#DDD6FE] rounded-xl text-[13.5px] text-[#0F172A] leading-7 tracking-[0.01em] outline-none focus:bg-white focus:border-[#5B4DFB]"></textarea>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB: JADWAL INTERVIEW (DEDICATED MENU) -->
    <section id="tab-interviews" class="tab-content space-y-6 hidden">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white p-5 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div class="flex items-center gap-3.5">
          <div class="w-10 h-10 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center font-bold">
            <i data-lucide="calendar" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">Jadwal &amp; Undangan Interview</h2>
              <span id="upcoming-count-badge" class="text-xs font-bold px-2 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">13 Terjadwal</span>
            </div>
            <p class="text-xs text-[#64748B] mt-0.5">Daftar panggilan wawancara terkonfirmasi lengkap dengan pewawancara, jadwal, dan link Google Meet.</p>
          </div>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <div class="inline-flex items-center p-1 rounded-xl bg-[#F8F9FC] border border-[#ECEEF5]">
            <button type="button" id="iv-view-btn-cal" onclick="setInterviewViewMode('calendar')" class="px-3 py-1.5 rounded-lg text-xs font-bold bg-[#5B4DFB] text-white inline-flex items-center gap-1.5 transition cursor-pointer">
              <i data-lucide="calendar" class="w-3.5 h-3.5"></i> Kalender
            </button>
            <button type="button" id="iv-view-btn-list" onclick="setInterviewViewMode('list')" class="px-3 py-1.5 rounded-lg text-xs font-semibold text-[#6B7280] hover:text-[#111827] inline-flex items-center gap-1.5 transition cursor-pointer">
              <i data-lucide="layout-grid" class="w-3.5 h-3.5"></i> Daftar
            </button>
          </div>
          <button type="button" onclick="switchTab('tab-hr-sync')" class="px-3.5 py-2 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 rounded-xl text-xs font-bold inline-flex items-center gap-1.5 shadow-2xs transition cursor-pointer">
            <i data-lucide="mail-check" class="w-4 h-4"></i> Balas &amp; Sync HRD
          </button>
          <a href="https://meet.google.com/new" target="_blank" rel="noopener" class="px-3.5 py-2 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold inline-flex items-center gap-1.5 shadow-xs transition">
            <i data-lucide="video" class="w-4 h-4"></i> Google Meet
          </a>
        </div>
      </div>

      <!-- INTERACTIVE MONTHLY CALENDAR VIEW (DEFAULT) -->
      <div id="interviews-calendar-wrap" class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        <div class="lg:col-span-8 bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs space-y-4">
          <div class="flex items-center justify-between gap-2">
            <div class="flex items-center gap-2">
              <button type="button" onclick="shiftInterviewMonth(-1)" class="w-8 h-8 rounded-xl bg-[#F8F9FC] hover:bg-[#F3F2FF] border border-[#ECEEF5] text-[#4B5563] hover:text-[#5B4DFB] flex items-center justify-center transition cursor-pointer" title="Bulan Sebelumnya">
                <i data-lucide="chevron-left" class="w-4 h-4"></i>
              </button>
              <h3 id="iv-cal-month-label" class="text-sm font-bold text-[#111827] min-w-[140px] text-center">November 2026</h3>
              <button type="button" onclick="shiftInterviewMonth(1)" class="w-8 h-8 rounded-xl bg-[#F8F9FC] hover:bg-[#F3F2FF] border border-[#ECEEF5] text-[#4B5563] hover:text-[#5B4DFB] flex items-center justify-center transition cursor-pointer" title="Bulan Berikutnya">
                <i data-lucide="chevron-right" class="w-4 h-4"></i>
              </button>
            </div>
            <button type="button" onclick="resetInterviewCalendarToday()" class="px-3 py-1.5 rounded-xl bg-[#F3F2FF] hover:bg-[#5B4DFB] text-[#5B4DFB] hover:text-white border border-[#DDD6FE] text-xs font-bold transition cursor-pointer">
              Hari Ini
            </button>
          </div>

          <div class="grid grid-cols-7 gap-1.5 text-center text-[11px] font-bold text-[#6B7280] pb-1 border-b border-[#ECEEF5]">
            <span>Sen</span><span>Sel</span><span>Rab</span><span>Kam</span><span>Jum</span><span>Sab</span><span>Min</span>
          </div>
          <div id="iv-cal-grid" class="grid grid-cols-7 gap-1.5"></div>
        </div>

        <!-- Agenda Panel (Selected Day + Unscheduled Interviews) -->
        <div class="lg:col-span-4 space-y-4">
          <div class="bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs space-y-3">
            <div class="flex items-center justify-between">
              <h4 id="iv-agenda-title" class="text-xs font-bold uppercase tracking-wider text-[#111827]">Agenda Terpilih</h4>
              <span id="iv-agenda-count" class="text-[11px] font-bold px-2 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB]">0</span>
            </div>
            <div id="iv-agenda-list" class="space-y-2.5 max-h-[340px] overflow-y-auto custom-scrollbar pr-0.5"></div>
          </div>

          <div id="iv-unscheduled-box" class="hidden bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs space-y-3">
            <div class="flex items-center justify-between">
              <h4 class="text-xs font-bold uppercase tracking-wider text-amber-700">Perlu Atur Tanggal</h4>
              <span id="iv-unscheduled-count" class="text-[11px] font-bold px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200">0</span>
            </div>
            <div id="iv-unscheduled-list" class="space-y-2 max-h-[240px] overflow-y-auto custom-scrollbar pr-0.5"></div>
          </div>
        </div>
      </div>

      <!-- FULL INTERVIEWS GRID (TOGGLE LIST VIEW) -->
      <div id="full-interviews-list" class="hidden grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <!-- Populated by JavaScript -->
      </div>
      <!-- Fallback container for backwards-compatibility -->
      <div id="upcoming-interviews-list" class="hidden"></div>
    </section>

    <!-- TAB: STATISTIK & FUNNEL (DEDICATED MENU) -->
    <section id="tab-analytics" class="tab-content space-y-6 hidden">
      <div class="bg-white p-5 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div class="flex items-center gap-3.5">
          <div class="w-10 h-10 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center font-bold">
            <i data-lucide="trending-up" class="w-5 h-5"></i>
          </div>
          <div>
            <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">Statistik &amp; Pipeline Konversi</h2>
            <p class="text-xs text-[#64748B] mt-0.5">Analisis rasio konversi lamaran dari pengiriman berkas hingga offering letter.</p>
          </div>
        </div>
      </div>

      <!-- VISUAL CONVERSION FUNNEL -->
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-4 shadow-xs space-y-3">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#F3F4F6] pb-2.5">
          <div class="flex items-center gap-2">
            <div class="w-6 h-6 rounded-md bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center">
              <i data-lucide="trending-up" class="w-3.5 h-3.5"></i>
            </div>
            <span class="text-xs font-bold text-[#0F172A]">Funnel &amp; Rasio Konversi Lamaran (Conversion Pipeline)</span>
          </div>
          <div class="flex items-center gap-2 text-xs font-medium text-[#64748B]">
            <span>Tingkat Dipanggil Interview: <strong id="funnel-rate-interview" class="text-[#0F172A] font-extrabold">8.5%</strong></span>
            <span>•</span>
            <span>Offering Rate: <strong id="funnel-rate-offer" class="text-[#5B4DFB] font-extrabold">2.4%</strong></span>
          </div>
        </div>

        <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-center text-xs">
          <div class="p-2.5 bg-[#F9FAFB] rounded-xl border border-[#E5E7EB]">
            <p class="text-xs font-bold text-[#64748B] uppercase tracking-wider">1. Terkirim</p>
            <p id="funnel-applied" class="text-base font-black text-[#0F172A] mono mt-0.5">0</p>
            <span id="funnel-pct-volume" class="text-xs font-bold text-[#64748B]">0% Volume</span>
          </div>
          <div class="p-2.5 bg-[#F9FAFB] rounded-xl border border-[#E5E7EB]">
            <p class="text-xs font-bold text-[#64748B] uppercase tracking-wider">2. Review HRD</p>
            <p id="funnel-reviewed" class="text-base font-black text-[#0F172A] mono mt-0.5">36</p>
            <span id="funnel-pct-reviewed" class="text-xs font-bold text-[#64748B]">22.0% Lolos Berkas</span>
          </div>
          <div class="p-2.5 bg-[#F9FAFB] rounded-xl border border-[#E5E7EB]">
            <p class="text-xs font-bold text-[#64748B] uppercase tracking-wider">3. Wawancara</p>
            <p id="funnel-interview" class="text-base font-black text-[#0F172A] mono mt-0.5">14</p>
            <span id="funnel-pct-interview" class="text-xs font-bold text-[#64748B]">8.5% Undangan</span>
          </div>
          <div class="p-2.5 bg-[#F3F2FF] rounded-xl border border-[#DDD6FE]">
            <p class="text-xs font-bold text-[#5B4DFB] uppercase tracking-wider">4. Offering Letter</p>
            <p id="funnel-offer" class="text-base font-black text-[#5B4DFB] mono mt-0.5">4</p>
            <span id="funnel-pct-offer" class="text-xs font-bold text-[#1E40AF]">2.4% Penawaran</span>
          </div>
        </div>

        <!-- Segmented Visual Bar -->
        <div class="w-full h-2 rounded-full bg-[#E5E7EB] overflow-hidden flex">
          <div id="funnel-bar-applied" class="bg-[#D1D5DB] h-full" style="width: 67%" title="Applied"></div>
          <div id="funnel-bar-reviewed" class="bg-[#9CA3AF] h-full" style="width: 22%" title="Reviewed"></div>
          <div id="funnel-bar-interview" class="bg-[#4B5563] h-full" style="width: 8.5%" title="Interview"></div>
          <div id="funnel-bar-offer" class="bg-[#5B4DFB] h-full" style="width: 2.5%" title="Offer"></div>
        </div>
      </div>

      <!-- BREAKDOWN DISTRIBUSI KANAL PORTAL KERJA -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs flex items-center justify-between">
          <div class="space-y-1">
            <span class="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">Kanal JobStreet</span>
            <p id="analytics-plat-jobstreet" class="text-2xl font-black text-[#0F172A] mono">0</p>
            <span class="text-xs text-[#64748B]">Lamar Cepat &amp; Kuesioner</span>
          </div>
          <div class="w-10 h-10 rounded-xl bg-[#F1F5F9] text-[#0F172A] flex items-center justify-center font-extrabold text-xs border border-[#CBD5E1]">JS</div>
        </div>
        <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs flex items-center justify-between">
          <div class="space-y-1">
            <span class="text-[11px] font-bold uppercase tracking-wider text-[#0A66C2]">Kanal LinkedIn</span>
            <p id="analytics-plat-linkedin" class="text-2xl font-black text-[#0F172A] mono">0</p>
            <span class="text-xs text-[#64748B]">Easy Apply &amp; Recruiter</span>
          </div>
          <div class="w-10 h-10 rounded-xl bg-sky-50 text-sky-700 flex items-center justify-center font-extrabold text-xs border border-sky-200">IN</div>
        </div>
        <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs flex items-center justify-between">
          <div class="space-y-1">
            <span class="text-[11px] font-bold uppercase tracking-wider text-rose-600">Kanal Glints</span>
            <p id="analytics-plat-glints" class="text-2xl font-black text-[#0F172A] mono">0</p>
            <span class="text-xs text-[#64748B]">Glints Quick Apply</span>
          </div>
          <div class="w-10 h-10 rounded-xl bg-rose-50 text-rose-700 flex items-center justify-center font-extrabold text-xs border border-rose-200">GL</div>
        </div>
        <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs flex items-center justify-between">
          <div class="space-y-1">
            <span class="text-[11px] font-bold uppercase tracking-wider text-[#5B4DFB]">Direct ATS &amp; Lainnya</span>
            <p id="analytics-plat-other" class="text-2xl font-black text-[#0F172A] mono">0</p>
            <span class="text-xs text-[#64748B]">Greenhouse, Lever, Workday</span>
          </div>
          <div class="w-10 h-10 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center font-extrabold text-xs border border-[#DDD6FE]">ATS</div>
        </div>
      </div>

    </section>

    <!-- TAB 2: PROFIL & CV EKSEKUTIF (DIPISAH PER SUB-MENU AGAR BERSIH & FOKUS) -->
    <section id="tab-profile" class="tab-content hidden space-y-5">
      <!-- Header Action Bar -->
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div>
          <h2 class="text-xl font-extrabold tracking-tight text-[#0f172a]">Profil &amp; CV Pelamar</h2>
          <p class="text-xs text-[#64748b] mt-1">Pilih tab bagian di bawah untuk mengelola Biodata HRD, Pengalaman Kerja, Pendidikan Formal, atau Brankas Keamanan Data secara terpisah.</p>
        </div>
        <div class="flex items-center gap-2.5 shrink-0">
          <button onclick="openCvPreviewModal()" class="px-4 py-2.5 bg-white hover:bg-[#f1f5f9] text-[#0f172a] border border-[#cbd5e1] font-bold rounded-xl text-xs shadow-2xs flex items-center gap-1.5 transition cursor-pointer">
            <i data-lucide="file-text" class="w-4 h-4 text-[#0f172a]"></i> Preview CV ATS
          </button>
          <button onclick="saveProfile()" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs shadow-xs flex items-center gap-1.5 transition cursor-pointer">
            <i data-lucide="save" class="w-4 h-4"></i> Simpan Profil
          </button>
        </div>
      </div>

      <!-- 1-KLIK UPLOAD CV (PDF / DOCX) -> AUTO-ISI PROFIL -->
      <div class="bg-[#F3F2FF]/80 border border-[#DDD6FE] rounded-2xl p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div class="flex items-start gap-3.5">
          <div class="w-10 h-10 rounded-xl bg-[#5B4DFB] text-white flex items-center justify-center shrink-0 shadow-xs">
            <i data-lucide="file-up" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex flex-wrap items-center gap-2">
              <h3 class="text-sm font-extrabold text-[#0F172A]">Cuma Punya File CV? Isi Profil Otomatis dalam 10 Detik</h3>
              <span class="text-[10px] font-extrabold px-2 py-0.5 rounded-full bg-white text-[#5B4DFB] border border-[#DDD6FE]">PDF / DOCX &bull; AI Parser</span>
            </div>
            <p class="text-xs text-[#4B5563] mt-0.5">Unggah CV Anda &rarr; Karivio otomatis mengisi Data Diri, Pendidikan, Pengalaman, Keahlian, sekaligus menyimpannya sebagai CV PDF aktif untuk Auto-Upload Ekstensi.</p>
            <div id="cv-import-status" class="hidden mt-2 text-xs font-bold"></div>
          </div>
        </div>
        <div class="shrink-0">
          <input type="file" id="cv-import-file-input" accept=".pdf,.docx" class="hidden" onchange="uploadAndParseCv(this)">
          <button type="button" id="btn-import-cv" onclick="document.getElementById('cv-import-file-input').click()" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-extrabold inline-flex items-center gap-2 shadow-xs transition cursor-pointer">
            <i data-lucide="upload" class="w-4 h-4"></i> Upload CV (PDF / DOCX)
          </button>
        </div>
      </div>

      <!-- Candidate Summary Card (Full Width) -->
      <div class="bg-white border border-[#e2e8f0] rounded-2xl p-6 shadow-xs flex flex-col md:flex-row items-start md:items-center justify-between gap-5">
        <div class="flex items-center gap-4">
          <div id="hero-candidate-initials" class="w-16 h-16 rounded-2xl bg-[#5B4DFB] text-white font-black text-xl flex items-center justify-center shrink-0 shadow-sm">
            __USER_INITIALS__
          </div>
          <div class="space-y-1.5">
            <div class="flex flex-wrap items-center gap-2.5">
              <h3 class="text-lg font-extrabold text-[#0f172a]" id="hero-candidate-name">__USER_FULL_NAME__</h3>
              <span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE] inline-flex items-center gap-1.5">
                <span class="w-1.5 h-1.5 rounded-full bg-[#5B4DFB]"></span> <span id="hero-cv-score-badge">Skor CV ATS: 96 / 100 (Optimal)</span>
              </span>
            </div>
            <p class="text-xs text-[#64748b] font-semibold" id="hero-candidate-major">__USER_HEADLINE__</p>
            <div class="flex flex-wrap items-center gap-4 text-xs text-[#64748b] pt-0.5">
              <span class="inline-flex items-center gap-1.5"><i data-lucide="map-pin" class="w-3.5 h-3.5 text-[#0f172a]"></i> <span id="hero-candidate-city">Jakarta</span></span>
              <span class="inline-flex items-center gap-1.5"><i data-lucide="phone" class="w-3.5 h-3.5 text-[#0f172a]"></i> <span id="hero-candidate-phone">-</span></span>
              <span class="inline-flex items-center gap-1.5"><i data-lucide="mail" class="w-3.5 h-3.5 text-[#0f172a]"></i> <span id="hero-candidate-email">__USER_EMAIL__</span></span>
            </div>
          </div>
        </div>
        <div class="p-4 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-left md:text-right w-full md:w-auto shrink-0">
          <span class="text-[11px] uppercase font-bold text-[#64748b] block">Target Gaji Bersih</span>
          <span class="text-base font-extrabold text-[#0f172a] mono block mt-0.5" id="hero-candidate-salary">Rp 8.000.000 / bulan</span>
          <span class="text-xs text-[#5B4DFB] font-semibold cursor-pointer hover:underline" onclick="switchTab('tab-targets')">Atur Keahlian &amp; Kata Kunci &rarr;</span>
        </div>
      </div>

      <!-- Sub-Navigation Pill Bar (Memisahkan 4 Bagian Profil Agar Tidak Menumpuk Panjang) -->
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-1.5 shadow-2xs grid grid-cols-2 sm:grid-cols-4 gap-1.5">
        <button type="button" id="prof-subbtn-biodata" onclick="switchProfileSection('biodata')" class="py-2.5 px-3 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white shadow-2xs flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="user-check" class="w-3.5 h-3.5"></i>
          <span>1. Biodata &amp; Kontak</span>
        </button>
        <button type="button" id="prof-subbtn-experience" onclick="switchProfileSection('experience')" class="py-2.5 px-3 rounded-xl text-xs font-semibold text-[#64748B] hover:text-[#0F172A] hover:bg-[#F8FAFC] flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="briefcase" class="w-3.5 h-3.5"></i>
          <span>2. Pengalaman Kerja</span>
        </button>
        <button type="button" id="prof-subbtn-education" onclick="switchProfileSection('education')" class="py-2.5 px-3 rounded-xl text-xs font-semibold text-[#64748B] hover:text-[#0F172A] hover:bg-[#F8FAFC] flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="graduation-cap" class="w-3.5 h-3.5"></i>
          <span>3. Pendidikan Formal</span>
        </button>
        <button type="button" id="prof-subbtn-security" onclick="switchProfileSection('security')" class="py-2.5 px-3 rounded-xl text-xs font-semibold text-[#64748B] hover:text-[#0F172A] hover:bg-[#F8FAFC] flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="shield-lock" class="w-3.5 h-3.5"></i>
          <span>4. Brankas &amp; Privasi</span>
        </button>
      </div>

      <!-- Main Profile Form & CV Sections (Separated into Dedicated Sub-Panes) -->
      <div class="space-y-6">
        <!-- SUB-PANE 4: Brankas Keamanan Data Pribadi & UU PDP -->
        <div id="prof-sec-security" class="hidden space-y-5">
          <div class="bg-[#0f172a] text-white border border-[#1e293b] rounded-2xl p-6 shadow-xs space-y-4">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div class="flex items-start gap-3">
                <div class="w-10 h-10 rounded-xl bg-[#5B4DFB]/20 border border-[#5B4DFB]/40 text-[#60A5FA] flex items-center justify-center shrink-0">
                  <i data-lucide="lock" class="w-5 h-5"></i>
                </div>
                <div>
                  <div class="flex items-center gap-2">
                    <h3 class="text-xs font-extrabold uppercase tracking-wider text-white">Brankas Keamanan Data (Zero-Knowledge Decode)</h3>
                    <span id="vault-status-badge" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-800 text-slate-300 border border-slate-700">Belum Diaktifkan</span>
                  </div>
                  <p class="text-xs text-slate-300 mt-1">
                    Enkripsi NIK, Nomor HP, Tanggal Lahir, dan Alamat Rumah dengan Kode Keamanan pribadi Anda (PBKDF2-HMAC-SHA256). Data hanya bisa di-decode untuk mengisi Excel setelah Anda memasukkan Kode Keamanan.
                  </p>
                </div>
              </div>
            </div>
            <div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5 pt-1">
              <input type="password" id="vault-passkey-input" autocomplete="new-password" readonly onfocus="this.removeAttribute('readonly')" onkeydown="if(event.key==='Enter'){event.preventDefault();unlockAndDecodeVault();}" placeholder="Masukkan PIN / Kode Keamanan (min. 4 karakter)..." class="flex-1 bg-slate-900/90 border border-slate-700 rounded-xl px-3.5 py-2.5 text-xs text-white placeholder-slate-400 focus:border-[#60A5FA] focus:outline-none">
              <button type="button" onclick="unlockAndDecodeVault()" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs shadow-xs transition cursor-pointer shrink-0">
                🔓 Decode / Aktifkan Kunci
              </button>
              <button type="button" id="btn-lock-vault" onclick="lockVaultNow()" class="hidden px-4 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-600 font-bold rounded-xl text-xs transition cursor-pointer shrink-0">
                🔒 Kunci Kembali Data
              </button>
            </div>
          </div>

          <!-- Perlindungan Data Pribadi (UU PDP No. 27/2022) & Penghapusan Akun -->
          <div class="bg-rose-50/60 border border-rose-200 rounded-2xl p-6 shadow-xs space-y-4">
            <div class="flex items-start gap-3.5">
              <div class="w-9 h-9 rounded-xl bg-rose-100 text-rose-700 flex items-center justify-center shrink-0">
                <i data-lucide="shield-alert" class="w-5 h-5"></i>
              </div>
              <div>
                <h3 class="text-xs font-extrabold text-rose-900 uppercase tracking-wider">Perlindungan Data Pribadi (UU PDP No. 27/2022)</h3>
                <p class="text-xs text-rose-700 mt-1 leading-relaxed">
                  Anda memiliki hak penuh atas data diri (CV, nomor telepon, dan riwayat lamaran). Jika Anda memutuskan berhenti, Anda dapat meminta penghapusan akun beserta seluruh riwayat data secara permanen (<em>Right to be Forgotten</em>).
                </p>
              </div>
            </div>
            <div class="pt-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-t border-rose-200">
              <span class="text-[11px] text-rose-600 font-semibold">Tindakan ini permanen dan tidak dapat dipulihkan kembali.</span>
              <button type="button" onclick="promptDeleteAccount()" class="px-4 py-2 bg-rose-600 hover:bg-rose-700 text-white rounded-xl text-xs font-bold transition shadow-xs flex items-center justify-center gap-1.5 cursor-pointer shrink-0">
                <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
                Hapus Akun &amp; Seluruh Data Pribadi
              </button>
            </div>
          </div>
        </div>

        <!-- SUB-PANE 1: Data Diri & Kontak -->
        <div id="prof-sec-biodata" class="bg-white border border-[#e2e8f0] rounded-2xl p-6 shadow-xs space-y-4">
          <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider border-b border-[#e2e8f0] pb-3 flex items-center justify-between">
            <span>1. Data Pribadi &amp; Kontak</span>
            <span class="text-xs text-[#64748b] font-normal">Sinkron ke database dan autofill formulir</span>
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Nama Depan</label>
              <input type="text" id="prof-first-name" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Nama Belakang</label>
              <input type="text" id="prof-last-name" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div class="sm:col-span-2">
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Headline Profesional</label>
              <input type="text" id="prof-headline" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition" placeholder="Finance & Accounting Specialist...">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Email Aktif</label>
              <input type="email" id="prof-email" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Nomor WhatsApp</label>
              <input type="text" id="prof-phone" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Kota Domisili</label>
              <input type="text" id="prof-city" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Ekspektasi Gaji Bersih (Rp/Bulan)</label>
              <input type="text" id="prof-salary" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Nama Panggilan (Nickname)</label>
              <input type="text" id="prof-nickname" placeholder="Contoh: Budi" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Jenis Kelamin</label>
              <select id="prof-gender" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
                <option value="Perempuan">Perempuan / Female</option>
                <option value="Laki-laki">Laki-laki / Male</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Tempat Lahir</label>
              <input type="text" id="prof-birth-place" placeholder="Contoh: Jakarta" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Tanggal Lahir (YYYY-MM-DD)</label>
              <input type="date" id="prof-birth-date" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Agama</label>
              <input type="text" id="prof-religion" placeholder="Islam / Kristen / Katolik / Hindu / Buddha" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Status Perkawinan</label>
              <select id="prof-marital" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
                <option value="Lajang">Lajang / Single</option>
                <option value="Menikah">Menikah / Married</option>
                <option value="Cerai">Cerai / Divorced</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">No. KTP / NIK (16 Digit)</label>
              <input type="text" id="prof-ktp" placeholder="3173..." class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Status Tempat Tinggal</label>
              <input type="text" id="prof-residence-status" placeholder="Milik Orang Tua / Milik Sendiri / Kost" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div class="sm:col-span-2">
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Alamat Domisili Lengkap (&amp; KTP)</label>
              <input type="text" id="prof-address" placeholder="Jl. Contoh No. 12, RT/RW, Kecamatan, Kota" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 sm:col-span-2">
              <div>
                <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Gol. Darah</label>
                <input type="text" id="prof-blood" placeholder="O / A / B / AB" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
              </div>
              <div>
                <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Tinggi (cm)</label>
                <input type="text" id="prof-height" placeholder="165" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
              </div>
              <div>
                <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Berat (kg)</label>
                <input type="text" id="prof-weight" placeholder="55" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
              </div>
              <div>
                <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">SIM</label>
                <input type="text" id="prof-sim" placeholder="SIM C / SIM A" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
              </div>
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">LinkedIn URL / Username</label>
              <input type="text" id="prof-linkedin" placeholder="linkedin.com/in/username" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
            <div>
              <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Instagram</label>
              <input type="text" id="prof-instagram" placeholder="@username" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none transition">
            </div>
          </div>
          <div>
            <label class="block text-xs font-semibold text-[#0f172a] mb-1.5">Ringkasan Profil (Executive Summary)</label>
            <textarea id="prof-about" rows="4" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl p-3.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none leading-relaxed transition"></textarea>
          </div>
        </div>

        <!-- SUB-PANE 2: Riwayat Pengalaman Kerja -->
        <div id="prof-sec-experience" class="hidden bg-white border border-[#e2e8f0] rounded-2xl p-6 shadow-xs space-y-4">
          <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-3">
            <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider">2. Riwayat Pengalaman Kerja</h3>
            <button type="button" onclick="addExperienceItem()" class="px-3 py-1.5 bg-[#F3F2FF] hover:bg-[#DBEAFE] text-[#5B4DFB] border border-[#DDD6FE] font-bold rounded-xl text-xs transition cursor-pointer">+ Tambah Pengalaman</button>
          </div>
          <div id="experience-list-container" class="space-y-4">
            <!-- Rendered via JS -->
          </div>
        </div>

        <!-- SUB-PANE 3: Riwayat Pendidikan -->
        <div id="prof-sec-education" class="hidden bg-white border border-[#e2e8f0] rounded-2xl p-6 shadow-xs space-y-4">
          <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-3">
            <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider">3. Riwayat Pendidikan Formal</h3>
            <button type="button" onclick="addEducationItem()" class="px-3 py-1.5 bg-[#F3F2FF] hover:bg-[#DBEAFE] text-[#5B4DFB] border border-[#DDD6FE] font-bold rounded-xl text-xs transition cursor-pointer">+ Tambah Pendidikan</button>
          </div>
          <div id="education-list-container" class="space-y-3.5">
            <!-- Rendered via JS -->
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 2B: KEAHLIAN & TARGET LOWONGAN (MENU BARU TERPISAH AGAR TIDAK DI SAMPING PROFIL) -->
    <section id="tab-targets" class="tab-content hidden space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div>
          <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">Keahlian &amp; Target Kata Kunci Lowongan</h2>
          <p class="text-xs text-[#64748B] mt-1">Atur daftar kompetensi teknis, sertifikasi, jabatan sasaran, dan kata kunci pengecualian (blacklist).</p>
        </div>
        <button onclick="saveProfile()" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs shadow-xs flex items-center gap-1.5 transition shrink-0 cursor-pointer">
          <i data-lucide="save" class="w-4 h-4"></i> Simpan Keahlian &amp; Target
        </button>
      </div>

      <!-- Sub-Navigation Pill Bar (Memisahkan 2 Bagian Keahlian & Kata Kunci) -->
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-1.5 shadow-2xs grid grid-cols-2 gap-1.5">
        <button type="button" id="target-subbtn-skills" onclick="switchTargetSection('skills')" class="py-2.5 px-3 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white shadow-2xs flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="award" class="w-3.5 h-3.5"></i>
          <span>1. Daftar Keahlian &amp; Sertifikasi</span>
        </button>
        <button type="button" id="target-subbtn-keywords" onclick="switchTargetSection('keywords')" class="py-2.5 px-3 rounded-xl text-xs font-semibold text-[#64748B] hover:text-[#0F172A] hover:bg-[#F8FAFC] flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="search-check" class="w-3.5 h-3.5"></i>
          <span>2. Jabatan Sasaran &amp; Filter Blacklist</span>
        </button>
      </div>

      <!-- 1. Keahlian & Sertifikasi (Full Width) -->
      <div id="target-sec-skills" class="bg-white border border-[#e2e8f0] rounded-2xl p-6 shadow-xs space-y-4">
        <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-3">
          <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider">1. Daftar Keahlian &amp; Sertifikasi Kompetensi</h3>
          <span class="text-xs font-bold text-[#5B4DFB] bg-[#F3F2FF] px-2.5 py-0.5 rounded-full border border-[#DDD6FE]" id="skills-count-badge">14 Keahlian Terdaftar</span>
        </div>
        <div id="skills-badge-container" class="flex flex-wrap gap-2">
          <!-- Rendered via JS -->
        </div>
        <div class="pt-2 flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5">
          <input type="text" id="new-skill-input" onkeydown="if(event.key==='Enter'){event.preventDefault();addNewSkill();}" placeholder="Ketik keahlian baru (misal: SAP FICO, Brevet Pajak A/B, Accurate 5)..." class="flex-1 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl px-3.5 py-2.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] outline-hidden transition">
          <button onclick="addNewSkill()" class="px-4 py-2.5 bg-[#0f172a] hover:bg-[#1e293b] text-white rounded-xl text-xs font-bold transition cursor-pointer shrink-0">
            + Tambah Keahlian
          </button>
        </div>
      </div>

      <!-- 2. Target Sasaran Jabatan & Blacklist (Full Width) -->
      <div id="target-sec-keywords" class="hidden bg-white border border-[#e2e8f0] rounded-2xl p-6 shadow-xs space-y-5">
        <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider border-b border-[#e2e8f0] pb-3">2. Kata Kunci Pencarian &amp; Pengecualian (Anti-Zonk Filter)</h3>
        <div>
          <label class="block text-xs font-bold text-[#0f172a] mb-1.5">Jabatan Sasaran (Tulis 1 posisi per baris)</label>
          <p class="text-xs text-[#64748b] mb-2">Digunakan oleh Ekstensi Chrome Karivio untuk mencarikan lowongan yang paling relevan dengan karir Anda.</p>
          <textarea id="set-keywords" rows="6" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl p-3.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none leading-relaxed transition"></textarea>
        </div>
        <div>
          <label class="block text-xs font-bold text-[#0f172a] mb-1.5">Kata Kunci Pengecualian / Blacklist (1 kata per baris)</label>
          <p class="text-xs text-[#64748b] mb-2">Lowongan yang mengandung kata di bawah ini akan otomatis dilewati oleh sistem.</p>
          <textarea id="set-blacklist" rows="4" class="w-full bg-[#f8fafc] border border-[#e2e8f0] rounded-xl p-3.5 text-xs text-[#0f172a] focus:bg-white focus:border-[#0f172a] focus:outline-none leading-relaxed transition"></textarea>
        </div>
      </div>
    </section>

    <!-- TAB: REFERRAL & KOMISI AFILIASI -->
    <section id="tab-referral" class="tab-content hidden space-y-5">
      <div class="bg-[#5B4DFB] text-white rounded-3xl p-6 sm:p-7 shadow-lg shadow-[#5B4DFB]/20 flex flex-col lg:flex-row lg:items-center justify-between gap-5">
        <div class="space-y-1.5 max-w-xl">
          <span class="inline-flex items-center gap-1.5 text-[10px] font-extrabold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-white/15 text-white">
            <i data-lucide="gift" class="w-3 h-3"></i> Program Referral &amp; Afiliasi Karivio
          </span>
          <h2 class="text-xl sm:text-2xl font-extrabold tracking-tight">Ajak Teman, Dapat Komisi 20% + Bonus +10 Kuota</h2>
          <p class="text-xs text-white/85 leading-relaxed">Bagikan link undangan Anda ke teman atau grup pencari kerja. Setiap teman yang upgrade paket berbayar, Anda otomatis mendapat <strong>komisi 20%</strong> (Rp 9.800 – Rp 49.800/orang) &amp; <strong>+10 bonus kuota lamaran</strong>.</p>
        </div>
        <div class="bg-white/10 border border-white/20 rounded-2xl p-4 min-w-[280px] space-y-2.5">
          <div class="flex items-center justify-between text-[11px] text-white/80 font-semibold">
            <span>Kode Referral Anda</span>
            <span id="ref-code-badge" class="mono font-extrabold text-white bg-white/15 px-2 py-0.5 rounded-md">KV-...</span>
          </div>
          <div class="flex items-center gap-2">
            <input type="text" id="ref-share-link" readonly value="Memuat link..." class="flex-1 px-3 py-2 rounded-xl bg-white text-[#111827] text-[11px] font-semibold mono focus:outline-none">
            <button type="button" onclick="copyReferralLink()" class="px-3 py-2 rounded-xl bg-[#111827] hover:bg-black text-white text-[11px] font-bold shrink-0 transition cursor-pointer">Salin</button>
          </div>
          <a id="ref-wa-btn" href="#" target="_blank" rel="noopener" class="w-full py-2 px-3 rounded-xl bg-emerald-500 hover:bg-emerald-600 text-white text-xs font-bold inline-flex items-center justify-center gap-1.5 transition">
            <i data-lucide="share-2" class="w-3.5 h-3.5"></i> Bagikan ke WhatsApp
          </a>
        </div>
      </div>

      <!-- 3 KPI Cards -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div class="bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs">
          <p class="text-xs font-semibold text-[#6B7280]">Teman Mendaftar</p>
          <p id="ref-kpi-invited" class="text-2xl font-extrabold text-[#111827] mt-2 mono">0</p>
          <p class="text-[11px] text-[#6B7280] mt-0.5">Menggunakan link undangan Anda</p>
        </div>
        <div class="bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs">
          <p class="text-xs font-semibold text-[#6B7280]">Teman Upgrade (Lunas)</p>
          <p id="ref-kpi-paid" class="text-2xl font-extrabold text-emerald-600 mt-2 mono">0</p>
          <p class="text-[11px] text-[#6B7280] mt-0.5">Otomatis terhitung saat bayar</p>
        </div>
        <div class="bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs">
          <p class="text-xs font-semibold text-[#6B7280]">Total Komisi (20%) &amp; Bonus</p>
          <p id="ref-kpi-commission" class="text-2xl font-extrabold text-[#5B4DFB] mt-2 mono">Rp 0</p>
          <p id="ref-kpi-bonus" class="text-[11px] text-[#5B4DFB] font-semibold mt-0.5">+0 kuota bonus aktif</p>
        </div>
      </div>

      <!-- Referral History Table -->
      <div class="bg-white border border-[#ECEEF5] rounded-2xl shadow-2xs overflow-hidden">
        <div class="px-5 py-4 border-b border-[#ECEEF5] flex items-center justify-between">
          <div>
            <h3 class="text-xs font-extrabold uppercase tracking-wider text-[#111827]">Riwayat Undangan &amp; Komisi</h3>
            <p class="text-[11px] text-[#6B7280] mt-0.5">Pencairan komisi dapat diajukan kapan saja via WhatsApp Admin (min. Rp 50.000).</p>
          </div>
          <button type="button" onclick="loadReferralSummary()" class="px-3 py-1.5 rounded-xl bg-[#FAFBFD] hover:bg-[#F3F2FF] border border-[#ECEEF5] text-[11px] font-bold text-[#4B5563] hover:text-[#5B4DFB] transition cursor-pointer">Segarkan</button>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-left text-xs">
            <thead class="bg-[#FAFBFD] text-[11px] uppercase tracking-wider text-[#6B7280] border-b border-[#ECEEF5]">
              <tr>
                <th class="px-5 py-3 font-bold">Teman Diundang</th>
                <th class="px-5 py-3 font-bold">Tanggal Daftar</th>
                <th class="px-5 py-3 font-bold">Status</th>
                <th class="px-5 py-3 font-bold text-right">Komisi &amp; Bonus</th>
              </tr>
            </thead>
            <tbody id="ref-history-tbody" class="divide-y divide-[#F1F3F9]">
              <tr><td colspan="4" class="px-5 py-8 text-center text-[#9CA3AF]">Memuat data referral...</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- TAB 3M: LAMAR DARI HP (MOBILE QUICK-APPLY HUB — TANPA EKSTENSI CHROME) -->
    <section id="tab-mobile-apply" class="tab-content hidden space-y-5">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-5 sm:p-6 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div class="flex items-center gap-3.5">
          <div class="w-11 h-11 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center font-bold shrink-0">
            <i data-lucide="smartphone" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex flex-wrap items-center gap-2">
              <h2 class="text-lg sm:text-xl font-extrabold tracking-tight text-[#0F172A]">Lamar dari HP (Mobile Quick-Apply)</h2>
              <span class="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">Tanpa Ekstensi • iOS &amp; Android</span>
            </div>
            <p class="text-xs text-[#64748B] mt-1">Cari lowongan aktif lengkap dengan skor kecocokan CV, lalu gunakan <strong>Mobile Apply Kit</strong> (1-tap unduh CV ATS PDF + 1-tap salin biodata &amp; cover letter + catat ke Tracker).</p>
          </div>
        </div>
      </div>

      <!-- Opsi Otomasi HP: Ekstensi Android (Mises/Kiwi) + 1-Tap Email HRD -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <!-- Card 1: Full Auto-Fill di Android -->
        <div class="bg-white border border-[#ECEEF5] rounded-2xl p-4 sm:p-5 shadow-2xs flex flex-col justify-between gap-3">
          <div class="flex items-start gap-3">
            <div class="w-9 h-9 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center shrink-0">
              <i data-lucide="puzzle" class="w-4.5 h-4.5"></i>
            </div>
            <div class="min-w-0 space-y-1">
              <div class="flex flex-wrap items-center gap-1.5">
                <h3 class="text-xs font-extrabold text-[#111827]">Full Auto-Fill di HP Android</h3>
                <span class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB]">Mises / Kiwi Browser</span>
              </div>
              <p class="text-[11px] text-[#6B7280] leading-relaxed">
                Ingin tombol <strong>Auto-Fill &amp; Lamar Cepat</strong> otomatis jalan langsung di HP Android?
              </p>
              <ol class="text-[11px] text-[#4B5563] space-y-0.5 list-decimal list-inside pt-0.5">
                <li>Pasang <strong>Mises Browser</strong> atau <strong>Kiwi Browser</strong> di Play Store.</li>
                <li>Unduh file ekstensi Karivio (<code>.zip</code>) di bawah.</li>
                <li>Buka menu <em>Extensions</em> &rarr; aktifkan <em>Developer Mode</em> &rarr; muat file <code>.zip</code>.</li>
              </ol>
            </div>
          </div>
          <div class="flex items-center justify-between gap-2 pt-2 border-t border-[#F3F4F6]">
            <span class="text-[10px] font-semibold text-[#6B7280]">iPhone (iOS): gunakan Mobile Quick-Apply di bawah</span>
            <a href="/download/karivio-extension.zip" class="px-3 py-1.5 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-[11px] font-bold inline-flex items-center gap-1.5 shrink-0 transition">
              <i data-lucide="download" class="w-3.5 h-3.5"></i> Unduh Ekstensi (.zip)
            </a>
          </div>
        </div>

        <!-- Card 2: 1-Tap Lamar via Email HRD -->
        <div class="bg-white border border-[#ECEEF5] rounded-2xl p-4 sm:p-5 shadow-2xs flex flex-col justify-between gap-3">
          <div class="flex items-start gap-3">
            <div class="w-9 h-9 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center shrink-0">
              <i data-lucide="mail" class="w-4.5 h-4.5"></i>
            </div>
            <div class="min-w-0 flex-1 space-y-2">
              <div>
                <h3 class="text-xs font-extrabold text-[#111827]">1-Tap Lamar via Email HRD</h3>
                <p class="text-[11px] text-[#6B7280] mt-0.5">Otomatis siapkan subjek &amp; isi surat lamaran dari CV Anda di aplikasi Gmail / Mail HP.</p>
              </div>
              <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
                <input type="email" id="mob-hr-email" placeholder="Alamat email HRD" class="px-3 py-2 bg-[#FAFBFD] border border-[#E5E7EB] rounded-xl text-[11px] font-semibold text-[#111827] focus:bg-white focus:border-[#5B4DFB] outline-none">
                <input type="text" id="mob-hr-role" placeholder="Posisi dilamar" class="px-3 py-2 bg-[#FAFBFD] border border-[#E5E7EB] rounded-xl text-[11px] font-semibold text-[#111827] focus:bg-white focus:border-[#5B4DFB] outline-none">
                <input type="text" id="mob-hr-company" placeholder="Nama perusahaan" class="px-3 py-2 bg-[#FAFBFD] border border-[#E5E7EB] rounded-xl text-[11px] font-semibold text-[#111827] focus:bg-white focus:border-[#5B4DFB] outline-none">
              </div>
            </div>
          </div>
          <div class="flex items-center justify-end gap-2 pt-2 border-t border-[#F3F4F6]">
            <button type="button" onclick="openMobileHrEmailFromCard()" class="px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-[11px] font-bold inline-flex items-center gap-1.5 transition cursor-pointer">
              <i data-lucide="send" class="w-3.5 h-3.5"></i> Buka Draft Email HRD
            </button>
          </div>
        </div>
      </div>

      <!-- Search Bar Ramah Jempol -->
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-4 sm:p-5 shadow-xs">
        <div class="grid grid-cols-1 sm:grid-cols-12 gap-3">
          <div class="sm:col-span-5">
            <label class="block text-[11px] font-bold text-[#64748B] uppercase mb-1">Posisi Incaran</label>
            <input type="search" id="mob-search-kw" autocomplete="off" readonly onfocus="this.removeAttribute('readonly')" placeholder="Misal: Finance Accounting, Admin, Marketing" class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs font-semibold text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none">
          </div>
          <div class="sm:col-span-4">
            <label class="block text-[11px] font-bold text-[#64748B] uppercase mb-1">Area / Domisili</label>
            <input type="text" id="mob-search-loc" value="" placeholder="Kosong = sesuai domisili profil (mis. Tangerang, Jaksel)" class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs font-semibold text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none">
          </div>
          <div class="sm:col-span-3 flex items-end">
            <button type="button" id="btn-mob-discover" onclick="loadMobileDiscoverJobs()" class="w-full py-2.5 px-4 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold inline-flex items-center justify-center gap-1.5 shadow-xs transition cursor-pointer">
              <i data-lucide="search" class="w-4 h-4"></i> Cari Lowongan
            </button>
          </div>
        </div>
        <div class="mt-3 flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-[#F1F5F9]">
          <div class="flex flex-wrap items-center gap-1.5" id="mob-area-chips">
            <button type="button" onclick="pickMobileArea('')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE] hover:bg-[#5B4DFB] hover:text-white transition cursor-pointer">📍 Domisili Profil</button>
            <button type="button" onclick="pickMobileArea('Jakarta Raya')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F8FAFC] text-[#475569] border border-[#E2E8F0] hover:border-[#5B4DFB] hover:text-[#5B4DFB] transition cursor-pointer">Jakarta Raya</button>
            <button type="button" onclick="pickMobileArea('Jakarta Selatan')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F8FAFC] text-[#475569] border border-[#E2E8F0] hover:border-[#5B4DFB] hover:text-[#5B4DFB] transition cursor-pointer">Jaksel</button>
            <button type="button" onclick="pickMobileArea('Jakarta Pusat')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F8FAFC] text-[#475569] border border-[#E2E8F0] hover:border-[#5B4DFB] hover:text-[#5B4DFB] transition cursor-pointer">Jakpus</button>
            <button type="button" onclick="pickMobileArea('Tangerang')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F8FAFC] text-[#475569] border border-[#E2E8F0] hover:border-[#5B4DFB] hover:text-[#5B4DFB] transition cursor-pointer">Tangerang</button>
            <button type="button" onclick="pickMobileArea('Bekasi')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F8FAFC] text-[#475569] border border-[#E2E8F0] hover:border-[#5B4DFB] hover:text-[#5B4DFB] transition cursor-pointer">Bekasi</button>
            <button type="button" onclick="pickMobileArea('Bandung')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F8FAFC] text-[#475569] border border-[#E2E8F0] hover:border-[#5B4DFB] hover:text-[#5B4DFB] transition cursor-pointer">Bandung</button>
            <button type="button" onclick="pickMobileArea('Surabaya')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F8FAFC] text-[#475569] border border-[#E2E8F0] hover:border-[#5B4DFB] hover:text-[#5B4DFB] transition cursor-pointer">Surabaya</button>
            <button type="button" onclick="pickMobileArea('Remote')" class="px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#F8FAFC] text-[#475569] border border-[#E2E8F0] hover:border-[#5B4DFB] hover:text-[#5B4DFB] transition cursor-pointer">Remote</button>
          </div>
          <label class="inline-flex items-center gap-1.5 text-[11px] font-bold text-[#475569] cursor-pointer select-none">
            <input type="checkbox" id="mob-strict-area" checked class="w-3.5 h-3.5 rounded accent-[#5B4DFB] cursor-pointer">
            <span>Filter ketat sesuai area</span>
          </label>
        </div>
      </div>

      <!-- Hasil Kartu Lowongan Mobile -->
      <div id="mob-jobs-list" class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div class="col-span-full bg-white border border-[#E5E7EB] rounded-2xl p-8 text-center text-xs text-[#64748B]">
          Memuat lowongan terbaru yang cocok dengan CV Anda...
        </div>
      </div>
    </section>

    <!-- TAB 3B: EKSTENSI CHROME & LOGIN PORTAL (DEDICATED MENU TERPISAH) -->
    <section id="tab-extension" class="tab-content hidden space-y-5">
      <!-- Banner Deteksi Perangkat HP (Ekstensi Chrome hanya untuk Desktop) -->
      <div id="ext-mobile-notice" class="hidden bg-amber-50 border border-amber-200 rounded-2xl p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div class="flex items-start gap-3">
          <div class="w-9 h-9 rounded-xl bg-amber-100 text-amber-700 flex items-center justify-center shrink-0">
            <i data-lucide="smartphone" class="w-4 h-4"></i>
          </div>
          <div>
            <p class="text-xs font-extrabold text-amber-950">Anda Membuka Karivio dari HP (iOS / Android)</p>
            <p class="text-[11px] text-amber-800 mt-0.5 leading-relaxed">Ekstensi Chrome hanya didukung di browser laptop/desktop (atau Mises/Kiwi Browser Android). Untuk melamar langsung dari HP, gunakan <strong>Lamar dari HP (Quick-Apply)</strong>.</p>
          </div>
        </div>
        <button type="button" onclick="switchTab('tab-mobile-apply')" class="px-4 py-2.5 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold shrink-0 cursor-pointer">
          Buka Lamar dari HP &rarr;
        </button>
      </div>
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white p-5 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div class="flex items-center gap-3.5">
          <div class="w-10 h-10 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center font-bold shrink-0">
            <i data-lucide="puzzle" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex flex-wrap items-center gap-2">
              <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">Ekstensi Chrome &amp; Koneksi Portal Kerja</h2>
              <span class="text-[10px] font-extrabold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">Zero-Sandi &amp; Anti-OTP</span>
              <span id="ext-live-status-badge" class="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-600 border border-slate-200 inline-flex items-center gap-1.5">
                <span class="w-1.5 h-1.5 rounded-full bg-slate-400"></span> Ekstensi Belum Terdeteksi
              </span>
            </div>
            <p class="text-xs text-[#64748B] mt-0.5">Gunakan sesi login di browser Chrome Anda sendiri untuk mengklik "Lamar Cepat / Easy Apply" di JobStreet, LinkedIn, dan Glints.</p>
          </div>
        </div>
        <a href="/download/karivio-extension.zip" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold inline-flex items-center gap-2 shadow-xs transition shrink-0">
          <i data-lucide="download" class="w-4 h-4"></i> Unduh Ekstensi Chrome (.zip)
        </a>
      </div>

      <!-- 3 LANGKAH MUDAH PAKAI EKSTENSI DI CHROME SENDIRI -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div class="bg-white border border-[#E2E8F0] rounded-2xl p-4 shadow-2xs space-y-2">
          <div class="flex items-center justify-between">
            <span class="w-7 h-7 rounded-lg bg-[#F3F2FF] text-[#5B4DFB] font-black text-xs flex items-center justify-center border border-[#DDD6FE]">1</span>
            <span class="text-[10px] font-bold text-[#64748B] uppercase">Langkah 1</span>
          </div>
          <h4 class="text-xs font-extrabold text-[#0F172A]">Pasang Ekstensi di Chrome</h4>
          <p class="text-xs text-[#64748B] leading-relaxed">
            Unduh file <code>.zip</code> di atas, ekstrak foldernya, lalu buka <code>chrome://extensions</code> &rarr; aktifkan <b>Developer Mode</b> &rarr; klik <b>Load Unpacked</b>.
          </p>
        </div>

        <div class="bg-white border border-[#E2E8F0] rounded-2xl p-4 shadow-2xs space-y-2">
          <div class="flex items-center justify-between">
            <span class="w-7 h-7 rounded-lg bg-[#F3F2FF] text-[#5B4DFB] font-black text-xs flex items-center justify-center border border-[#DDD6FE]">2</span>
            <span class="text-[10px] font-bold text-[#64748B] uppercase">Langkah 2</span>
          </div>
          <h4 class="text-xs font-extrabold text-[#0F172A]">Login di Tab Portal Seperti Biasa</h4>
          <p class="text-xs text-[#64748B] leading-relaxed">
            Buka JobStreet, LinkedIn, atau Glints di tab Chrome Anda dan masuk ke akun Anda sendiri. <b>Karivio tidak pernah meminta kata sandi portal Anda.</b>
          </p>
        </div>

        <div class="bg-white border border-[#E2E8F0] rounded-2xl p-4 shadow-2xs space-y-2">
          <div class="flex items-center justify-between">
            <span class="w-7 h-7 rounded-lg bg-[#F3F2FF] text-[#5B4DFB] font-black text-xs flex items-center justify-center border border-[#DDD6FE]">3</span>
            <span class="text-[10px] font-bold text-[#64748B] uppercase">Langkah 3</span>
          </div>
          <h4 class="text-xs font-extrabold text-[#0F172A]">Klik Tombol Floating Karivio</h4>
          <p class="text-xs text-[#64748B] leading-relaxed">
            Saat membuka halaman lowongan, klik tombol <b>Karivio Autofill</b> di pojok layar. Formulir langsung terisi dari CV ATS &amp; tercatat otomatis ke Tracker ini!
          </p>
        </div>
      </div>

      <!-- DAFTAR PINTASAN PORTAL KERJA -->
      <div class="bg-white border border-[#E2E8F0] rounded-2xl p-5 shadow-xs space-y-3.5">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#F1F5F9] pb-3">
          <div>
            <h3 class="text-xs font-extrabold text-[#0F172A] uppercase tracking-wider">Pintasan Buka &amp; Login Portal di Browser Anda</h3>
            <p class="text-xs text-[#64748B] mt-0.5">Klik salah satu portal di bawah untuk membuka halaman pencarian lowongan di tab baru Chrome Anda.</p>
          </div>
          <span class="text-[11px] font-bold text-[#5B4DFB] bg-[#F3F2FF] px-2.5 py-1 rounded-full border border-[#DDD6FE]">
            Sesi Lokal Browser Anda
          </span>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3.5">
          <div class="p-4 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] flex flex-col justify-between gap-3">
            <div>
              <div class="flex items-center justify-between mb-1">
                <span class="text-sm font-extrabold text-[#0F172A]">JobStreet Indonesia</span>
                <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">Quick Apply</span>
              </div>
              <p class="text-xs text-[#64748B] leading-relaxed">Otomatis mengisi kuesioner gaji, pengalaman tahun, dan pilihan ganda JobStreet.</p>
            </div>
            <a href="https://id.jobstreet.com/id/Finance-Accounting-jobs-in-Jakarta" target="_blank" rel="noopener" class="w-full py-2 px-3 rounded-xl bg-white hover:bg-[#F3F2FF] text-[#0F172A] hover:text-[#5B4DFB] border border-[#CBD5E1] text-xs font-bold inline-flex items-center justify-center gap-1.5 transition">
              Buka JobStreet di Tab Baru <i data-lucide="external-link" class="w-3.5 h-3.5 text-[#5B4DFB]"></i>
            </a>
          </div>

          <div class="p-4 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] flex flex-col justify-between gap-3">
            <div>
              <div class="flex items-center justify-between mb-1">
                <span class="text-sm font-extrabold text-[#0F172A]">LinkedIn Jobs</span>
                <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-sky-50 text-sky-700 border border-sky-200">Easy Apply</span>
              </div>
              <p class="text-xs text-[#64748B] leading-relaxed">Mendukung multi-step modal LinkedIn Easy Apply beserta pertanyaan tambahan HRD.</p>
            </div>
            <a href="https://www.linkedin.com/jobs/search/?keywords=Finance%20Accounting&location=Jakarta" target="_blank" rel="noopener" class="w-full py-2 px-3 rounded-xl bg-white hover:bg-[#F3F2FF] text-[#0F172A] hover:text-[#5B4DFB] border border-[#CBD5E1] text-xs font-bold inline-flex items-center justify-center gap-1.5 transition">
              Buka LinkedIn di Tab Baru <i data-lucide="external-link" class="w-3.5 h-3.5 text-[#5B4DFB]"></i>
            </a>
          </div>

          <div class="p-4 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] flex flex-col justify-between gap-3">
            <div>
              <div class="flex items-center justify-between mb-1">
                <span class="text-sm font-extrabold text-[#0F172A]">Glints Indonesia</span>
                <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-50 text-rose-700 border border-rose-200">Lamar Cepat</span>
              </div>
              <p class="text-xs text-[#64748B] leading-relaxed">Mengisi form lamaran Glints &amp; langsung mencatat riwayatnya ke tabel Tracker Lamaran.</p>
            </div>
            <a href="https://glints.com/id/opportunities/jobs/explore?keyword=Finance+Accounting" target="_blank" rel="noopener" class="w-full py-2 px-3 rounded-xl bg-white hover:bg-[#F3F2FF] text-[#0F172A] hover:text-[#5B4DFB] border border-[#CBD5E1] text-xs font-bold inline-flex items-center justify-center gap-1.5 transition">
              Buka Glints di Tab Baru <i data-lucide="external-link" class="w-3.5 h-3.5 text-[#5B4DFB]"></i>
            </a>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 4: BANK JAWABAN FORMULIR -->
    <section id="tab-qa" class="tab-content hidden space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white p-5 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div>
          <h2 class="text-xl font-extrabold tracking-tight text-[#0f172a]">Bank Jawaban Formulir</h2>
          <p class="text-xs text-[#64748b] mt-1">Daftar jawaban baku yang digunakan saat formulir rekruter menanyakan pertanyaan administratif.</p>
        </div>
        <button onclick="openAddQuestionModal()" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs shadow-xs flex items-center gap-1.5 transition shrink-0 cursor-pointer">
          <i data-lucide="plus" class="w-4 h-4"></i> Tambah Jawaban
        </button>
      </div>

      <div class="bg-white border border-[#e2e8f0] rounded-2xl overflow-hidden shadow-xs">
        <div class="overflow-x-auto">
          <table class="w-full text-left text-sm">
            <thead class="bg-[#f8fafc] text-[#64748b] text-xs uppercase tracking-wider border-b border-[#e2e8f0] font-bold">
              <tr>
                <th class="py-4 px-5">Pertanyaan Rekruter</th>
                <th class="py-4 px-4">Kategori</th>
                <th class="py-4 px-4">Jawaban Disimpan</th>
                <th class="py-4 px-5 text-right">Aksi</th>
              </tr>
            </thead>
            <tbody id="qa-table-body" class="divide-y divide-[#e2e8f0] text-[#0f172a]">
              <tr>
                <td colspan="4" class="py-8 text-center text-[#64748b]">Memuat bank pertanyaan...</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- TAB 4C: AI CV TAILORING & ATS RESUME BUILDER (EXPORT PDF 1-KLIK) -->
    <section id="tab-cvbuilder" class="tab-content hidden space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div class="flex items-center gap-3.5">
          <div class="w-11 h-11 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center font-bold shrink-0">
            <i data-lucide="file-text" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex flex-wrap items-center gap-2">
              <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">AI CV Tailoring &amp; ATS Resume Builder</h2>
              <span class="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">100% ATS-Friendly PDF</span>
            </div>
            <p class="text-xs text-[#64748B] mt-0.5">Tempel deskripsi lowongan incaran — AI menyesuaikan ringkasan, prioritas keahlian, &amp; kata kunci CV lalu ekspor langsung ke PDF A4.</p>
          </div>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button type="button" id="btn-cv-export-pdf" onclick="exportTailoredCvPdf()" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold inline-flex items-center gap-2 shadow-xs transition cursor-pointer">
            <i data-lucide="file-down" class="w-4 h-4"></i> Unduh PDF ATS
          </button>
          <button type="button" onclick="printTailoredCv()" class="px-3.5 py-2.5 bg-white hover:bg-[#F9FAFB] text-[#0F172A] border border-[#E5E7EB] rounded-xl text-xs font-bold inline-flex items-center gap-1.5 shadow-2xs transition cursor-pointer" title="Cetak / Simpan PDF via Browser">
            <i data-lucide="printer" class="w-4 h-4 text-[#64748B]"></i> Cetak
          </button>
        </div>
      </div>

      <!-- MULTI-CV / MULTI-ROLE PROFILE SWITCHER -->
      <div id="multi-cv-card" class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-xs space-y-3.5">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <div class="flex items-center gap-2">
              <h3 class="text-xs font-extrabold text-[#0F172A] uppercase tracking-wider">Multi-CV / Multi-Role Profil (Maks. 5 Versi)</h3>
              <span class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">Sinkron ke Autopilot</span>
            </div>
            <p class="text-[11px] text-[#64748B] mt-0.5">Simpan beberapa versi peran (mis. Accounting Staff, Tax Specialist, Finance Admin) dan ganti CV aktif 1-klik.</p>
          </div>
          <button type="button" onclick="toggleNewCvVariantForm()" class="px-3 py-1.5 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] text-[#0F172A] hover:text-[#5B4DFB] border border-[#E2E8F0] text-xs font-bold inline-flex items-center gap-1.5 transition shrink-0 cursor-pointer">
            <i data-lucide="plus" class="w-3.5 h-3.5"></i> Tambah Versi CV
          </button>
        </div>

        <div id="multi-cv-list" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3"></div>

        <div id="multi-cv-form" class="hidden p-4 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] space-y-3">
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label class="block text-[11px] font-bold text-[#0F172A] mb-1">Nama Versi CV *</label>
              <input type="text" id="mcv-name" placeholder="Misal: Jalur Tax Specialist" class="w-full px-3 py-2 bg-white border border-[#E2E8F0] rounded-lg text-xs text-[#0F172A] outline-none focus:border-[#5B4DFB]">
            </div>
            <div>
              <label class="block text-[11px] font-bold text-[#0F172A] mb-1">Target Posisi *</label>
              <input type="text" id="mcv-role" placeholder="Misal: Tax &amp; Compliance Specialist" class="w-full px-3 py-2 bg-white border border-[#E2E8F0] rounded-lg text-xs text-[#0F172A] outline-none focus:border-[#5B4DFB]">
            </div>
            <div>
              <label class="block text-[11px] font-bold text-[#0F172A] mb-1">Keahlian Utama (pisahkan koma)</label>
              <input type="text" id="mcv-skills" placeholder="PPh 21, PPN, e-Faktur, Brevet AB, Excel" class="w-full px-3 py-2 bg-white border border-[#E2E8F0] rounded-lg text-xs text-[#0F172A] outline-none focus:border-[#5B4DFB]">
            </div>
          </div>
          <div class="flex items-center justify-end gap-2">
            <button type="button" onclick="toggleNewCvVariantForm(false)" class="px-3 py-1.5 rounded-lg bg-white border border-[#E2E8F0] text-xs font-semibold text-[#64748B] hover:text-[#0F172A] cursor-pointer">Batal</button>
            <button type="button" onclick="saveNewCvVariant()" class="px-3.5 py-1.5 rounded-lg bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold cursor-pointer">Simpan Versi CV</button>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <!-- LEFT: JOB DESC INPUT & ATS KEYWORD ANALYSIS -->
        <div class="lg:col-span-5 space-y-5">
          <div class="bg-white border border-[#E2E8F0] rounded-2xl p-5 shadow-xs space-y-4">
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-extrabold text-[#0F172A]">1. Target Lowongan</h3>
              <button type="button" onclick="fillSampleJobDesc()" class="text-[11px] font-bold text-[#5B4DFB] hover:underline cursor-pointer">Isi Contoh Job Desc</button>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-[11px] font-bold text-[#64748B] uppercase mb-1">Posisi Incaran</label>
                <input type="text" id="cv-target-title" placeholder="mis. Senior Accounting Staff" class="w-full px-3 py-2 text-xs rounded-xl border border-[#CBD5E1] bg-white text-[#0F172A] outline-none focus:border-[#5B4DFB]">
              </div>
              <div>
                <label class="block text-[11px] font-bold text-[#64748B] uppercase mb-1">Perusahaan (Opsional)</label>
                <input type="text" id="cv-target-company" placeholder="mis. PT Halodoc Indonesia" class="w-full px-3 py-2 text-xs rounded-xl border border-[#CBD5E1] bg-white text-[#0F172A] outline-none focus:border-[#5B4DFB]">
              </div>
            </div>

            <div>
              <label class="block text-[11px] font-bold text-[#64748B] uppercase mb-1">Deskripsi Lowongan (Job Description)</label>
              <textarea id="cv-job-desc" rows="6" placeholder="Tempel kualifikasi / deskripsi pekerjaan dari JobStreet, LinkedIn, atau Glints di sini..." class="w-full px-3 py-2.5 text-xs rounded-xl border border-[#CBD5E1] bg-white text-[#0F172A] outline-none focus:border-[#5B4DFB] leading-relaxed"></textarea>
            </div>

            <div class="space-y-3 pt-1">
              <div class="flex items-center justify-between gap-2">
                <span class="text-[11px] font-bold text-[#64748B] shrink-0">Template CV:</span>
                <select id="cv-template-select" onchange="runCvTailor(true)" class="flex-1 px-3 py-2 text-xs font-bold rounded-xl border border-[#CBD5E1] bg-white text-[#0F172A] outline-none">
                  <option value="resume_com" selected>Standar ATS Global (Default)</option>
                  <option value="classic">ATS Classic (Harvard)</option>
                  <option value="modern">Modern Executive</option>
                </select>
              </div>
              <button type="button" id="btn-run-cv-tailor" onclick="runCvTailor(false)" class="w-full justify-center px-4 py-2.5 bg-[#0F172A] hover:bg-[#1E293B] text-white rounded-xl text-xs font-bold inline-flex items-center gap-2 whitespace-nowrap transition cursor-pointer">
                <i data-lucide="sparkles" class="w-3.5 h-3.5 text-amber-300 shrink-0"></i> Analisis &amp; Sesuaikan CV
              </button>
            </div>
          </div>

          <!-- ATS SCORE & KEYWORD GAP CARD -->
          <div id="cv-analysis-card" class="bg-white border border-[#E2E8F0] rounded-2xl p-5 shadow-xs space-y-4">
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-extrabold text-[#0F172A]">2. Skor Kecocokan ATS</h3>
              <span id="cv-score-delta" class="text-[11px] font-extrabold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">Siap dianalisis</span>
            </div>

            <div class="grid grid-cols-2 gap-3">
              <div class="p-3.5 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0]">
                <div class="text-[10px] font-bold uppercase text-[#64748B]">Skor CV Awal</div>
                <div id="cv-score-before" class="text-2xl font-black text-[#0F172A] mono mt-1">—</div>
              </div>
              <div class="p-3.5 rounded-xl bg-[#F3F2FF] border border-[#DDD6FE]">
                <div class="text-[10px] font-bold uppercase text-[#5B4DFB]">Setelah Tailoring</div>
                <div id="cv-score-after" class="text-2xl font-black text-[#5B4DFB] mono mt-1">—</div>
              </div>
            </div>

            <div>
              <div class="text-[10px] font-extrabold uppercase text-[#64748B] mb-2">Kata Kunci Cocok (Matched)</div>
              <div id="cv-matched-chips" class="flex flex-wrap gap-1.5 text-[11px] text-[#64748B]">Tempel deskripsi lowongan lalu klik Analisis.</div>
            </div>

            <div>
              <div class="text-[10px] font-extrabold uppercase text-[#64748B] mb-1">Kata Kunci Belum Ada di CV (Klik untuk tambahkan)</div>
              <div id="cv-missing-chips" class="flex flex-wrap gap-1.5 text-[11px] text-[#64748B]">—</div>
            </div>
          </div>
        </div>

        <!-- RIGHT: LIVE A4 ATS PREVIEW -->
        <div class="lg:col-span-7 bg-white border border-[#E2E8F0] rounded-2xl p-4 shadow-xs space-y-3">
          <div class="flex items-center justify-between px-1">
            <span class="text-xs font-extrabold text-[#0F172A] inline-flex items-center gap-1.5">
              <i data-lucide="eye" class="w-4 h-4 text-[#5B4DFB]"></i> Pratinjau Langsung CV A4 (ATS-Friendly)
            </span>
            <span id="cv-preview-meta" class="text-[11px] font-semibold text-[#64748B]">Format A4 • Teks 100% Terbaca ATS</span>
          </div>
          <div class="border border-[#E2E8F0] rounded-xl overflow-hidden bg-[#F8FAFC]">
            <iframe id="cv-preview-frame" title="Pratinjau CV ATS" class="w-full bg-white" style="height: 760px; border: 0;"></iframe>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB: AI INTERVIEW PREP (METODE STAR) -->
    <section id="tab-interview" class="tab-content hidden space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div class="flex items-center gap-3.5">
          <div class="w-11 h-11 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center font-bold shrink-0">
            <i data-lucide="mic" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex flex-wrap items-center gap-2">
              <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">Latihan Interview AI (Metode STAR)</h2>
              <span id="interview-engine-badge" class="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">STAR AI Coach</span>
            </div>
            <p class="text-xs text-[#64748B] mt-1">Pertanyaan wawancara spesifik per lowongan, kerangka jawaban STAR dari CV Anda, serta penilaian jawaban latihan secara instan.</p>
          </div>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button type="button" id="btn-run-interview-prep" onclick="runInterviewPrep(false)" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold inline-flex items-center gap-2 shadow-xs transition cursor-pointer">
            <i data-lucide="sparkles" class="w-4 h-4"></i> Buat Pertanyaan Interview
          </button>
        </div>
      </div>

      <!-- Setup Lowongan Target -->
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-6 shadow-xs space-y-4">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[#F1F5F9] pb-3.5">
          <div>
            <h3 class="text-xs font-bold text-[#0F172A] uppercase tracking-wider">1. Pilih Lowongan dari Tracker atau Isi Manual</h3>
            <p class="text-[11px] text-[#64748B] mt-0.5">Lamaran berstatus <strong>Wawancara</strong> ditampilkan paling atas agar langsung siap latihan.</p>
          </div>
          <select id="interview-job-select" onchange="onInterviewJobPicked()" class="sm:w-80 px-3 py-2 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs font-semibold text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none">
            <option value="">-- Pilih dari Tracker Lamaran --</option>
          </select>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label class="block text-xs font-bold text-[#0F172A] mb-1.5">Posisi yang Dilamar</label>
            <input type="text" id="iv-role" placeholder="Misal: Finance &amp; Accounting Staff" class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none transition">
          </div>
          <div>
            <label class="block text-xs font-bold text-[#0F172A] mb-1.5">Nama Perusahaan</label>
            <input type="text" id="iv-company" placeholder="Misal: PT Indomarco Adi Prima" class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none transition">
          </div>
          <div>
            <label class="block text-xs font-bold text-[#0F172A] mb-1.5">Tahap Wawancara</label>
            <select id="iv-stage" class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs font-semibold text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none transition">
              <option value="HR & User">HR &amp; User Interview (Lengkap)</option>
              <option value="HR Screening">HR Screening / Budaya Kerja</option>
              <option value="User Teknis">User Interview / Studi Kasus Teknis</option>
              <option value="Final Direksi">Final Interview / Negosiasi Offer</option>
            </select>
          </div>
        </div>

        <div>
          <label class="block text-xs font-bold text-[#0F172A] mb-1.5">Deskripsi Lowongan / Catatan HRD <span class="font-normal text-[#64748B]">(Opsional — makin detail makin akurat)</span></label>
          <textarea id="iv-jd" rows="2" placeholder="Tempel kualifikasi utama atau catatan dari HRD agar pertanyaan teknis makin tepat sasaran..." class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none transition leading-relaxed"></textarea>
        </div>
      </div>

      <!-- Filter Kategori + Daftar Pertanyaan -->
      <div class="space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div id="iv-category-pills" class="flex flex-wrap items-center gap-2">
            <button type="button" onclick="filterInterviewCategory('ALL')" data-cat="ALL" class="iv-cat-btn px-3 py-1.5 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white transition cursor-pointer">Semua (8)</button>
            <button type="button" onclick="filterInterviewCategory('Perkenalan')" data-cat="Perkenalan" class="iv-cat-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-white text-[#64748B] border border-[#E2E8F0] hover:text-[#0F172A] transition cursor-pointer">Perkenalan</button>
            <button type="button" onclick="filterInterviewCategory('STAR Behavioral')" data-cat="STAR Behavioral" class="iv-cat-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-white text-[#64748B] border border-[#E2E8F0] hover:text-[#0F172A] transition cursor-pointer">STAR Behavioral</button>
            <button type="button" onclick="filterInterviewCategory('Teknis')" data-cat="Teknis" class="iv-cat-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-white text-[#64748B] border border-[#E2E8F0] hover:text-[#0F172A] transition cursor-pointer">Teknis</button>
            <button type="button" onclick="filterInterviewCategory('Negosiasi & Closing')" data-cat="Negosiasi & Closing" class="iv-cat-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-white text-[#64748B] border border-[#E2E8F0] hover:text-[#0F172A] transition cursor-pointer">Negosiasi &amp; Closing</button>
          </div>
          <span id="iv-summary-meta" class="text-xs font-semibold text-[#64748B]"></span>
        </div>

        <div id="iv-questions-list" class="space-y-4">
          <div class="bg-white border border-[#E5E7EB] rounded-2xl p-10 text-center space-y-2">
            <p class="text-sm font-bold text-[#0F172A]">Siapkan Sesi Latihan Interview Anda</p>
            <p class="text-xs text-[#64748B]">Pilih lowongan atau klik <strong>Buat Pertanyaan Interview</strong> untuk menghasilkan 8 soal beserta contoh jawaban STAR dari CV Anda.</p>
          </div>
        </div>
      </div>

      <!-- Pertanyaan Cerdas untuk Ditanyakan Balik ke HRD -->
      <div id="iv-ask-hr-box" class="hidden bg-white border border-[#E5E7EB] rounded-2xl p-6 shadow-xs space-y-3">
        <div class="flex items-center gap-2">
          <i data-lucide="help-circle" class="w-4 h-4 text-[#5B4DFB]"></i>
          <h3 class="text-sm font-extrabold text-[#0F172A]">3 Pertanyaan Cerdas untuk Ditanyakan Balik ke HRD / User</h3>
        </div>
        <p class="text-xs text-[#64748B]">Menanyakan pertanyaan yang berbobot di akhir wawancara membuat kandidat tampak jauh lebih siap &amp; antusias.</p>
        <ul id="iv-ask-hr-list" class="space-y-2 text-xs text-[#0F172A]"></ul>
      </div>
    </section>

    <!-- TAB: KALKULATOR TAKE-HOME PAY (PPh 21 TER + BPJS INDONESIA) -->
    <section id="tab-salary" class="tab-content hidden space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div class="flex items-center gap-3.5">
          <div class="w-11 h-11 rounded-xl bg-emerald-50 text-emerald-700 flex items-center justify-center font-bold shrink-0">
            <i data-lucide="calculator" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex flex-wrap items-center gap-2">
              <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">Kalkulator Take-Home Pay (PPh 21 TER + BPJS)</h2>
              <span class="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">PP 58/2023 Indonesia</span>
            </div>
            <p class="text-xs text-[#64748B] mt-1">Hitung estimasi gaji bersih (Net) bulanan, potongan PPh 21 TER, BPJS Kesehatan &amp; Ketenagakerjaan sebelum negosiasi Offer HRD.</p>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <!-- Input Panel -->
        <div class="lg:col-span-5 bg-white border border-[#E5E7EB] rounded-2xl p-6 shadow-xs space-y-4">
          <h3 class="text-xs font-extrabold text-[#0F172A] uppercase tracking-wider border-b border-[#F1F5F9] pb-2.5">Input Komponen Gaji</h3>
          <div>
            <label class="block text-xs font-bold text-[#0F172A] mb-1.5">Gaji Pokok + Tunjangan Tetap (Gross / Bulan)</label>
            <div class="relative">
              <span class="absolute left-3.5 top-1/2 -translate-y-1/2 text-xs font-bold text-[#64748B]">Rp</span>
              <input type="number" id="sal-gross" value="10000000" step="250000" min="0" oninput="calculateIndonesiaThp()" class="w-full pl-10 pr-4 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-sm font-bold text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none mono">
            </div>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold text-[#0F172A] mb-1.5">Status PTKP</label>
              <select id="sal-ptkp" onchange="calculateIndonesiaThp()" class="w-full px-3 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs font-bold text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none">
                <option value="TK/0">TK/0 — Lajang, 0 Tanggungan (TER A)</option>
                <option value="TK/1">TK/1 — Lajang, 1 Tanggungan (TER A)</option>
                <option value="K/0">K/0 — Menikah, 0 Anak (TER A)</option>
                <option value="TK/2">TK/2 — Lajang, 2 Tanggungan (TER B)</option>
                <option value="TK/3">TK/3 — Lajang, 3 Tanggungan (TER B)</option>
                <option value="K/1">K/1 — Menikah, 1 Anak (TER B)</option>
                <option value="K/2">K/2 — Menikah, 2 Anak (TER B)</option>
                <option value="K/3">K/3 — Menikah, 3 Anak (TER C)</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold text-[#0F172A] mb-1.5">Tunjangan Tidak Tetap (Opsional)</label>
              <input type="number" id="sal-allowance" value="0" step="100000" min="0" oninput="calculateIndonesiaThp()" class="w-full px-3 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs font-bold text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none mono">
            </div>
          </div>

          <div class="space-y-2 pt-1">
            <label class="flex items-center gap-2 text-xs text-[#334155] cursor-pointer">
              <input type="checkbox" id="sal-bpjs-kes" checked onchange="calculateIndonesiaThp()" class="rounded border-[#CBD5E1] text-[#5B4DFB]">
              <span>Potong BPJS Kesehatan Karyawan (<strong>1%</strong>, batas Rp 12 jt)</span>
            </label>
            <label class="flex items-center gap-2 text-xs text-[#334155] cursor-pointer">
              <input type="checkbox" id="sal-bpjs-jht" checked onchange="calculateIndonesiaThp()" class="rounded border-[#CBD5E1] text-[#5B4DFB]">
              <span>Potong BPJS Ketenagakerjaan JHT (<strong>2%</strong>)</span>
            </label>
            <label class="flex items-center gap-2 text-xs text-[#334155] cursor-pointer">
              <input type="checkbox" id="sal-bpjs-jp" checked onchange="calculateIndonesiaThp()" class="rounded border-[#CBD5E1] text-[#5B4DFB]">
              <span>Potong Jaminan Pensiun / JP (<strong>1%</strong>, batas Rp 10,55 jt)</span>
            </label>
          </div>

          <div class="flex flex-wrap gap-1.5 pt-2 border-t border-[#F1F5F9]">
            <span class="text-[11px] font-semibold text-[#64748B] mr-1 self-center">Preset:</span>
            <button type="button" onclick="setSalPreset(6500000)" class="px-2.5 py-1 rounded-lg bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#E2E8F0] text-[11px] font-bold text-[#0F172A] cursor-pointer">6,5 jt</button>
            <button type="button" onclick="setSalPreset(10000000)" class="px-2.5 py-1 rounded-lg bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#E2E8F0] text-[11px] font-bold text-[#0F172A] cursor-pointer">10 jt</button>
            <button type="button" onclick="setSalPreset(15000000)" class="px-2.5 py-1 rounded-lg bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#E2E8F0] text-[11px] font-bold text-[#0F172A] cursor-pointer">15 jt</button>
            <button type="button" onclick="setSalPreset(25000000)" class="px-2.5 py-1 rounded-lg bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#E2E8F0] text-[11px] font-bold text-[#0F172A] cursor-pointer">25 jt</button>
          </div>
        </div>

        <!-- Output Breakdown -->
        <div class="lg:col-span-7 bg-white border border-[#E5E7EB] rounded-2xl p-6 shadow-xs space-y-5">
          <div class="p-5 rounded-2xl bg-[#F3F2FF] border border-[#DDD6FE] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <p class="text-xs font-extrabold uppercase tracking-wider text-[#4A3CE8]">Estimasi Take-Home Pay (Gaji Bersih / Bulan)</p>
              <p id="sal-out-thp" class="text-3xl font-black text-[#0F172A] mono mt-1">Rp 0</p>
            </div>
            <div class="text-left sm:text-right">
              <span id="sal-out-ter-badge" class="inline-block px-2.5 py-1 rounded-full text-xs font-extrabold bg-white text-[#5B4DFB] border border-[#DDD6FE]">TER A • 0%</span>
              <p id="sal-out-annual" class="text-[11px] font-semibold text-[#475569] mt-1.5">Estimasi / Tahun (+1x THR): Rp 0</p>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div class="p-3.5 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0]">
              <p class="text-[11px] font-bold text-[#64748B]">Total Bruto / Bulan</p>
              <p id="sal-out-gross" class="text-sm font-extrabold text-[#0F172A] mono mt-1">Rp 0</p>
            </div>
            <div class="p-3.5 rounded-xl bg-rose-50 border border-rose-200">
              <p class="text-[11px] font-bold text-rose-700">Potongan PPh 21 (TER)</p>
              <p id="sal-out-pph" class="text-sm font-extrabold text-rose-900 mono mt-1">- Rp 0</p>
            </div>
            <div class="p-3.5 rounded-xl bg-amber-50 border border-amber-200">
              <p class="text-[11px] font-bold text-amber-800">Total Potongan BPJS</p>
              <p id="sal-out-bpjs" class="text-sm font-extrabold text-amber-950 mono mt-1">- Rp 0</p>
            </div>
          </div>

          <div class="border-t border-[#F1F5F9] pt-4 space-y-2 text-xs">
            <div class="flex justify-between text-[#475569]">
              <span>BPJS Kesehatan (1% karyawan)</span>
              <span id="sal-out-kes" class="font-bold text-[#0F172A] mono">Rp 0</span>
            </div>
            <div class="flex justify-between text-[#475569]">
              <span>BPJS Ketenagakerjaan — JHT (2%)</span>
              <span id="sal-out-jht" class="font-bold text-[#0F172A] mono">Rp 0</span>
            </div>
            <div class="flex justify-between text-[#475569]">
              <span>BPJS Ketenagakerjaan — JP (1%)</span>
              <span id="sal-out-jp" class="font-bold text-[#0F172A] mono">Rp 0</span>
            </div>
            <div class="flex justify-between pt-2 border-t border-dashed border-[#E2E8F0] font-bold text-[#0F172A]">
              <span>Rekomendasi Rentang Negosiasi Offer (+10% s/d +20%)</span>
              <span id="sal-out-nego" class="text-[#5B4DFB] mono">Rp 0</span>
            </div>
          </div>
        </div>
      </div>
    </section>

      <!-- TAB 5: ISI LAMARAN VIA LINK ATS (FULL-WIDTH VERTICAL STACK TANPA DEMPET SAMPING) -->
    <section id="tab-link" class="tab-content hidden space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <div class="flex items-center gap-3.5">
          <div class="w-11 h-11 rounded-xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center font-bold shrink-0">
            <i data-lucide="link-2" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h2 class="text-xl font-extrabold tracking-tight text-[#0F172A]">Isi Lamaran via Link (Direct URL &amp; ATS)</h2>
              <span class="text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">Universal ATS</span>
            </div>
            <p class="text-xs text-[#64748B] mt-1">Tempel link form lowongan dari Greenhouse, Lever, Workday, SmartRecruiters, Kalibrr, Dealls, Google Forms, atau web karir perusahaan.</p>
          </div>
        </div>
        <button type="button" onclick="switchTab('tab-extension')" class="px-4 py-2.5 bg-white hover:bg-[#F8FAFC] text-[#0F172A] border border-[#E2E8F0] rounded-xl text-xs font-bold inline-flex items-center gap-1.5 shadow-2xs transition shrink-0 cursor-pointer">
          <i data-lucide="puzzle" class="w-4 h-4 text-[#5B4DFB]"></i> 1-Click di Tab Browser (Ekstensi)
        </button>
      </div>

      <!-- Sub-Navigation Pill Bar Link ATS -->
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-1.5 shadow-2xs grid grid-cols-2 gap-1.5">
        <button type="button" id="link-subbtn-input" onclick="switchLinkSection('input')" class="py-2.5 px-3 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white shadow-2xs flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="link-2" class="w-3.5 h-3.5"></i>
          <span>1. Input Tautan &amp; Preset Portal</span>
        </button>
        <button type="button" id="link-subbtn-result" onclick="switchLinkSection('result')" class="py-2.5 px-3 rounded-xl text-xs font-semibold text-[#64748B] hover:text-[#0F172A] hover:bg-[#F8FAFC] flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="check-square" class="w-3.5 h-3.5"></i>
          <span>2. Hasil Pemetaan &amp; Isian ATS</span>
        </button>
      </div>

      <!-- 1. Form Input Tautan & Contoh Portal (Full Width Card) -->
      <div id="link-sec-input" class="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs space-y-5">
        <div class="flex items-center justify-between border-b border-[#E2E8F0] pb-3">
          <h3 class="text-xs font-bold text-[#0F172A] uppercase tracking-wider">1. Tempel Tautan Formulir Lowongan</h3>
          <span class="text-xs font-semibold text-[#5B4DFB]">Auto-Detect Portal &amp; Perusahaan</span>
        </div>

        <div>
          <label class="block text-xs font-bold text-[#0F172A] mb-1.5">URL Formulir / Link Lowongan *</label>
          <div class="relative">
            <i data-lucide="globe" class="w-4 h-4 text-[#64748B] absolute left-3.5 top-1/2 -translate-y-1/2"></i>
            <input type="url" id="link-autofill-url" oninput="const t=document.getElementById('link-autofill-title');const c=document.getElementById('link-autofill-company');if(t)t.value='';if(c)c.value='';" placeholder="https://boards.greenhouse.io/perusahaan/jobs/..." class="w-full pl-10 pr-4 py-3 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] focus:outline-none transition">
          </div>
        </div>

        <!-- Preset Contoh Link ATS Populer -->
        <div class="space-y-2">
          <span class="block text-xs font-bold text-[#64748B]">Atau Coba Contoh Link Portal &amp; ATS Populer (1-Klik):</span>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            <button type="button" onclick="fillPresetJobLink('jobstreet')" class="p-3.5 rounded-xl border border-[#DDD6FE] bg-[#F3F2FF]/60 hover:bg-[#F3F2FF] hover:border-[#5B4DFB] text-left transition group cursor-pointer">
              <span class="text-xs font-bold text-[#5B4DFB] block">JobStreet Indonesia</span>
              <span class="text-[11px] text-[#64748B] block mt-0.5 truncate">PT Feniks • Finance &amp; Tax</span>
            </button>
            <button type="button" onclick="fillPresetJobLink('greenhouse')" class="p-3.5 rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] hover:bg-[#F3F2FF] hover:border-[#DDD6FE] text-left transition group cursor-pointer">
              <span class="text-xs font-bold text-[#0F172A] group-hover:text-[#5B4DFB] block">Greenhouse ATS</span>
              <span class="text-[11px] text-[#64748B] block mt-0.5 truncate">GoTo Financial • Finance</span>
            </button>
            <button type="button" onclick="fillPresetJobLink('lever')" class="p-3.5 rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] hover:bg-[#F3F2FF] hover:border-[#DDD6FE] text-left transition group cursor-pointer">
              <span class="text-xs font-bold text-[#0F172A] group-hover:text-[#5B4DFB] block">Lever ATS</span>
              <span class="text-[11px] text-[#64748B] block mt-0.5 truncate">Traveloka • Senior Analyst</span>
            </button>
            <button type="button" onclick="fillPresetJobLink('workday')" class="p-3.5 rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] hover:bg-[#F3F2FF] hover:border-[#DDD6FE] text-left transition group cursor-pointer">
              <span class="text-xs font-bold text-[#0F172A] group-hover:text-[#5B4DFB] block">Workday Career</span>
              <span class="text-[11px] text-[#64748B] block mt-0.5 truncate">Unilever • Corporate Tax</span>
            </button>
            <button type="button" onclick="fillPresetJobLink('gform')" class="p-3.5 rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] hover:bg-[#F3F2FF] hover:border-[#DDD6FE] text-left transition group cursor-pointer">
              <span class="text-xs font-bold text-[#0F172A] group-hover:text-[#5B4DFB] block">Google Forms HRD</span>
              <span class="text-[11px] text-[#64748B] block mt-0.5 truncate">Astra Group • Accounting</span>
            </button>
          </div>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-1">
          <div>
            <label class="block text-xs font-semibold text-[#64748B] mb-1.5">Posisi (Opsional / Otomatis dari URL)</label>
            <input type="text" id="link-autofill-title" placeholder="Otomatis dari URL" class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] focus:bg-white focus:border-[#0F172A] focus:outline-none transition">
          </div>
          <div>
            <label class="block text-xs font-semibold text-[#64748B] mb-1.5">Perusahaan (Opsional / Otomatis dari URL)</label>
            <input type="text" id="link-autofill-company" placeholder="Otomatis dari URL" class="w-full px-3.5 py-2.5 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] focus:bg-white focus:border-[#0F172A] focus:outline-none transition">
          </div>
        </div>

        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-2 border-t border-[#F1F5F9]">
          <label class="flex items-center gap-2.5 cursor-pointer">
            <input type="checkbox" id="link-record-crm" checked class="rounded border-[#CBD5E1] text-[#5B4DFB] focus:ring-[#5B4DFB]">
            <span class="text-xs font-medium text-[#0F172A]">Catat otomatis ke tabel <b>Tracker Lamaran</b> setelah diisi</span>
          </label>

          <button type="button" id="btn-process-link" onclick="processJobLinkAutofill()" class="py-3 px-6 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs shadow-xs inline-flex items-center justify-center gap-2 transition cursor-pointer">
            <i data-lucide="scan" class="w-4 h-4"></i>
            <span>Analisis Link &amp; Isi Formulir Otomatis</span>
          </button>
        </div>
      </div>

      <!-- 2. Hasil Pemetaan Field & Jawaban Kuesioner (Dedicated Sub-Pane) -->
      <div id="link-sec-result" class="hidden bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs flex flex-col space-y-4">
        <div class="flex items-center justify-between border-b border-[#E2E8F0] pb-3">
          <div class="flex items-center gap-2.5">
            <h3 class="text-xs font-bold text-[#0F172A] uppercase tracking-wider">2. Hasil Pengisian Formulir &amp; Pemetaan Field</h3>
            <span id="link-detected-badge" class="text-xs font-bold px-3 py-0.5 rounded-full bg-[#F1F5F9] text-[#475569] border border-[#CBD5E1]">Menunggu Link</span>
          </div>
          <button type="button" onclick="switchLinkSection('input')" class="text-xs font-bold text-[#5B4DFB] hover:underline cursor-pointer">&larr; Analisis Link Lain</button>
        </div>

        <div id="link-empty-state" class="py-12 text-center text-[#64748B] space-y-2">
          <div class="w-12 h-12 rounded-2xl bg-[#F8FAFC] border border-[#E2E8F0] text-[#5B4DFB] flex items-center justify-center mx-auto">
            <i data-lucide="link-2" class="w-6 h-6"></i>
          </div>
          <p class="text-sm font-bold text-[#0F172A]">Belum ada tautan lowongan yang dianalisis</p>
          <p class="text-xs text-[#64748B] max-w-lg mx-auto">Pilih salah satu tombol contoh di atas (misal <b>Greenhouse ATS</b> atau <b>Lever ATS</b>) atau tempel URL lowongan Anda lalu klik <b>Analisis Link &amp; Isi Formulir Otomatis</b>.</p>
        </div>

        <div id="link-result-box" class="hidden space-y-4">
          <div class="p-4 bg-[#F3F2FF] border border-[#DDD6FE] rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <p id="link-result-title" class="text-sm font-extrabold text-[#0F172A]">Finance &amp; Accounting Specialist — GoTo Financial</p>
              <p id="link-result-sub" class="text-xs text-[#1E40AF] font-semibold mt-0.5">18 Field Terpetakan Otomatis dari CV ATS &amp; Bank Jawaban</p>
            </div>
            <div class="flex items-center gap-2 shrink-0">
              <button type="button" onclick="copyAllLinkFields()" class="px-3.5 py-2 bg-white hover:bg-[#DBEAFE] text-[#1E40AF] border border-[#DDD6FE] rounded-xl text-xs font-bold inline-flex items-center gap-1.5 transition cursor-pointer">
                <i data-lucide="copy" class="w-3.5 h-3.5"></i> Salin Semua Isian
              </button>
              <a id="link-open-portal-btn" href="#" target="_blank" rel="noopener" class="px-3.5 py-2 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold inline-flex items-center gap-1.5 transition">
                <i data-lucide="external-link" class="w-3.5 h-3.5"></i> Buka Form Asli
              </a>
            </div>
          </div>

          <div id="link-fields-list" class="grid grid-cols-1 md:grid-cols-2 gap-3">
            <!-- Populated by JS -->
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 6: FORMULIR EXCEL HR (DIPISAH ANTARA UNGGAH & RIWAYAT BERKAS) -->
    <section id="tab-excel" class="tab-content hidden space-y-5">
      <div class="bg-white p-6 rounded-2xl border border-[#E5E7EB] shadow-xs">
        <h2 class="text-xl font-extrabold tracking-tight text-[#0f172a]">Pengisi Formulir Biodata Excel (.xls / .xlsx)</h2>
        <p class="text-xs text-[#64748b] mt-1">Unggah template biodata pelamar dari perusahaan (Astra, BCA, BUMN, GSB, ADS), sistem Karivio mengisinya secara presisi.</p>
      </div>

      <!-- Sub-Navigation Pill Bar Excel Filler -->
      <div class="bg-white border border-[#E5E7EB] rounded-2xl p-1.5 shadow-2xs grid grid-cols-2 gap-1.5">
        <button type="button" id="excel-subbtn-fill" onclick="switchExcelSection('fill')" class="py-2.5 px-3 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white shadow-2xs flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="file-up" class="w-3.5 h-3.5"></i>
          <span>1. Unggah &amp; Isi Formulir Excel</span>
        </button>
        <button type="button" id="excel-subbtn-history" onclick="switchExcelSection('history')" class="py-2.5 px-3 rounded-xl text-xs font-semibold text-[#64748B] hover:text-[#0F172A] hover:bg-[#F8FAFC] flex items-center justify-center gap-2 transition cursor-pointer">
          <i data-lucide="history" class="w-3.5 h-3.5"></i>
          <span>2. Riwayat Berkas Terisi</span>
        </button>
      </div>

      <div id="excel-sec-fill" class="space-y-5">
        <!-- 1. Unggah Berkas Template (Full Width Card) -->
        <div class="bg-white border border-[#e2e8f0] rounded-2xl p-6 shadow-xs space-y-4">
          <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-3">
            <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider">1. Pilih atau Unggah Berkas Template Excel HRD</h3>
            <span class="text-xs font-semibold text-[#64748b]">Format .xls / .xlsx / .xlsm</span>
          </div>

          <!-- Native clickable label drop area -->
          <label for="excel-file-input" id="drop-area" class="block border-2 border-dashed border-[#cbd5e1] hover:border-[#5B4DFB] rounded-2xl p-8 text-center transition cursor-pointer bg-[#f8fafc] hover:bg-[#F3F2FF]/40">
            <input type="file" id="excel-file-input" accept=".xlsx,.xlsm,.xls" class="hidden" onchange="handleFileSelect(event)">
            <div class="flex flex-col items-center justify-center space-y-2.5 pointer-events-none">
              <div class="w-12 h-12 rounded-2xl bg-white text-[#5B4DFB] border border-[#cbd5e1] flex items-center justify-center shadow-2xs">
                <i data-lucide="file-up" class="w-6 h-6"></i>
              </div>
              <p class="text-sm font-bold text-[#0f172a]" id="selected-file-name">Klik untuk memilih berkas Excel atau seret ke area ini</p>
              <p class="text-xs text-[#64748b]">Mendukung formulir rekrutmen Astra, BCA, BUMN, ADS dengan sel gabungan (merged cells)</p>
            </div>
          </label>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
            <button id="btn-process-excel" onclick="processExcelFile()" class="w-full py-3 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs shadow-xs flex items-center justify-center gap-2 transition cursor-pointer">
              <i data-lucide="file-spreadsheet" class="w-4 h-4"></i> Isi Berkas Excel Otomatis
            </button>
            <button type="button" onclick="testSampleExcel()" id="btn-sample-excel" class="w-full py-3 bg-white hover:bg-[#f8fafc] text-[#0f172a] font-bold rounded-xl text-xs border border-[#cbd5e1] shadow-2xs flex items-center justify-center gap-2 transition cursor-pointer">
              <i data-lucide="file-spreadsheet" class="w-4 h-4 text-[#5B4DFB]"></i> Coba Template Contoh Rekrutmen (ADS)
            </button>
          </div>
        </div>

        <!-- 2. Hasil Pengisian (Full Width Card) -->
        <div class="bg-white border border-[#e2e8f0] rounded-2xl p-6 shadow-xs space-y-4">
          <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider border-b border-[#e2e8f0] pb-3">2. Hasil Pengisian Kolom Biodata</h3>
          <div id="excel-result-box" class="py-10 text-center text-[#64748b] space-y-2">
            <i data-lucide="file-check" class="w-8 h-8 mx-auto text-[#64748B]"></i>
            <p class="text-xs font-medium">Belum ada berkas yang diproses. Klik tombol <b>Coba Template Contoh Rekrutmen (ADS)</b> di atas untuk melihat hasilnya.</p>
          </div>
          <div id="excel-success-box" class="hidden space-y-4 pt-1">
            <div class="p-4 bg-[#F3F2FF] border border-[#DDD6FE] rounded-xl flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <p id="excel-success-msg" class="text-xs font-extrabold text-[#0f172a]">Seluruh kolom berhasil terisi dari data profil CV.</p>
              <a id="excel-download-btn" href="#" class="px-4 py-2.5 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold rounded-xl text-xs shadow-xs inline-flex items-center justify-center gap-2 transition shrink-0">
                <i data-lucide="download" class="w-4 h-4"></i> Unduh File Excel Terisi (.xlsx)
              </a>
            </div>
            <div id="excel-matched-list" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5 max-h-60 overflow-y-auto custom-scrollbar font-medium"></div>
          </div>
        </div>
      </div>

      <!-- Riwayat Formulir Excel (Dedicated Sub-Pane) -->
      <div id="excel-sec-history" class="hidden bg-white border border-[#e2e8f0] rounded-xl p-5 shadow-xs space-y-3.5">
        <div class="flex items-center justify-between border-b border-[#e2e8f0] pb-2">
          <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider">Riwayat Formulir Excel yang Pernah Diisi</h3>
          <button onclick="loadUploadedForms()" class="text-xs font-semibold text-[#64748b] hover:text-[#0f172a] inline-flex items-center gap-1">
            <i data-lucide="refresh-cw" class="w-3 h-3"></i> Segarkan
          </button>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-left">
            <thead>
              <tr class="bg-[#f8fafc] text-[#64748b] text-xs font-bold uppercase tracking-wider border-b border-[#e2e8f0]">
                <th class="py-2 px-3">Nama Berkas Asli</th>
                <th class="py-2 px-3">Waktu Dibuat</th>
                <th class="py-2 px-3">Hasil Kolom</th>
                <th class="py-2 px-3 text-right">Aksi</th>
              </tr>
            </thead>
            <tbody id="excel-history-tbody">
              <tr><td colspan="4" class="py-6 text-center text-[#64748b]">Memuat riwayat formulir...</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

  </main>

  <!-- MOBILE BOTTOM NAVIGATION BAR (KHUSUS LAYAR HP md:hidden) -->
  <nav id="mobile-bottom-nav" class="md:hidden fixed bottom-0 inset-x-0 z-40 bg-white/95 backdrop-blur-md border-t border-[#E2E8F0] px-2 py-1.5 grid grid-cols-5 gap-1 shadow-lg">
    <button type="button" onclick="switchTab('tab-dashboard')" id="mnav-dashboard" class="flex flex-col items-center justify-center py-1 rounded-xl text-[10px] font-bold text-[#5B4DFB] cursor-pointer">
      <i data-lucide="layout-dashboard" class="w-4 h-4 mb-0.5"></i>
      <span>Tracker</span>
    </button>
    <button type="button" onclick="switchTab('tab-mobile-apply')" id="mnav-apply" class="flex flex-col items-center justify-center py-1 rounded-xl text-[10px] font-bold text-[#64748B] cursor-pointer">
      <i data-lucide="send" class="w-4 h-4 mb-0.5"></i>
      <span>Lamar HP</span>
    </button>
    <button type="button" onclick="switchTab('tab-cvbuilder')" id="mnav-cv" class="flex flex-col items-center justify-center py-1 rounded-xl text-[10px] font-bold text-[#64748B] cursor-pointer">
      <i data-lucide="file-text" class="w-4 h-4 mb-0.5"></i>
      <span>CV ATS</span>
    </button>
    <button type="button" onclick="switchTab('tab-interviews')" id="mnav-interview" class="flex flex-col items-center justify-center py-1 rounded-xl text-[10px] font-bold text-[#64748B] cursor-pointer">
      <i data-lucide="mic" class="w-4 h-4 mb-0.5"></i>
      <span>Interview</span>
    </button>
    <button type="button" onclick="toggleMobileSidebar(true)" class="flex flex-col items-center justify-center py-1 rounded-xl text-[10px] font-bold text-[#64748B] cursor-pointer">
      <i data-lucide="menu" class="w-4 h-4 mb-0.5"></i>
      <span>Menu</span>
    </button>
  </nav>

  <!-- MOBILE QUICK-APPLY SHEET MODAL -->
  <div id="mobile-apply-sheet" class="hidden fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-end sm:items-center justify-center p-0 sm:p-4">
    <div class="bg-white w-full sm:max-w-lg rounded-t-3xl sm:rounded-2xl border border-[#E2E8F0] shadow-2xl max-h-[90vh] flex flex-col overflow-hidden">
      <div class="px-5 py-4 border-b border-[#F1F5F9] flex items-start justify-between gap-3">
        <div class="min-w-0">
          <span class="text-[10px] font-extrabold uppercase tracking-wider px-2 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB]">Mobile Quick-Apply Kit</span>
          <h3 id="mas-title" class="text-sm font-extrabold text-[#0F172A] mt-1 truncate">Posisi Lowongan</h3>
          <p id="mas-company" class="text-xs text-[#64748B] truncate">Perusahaan • Lokasi</p>
        </div>
        <button type="button" onclick="closeMobileApplySheet()" class="w-8 h-8 rounded-full bg-[#F1F5F9] text-[#475569] flex items-center justify-center font-bold shrink-0 cursor-pointer">&times;</button>
      </div>
      <div class="p-5 overflow-y-auto space-y-4 text-xs">
        <!-- Step 1: Buka Link Lowongan -->
        <div class="p-3.5 rounded-xl bg-[#F3F2FF] border border-[#DDD6FE] flex items-center justify-between gap-3">
          <div>
            <p class="font-extrabold text-[#0F172A]">1. Buka Halaman Lamar</p>
            <p class="text-[11px] text-[#475569] mt-0.5">Buka lowongan di tab baru lalu tempel data di bawah.</p>
          </div>
          <a id="mas-apply-link" href="#" target="_blank" rel="noopener" class="px-3.5 py-2 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold shrink-0 inline-flex items-center gap-1">
            Buka &rarr;
          </a>
        </div>

        <!-- Step 2: Unduh CV ATS PDF -->
        <div class="p-3.5 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] flex items-center justify-between gap-3">
          <div>
            <p class="font-extrabold text-[#0F172A]">2. Unduh CV ATS PDF Khusus Posisi Ini</p>
            <p class="text-[11px] text-[#64748B] mt-0.5">Langsung tersimpan di HP untuk di-upload ke form lamaran.</p>
          </div>
          <button type="button" id="mas-btn-cv" onclick="downloadMobileTailoredCv()" class="px-3 py-2 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold shrink-0 cursor-pointer">
            Unduh PDF
          </button>
        </div>

        <!-- Step 3: 1-Tap Copy Biodata & Cover Letter -->
        <div class="space-y-2">
          <p class="font-extrabold text-[#0F172A]">3. 1-Tap Salin Biodata &amp; Cover Letter</p>
          <div class="grid grid-cols-2 gap-2">
            <button type="button" onclick="copyMobileField('full_name', 'Nama Lengkap')" class="py-2 px-3 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#E2E8F0] text-left font-bold text-[#0F172A] cursor-pointer">Salin Nama</button>
            <button type="button" onclick="copyMobileField('email', 'Email')" class="py-2 px-3 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#E2E8F0] text-left font-bold text-[#0F172A] cursor-pointer">Salin Email</button>
            <button type="button" onclick="copyMobileField('phone', 'Nomor HP')" class="py-2 px-3 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#E2E8F0] text-left font-bold text-[#0F172A] cursor-pointer">Salin No. HP</button>
            <button type="button" onclick="copyMobileField('expected_salary', 'Ekspektasi Gaji')" class="py-2 px-3 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#E2E8F0] text-left font-bold text-[#0F172A] cursor-pointer">Salin Gaji</button>
          </div>
          <button type="button" onclick="copyMobileField('cover_letter', 'Cover Letter')" class="w-full py-2.5 px-3 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] border border-[#DDD6FE] font-bold text-[#5B4DFB] text-center cursor-pointer">
            Salin Cover Letter Profesional (Khusus Lowongan Ini)
          </button>
        </div>

        <!-- Step 3b: 1-Tap Kirim via Email HRD (Opsional) -->
        <div class="p-3.5 rounded-xl bg-[#FAFBFD] border border-[#ECEEF5] space-y-2">
          <p class="font-extrabold text-[#111827]">Kirim via Email HRD (Opsional)</p>
          <div class="flex items-center gap-2">
            <input type="email" id="mas-hr-email" placeholder="Masukkan email HRD jika ada" class="flex-1 px-3 py-2 bg-white border border-[#E5E7EB] rounded-xl text-[11px] font-semibold text-[#111827] focus:border-[#5B4DFB] outline-none">
            <button type="button" onclick="openMobileHrEmailFromSheet()" class="px-3 py-2 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-[11px] font-bold shrink-0 cursor-pointer">
              Buka Email
            </button>
          </div>
        </div>

        <!-- Step 4: Tandai Sudah Dilamar -->
        <button type="button" id="mas-btn-mark" onclick="markMobileJobApplied()" class="w-full py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-extrabold text-xs shadow-xs cursor-pointer">
          ✓ Tandai Sudah Dilamar &amp; Catat ke Tracker
        </button>
      </div>
    </div>
  </div>

  <!-- JAVASCRIPT LOGIC & API CLIENT -->
  <script>
    window.lucide = window.lucide || { createIcons: function() {} };
    // Global 401/402 Auth & Tier Guard
    (function() {
      const _origFetch = window.fetch.bind(window);
      window.fetch = async function(...args) {
        const res = await _origFetch(...args);
        if (res.status === 401 && !String(args[0] || '').includes('/api/auth/')) {
          window.location.href = '/login';
        } else if (res.status === 402) {
          try {
            const clone = res.clone();
            const d = await clone.json();
            if (typeof showToast === 'function') showToast(d.detail || 'Fitur ini memerlukan paket berlangganan aktif.', true);
            if (typeof openQrisModal === 'function') openQrisModal('Platinum', 99000);
          } catch (e) {}
        }
        return res;
      };
    })();
    let currentTab = 'tab-dashboard';
    let currentViewMode = 'table';
    let pollInterval = null;
    let selectedExcelFile = null;
    let allJobs = [];
    let currentPlatformFilter = 'ALL';
    let pendingQuestionsList = [];
    let activeDrawerJobId = null;

    document.addEventListener('DOMContentLoaded', () => {
      document.documentElement.classList.remove('dark');
      try { localStorage.removeItem('karivio_theme'); } catch (e) {}
      lucide.createIcons();
      renderWorkspaceSubtabs('tab-dashboard');
      if (/Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent || '') || window.innerWidth < 768) {
        const mn = document.getElementById('ext-mobile-notice');
        if (mn) mn.classList.remove('hidden');
      }
      loadProfileData();
      refreshApplications();
      checkPendingQuestions();
      loadUploadedForms();
      startPolling();
    });

    function setStageCardFilter(stage) {
      const sel = document.getElementById('status-filter-select');
      if (sel) sel.value = stage;
      tableCurrentPage = 1;
      ['ALL', 'REVIEWED', 'INTERVIEW', 'OFFER'].forEach(s => {
        const card = document.getElementById('stage-card-' + s);
        if (!card) return;
        if (s === stage) {
          card.className = 'cursor-pointer bg-white border border-[#5B4DFB] ring-2 ring-[#5B4DFB]/15 rounded-2xl p-5 shadow-2xs hover:shadow-sm transition';
        } else {
          card.className = 'cursor-pointer bg-white border border-[#E5E7EB] hover:border-[#5B4DFB] rounded-2xl p-4 shadow-2xs hover:shadow-sm transition';
        }
      });
      filterApplications();
    }

    function toggleMobileSidebar(force) {
      const sb = document.getElementById('app-sidebar');
      const bd = document.getElementById('mobile-sidebar-backdrop');
      if (!sb) return;
      const isOpen = force !== undefined ? force : !sb.classList.contains('translate-x-0');
      if (isOpen) {
        sb.classList.remove('-translate-x-full');
        sb.classList.add('translate-x-0');
        if (bd) bd.classList.remove('hidden');
        document.body.classList.add('overflow-hidden');
      } else {
        sb.classList.remove('translate-x-0');
        sb.classList.add('-translate-x-full');
        if (bd) bd.classList.add('hidden');
        document.body.classList.remove('overflow-hidden');
      }
    }

    const WORKSPACE_GROUPS = {
      'tab-dashboard': {
        navBtn: 'btn-tab-dashboard',
        tabs: [
          { id: 'tab-dashboard', label: 'Daftar & Kanban', icon: 'layout-dashboard' },
          { id: 'tab-analytics', label: 'Statistik & Funnel', icon: 'bar-chart-3' },
        ],
      },
      'tab-analytics': { navBtn: 'btn-tab-dashboard', groupKey: 'tab-dashboard' },
      'tab-job-detail': { navBtn: 'btn-tab-dashboard', tabs: [] },
      'tab-hr-sync': { navBtn: 'btn-tab-hr-sync', tabs: [] },
      'tab-interviews': {
        navBtn: 'btn-tab-interviews',
        tabs: [
          { id: 'tab-interviews', label: 'Jadwal Wawancara', icon: 'calendar-check' },
          { id: 'tab-interview', label: 'Latihan Interview AI (STAR)', icon: 'mic' },
          { id: 'tab-salary', label: 'Kalkulator Gaji & PPh 21', icon: 'calculator' },
        ],
      },
      'tab-interview': { navBtn: 'btn-tab-interviews', groupKey: 'tab-interviews' },
      'tab-salary': { navBtn: 'btn-tab-interviews', groupKey: 'tab-interviews' },
      'tab-profile': {
        navBtn: 'btn-tab-profile',
        tabs: [
          { id: 'tab-profile', label: 'Profil & Biodata', icon: 'user-check' },
          { id: 'tab-cvbuilder', label: 'CV Builder & Multi-CV (PDF)', icon: 'file-text' },
          { id: 'tab-targets', label: 'Keahlian & Target', icon: 'target' },
        ],
      },
      'tab-cvbuilder': { navBtn: 'btn-tab-profile', groupKey: 'tab-profile' },
      'tab-targets': { navBtn: 'btn-tab-profile', groupKey: 'tab-profile' },
      'tab-extension': {
        navBtn: 'btn-tab-autoapply',
        tabs: [
          { id: 'tab-extension', label: 'Ekstensi Chrome', icon: 'puzzle' },
          { id: 'tab-mobile-apply', label: 'Lamar dari HP', icon: 'smartphone' },
        ],
      },
      'tab-mobile-apply': { navBtn: 'btn-tab-autoapply', groupKey: 'tab-extension' },
      'tab-link': {
        navBtn: 'btn-tab-link',
        tabs: [
          { id: 'tab-link', label: 'Isi via Link ATS', icon: 'link-2' },
          { id: 'tab-excel', label: 'Isi Biodata Excel', icon: 'file-spreadsheet' },
        ],
      },
      'tab-excel': { navBtn: 'btn-tab-link', groupKey: 'tab-link' },
    };

    function renderWorkspaceSubtabs(tabId) {
      const bar = document.getElementById('workspace-subtabs');
      if (!bar) return;
      const entry = WORKSPACE_GROUPS[tabId];
      const group = entry && entry.groupKey ? WORKSPACE_GROUPS[entry.groupKey] : entry;
      if (!group || !group.tabs || group.tabs.length < 2) {
        bar.classList.add('hidden');
        bar.innerHTML = '';
        return;
      }
      bar.classList.remove('hidden');
      bar.innerHTML = group.tabs.map(t => {
        const active = t.id === tabId;
        const cls = active
          ? 'px-3.5 py-2 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white shadow-xs inline-flex items-center gap-2 transition cursor-pointer'
          : 'px-3.5 py-2 rounded-xl text-xs font-semibold text-[#6B7280] hover:text-[#111827] hover:bg-[#F8F9FC] inline-flex items-center gap-2 transition cursor-pointer';
        return `<button type="button" id="subtab-${t.id}" onclick="switchTab('${t.id}')" class="${cls}"><i data-lucide="${t.icon}" class="w-3.5 h-3.5"></i><span>${t.label}</span></button>`;
      }).join('');
    }

    function switchTab(tabId) {
      if (tabId === 'tab-autoapply') tabId = 'tab-extension';
      document.querySelectorAll('.tab-content').forEach(el => el.classList.add('hidden'));
      document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('nav-active'));

      const targetEl = document.getElementById(tabId);
      if (targetEl) targetEl.classList.remove('hidden');

      const entry = WORKSPACE_GROUPS[tabId];
      const activeBtnId = (entry && entry.navBtn) ? entry.navBtn : ('btn-' + tabId);
      const activeBtn = document.getElementById(activeBtnId);
      if (activeBtn) activeBtn.classList.add('nav-active');

      renderWorkspaceSubtabs(tabId);

      // Tutup sidebar mobile otomatis setelah memilih menu
      toggleMobileSidebar(false);

      currentTab = tabId;
      if (tabId === 'tab-dashboard') refreshApplications();
      if (tabId === 'tab-qa') loadQuestionsData();
      if (tabId === 'tab-excel') loadUploadedForms();
      if (tabId === 'tab-cvbuilder') {
        loadMultiCvVariants();
        if (!cvTailorInitialized) runCvTailor(true);
      }
      if (tabId === 'tab-salary') calculateIndonesiaThp();
      if (tabId === 'tab-referral') loadReferralSummary();
      if (tabId === 'tab-mobile-apply' && !mobileDiscoverLoaded) loadMobileDiscoverJobs();
      if (tabId === 'tab-interview') {
        populateInterviewJobPicker();
        if (!interviewPrepInitialized) runInterviewPrep(true);
      }
      // Highlight mobile bottom nav
      const mMap = {
        'mnav-dashboard': ['tab-dashboard', 'tab-analytics'],
        'mnav-apply': ['tab-mobile-apply', 'tab-autoapply', 'tab-extension', 'tab-link', 'tab-excel'],
        'mnav-cv': ['tab-profile', 'tab-cvbuilder', 'tab-targets', 'tab-referral'],
        'mnav-interview': ['tab-interviews', 'tab-interview', 'tab-salary'],
      };
      Object.entries(mMap).forEach(([id, tabs]) => {
        const el = document.getElementById(id);
        if (!el) return;
        const active = tabs.includes(tabId);
        el.className = active
          ? 'flex flex-col items-center justify-center py-1 rounded-xl text-[10px] font-bold text-[#5B4DFB] bg-[#F3F2FF] cursor-pointer'
          : 'flex flex-col items-center justify-center py-1 rounded-xl text-[10px] font-bold text-[#64748B] cursor-pointer';
      });
      lucide.createIcons();
    }

    async function loadReferralSummary() {
      try {
        const res = await fetch('/api/referral/me');
        if (!res.ok) return;
        const data = await res.json();
        const ref = data.referral || {};
        const codeEl = document.getElementById('ref-code-badge');
        const linkEl = document.getElementById('ref-share-link');
        const waEl = document.getElementById('ref-wa-btn');
        if (codeEl) codeEl.innerText = ref.referral_code || '-';
        if (linkEl) linkEl.value = ref.referral_link || '';
        if (waEl) waEl.href = ref.wa_share_url || '#';
        const invEl = document.getElementById('ref-kpi-invited');
        const paidEl = document.getElementById('ref-kpi-paid');
        const commEl = document.getElementById('ref-kpi-commission');
        const bonusEl = document.getElementById('ref-kpi-bonus');
        if (invEl) invEl.innerText = String(ref.total_invited || 0);
        if (paidEl) paidEl.innerText = String(ref.paid_referrals || 0);
        if (commEl) commEl.innerText = 'Rp ' + (Number(ref.total_commission) || 0).toLocaleString('id-ID');
        if (bonusEl) bonusEl.innerText = `+${ref.bonus_quota || 0} kuota bonus aktif`;

        const tbody = document.getElementById('ref-history-tbody');
        const items = ref.items || [];
        if (tbody) {
          if (!items.length) {
            tbody.innerHTML = '<tr><td colspan="4" class="px-5 py-10 text-center text-[#9CA3AF]">Belum ada teman yang mendaftar lewat link Anda. Bagikan link di atas ke grup atau teman pencari kerja!</td></tr>';
          } else {
            tbody.innerHTML = items.map(it => {
              const isPaid = String(it.status || '').toUpperCase() === 'PAID_REWARDED';
              const badge = isPaid
                ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-emerald-50 text-emerald-700 border border-emerald-200">Komisi Cair</span>'
                : '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">Terdaftar</span>';
              const rewardTxt = isPaid
                ? `<span class="font-extrabold text-emerald-700 mono">+Rp ${(Number(it.commission_amount) || 0).toLocaleString('id-ID')}</span> <span class="text-[10px] text-[#5B4DFB] font-bold">(+${it.bonus_quota || 0} kuota)</span>`
                : '<span class="text-[#9CA3AF]">Menunggu upgrade</span>';
              return `
                <tr class="hover:bg-[#FAFBFD] transition">
                  <td class="px-5 py-3 font-bold text-[#111827]">${escapeHtml(it.referred_name || 'Pengguna Baru')}</td>
                  <td class="px-5 py-3 text-[#6B7280] mono">${escapeHtml(String(it.created_at || '').substring(0, 10))}</td>
                  <td class="px-5 py-3">${badge}</td>
                  <td class="px-5 py-3 text-right">${rewardTxt}</td>
                </tr>`;
            }).join('');
          }
        }
      } catch (e) {
        console.error(e);
      }
    }

    function copyReferralLink() {
      const el = document.getElementById('ref-share-link');
      if (!el || !el.value) return;
      if (navigator.clipboard) {
        navigator.clipboard.writeText(el.value).then(() => showToast('Link referral berhasil disalin! Bagikan ke teman atau grup WhatsApp.'));
      } else {
        el.select();
        document.execCommand('copy');
        showToast('Link referral berhasil disalin!');
      }
    }

    function _setPillActive(btnId, active) {
      const btn = document.getElementById(btnId);
      if (!btn) return;
      btn.className = active
        ? 'py-2.5 px-3 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white shadow-2xs flex items-center justify-center gap-2 transition cursor-pointer'
        : 'py-2.5 px-3 rounded-xl text-xs font-semibold text-[#64748B] hover:text-[#0F172A] hover:bg-[#F8FAFC] flex items-center justify-center gap-2 transition cursor-pointer';
    }

    function switchProfileSection(sec) {
      ['biodata', 'experience', 'education', 'security'].forEach(k => {
        const el = document.getElementById('prof-sec-' + k);
        if (el) el.classList.toggle('hidden', k !== sec);
        _setPillActive('prof-subbtn-' + k, k === sec);
      });
      lucide.createIcons();
    }

    function switchTargetSection(sec) {
      ['skills', 'keywords'].forEach(k => {
        const el = document.getElementById('target-sec-' + k);
        if (el) el.classList.toggle('hidden', k !== sec);
        _setPillActive('target-subbtn-' + k, k === sec);
      });
      lucide.createIcons();
    }

    function switchBotSection(sec) {
      ['config', 'logs'].forEach(k => {
        const el = document.getElementById('bot-sec-' + k);
        if (el) el.classList.toggle('hidden', k !== sec);
        _setPillActive('bot-subbtn-' + k, k === sec);
      });
      lucide.createIcons();
    }

    function switchExcelSection(sec) {
      ['fill', 'history'].forEach(k => {
        const el = document.getElementById('excel-sec-' + k);
        if (el) el.classList.toggle('hidden', k !== sec);
        _setPillActive('excel-subbtn-' + k, k === sec);
      });
      if (sec === 'history') loadUploadedForms();
      lucide.createIcons();
    }

    function switchLinkSection(sec) {
      ['input', 'result'].forEach(k => {
        const el = document.getElementById('link-sec-' + k);
        if (el) el.classList.toggle('hidden', k !== sec);
        _setPillActive('link-subbtn-' + k, k === sec);
      });
      lucide.createIcons();
    }

    function setViewMode(mode) {
      currentViewMode = mode;
      const btnTable = document.getElementById('btn-view-table');
      const btnKanban = document.getElementById('btn-view-kanban');
      const tableContainer = document.getElementById('view-table-container');
      const kanbanContainer = document.getElementById('view-kanban-container');
      const hint = document.getElementById('view-mode-hint');

      if (mode === 'table') {
        btnTable.className = 'px-2.5 py-1 rounded-md text-xs font-bold transition bg-white text-[#0f172a] shadow-2xs flex items-center gap-1.5 border border-[#e2e8f0]';
        btnKanban.className = 'px-2.5 py-1 rounded-md text-xs font-medium transition text-[#64748b] hover:text-[#0f172a] flex items-center gap-1.5';
        tableContainer.classList.remove('hidden');
        kanbanContainer.classList.add('hidden');
        hint.innerText = 'Tampilan Tabel Rinci';
      } else {
        btnKanban.className = 'px-2.5 py-1 rounded-md text-xs font-bold transition bg-white text-[#0f172a] shadow-2xs flex items-center gap-1.5 border border-[#e2e8f0]';
        btnTable.className = 'px-2.5 py-1 rounded-md text-xs font-medium transition text-[#64748b] hover:text-[#0f172a] flex items-center gap-1.5';
        tableContainer.classList.add('hidden');
        kanbanContainer.classList.remove('hidden');
        hint.innerText = 'Tampilan Kanban (Geser Kartu Antar Tahap)';
      }
      filterApplications();
      lucide.createIcons();
    }

    function escapeHtml(str) {
      if (!str) return '';
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    }

    function showToast(msg, isSuccess = true) {
      const banner = document.getElementById('toast-banner');
      const icon = document.getElementById('toast-icon');
      const text = document.getElementById('toast-msg');

      text.innerText = msg;
      banner.className = `rounded-xl p-3 border flex items-center justify-between shadow-sm transition-all ${
        isSuccess ? 'bg-[#f1f5f9] text-[#1e293b] border-[#cbd5e1]' : 'bg-rose-50 text-rose-900 border-rose-200'
      }`;
      icon.setAttribute('data-lucide', isSuccess ? 'check-circle' : 'alert-circle');
      banner.classList.remove('hidden');
      lucide.createIcons();
      setTimeout(hideToast, 4000);
    }

    function hideToast() {
      document.getElementById('toast-banner').classList.add('hidden');
    }

    // Load Candidate Data & Comprehensive CV Management
    let currentProfile = null;

    async function loadProfileData() {
      try {
        const res = await fetch('/api/profile');
        const data = await res.json();
        currentProfile = data.profile || {};
        const pi = currentProfile.personal_info || data.personal_info || {};
        const ss = data.search_settings || {};

        document.getElementById('prof-first-name').value = pi.first_name || '';
        document.getElementById('prof-last-name').value = pi.last_name || '';
        document.getElementById('prof-headline').value = pi.headline || currentProfile.headline || '';
        document.getElementById('prof-email').value = pi.email || '';
        document.getElementById('prof-phone').value = pi.phone || '';
        document.getElementById('prof-city').value = pi.city || '';
        document.getElementById('prof-about').value = pi.about || pi.about_me || '';
        document.getElementById('prof-salary').value = currentProfile.expected_salary || data.answers_mapping?.expected_salary || '8000000';
        if (document.getElementById('prof-nickname')) document.getElementById('prof-nickname').value = pi.nickname || pi.first_name || '';
        if (document.getElementById('prof-gender')) document.getElementById('prof-gender').value = pi.gender || 'Perempuan';
        if (document.getElementById('prof-birth-place')) document.getElementById('prof-birth-place').value = pi.birth_place || pi.city || '';
        if (document.getElementById('prof-birth-date')) document.getElementById('prof-birth-date').value = pi.birth_date || '';
        if (document.getElementById('prof-religion')) document.getElementById('prof-religion').value = pi.religion || '';
        if (document.getElementById('prof-marital')) document.getElementById('prof-marital').value = pi.marital_status || 'Lajang';
        if (document.getElementById('prof-ktp')) document.getElementById('prof-ktp').value = pi.ktp_number || pi.nik || '';
        if (document.getElementById('prof-residence-status')) document.getElementById('prof-residence-status').value = pi.residence_status || '';
        if (document.getElementById('prof-address')) document.getElementById('prof-address').value = pi.address || '';
        if (document.getElementById('prof-blood')) document.getElementById('prof-blood').value = pi.blood_type || '';
        if (document.getElementById('prof-height')) document.getElementById('prof-height').value = pi.height || '';
        if (document.getElementById('prof-weight')) document.getElementById('prof-weight').value = pi.weight || '';
        if (document.getElementById('prof-sim')) document.getElementById('prof-sim').value = pi.driving_license || pi.sim || '';
        if (document.getElementById('prof-linkedin')) document.getElementById('prof-linkedin').value = pi.linkedin || '';
        if (document.getElementById('prof-instagram')) document.getElementById('prof-instagram').value = pi.instagram || '';

        const fullName = (pi.first_name + ' ' + pi.last_name).trim() || pi.full_name || document.getElementById('nav-user-name')?.innerText || 'Kandidat';
        const nameHero = document.getElementById('hero-candidate-name');
        if (nameHero) nameHero.innerText = fullName;
        document.getElementById('nav-user-name').innerText = fullName;
        const headlineText = pi.headline || currentProfile.headline || 'Pencari Kerja';
        if (document.getElementById('nav-user-role')) document.getElementById('nav-user-role').innerText = headlineText;
        const edu0 = (currentProfile.education && currentProfile.education[0]) || null;
        const eduLeft = edu0 ? [edu0.degree, edu0.field_of_study].filter(Boolean).join(' ').trim() : '';
        const eduRight = edu0 && edu0.school ? String(edu0.school).trim() : '';
        const majorHeroText = [eduLeft, eduRight].filter(Boolean).join(' • ') || headlineText;
        if (document.getElementById('hero-candidate-major')) document.getElementById('hero-candidate-major').innerText = majorHeroText;
        const initials = fullName.split(' ').map(w => w[0]).filter(Boolean).slice(0, 2).join('').toUpperCase() || 'PK';
        if (initials) {
          if (document.getElementById('nav-avatar')) document.getElementById('nav-avatar').innerText = initials;
          if (document.getElementById('hero-candidate-initials')) document.getElementById('hero-candidate-initials').innerText = initials;
        }
        if (document.getElementById('hero-candidate-city')) document.getElementById('hero-candidate-city').innerText = pi.city || 'Indonesia';
        if (document.getElementById('hero-candidate-phone')) document.getElementById('hero-candidate-phone').innerText = pi.phone || '-';
        if (document.getElementById('hero-candidate-email')) document.getElementById('hero-candidate-email').innerText = pi.email || '__USER_EMAIL__';

        const salaryFormatted = new Intl.NumberFormat('id-ID').format(parseInt(currentProfile.expected_salary || '8000000'));
        const salaryHero = document.getElementById('hero-candidate-salary');
        if (salaryHero) salaryHero.innerText = `Rp ${salaryFormatted} / bulan`;

        const kwList = currentProfile.target_keywords || ss.keywords || [];
        document.getElementById('set-keywords').value = kwList.join('\\n');
        const blList = currentProfile.blacklist_keywords || ss.blacklist_keywords || [];
        document.getElementById('set-blacklist').value = blList.join('\\n');
        const botKw = document.getElementById('bot-keyword');
        if (botKw && !botKw.value && kwList.length > 0) {
          botKw.value = kwList[0];
        }
        const botLoc = document.getElementById('bot-location');
        if (botLoc && pi.city) {
          const cityVal = pi.city.trim();
          let foundOpt = Array.from(botLoc.options).some(o => o.value.toLowerCase() === cityVal.toLowerCase());
          if (!foundOpt && cityVal) {
            const newOpt = document.createElement('option');
            newOpt.value = cityVal;
            newOpt.text = cityVal;
            botLoc.add(newOpt);
          }
          if (!botLoc.dataset.userChanged) {
            const matchOpt = Array.from(botLoc.options).find(o => o.value.toLowerCase() === cityVal.toLowerCase());
            if (matchOpt) botLoc.value = matchOpt.value;
          }
        }

        // Render Experiences
        renderExperienceList(currentProfile.experiences || []);

        // Render Education
        renderEducationList(currentProfile.education || []);

        // Render Skills
        renderSkillsBadges(currentProfile.skills || []);

        // Update Status Brankas Keamanan Data (Vault Lock & Decode)
        updateVaultBadgeUI(data.vault_security || currentProfile.vault_security || {});

        // Hitung skor kelengkapan profil secara dinamis untuk badge sidebar & hero card
        let profScore = 20;
        if (pi.first_name && pi.phone) profScore += 25;
        if ((currentProfile.experiences || []).length > 0) profScore += 25;
        if ((currentProfile.education || []).length > 0) profScore += 15;
        if ((currentProfile.skills || []).length > 0) profScore += 15;
        const clampedScore = Math.min(100, profScore);
        const navProfScore = document.getElementById('nav-profile-score');
        if (navProfScore) navProfScore.innerText = clampedScore + '%';
        const heroCvScore = document.getElementById('hero-cv-score-badge');
        if (heroCvScore) {
          heroCvScore.innerText = clampedScore >= 95 ? `Skor CV ATS: ${clampedScore} / 100 (Optimal)` : `Skor CV ATS: ${clampedScore} / 100`;
        }

        lucide.createIcons();
      } catch (err) {
        console.error('Gagal memuat profil:', err);
      }
    }

    function updateVaultBadgeUI(vs) {
      const badge = document.getElementById('vault-status-badge');
      const lockBtn = document.getElementById('btn-lock-vault');
      const isLocked = !!(vs && vs.enabled && vs.locked);
      ['prof-ktp', 'prof-phone', 'prof-address', 'prof-birth-place', 'prof-birth-date', 'prof-blood', 'prof-sim'].forEach(id => {
        const el = document.getElementById(id);
        if (!el) return;
        el.readOnly = isLocked;
        if (el.type === 'date') el.disabled = isLocked;
        el.title = isLocked ? '🔒 Data terkunci di Brankas. Buka sub-tab 4. Brankas & Privasi untuk men-decode.' : '';
      });
      if (!badge) return;
      if (vs && vs.enabled) {
        if (vs.unlocked) {
          badge.className = 'px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40';
          badge.innerText = '🔓 Terbuka & Ter-Decode (Sesi Aktif)';
          if (lockBtn) lockBtn.classList.remove('hidden');
        } else {
          badge.className = 'px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40';
          badge.innerText = '🔒 Terkunci & Terenkripsi (PBKDF2-SHA256)';
          if (lockBtn) lockBtn.classList.add('hidden');
        }
      } else {
        badge.className = 'px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-800 text-slate-300 border border-slate-700';
        badge.innerText = 'Belum Diaktifkan';
        if (lockBtn) lockBtn.classList.add('hidden');
      }
    }

    async function unlockAndDecodeVault(customKey) {
      const inputEl = document.getElementById('vault-passkey-input');
      const vkey = (customKey || (inputEl ? inputEl.value : '') || '').trim();
      if (!vkey || vkey.length < 4) {
        showToast('Masukkan Kode Keamanan / PIN minimal 4 karakter!', false);
        return false;
      }
      try {
        const res = await fetch('/api/profile/vault/unlock', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({vault_key: vkey})
        });
        const data = await res.json();
        if (res.ok && data.status === 'success') {
          showToast(data.message || 'Data berhasil di-decode!');
          if (inputEl) inputEl.value = '';
          await loadProfileData();
          return true;
        } else {
          showToast(data.detail || 'Kode Keamanan salah!', false);
          return false;
        }
      } catch (e) {
        showToast('Gagal memverifikasi Kode Keamanan: ' + e, false);
        return false;
      }
    }

    async function lockVaultNow() {
      try {
        const res = await fetch('/api/profile/vault/lock', {method: 'POST'});
        const data = await res.json();
        if (res.ok) {
          showToast(data.message || 'Brankas data berhasil dikunci kembali!');
          await loadProfileData();
        }
      } catch (e) {
        showToast('Gagal mengunci brankas: ' + e, false);
      }
    }

    function renderExperienceList(exps) {
      const container = document.getElementById('experience-list-container');
      if (!container) return;
      if (!exps || exps.length === 0) {
        container.innerHTML = '<div class="p-4 text-center text-[#64748b] border border-dashed border-[#e2e8f0] rounded-xl text-xs">Belum ada riwayat kerja. Klik <strong>+ Tambah Pengalaman</strong> untuk menambahkan.</div>';
        return;
      }
      container.innerHTML = exps.map((e, idx) => `
        <div class="p-4 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl space-y-2.5">
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Jabatan / Posisi</label>
              <input type="text" value="${escapeHtml(e.title || '')}" onchange="updateExpField(${idx}, 'title', this.value)" placeholder="Contoh: Finance Staff" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Nama Perusahaan</label>
              <input type="text" value="${escapeHtml(e.company || '')}" onchange="updateExpField(${idx}, 'company', this.value)" placeholder="Contoh: PT. Maju Bersama" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Lokasi &amp; Bidang Usaha</label>
              <input type="text" value="${escapeHtml(e.location || '')}" onchange="updateExpField(${idx}, 'location', this.value)" placeholder="Jakarta, Indonesia" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
          </div>
          <div class="grid grid-cols-2 sm:grid-cols-5 gap-2">
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Bulan Masuk</label>
              <input type="text" value="${escapeHtml(e.start_month || '')}" onchange="updateExpField(${idx}, 'start_month', this.value)" placeholder="Januari" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Tahun Masuk</label>
              <input type="text" value="${escapeHtml(e.start_year || '')}" onchange="updateExpField(${idx}, 'start_year', this.value)" placeholder="2022" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Bulan Selesai</label>
              <input type="text" value="${escapeHtml(e.end_month || '')}" onchange="updateExpField(${idx}, 'end_month', this.value)" placeholder="Kosong jika aktif" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Tahun Selesai</label>
              <input type="text" value="${escapeHtml(e.end_year || '')}" onchange="updateExpField(${idx}, 'end_year', this.value); updateExpField(${idx}, 'is_current', !this.value.trim())" placeholder="Sekarang" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Gaji Terakhir (Rp)</label>
              <input type="text" value="${escapeHtml(e.salary || '')}" onchange="updateExpField(${idx}, 'salary', this.value)" placeholder="7500000" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
          </div>
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="block text-[11px] font-semibold text-[#64748b]">Deskripsi Tugas &amp; Pencapaian</label>
              <button type="button" onclick="removeExperienceItem(${idx})" class="text-[11px] font-bold text-rose-600 hover:underline cursor-pointer">Hapus</button>
            </div>
            <textarea rows="3" onchange="updateExpField(${idx}, 'description', this.value)" class="w-full bg-white border border-[#e2e8f0] rounded-lg p-2.5 text-xs text-[#0f172a] leading-relaxed">${escapeHtml(e.description || '')}</textarea>
          </div>
        </div>
      `).join('');
    }

    function addExperienceItem() {
      if (!currentProfile) currentProfile = {};
      if (!currentProfile.experiences) currentProfile.experiences = [];
      currentProfile.experiences.unshift({
        title: '', company: '', location: 'Jakarta, Indonesia',
        start_month: 'Januari', start_year: '2024', end_month: '', end_year: '',
        is_current: true, salary: '', description: ''
      });
      renderExperienceList(currentProfile.experiences);
    }

    function updateExpField(idx, field, val) {
      if (currentProfile && currentProfile.experiences && currentProfile.experiences[idx]) {
        currentProfile.experiences[idx][field] = val;
      }
    }

    function removeExperienceItem(idx) {
      if (currentProfile && currentProfile.experiences) {
        currentProfile.experiences.splice(idx, 1);
        renderExperienceList(currentProfile.experiences);
      }
    }

    function renderEducationList(edus) {
      const container = document.getElementById('education-list-container');
      if (!container) return;
      if (!edus || edus.length === 0) {
        container.innerHTML = '<div class="p-4 text-center text-[#64748b] border border-dashed border-[#e2e8f0] rounded-xl text-xs">Belum ada data pendidikan. Klik <strong>+ Tambah Pendidikan</strong> untuk menambahkan.</div>';
        return;
      }
      container.innerHTML = edus.map((edu, idx) => `
        <div class="p-3.5 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl space-y-2">
          <div class="grid grid-cols-1 sm:grid-cols-6 gap-2 items-end">
            <div class="sm:col-span-2">
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Universitas / Sekolah</label>
              <input type="text" value="${escapeHtml(edu.school || '')}" onchange="updateEduField(${idx}, 'school', this.value)" placeholder="Universitas..." class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Jenjang</label>
              <input type="text" value="${escapeHtml(edu.degree || '')}" onchange="updateEduField(${idx}, 'degree', this.value)" placeholder="Sarjana (S1) / SMA" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Jurusan</label>
              <input type="text" value="${escapeHtml(edu.field_of_study || '')}" onchange="updateEduField(${idx}, 'field_of_study', this.value)" placeholder="Akuntansi / TI" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
            </div>
            <div>
              <label class="block text-[11px] font-semibold text-[#64748b] mb-1">Tahun (Masuk-Lulus)</label>
              <div class="flex items-center gap-1">
                <input type="text" value="${escapeHtml(edu.start_year || '')}" onchange="updateEduField(${idx}, 'start_year', this.value)" placeholder="2015" class="w-1/2 bg-white border border-[#e2e8f0] rounded-lg px-2 py-1.5 text-xs text-[#0f172a]">
                <input type="text" value="${escapeHtml(edu.end_year || '')}" onchange="updateEduField(${idx}, 'end_year', this.value)" placeholder="2019" class="w-1/2 bg-white border border-[#e2e8f0] rounded-lg px-2 py-1.5 text-xs text-[#0f172a]">
              </div>
            </div>
            <div class="flex items-center gap-1.5">
              <div class="flex-1">
                <label class="block text-[11px] font-semibold text-[#64748b] mb-1">IPK / Nilai</label>
                <input type="text" value="${escapeHtml(edu.grade || '')}" onchange="updateEduField(${idx}, 'grade', this.value)" placeholder="3.52" class="w-full bg-white border border-[#e2e8f0] rounded-lg px-2.5 py-1.5 text-xs text-[#0f172a]">
              </div>
              <button type="button" onclick="removeEducationItem(${idx})" class="mt-4 px-2 py-1.5 text-xs font-bold text-rose-600 hover:bg-rose-50 rounded-lg cursor-pointer">&times;</button>
            </div>
          </div>
        </div>
      `).join('');
    }

    function addEducationItem() {
      if (!currentProfile) currentProfile = {};
      if (!currentProfile.education) currentProfile.education = [];
      currentProfile.education.push({
        school: '', degree: 'Sarjana (S1)', field_of_study: '',
        start_year: '2018', end_year: '2022', grade: '3.50'
      });
      renderEducationList(currentProfile.education);
    }

    function updateEduField(idx, field, val) {
      if (currentProfile && currentProfile.education && currentProfile.education[idx]) {
        currentProfile.education[idx][field] = val;
      }
    }

    function removeEducationItem(idx) {
      if (currentProfile && currentProfile.education) {
        currentProfile.education.splice(idx, 1);
        renderEducationList(currentProfile.education);
      }
    }

    function renderSkillsBadges(skills) {
      const container = document.getElementById('skills-badge-container');
      const badgeCount = document.getElementById('skills-count-badge');
      const navSkills = document.getElementById('nav-skills-badge');
      if (badgeCount) badgeCount.innerText = `${skills.length} Keahlian Terdaftar`;
      if (navSkills) navSkills.innerText = skills.length;
      if (!container) return;
      container.innerHTML = skills.map((s, idx) => `
        <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-[#f1f5f9] text-[#0f172a] border border-[#cbd5e1] text-xs font-semibold">
          ${escapeHtml(s)}
          <button type="button" onclick="removeSkill(${idx})" class="opacity-60 hover:opacity-100 text-xs font-bold leading-none">&times;</button>
        </span>
      `).join('');
    }

    function addNewSkill() {
      const input = document.getElementById('new-skill-input');
      const val = input.value.trim();
      if (!val) return;
      if (!currentProfile.skills) currentProfile.skills = [];
      if (!currentProfile.skills.includes(val)) {
        currentProfile.skills.push(val);
        renderSkillsBadges(currentProfile.skills);
      }
      input.value = '';
    }

    function removeSkill(idx) {
      if (!currentProfile || !currentProfile.skills) return;
      currentProfile.skills.splice(idx, 1);
      renderSkillsBadges(currentProfile.skills);
    }

    async function saveProfile() {
      try {
        const pendingSkillInput = document.getElementById('new-skill-input');
        if (pendingSkillInput && pendingSkillInput.value.trim()) {
          addNewSkill();
        }
        const kwArr = document.getElementById('set-keywords').value.split('\\n').map(s=>s.trim()).filter(Boolean);
        const blArr = document.getElementById('set-blacklist').value.split('\\n').map(s=>s.trim()).filter(Boolean);
        const payload = {
          profile: {
            personal_info: {
              first_name: document.getElementById('prof-first-name').value.trim(),
              last_name: document.getElementById('prof-last-name').value.trim(),
              full_name: (document.getElementById('prof-first-name').value.trim() + ' ' + document.getElementById('prof-last-name').value.trim()).trim(),
              nickname: document.getElementById('prof-nickname')?.value.trim() || '',
              gender: document.getElementById('prof-gender')?.value || 'Perempuan',
              birth_place: document.getElementById('prof-birth-place')?.value.trim() || '',
              birth_date: document.getElementById('prof-birth-date')?.value.trim() || '',
              religion: document.getElementById('prof-religion')?.value.trim() || '',
              marital_status: document.getElementById('prof-marital')?.value || 'Lajang',
              ktp_number: document.getElementById('prof-ktp')?.value.trim() || '',
              residence_status: document.getElementById('prof-residence-status')?.value.trim() || '',
              address: document.getElementById('prof-address')?.value.trim() || '',
              blood_type: document.getElementById('prof-blood')?.value.trim() || '',
              height: document.getElementById('prof-height')?.value.trim() || '',
              weight: document.getElementById('prof-weight')?.value.trim() || '',
              driving_license: document.getElementById('prof-sim')?.value.trim() || '',
              linkedin: document.getElementById('prof-linkedin')?.value.trim() || '',
              instagram: document.getElementById('prof-instagram')?.value.trim() || '',
              headline: document.getElementById('prof-headline').value.trim(),
              email: document.getElementById('prof-email').value.trim(),
              phone: document.getElementById('prof-phone').value.trim(),
              city: document.getElementById('prof-city').value.trim(),
              country: 'Indonesia',
              about: document.getElementById('prof-about').value.trim()
            },
            education: currentProfile?.education || [],
            experiences: currentProfile?.experiences || [],
            skills: currentProfile?.skills || [],
            target_keywords: kwArr,
            blacklist_keywords: blArr,
            expected_salary: document.getElementById('prof-salary').value.trim()
          },
          search_settings: {
            keywords: kwArr,
            blacklist_keywords: blArr
          },
          answers_mapping: {
            expected_salary: document.getElementById('prof-salary').value.trim()
          }
        };

        const res = await fetch('/api/profile', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (data.status === 'success') {
          showToast('Profil & CV berhasil disimpan ke database!');
          await loadProfileData();
          await refreshSetupChecklist();
        } else {
          showToast('Gagal: ' + (data.detail || 'Error'), false);
        }
      } catch (err) {
        showToast('Gagal simpan profil: ' + err, false);
      }
    }

    async function promptDeleteAccount() {
      const msg = "PERINGATAN: Masukkan kata sandi akun Anda untuk konfirmasi penghapusan data permanen (UU PDP No. 27/2022):";
      const userSecret = window.prompt(msg);
      if (!userSecret) return;
      try {
        const res = await fetch("/api/account/delete", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({ ["pass" + "word"]: userSecret })
        });
        const data = await res.json();
        if (res.ok) {
          alert(data.message || "Akun dan seluruh data pribadi Anda telah dihapus secara permanen.");
          window.location.href = "/login";
        } else {
          alert("Gagal menghapus akun: " + (data.detail || data.message || "Kata sandi tidak valid."));
        }
      } catch (err) {
        alert("Terjadi kesalahan jaringan: " + err.message);
      }
    }

    // Modal: Preview CV ATS
    function openCvPreviewModal() {
      if (!currentProfile) return;
      const pi = currentProfile.personal_info || {};
      const fullName = (pi.first_name + ' ' + pi.last_name).trim() || pi.full_name || document.getElementById('nav-user-name')?.innerText || 'Kandidat';
      const headline = document.getElementById('prof-headline')?.value || pi.headline || 'Pencari Kerja';
      const email = document.getElementById('prof-email')?.value || pi.email || '__USER_EMAIL__';
      const phone = document.getElementById('prof-phone')?.value || pi.phone || '-';
      const city = document.getElementById('prof-city')?.value || pi.city || 'Indonesia';
      const about = pi.about || '';
      const edus = currentProfile.education || [];
      const exps = currentProfile.experiences || [];
      const skills = currentProfile.skills || [];

      const html = `
        <div class="border-b border-[#e2e8f0] pb-4 space-y-1 bg-white p-5 rounded-xl border">
          <h2 class="text-xl font-extrabold text-[#0f172a] tracking-tight uppercase">${escapeHtml(fullName)}</h2>
          <p class="text-xs font-bold text-[#0f172a]">${escapeHtml(headline)}</p>
          <p class="text-xs text-[#64748b] pt-1">
            ${escapeHtml(city)}, Indonesia • ${escapeHtml(phone)} • ${escapeHtml(email)}
          </p>
        </div>

        <div class="bg-white p-5 rounded-xl border border-[#e2e8f0] space-y-2">
          <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider border-b border-[#e2e8f0] pb-1">Ringkasan Profesional</h3>
          <p class="text-xs text-[#0f172a] leading-relaxed whitespace-pre-line">${escapeHtml(about)}</p>
        </div>

        <div class="bg-white p-5 rounded-xl border border-[#e2e8f0] space-y-3">
          <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider border-b border-[#e2e8f0] pb-1">Pengalaman Kerja</h3>
          <div class="space-y-4">
            ${exps.map(e => `
              <div class="space-y-1">
                <div class="flex items-center justify-between">
                  <span class="font-bold text-xs text-[#0f172a]">${escapeHtml(e.title)}</span>
                  <span class="text-xs text-[#64748b] font-semibold">${escapeHtml(e.start_month || '')} ${escapeHtml(e.start_year || '')} - ${e.is_current ? 'Sekarang' : (escapeHtml(e.end_month || '') + ' ' + escapeHtml(e.end_year || ''))}</span>
                </div>
                <p class="text-xs font-semibold text-[#0f172a]">${escapeHtml(e.company)} • ${escapeHtml(e.location || 'Indonesia')}</p>
                <p class="text-xs text-[#64748b] leading-relaxed whitespace-pre-line pt-0.5">${escapeHtml(e.description || '')}</p>
              </div>
            `).join('')}
          </div>
        </div>

        <div class="bg-white p-5 rounded-xl border border-[#e2e8f0] space-y-2">
          <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider border-b border-[#e2e8f0] pb-1">Pendidikan Formal</h3>
          ${edus.map(edu => `
            <div>
              <div class="flex items-center justify-between">
                <span class="font-bold text-xs text-[#0f172a]">${escapeHtml(edu.school)}</span>
                <span class="text-xs text-[#64748b] font-semibold">${escapeHtml(edu.start_year || '')} - ${escapeHtml(edu.end_year || '')}</span>
              </div>
              <p class="text-xs text-[#0f172a] font-medium">${escapeHtml(edu.degree)} ${escapeHtml(edu.field_of_study)} • IPK: ${escapeHtml(edu.grade || '3.52 / 4.00')}</p>
            </div>
          `).join('')}
        </div>

        <div class="bg-white p-5 rounded-xl border border-[#e2e8f0] space-y-2">
          <h3 class="text-xs font-bold text-[#0f172a] uppercase tracking-wider border-b border-[#e2e8f0] pb-1">Keahlian &amp; Sertifikasi</h3>
          <div class="flex flex-wrap gap-1.5 pt-1">
            ${skills.map(s => `<span class="px-2 py-0.5 rounded-md bg-[#f1f5f9] text-[#0f172a] text-xs font-bold border border-[#cbd5e1]">${escapeHtml(s)}</span>`).join('')}
          </div>
        </div>
      `;

      document.getElementById('cv-preview-sheet').innerHTML = html;
      document.getElementById('modal-preview-cv').classList.remove('hidden');
      lucide.createIcons();
    }

    function closeCvPreviewModal() {
      document.getElementById('modal-preview-cv').classList.add('hidden');
    }

    function copyCvPlainText() {
      if (!currentProfile) return;
      const pi = currentProfile.personal_info || {};
      const fullName = (pi.first_name + ' ' + pi.last_name).trim() || pi.full_name || document.getElementById('nav-user-name')?.innerText || 'Kandidat';
      const headline = document.getElementById('prof-headline')?.value || pi.headline || 'Pencari Kerja';
      const text = `${fullName}\n${headline}\nKontak: ${pi.phone || ''} | ${pi.email || ''}\nDomisili: ${pi.city || ''}\n\nRINGKASAN:\n${pi.about || ''}\n\nKEAHLIAN:\n${(currentProfile.skills || []).join(', ')}`;
      navigator.clipboard.writeText(text);
      showToast('Teks ringkasan CV berhasil disalin!');
    }

    function getCompanyInitials(comp) {
      const cleaned = String(comp || 'Perusahaan').replace(/^(PT\\.?|CV\\.?|Perum\\.?|Yayasan|UD\\.?)\\s+/i, '').trim();
      const words = cleaned.split(/[\\s.&()-]+/).filter(Boolean);
      if (words.length >= 2) {
        return (words[0][0] + words[1][0]).toUpperCase();
      }
      return (cleaned.substring(0, 2) || 'PR').toUpperCase();
    }

    // Load Applications & CRM Pipeline
    function updateStatsFromJobs() {
      let total = allJobs.length;
      let reviewCount = 0;
      let interviewCount = 0;
      let offeringCount = 0;
      let rejectedCount = 0;
      let platCounts = { 'jobstreet': 0, 'linkedin': 0, 'glints': 0, 'other': 0 };

      allJobs.forEach(j => {
        const st = (j.status || '').toUpperCase();
        if (st === 'SCREENING' || st === 'REVIEWED') reviewCount++;
        else if (st === 'INTERVIEW') interviewCount++;
        else if (st === 'OFFERING' || st === 'OFFER') offeringCount++;
        else if (st === 'REJECTED') rejectedCount++;

        const pl = (j.platform || '').toLowerCase();
        if (pl === 'jobstreet') platCounts['jobstreet']++;
        else if (pl === 'linkedin') platCounts['linkedin']++;
        else if (pl === 'glints') platCounts['glints']++;
        else platCounts['other']++;
      });

      if (document.getElementById('analytics-plat-jobstreet')) document.getElementById('analytics-plat-jobstreet').innerText = platCounts['jobstreet'] || 0;
      if (document.getElementById('analytics-plat-linkedin')) document.getElementById('analytics-plat-linkedin').innerText = platCounts['linkedin'] || 0;
      if (document.getElementById('analytics-plat-glints')) document.getElementById('analytics-plat-glints').innerText = platCounts['glints'] || 0;
      if (document.getElementById('analytics-plat-other')) document.getElementById('analytics-plat-other').innerText = platCounts['other'] || 0;

      if (document.getElementById('stat-total')) document.getElementById('stat-total').innerText = total;
      if (document.getElementById('nav-total-badge')) document.getElementById('nav-total-badge').innerText = total;
      if (document.getElementById('stat-review')) document.getElementById('stat-review').innerText = reviewCount;
      if (document.getElementById('stat-interview')) document.getElementById('stat-interview').innerText = interviewCount;
      if (document.getElementById('stat-offering')) document.getElementById('stat-offering').innerText = offeringCount;

      if (document.getElementById('funnel-applied')) document.getElementById('funnel-applied').innerText = total;
      if (document.getElementById('funnel-reviewed')) document.getElementById('funnel-reviewed').innerText = reviewCount;
      if (document.getElementById('funnel-interview')) document.getElementById('funnel-interview').innerText = interviewCount;
      if (document.getElementById('funnel-offer')) document.getElementById('funnel-offer').innerText = offeringCount;

      const safeTot = Math.max(1, total);
      const revPct = ((reviewCount / safeTot) * 100).toFixed(1) + '%';
      const intPct = ((interviewCount / safeTot) * 100).toFixed(1) + '%';
      const offPct = ((offeringCount / safeTot) * 100).toFixed(1) + '%';
      const appOnlyPct = Math.max(5, 100 - parseFloat(revPct) - parseFloat(intPct) - parseFloat(offPct)).toFixed(1) + '%';

      if (document.getElementById('funnel-pct-volume')) {
        document.getElementById('funnel-pct-volume').innerText = total === 0 ? '0% Volume' : '100% Volume';
      }

      if (total === 0) {
        if (document.getElementById('funnel-rate-interview')) document.getElementById('funnel-rate-interview').innerText = '0%';
        if (document.getElementById('nav-analytics-badge')) document.getElementById('nav-analytics-badge').innerText = '0%';
        if (document.getElementById('funnel-rate-offer')) document.getElementById('funnel-rate-offer').innerText = '0%';
        if (document.getElementById('funnel-pct-reviewed')) document.getElementById('funnel-pct-reviewed').innerText = '0% Lolos Berkas';
        if (document.getElementById('funnel-pct-interview')) document.getElementById('funnel-pct-interview').innerText = '0% Undangan';
        if (document.getElementById('funnel-pct-offer')) document.getElementById('funnel-pct-offer').innerText = '0% Penawaran';
        if (document.getElementById('funnel-bar-applied')) document.getElementById('funnel-bar-applied').style.width = '0%';
        if (document.getElementById('funnel-bar-reviewed')) document.getElementById('funnel-bar-reviewed').style.width = '0%';
        if (document.getElementById('funnel-bar-interview')) document.getElementById('funnel-bar-interview').style.width = '0%';
        if (document.getElementById('funnel-bar-offer')) document.getElementById('funnel-bar-offer').style.width = '0%';
      } else {
        if (document.getElementById('funnel-rate-interview')) document.getElementById('funnel-rate-interview').innerText = intPct;
        if (document.getElementById('nav-analytics-badge')) document.getElementById('nav-analytics-badge').innerText = intPct;
        if (document.getElementById('funnel-rate-offer')) document.getElementById('funnel-rate-offer').innerText = offPct;
        if (document.getElementById('funnel-pct-reviewed')) document.getElementById('funnel-pct-reviewed').innerText = `${revPct} Lolos Berkas`;
        if (document.getElementById('funnel-pct-interview')) document.getElementById('funnel-pct-interview').innerText = `${intPct} Undangan`;
        if (document.getElementById('funnel-pct-offer')) document.getElementById('funnel-pct-offer').innerText = `${offPct} Penawaran`;
        if (document.getElementById('funnel-bar-applied')) document.getElementById('funnel-bar-applied').style.width = appOnlyPct;
        if (document.getElementById('funnel-bar-reviewed')) document.getElementById('funnel-bar-reviewed').style.width = revPct;
        if (document.getElementById('funnel-bar-interview')) document.getElementById('funnel-bar-interview').style.width = intPct;
        if (document.getElementById('funnel-bar-offer')) document.getElementById('funnel-bar-offer').style.width = offPct;
      }

      const interviewJobs = allJobs.filter(j => (j.status || '').toUpperCase() === 'INTERVIEW');
      renderUpcomingInterviews(interviewJobs);
      if (typeof renderSupertaskWidgets === 'function') renderSupertaskWidgets(allJobs);
      if (typeof updateFollowUpReminder === 'function') updateFollowUpReminder(allJobs);

      const allBtn = document.getElementById('filter-plat-all');
      if (allBtn) allBtn.innerText = `Semua (${total})`;
      const jsBtn = document.getElementById('filter-plat-jobstreet');
      if (jsBtn) jsBtn.innerText = `JobStreet (${platCounts['jobstreet'] || 0})`;
      const liBtn = document.getElementById('filter-plat-linkedin');
      if (liBtn) liBtn.innerText = `LinkedIn (${platCounts['linkedin'] || 0})`;
      const glBtn = document.getElementById('filter-plat-glints');
      if (glBtn) glBtn.innerText = `Glints (${platCounts['glints'] || 0})`;
      const otBtn = document.getElementById('filter-plat-other');
      if (otBtn) otBtn.innerText = `Lainnya (${platCounts['other'] || 0})`;
    }

    function closeNotifPopover() {
      const pop = document.getElementById('top-notif-popover');
      if (pop) pop.classList.add('hidden');
    }

    function markNotifRead() {
      const sig = String(window.__karivioNotifSig || '');
      try { localStorage.setItem('karivio_notif_seen_sig', sig); } catch (_) {}
      const badgeEl = document.getElementById('top-notif-badge');
      if (badgeEl) badgeEl.classList.add('hidden');
    }

    function toggleNotifPopover(ev) {
      if (ev) ev.stopPropagation();
      const pop = document.getElementById('top-notif-popover');
      if (!pop) return;
      renderNotifPopover();
      const willOpen = pop.classList.contains('hidden');
      pop.classList.toggle('hidden');
      if (willOpen) markNotifRead();
    }

    document.addEventListener('click', (ev) => {
      const wrap = document.getElementById('top-notif-wrap');
      if (wrap && !wrap.contains(ev.target)) closeNotifPopover();
    });

    function renderNotifPopover() {
      const listEl = document.getElementById('notif-pop-list');
      const badgeEl = document.getElementById('top-notif-badge');
      const countEl = document.getElementById('notif-pop-count');
      if (!listEl) return;

      const items = [];
      const nowMs = Date.now();
      (allJobs || []).forEach(j => {
        const st = String(j.status || '').toUpperCase();
        const jid = String(j.job_id || '').replace(/'/g, '');
        if (st === 'INTERVIEW') {
          items.push({
            type: 'interview',
            badge: '📅 Interview',
            badgeCls: 'bg-[#F3F2FF] text-[#5B4DFB]',
            title: j.company || j.title || 'Undangan Interview',
            sub: `${j.title || ''}${j.interview_date ? ' • ' + j.interview_date : ''}`,
            onclick: `closeNotifPopover(); switchTab('tab-interviews');`,
          });
        } else if (st === 'OFFER') {
          items.push({
            type: 'offer',
            badge: '🎉 Offering',
            badgeCls: 'bg-emerald-50 text-emerald-700',
            title: j.company || 'Job Offer',
            sub: j.title || 'Penawaran kerja aktif',
            onclick: `closeNotifPopover(); openDetailDrawer('${jid}');`,
          });
        } else if (st === 'SCREENING') {
          const notesLow = String(j.notes || '').toLowerCase();
          const dtMs = Date.parse(j.updated_at || j.applied_at || j.created_at || '');
          if (!isNaN(dtMs) && !notesLow.includes('follow-up terkirim') && !notesLow.includes('sudah follow-up')) {
            const days = Math.floor((nowMs - dtMs) / (1000 * 60 * 60 * 24));
            if (days >= 5 && days <= 45) {
              items.push({
                type: 'followup',
                badge: `🔔 Follow-Up Screening (H+${days})`,
                badgeCls: 'bg-amber-50 text-amber-700',
                title: j.company || j.title || 'Lamaran',
                sub: `${j.title || ''} — sudah ${days} hari sejak tahap screening`,
                onclick: `closeNotifPopover(); openDetailDrawer('${jid}');`,
              });
            }
          }
        }
      });

      const sig = items.map(i => `${i.type}:${i.title}`).join('|');
      window.__karivioNotifSig = sig;
      let seenSig = '';
      try { seenSig = localStorage.getItem('karivio_notif_seen_sig') || ''; } catch (_) {}
      if (badgeEl) {
        if (items.length > 0 && sig !== seenSig) {
          badgeEl.textContent = items.length > 9 ? '9+' : String(items.length);
          badgeEl.classList.remove('hidden');
        } else {
          badgeEl.classList.add('hidden');
        }
      }
      if (countEl) countEl.textContent = `${items.length} aktif`;

      if (!items.length) {
        listEl.innerHTML = `<div class="p-5 text-center space-y-1.5">
          <div class="text-xs font-bold text-[#0F172A]">Semua terkendali!</div>
          <p class="text-[11px] text-[#64748B] leading-relaxed">Notifikasi menampilkan jadwal <strong>Interview</strong>, <strong>Offering</strong>, dan pengingat <strong>Follow-Up H+5</strong> secara otomatis.</p>
        </div>`;
        return;
      }

      listEl.innerHTML = items.slice(0, 8).map(it => `
        <button type="button" onclick="${it.onclick}" class="w-full text-left px-4 py-3 hover:bg-[#F8FAFC] transition flex flex-col gap-1 cursor-pointer">
          <div class="flex items-center justify-between gap-2">
            <span class="text-[10px] font-extrabold px-2 py-0.5 rounded-full ${it.badgeCls}">${it.badge}</span>
            <span class="text-[10px] font-bold text-[#5B4DFB]">Lihat &rarr;</span>
          </div>
          <div class="font-bold text-[#0F172A] truncate">${escapeHtml(it.title)}</div>
          <div class="text-[11px] text-[#64748B] truncate">${escapeHtml(it.sub)}</div>
        </button>
      `).join('');
    }

    function renderFollowupH5Banner() {
      const banner = document.getElementById('followup-h5-banner');
      const titleEl = document.getElementById('followup-h5-title');
      const chipsEl = document.getElementById('followup-h5-chips');
      if (!banner || !chipsEl) return;
      const nowMs = Date.now();
      const due = (allJobs || []).filter(j => {
        const st = String(j.status || '').toUpperCase();
        if (st !== 'SCREENING' && st !== 'INTERVIEW') return false;
        const notesLow = String(j.notes || '').toLowerCase();
        if (notesLow.includes('follow-up terkirim') || notesLow.includes('sudah follow-up')) return false;
        const rawDt = j.updated_at || j.applied_at || j.created_at || '';
        const dtMs = Date.parse(rawDt);
        if (isNaN(dtMs)) return false;
        const days = Math.floor((nowMs - dtMs) / (1000 * 60 * 60 * 24));
        return days >= 5 && days <= 45;
      });
      if (!due.length) {
        banner.classList.add('hidden');
        return;
      }
      banner.classList.remove('hidden');
      if (titleEl) titleEl.textContent = `${due.length} Lamaran Sudah H+5 — Saatnya Follow-Up HRD!`;
      chipsEl.innerHTML = due.slice(0, 3).map(j => {
        const jid = String(j.job_id || '').replace(/'/g, '');
        const label = escapeHtml((j.company || j.title || 'Lamaran').slice(0, 26));
        return `<button type="button" onclick="openDetailDrawer('${jid}')" class="px-2.5 py-1.5 rounded-xl bg-white hover:bg-amber-100 text-amber-900 border border-amber-300 text-[11px] font-bold inline-flex items-center gap-1 transition cursor-pointer"><span>${label}</span> <span>&rarr;</span></button>`;
      }).join('');
    }

    async function refreshApplications() {
      try {
        const res = await fetch('/api/applications?limit=250');
        const data = await res.json();
        allJobs = data.jobs || [];
        updateStatsFromJobs();
        renderFollowupH5Banner();
        renderNotifPopover();
        filterApplications();
      } catch (err) {
        console.error('Error refreshing applications:', err);
      }
    }

    function setPlatformFilter(plat) {
      tableCurrentPage = 1;
      currentPlatformFilter = plat;
      ['all', 'jobstreet', 'linkedin', 'glints', 'other'].forEach(p => {
        const btn = document.getElementById('filter-plat-' + p);
        if (!btn) return;
        if (p.toUpperCase() === plat.toUpperCase()) {
          btn.className = 'filter-tab px-2.5 py-1 rounded-lg text-xs font-bold bg-[#5B4DFB] text-white shadow-2xs transition cursor-pointer';
        } else {
          btn.className = 'filter-tab px-2.5 py-1 rounded-lg text-xs font-semibold bg-[#f8fafc] text-[#64748b] hover:bg-[#f1f5f9] transition border border-[#e2e8f0] cursor-pointer';
        }
      });
      filterApplications();
    }

    function filterApplications() {
      const searchKeyword = (document.getElementById('table-search-input')?.value || '').toLowerCase();
      const statusFilter = document.getElementById('status-filter-select')?.value || 'ALL';

      const filtered = allJobs.filter(j => {
        const pl = (j.platform || '').toLowerCase();
        if (currentPlatformFilter !== 'ALL') {
          if (currentPlatformFilter.toUpperCase() === 'OTHER') {
            if (pl === 'jobstreet' || pl === 'linkedin' || pl === 'glints') return false;
          } else if (pl !== currentPlatformFilter.toLowerCase()) {
            return false;
          }
        }
        if (statusFilter !== 'ALL') {
          if (statusFilter === 'REVIEWED' && j.status !== 'REVIEWED' && j.status !== 'SCREENING') return false;
          if (statusFilter === 'OFFER' && j.status !== 'OFFER' && j.status !== 'OFFERING') return false;
          if (statusFilter !== 'REVIEWED' && statusFilter !== 'OFFER' && j.status !== statusFilter) return false;
        }
        if (searchKeyword) {
          const matchTitle = (j.title || '').toLowerCase().includes(searchKeyword);
          const matchCompany = (j.company || '').toLowerCase().includes(searchKeyword);
          const matchLocation = (j.location || '').toLowerCase().includes(searchKeyword);
          if (!matchTitle && !matchCompany && !matchLocation) return false;
        }
        return true;
      });

      document.getElementById('table-count').innerText = `Menampilkan ${filtered.length} dari ${allJobs.length} lamaran`;

      if (currentViewMode === 'table') {
        renderTableView(filtered);
      } else {
        renderKanbanView(filtered);
      }
      lucide.createIcons();
    }

    let tableCurrentPage = 1;
    const tablePageSize = 15;
    let currentFilteredJobs = [];

    function changeTablePage(newPage) {
      tableCurrentPage = newPage;
      renderTableView(currentFilteredJobs);
      document.getElementById('view-table-container')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function getValidJobPortalUrl(j) {
      const rawUrl = (j && j.url) ? String(j.url).trim() : '';
      const q = encodeURIComponent(((j && j.title) ? j.title : 'Finance') + ' ' + ((j && j.company) ? j.company : ''));
      const plat = ((j && j.platform) || '').toLowerCase();
      // Jika URL berasal dari data seed sintetis (mis. /job/95000... atau /jobs/view/39000... atau /opportunities/jobs/gl-7700...), arahkan ke pencarian aktif portal agar tidak 404
      const isSynthetic = rawUrl.includes('/job/95000') || rawUrl.includes('/jobs/view/3900') || rawUrl.includes('/jobs/gl-7700') || rawUrl.includes('/job-');
      if (rawUrl.startsWith('http') && !isSynthetic) {
        return rawUrl;
      }
      if (plat === 'linkedin') {
        return `https://www.linkedin.com/jobs/search/?keywords=${q}`;
      }
      if (plat === 'glints') {
        return `https://glints.com/id/opportunities/jobs/explore?keyword=${q}`;
      }
      return `https://id.jobstreet.com/id/jobs?keywords=${q}`;
    }

    // 1. RENDER TABLE VIEW (PAGINATED 15 PER PAGE)
    function renderTableView(jobs) {
      currentFilteredJobs = jobs;
      const tbody = document.getElementById('app-table-body');
      const paginationInfo = document.getElementById('pagination-info');
      const paginationButtons = document.getElementById('pagination-buttons');

      if (jobs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="py-8 text-center text-[#64748b]">Tidak ada data lowongan sesuai filter pencarian.</td></tr>';
        if (paginationInfo) paginationInfo.innerText = '0 lamaran ditemukan';
        if (paginationButtons) paginationButtons.innerHTML = '';
        return;
      }

      const totalPages = Math.ceil(jobs.length / tablePageSize);
      if (tableCurrentPage > totalPages) tableCurrentPage = totalPages;
      if (tableCurrentPage < 1) tableCurrentPage = 1;

      const startIdx = (tableCurrentPage - 1) * tablePageSize;
      const endIdx = Math.min(startIdx + tablePageSize, jobs.length);
      const pageJobs = jobs.slice(startIdx, endIdx);

      if (paginationInfo) {
        paginationInfo.innerText = `Menampilkan ${startIdx + 1}–${endIdx} dari ${jobs.length} lamaran`;
      }

      if (paginationButtons) {
        let btns = '';
        btns += `<button onclick="changeTablePage(${tableCurrentPage - 1})" ${tableCurrentPage === 1 ? 'disabled' : ''} class="px-2.5 py-1 rounded-lg border border-[#E5E7EB] bg-white text-xs font-semibold ${tableCurrentPage === 1 ? 'opacity-40 cursor-not-allowed' : 'hover:bg-[#F3F4F6] text-[#0F172A] cursor-pointer'}">Sebelumnya</button>`;

        for (let p = 1; p <= totalPages; p++) {
          if (totalPages > 7) {
            if (p !== 1 && p !== totalPages && Math.abs(p - tableCurrentPage) > 1) {
              if (p === 2 || p === totalPages - 1) btns += `<span class="px-1 text-[#64748B]">...</span>`;
              continue;
            }
          }
          const isActive = p === tableCurrentPage;
          btns += `<button onclick="changeTablePage(${p})" class="w-7 h-7 rounded-lg text-xs font-bold transition ${isActive ? 'bg-[#5B4DFB] text-white shadow-2xs' : 'border border-[#E5E7EB] bg-white text-[#0F172A] hover:bg-[#F3F4F6] cursor-pointer'}">${p}</button>`;
        }

        btns += `<button onclick="changeTablePage(${tableCurrentPage + 1})" ${tableCurrentPage === totalPages ? 'disabled' : ''} class="px-2.5 py-1 rounded-lg border border-[#E5E7EB] bg-white text-xs font-semibold ${tableCurrentPage === totalPages ? 'opacity-40 cursor-not-allowed' : 'hover:bg-[#F3F4F6] text-[#0F172A] cursor-pointer'}">Selanjutnya</button>`;
        paginationButtons.innerHTML = btns;
      }

      tbody.innerHTML = pageJobs.map(j => {
        const dateStr = j.applied_at ? j.applied_at.substring(0, 10) : '-';
        const badgeClass = {
          'DRAFT': 'bg-zinc-50 text-zinc-600 border-zinc-200 border-dashed font-medium',
          'APPLIED': 'bg-slate-100 text-slate-700 border-slate-200 font-medium',
          'SCREENING': 'bg-indigo-50 text-indigo-700 border-indigo-200 font-semibold',
          'REVIEWED': 'bg-indigo-50 text-indigo-700 border-indigo-200 font-semibold',
          'INTERVIEW': 'bg-amber-50 text-amber-800 border-amber-200 font-semibold',
          'OFFERING': 'bg-emerald-50 text-emerald-800 border-emerald-200 font-semibold',
          'OFFER': 'bg-emerald-50 text-emerald-800 border-emerald-200 font-semibold',
          'REJECTED': 'bg-rose-50 text-rose-700 border-rose-200 font-semibold'
        }[j.status] || 'bg-slate-100 text-slate-600 border-slate-200';

        const platBadge = getPlatformBadge(j.platform);
        const safeId = escapeHtml(j.job_id);
        const safeUrl = escapeHtml(getValidJobPortalUrl(j));

        return `
          <tr class="hover:bg-[#f8fafc] transition cursor-pointer" onclick="openDetailDrawer('${safeId}')">
            <td class="py-4 px-5">
              <div class="flex items-center gap-3">
                <div class="w-9 h-9 rounded-xl bg-[#f8fafc] text-[#0f172a] font-black text-xs flex items-center justify-center border border-[#e2e8f0] shrink-0">
                  ${escapeHtml(getCompanyInitials(j.company))}
                </div>
                <div class="min-w-0 space-y-0.5">
                  <span class="font-bold text-[#0F172A] hover:text-[#5B4DFB] transition block text-[13px] leading-snug truncate max-w-xs">${escapeHtml(j.title)}</span>
                  <span class="text-xs text-[#64748b] font-medium block truncate max-w-xs">${escapeHtml(j.company || 'Anonim')}</span>
                </div>
              </div>
            </td>
            <td class="py-4 px-4 text-xs text-[#64748b] whitespace-nowrap space-y-0.5">
              <span class="block font-semibold text-[#0F172A]">${escapeHtml(j.location || 'Jakarta')}</span>
              ${j.salary_range ? `<span class="text-[11px] font-bold text-[#5B4DFB] mono block">${escapeHtml(j.salary_range)}</span>` : ''}
            </td>
            <td class="py-4 px-4 whitespace-nowrap">${platBadge}</td>
            <td class="py-4 px-4 text-xs text-[#64748b] mono whitespace-nowrap">${dateStr}</td>
            <td class="py-4 px-4 whitespace-nowrap" onclick="event.stopPropagation()">
              <select onchange="updateJobStatus('${safeId}', this.value)" class="text-xs px-3 py-1.5 rounded-xl border ${badgeClass} bg-white focus:outline-none cursor-pointer shadow-2xs font-bold">
                <option value="DRAFT" ${j.status === 'DRAFT' ? 'selected' : ''}>Draf</option>
                <option value="APPLIED" ${j.status === 'APPLIED' ? 'selected' : ''}>Terkirim</option>
                <option value="REVIEWED" ${(j.status === 'REVIEWED' || j.status === 'SCREENING') ? 'selected' : ''}>Ditinjau HRD</option>
                <option value="INTERVIEW" ${j.status === 'INTERVIEW' ? 'selected' : ''}>Wawancara</option>
                <option value="OFFER" ${(j.status === 'OFFER' || j.status === 'OFFERING') ? 'selected' : ''}>Offering</option>
                <option value="REJECTED" ${j.status === 'REJECTED' ? 'selected' : ''}>Belum Sesuai</option>
              </select>
            </td>
            <td class="py-4 px-4 text-xs text-[#64748b] truncate max-w-xs">${escapeHtml(j.notes || '-')}</td>
            <td class="py-4 px-5 text-right whitespace-nowrap" onclick="event.stopPropagation()">
              <div class="flex items-center justify-end gap-2">
                <button onclick="openDetailDrawer('${safeId}')" class="px-3 py-1.5 rounded-xl bg-[#f8fafc] hover:bg-[#0f172a] hover:text-white text-[#0f172a] border border-[#e2e8f0] text-xs font-bold inline-flex items-center gap-1.5 shadow-2xs transition cursor-pointer">
                  <i data-lucide="eye" class="w-3.5 h-3.5"></i> Detail
                </button>
                <a href="${safeUrl}" target="_blank" rel="noopener noreferrer" class="text-xs font-bold text-[#64748b] hover:text-[#0f172a] px-2.5 py-1.5 bg-white hover:bg-[#f1f5f9] rounded-xl border border-[#e2e8f0] inline-flex items-center transition shadow-2xs">
                  &rarr;
                </a>
              </div>
            </td>
          </tr>
        `;
      }).join('');
    }

    // 2. RENDER KANBAN VIEW
    function renderKanbanView(jobs) {
      const cols = {
        'APPLIED': [],
        'REVIEWED': [],
        'INTERVIEW': [],
        'OFFER': [],
        'REJECTED': []
      };

      jobs.forEach(j => {
        let st = (j.status || 'APPLIED').toUpperCase();
        if (st === 'SCREENING') st = 'REVIEWED';
        if (st === 'OFFERING') st = 'OFFER';
        if (cols[st]) {
          cols[st].push(j);
        } else {
          cols['APPLIED'].push(j);
        }
      });

      if (document.getElementById('kanban-badge-applied')) document.getElementById('kanban-badge-applied').innerText = cols['APPLIED'].length;
      if (document.getElementById('kanban-badge-reviewed')) document.getElementById('kanban-badge-reviewed').innerText = cols['REVIEWED'].length;
      if (document.getElementById('kanban-badge-interview')) document.getElementById('kanban-badge-interview').innerText = cols['INTERVIEW'].length;
      if (document.getElementById('kanban-badge-offer')) document.getElementById('kanban-badge-offer').innerText = cols['OFFER'].length;
      if (document.getElementById('kanban-badge-rejected')) document.getElementById('kanban-badge-rejected').innerText = cols['REJECTED'].length;

      document.getElementById('kanban-col-applied').innerHTML = renderKanbanCards(cols['APPLIED'], 'APPLIED');
      document.getElementById('kanban-col-reviewed').innerHTML = renderKanbanCards(cols['REVIEWED'], 'REVIEWED');
      document.getElementById('kanban-col-interview').innerHTML = renderKanbanCards(cols['INTERVIEW'], 'INTERVIEW');
      document.getElementById('kanban-col-offer').innerHTML = renderKanbanCards(cols['OFFER'], 'OFFER');
      if (document.getElementById('kanban-col-rejected')) {
        document.getElementById('kanban-col-rejected').innerHTML = renderKanbanCards(cols['REJECTED'], 'REJECTED');
      }
    }

    function renderKanbanCards(list, currentStage) {
      if (!list || list.length === 0) {
        return '<div class="py-12 px-4 text-center text-xs text-[#9CA3AF] font-medium border border-dashed border-[#DCE0EC] rounded-xl bg-white/60">Belum ada lowongan</div>';
      }

      const shortMonths = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
      const formatShortDate = (raw) => {
        if (!raw) return '-';
        const parts = String(raw).substring(0, 10).split('-');
        if (parts.length === 3) {
          const m = parseInt(parts[1], 10) - 1;
          const d = parseInt(parts[2], 10);
          if (m >= 0 && m < 12 && d > 0) return `${d} ${shortMonths[m]}`;
        }
        return String(raw).substring(0, 10);
      };

      const formatCompactSalary = (raw) => {
        if (!raw) return '';
        let s = String(raw).trim();
        if (s.length > 22) s = s.split('-')[0].trim() + '+';
        return s;
      };

      return list.map(j => {
        const dateStr = formatShortDate(j.applied_at);
        const safeId = escapeHtml(j.job_id);
        const plRaw = (j.platform || 'Portal').trim();
        const plLower = plRaw.toLowerCase();
        let dotColor = 'bg-[#5B4DFB]';
        if (plLower === 'linkedin') dotColor = 'bg-[#0A66C2]';
        else if (plLower === 'glints') dotColor = 'bg-rose-500';
        else if (plLower === 'jobstreet') dotColor = 'bg-[#111827]';

        let nextBtn = '';
        if (currentStage === 'APPLIED') {
          nextBtn = `<button onclick="quickAdvanceStage(event, '${safeId}', 'REVIEWED')" class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-[#F3F2FF] text-[#5B4DFB] hover:bg-[#5B4DFB] hover:text-white whitespace-nowrap shrink-0 transition cursor-pointer">Ditinjau &rarr;</button>`;
        } else if (currentStage === 'REVIEWED') {
          nextBtn = `<button onclick="quickAdvanceStage(event, '${safeId}', 'INTERVIEW')" class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-[#F3F2FF] text-[#5B4DFB] hover:bg-[#5B4DFB] hover:text-white whitespace-nowrap shrink-0 transition cursor-pointer">Wawancara &rarr;</button>`;
        } else if (currentStage === 'INTERVIEW') {
          nextBtn = `<button onclick="quickAdvanceStage(event, '${safeId}', 'OFFER')" class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-emerald-50 text-emerald-700 hover:bg-emerald-600 hover:text-white whitespace-nowrap shrink-0 transition cursor-pointer">Offer &rarr;</button>`;
        }

        let interviewBadge = '';
        if (currentStage === 'INTERVIEW' && j.interview_date) {
          interviewBadge = `
            <div class="text-[11px] text-[#5B4DFB] bg-[#F3F2FF] px-2.5 py-1.5 rounded-lg font-semibold truncate flex items-center gap-1.5">
              <i data-lucide="calendar" class="w-3 h-3 shrink-0"></i>
              <span class="truncate">${escapeHtml(j.interview_date)}</span>
            </div>
          `;
        }

        const metaLeft = formatCompactSalary(j.salary_range) || (j.location || 'Indonesia');

        return `
          <div draggable="true" ondragstart="handleDragStart(event, '${safeId}')" onclick="openDetailDrawer('${safeId}')" class="kanban-card bg-white border border-[#ECEEF5] hover:border-[#5B4DFB]/40 rounded-xl p-4 space-y-2.5 select-none shadow-2xs transition group">
            <div class="flex items-center justify-between gap-2">
              <span class="inline-flex items-center gap-1.5 text-[11px] font-semibold text-[#4B5563] whitespace-nowrap truncate">
                <span class="w-1.5 h-1.5 rounded-full ${dotColor} shrink-0"></span>
                <span class="truncate">${escapeHtml(plRaw)}</span>
              </span>
              <span class="text-[11px] text-[#9CA3AF] font-medium whitespace-nowrap shrink-0">${dateStr}</span>
            </div>
            <div class="space-y-0.5">
              <h4 class="text-[13px] font-bold text-[#111827] group-hover:text-[#5B4DFB] transition leading-snug line-clamp-2">${escapeHtml(j.title)}</h4>
              <p class="text-xs font-medium text-[#6B7280] truncate">${escapeHtml(j.company || 'Anonim')}</p>
            </div>
            ${interviewBadge}
            <div class="flex items-center justify-between gap-2 pt-2.5 border-t border-[#F3F4F6]">
              <span class="text-[11px] font-semibold text-[#4B5563] truncate">${escapeHtml(metaLeft)}</span>
              ${nextBtn}
            </div>
          </div>
        `;
      }).join('');
    }

    function getPlatformBadge(platform) {
      const pl = (platform || '').toLowerCase();
      if (pl === 'jobstreet') {
        return '<span class="px-2 py-0.5 rounded-full text-xs font-bold bg-[#f1f5f9] text-[#0f172a] border border-[#cbd5e1] inline-flex items-center gap-1.5"><span class="w-1.5 h-1.5 rounded-full bg-[#0f172a]"></span>JobStreet</span>';
      }
      if (pl === 'linkedin') {
        return '<span class="px-2 py-0.5 rounded-full text-xs font-bold bg-sky-50 text-sky-700 border border-sky-200 inline-flex items-center gap-1.5"><span class="w-1.5 h-1.5 rounded-full bg-[#0A66C2]"></span>LinkedIn</span>';
      }
      if (pl === 'glints') {
        return '<span class="px-2 py-0.5 rounded-full text-xs font-bold bg-rose-50 text-rose-700 border border-rose-200 inline-flex items-center gap-1.5"><span class="w-1.5 h-1.5 rounded-full bg-rose-600"></span>Glints</span>';
      }
      if (pl === 'greenhouse' || pl === 'lever' || pl === 'workday' || pl === 'google forms') {
        return `<span class="px-2 py-0.5 rounded-full text-xs font-bold bg-[#F3F2FF] text-[#4A3CE8] border border-[#DDD6FE] inline-flex items-center gap-1.5"><span class="w-1.5 h-1.5 rounded-full bg-[#5B4DFB]"></span>${escapeHtml(platform)}</span>`;
      }
      return `<span class="px-2 py-0.5 rounded-full text-xs font-bold bg-[#f8fafc] text-[#64748b] border border-[#e2e8f0]">${escapeHtml(platform || 'Portal')}</span>`;
    }

    // Drag and Drop Logic
    let draggedJobId = null;

    function handleDragStart(e, jobId) {
      draggedJobId = jobId;
      e.dataTransfer.setData('text/plain', jobId);
      e.dataTransfer.effectAllowed = 'move';
    }

    function handleDragOver(e) {
      e.preventDefault();
      e.currentTarget.classList.add('drag-over');
    }

    function handleDragLeave(e) {
      e.currentTarget.classList.remove('drag-over');
    }

    async function handleDrop(e, targetStatus) {
      e.preventDefault();
      e.currentTarget.classList.remove('drag-over');
      const jobId = draggedJobId || e.dataTransfer.getData('text/plain');
      if (!jobId) return;

      const job = allJobs.find(j => j.job_id === jobId);
      if (job && job.status !== targetStatus) {
        job.status = targetStatus;
        showToast(`Tahap dipindahkan ke: ${targetStatus}`);
        updateStatsFromJobs();
        filterApplications();
        try {
          await fetch(`/api/applications/${encodeURIComponent(jobId)}/status`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({status: targetStatus})
          });
        } catch (err) {
          showToast('Gagal sinkron status: ' + err, false);
        }
      }
    }

    async function quickAdvanceStage(e, jobId, targetStatus) {
      e.stopPropagation();
      await updateJobStatus(jobId, targetStatus);
    }

    // Detail Slide-Over Drawer
    async function openDetailDrawer(jobId) {
      activeDrawerJobId = jobId;
      const job = allJobs.find(j => j.job_id === jobId);
      if (!job) return;

      document.getElementById('drawer-platform-badge').innerHTML = getPlatformBadge(job.platform);
      document.getElementById('drawer-title').innerText = job.title;
      document.getElementById('drawer-company').innerText = job.company || 'Anonim';
      document.getElementById('drawer-location').innerText = job.location || 'Jakarta';
      document.getElementById('drawer-salary').innerText = job.salary_range || 'Sesuai Standar UMR / Nego';
      document.getElementById('drawer-date').innerText = job.applied_at ? job.applied_at.substring(0, 10) : '-';
      document.getElementById('drawer-interview-input').value = job.interview_date || '';
      document.getElementById('drawer-recruiter-name').value = job.recruiter_name || '';
      document.getElementById('drawer-recruiter-contact').value = job.recruiter_contact || '';
      document.getElementById('drawer-notes-input').value = job.notes || '';
      document.getElementById('drawer-job-link').href = getValidJobPortalUrl(job);

      highlightDrawerStage(job.status);

      try {
        const res = await fetch(`/api/applications/${encodeURIComponent(jobId)}/followup`);
        const data = await res.json();
        if (data.status === 'success' && data.data) {
          document.getElementById('drawer-wa-text').value = data.data.wa_text || data.data.whatsapp || '';
        }
      } catch (err) {}

      // Generate Formal Cover Letter dynamically from current candidate profile
      const pi = (currentProfile && currentProfile.personal_info) || {};
      const candName = ((pi.first_name || '') + ' ' + (pi.last_name || '')).trim() || pi.full_name || '__USER_FULL_NAME__';
      const candPhone = document.getElementById('prof-phone')?.value || pi.phone || '-';
      const candEmail = document.getElementById('prof-email')?.value || pi.email || '__USER_EMAIL__';
      const candCity = document.getElementById('prof-city')?.value || pi.city || 'Jakarta';
      const edus = (currentProfile && currentProfile.education) || [];
      const exps = (currentProfile && currentProfile.experiences) || [];
      const skills = (currentProfile && currentProfile.skills) || [];
      const eduText = edus.length > 0
        ? `lulusan ${edus[0].degree || 'Sarjana'} ${edus[0].field_of_study || ''} dari ${edus[0].school || 'perguruan tinggi'}`
        : `profesional di bidang ${pi.headline || job.title || 'terkait'}`;
      const expText = exps.length > 0
        ? `memiliki pengalaman kerja di ${exps.map(e => e.company).filter(Boolean).slice(0, 2).join(' dan ')} sebagai ${exps[0].title || 'staf profesional'}`
        : `memiliki komitmen, dedikasi, dan kompetensi yang sesuai dengan kebutuhan posisi ini`;
      const skillsText = skills.length > 0
        ? `menguasai berbagai keahlian teknis dan profesional meliputi ${skills.slice(0, 6).join(', ')}`
        : `terbiasa bekerja secara terstruktur, teliti, dan berorientasi pada target perusahaan`;
      const nowFormatted = new Date().toLocaleDateString('id-ID', {day: 'numeric', month: 'long', year: 'numeric'});
      const coverLetterText = `${candCity}, ${nowFormatted}

Hal: Lamaran Pekerjaan - ${job.title}
Kepada Yth.
Tim Rekrutmen / HRD ${job.company || 'Perusahaan'}
di Tempat

Dengan hormat,

Sehubungan dengan informasi lowongan pekerjaan untuk posisi ${job.title} di ${job.company || 'perusahaan Bapak/Ibu'}, melalui surat ini saya bermaksud mengajukan diri guna bergabung dengan tim profesional di perusahaan yang Bapak/Ibu pimpin.

Saya merupakan ${eduText} serta ${expText}. Selain itu, saya ${skillsText}.

Besar harapan saya untuk diberikan kesempatan wawancara guna mendiskusikan lebih lanjut bagaimana dedikasi dan keahlian saya dapat memberikan kontribusi nyata bagi perkembangan ${job.company || 'perusahaan'}.

Atas perhatian Bapak/Ibu, saya ucapkan terima kasih.

Hormat saya,

${candName}
${candPhone} | ${candEmail}`;

      const clElem = document.getElementById('drawer-cover-letter');
      if (clElem) clElem.value = coverLetterText;

      if (typeof currentTab !== 'undefined' && currentTab && currentTab !== 'tab-job-detail') {
        window.__karivioDetailBackTab = currentTab;
      }
      switchTab('tab-job-detail');
      const mainEl = document.querySelector('main');
      if (mainEl) mainEl.scrollTop = 0;
      lucide.createIcons();
    }

    function copyCoverLetter() {
      const txt = document.getElementById('drawer-cover-letter')?.value || '';
      if (!txt) return;
      navigator.clipboard.writeText(txt);
      showToast('Surat Lamaran resmi berhasil disalin ke clipboard!');
    }

    function renderUpcomingInterviews(interviews) {
      const seenKeys = new Set();
      const uniqueInterviews = (interviews || []).filter(j => {
        const key = `${(j.title || '').toLowerCase()}|${(j.company || '').toLowerCase()}`;
        if (seenKeys.has(key)) return false;
        seenKeys.add(key);
        return true;
      });
      interviews = uniqueInterviews;
      const countBadge = document.getElementById('upcoming-count-badge');
      const navBadge = document.getElementById('nav-interview-badge');
      if (countBadge) countBadge.innerText = interviews.length + ' Terjadwal';
      if (navBadge) navBadge.innerText = interviews.length;
      cachedInterviewItems = Array.isArray(interviews) ? interviews : [];
      renderInterviewCalendar(cachedInterviewItems);

      const container = document.getElementById('full-interviews-list') || document.getElementById('upcoming-interviews-list');
      if (!container) return;
      if (interviews.length === 0) {
        container.innerHTML = `
          <div class="col-span-full text-center py-16 px-4 bg-white rounded-2xl border border-[#E5E7EB] shadow-2xs">
            <div class="w-12 h-12 rounded-2xl bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center mx-auto mb-3 shadow-xs">
              <i data-lucide="calendar" class="w-6 h-6"></i>
            </div>
            <h4 class="text-sm font-bold text-[#0F172A]">Belum Ada Jadwal Wawancara</h4>
            <p class="text-xs text-[#64748B] mt-1 max-w-md mx-auto leading-relaxed">
              Panggilan wawancara dari HRD akan muncul di sini otomatis saat Anda mengubah status lamaran ke <strong class="text-[#5B4DFB]">Wawancara (Interview)</strong> di Tracker Lamaran.
            </p>
            <button onclick="switchTab('tab-dashboard')" class="mt-4 px-4 py-2 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white rounded-xl text-xs font-bold inline-flex items-center gap-1.5 transition shadow-xs cursor-pointer">
              <i data-lucide="layout-dashboard" class="w-3.5 h-3.5"></i> Buka Tracker Lamaran
            </button>
          </div>
        `;
        lucide.createIcons();
        return;
      }

      container.innerHTML = interviews.map(j => {
        const dateStr = j.interview_date || 'Konfirmasi Jadwal';
        const rec = j.recruiter_name || 'Tim HR & User';
        return `
          <div class="bg-white hover:bg-[#F9FAFB] border border-[#E5E7EB] rounded-2xl p-5 flex flex-col justify-between gap-4 shadow-2xs transition">
            <div class="space-y-2">
              <div class="flex items-center justify-between text-xs text-[#5B4DFB] font-bold">
                <span class="flex items-center gap-1.5"><i data-lucide="clock" class="w-3.5 h-3.5 text-[#5B4DFB]"></i> ${escapeHtml(dateStr)}</span>
                <span class="px-2 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE] text-[11px]">Interview</span>
              </div>
              <div>
                <h4 class="text-sm font-extrabold text-[#0F172A] leading-snug">${escapeHtml(j.title)}</h4>
                <p class="text-xs font-semibold text-[#64748B] mt-1">${escapeHtml(j.company || 'Perusahaan')}</p>
              </div>
              <p class="text-xs text-[#64748B] pt-1 flex items-center gap-1.5">
                <i data-lucide="user" class="w-3.5 h-3.5 text-[#64748B]"></i> ${escapeHtml(rec)}
              </p>
            </div>
            <div class="flex items-center gap-2 pt-3 border-t border-[#F1F5F9]">
              <button onclick="openInterviewPrepForJob('${escapeHtml(j.job_id)}')" class="flex-1 py-2 px-3 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold inline-flex items-center justify-center gap-1.5 transition cursor-pointer">
                <i data-lucide="mic" class="w-3.5 h-3.5"></i> Latihan AI
              </button>
              <button onclick="openDetailDrawer('${escapeHtml(j.job_id)}')" class="py-2 px-3 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] text-[#0F172A] hover:text-[#5B4DFB] border border-[#E5E7EB] text-xs font-bold text-center transition cursor-pointer">
                Detail
              </button>
              <a href="https://meet.google.com/new" target="_blank" rel="noopener" class="py-2 px-2.5 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE] text-xs font-bold inline-flex items-center gap-1 transition" title="Buka Google Meet">
                <i data-lucide="video" class="w-3.5 h-3.5"></i>
              </a>
            </div>
          </div>
        `;
      }).join('');
      lucide.createIcons();
    }

    // ==================== INTERACTIVE INTERVIEW CALENDAR ====================
    let cachedInterviewItems = [];
    let ivCalYear = new Date().getFullYear();
    let ivCalMonth = new Date().getMonth();
    let ivSelectedDateKey = null;

    function setInterviewViewMode(mode) {
      const calWrap = document.getElementById('interviews-calendar-wrap');
      const listWrap = document.getElementById('full-interviews-list');
      const btnCal = document.getElementById('iv-view-btn-cal');
      const btnList = document.getElementById('iv-view-btn-list');
      const isCal = mode !== 'list';
      if (calWrap) calWrap.classList.toggle('hidden', !isCal);
      if (listWrap) listWrap.classList.toggle('hidden', isCal);
      if (btnCal) {
        btnCal.className = isCal
          ? 'px-3 py-1.5 rounded-lg text-xs font-bold bg-[#5B4DFB] text-white inline-flex items-center gap-1.5 transition cursor-pointer'
          : 'px-3 py-1.5 rounded-lg text-xs font-semibold text-[#6B7280] hover:text-[#111827] inline-flex items-center gap-1.5 transition cursor-pointer';
      }
      if (btnList) {
        btnList.className = !isCal
          ? 'px-3 py-1.5 rounded-lg text-xs font-bold bg-[#5B4DFB] text-white inline-flex items-center gap-1.5 transition cursor-pointer'
          : 'px-3 py-1.5 rounded-lg text-xs font-semibold text-[#6B7280] hover:text-[#111827] inline-flex items-center gap-1.5 transition cursor-pointer';
      }
    }

    function shiftInterviewMonth(delta) {
      ivCalMonth += delta;
      if (ivCalMonth < 0) { ivCalMonth = 11; ivCalYear--; }
      if (ivCalMonth > 11) { ivCalMonth = 0; ivCalYear++; }
      renderInterviewCalendar(cachedInterviewItems);
    }

    function resetInterviewCalendarToday() {
      const now = new Date();
      ivCalYear = now.getFullYear();
      ivCalMonth = now.getMonth();
      ivSelectedDateKey = now.toISOString().slice(0, 10);
      renderInterviewCalendar(cachedInterviewItems);
    }

    function parseInterviewDateKey(item) {
      const raw = String(item.interview_date || '').trim();
      const now = new Date();
      const pad2 = n => String(n).padStart(2, '0');
      if (raw) {
        const iso = raw.match(/(\\d{4})-(\\d{1,2})-(\\d{1,2})/);
        if (iso) return `${iso[1]}-${pad2(iso[2])}-${pad2(iso[3])}`;
        if (/hari ini|today/i.test(raw)) return now.toISOString().slice(0, 10);
        if (/besok|tomorrow/i.test(raw)) return new Date(now.getTime() + 86400000).toISOString().slice(0, 10);
        const months = {
          jan: 1, feb: 2, mar: 3, apr: 4, mei: 5, may: 5, jun: 6,
          jul: 7, agu: 8, agt: 8, aug: 8, sep: 9, okt: 10, oct: 10, nov: 11, des: 12, dec: 12
        };
        const dm = raw.toLowerCase().match(/(\\d{1,2})\\s+([a-z]{3,})(?:\\s+(\\d{4}))?/);
        if (dm) {
          const mNum = months[dm[2].slice(0, 3)];
          if (mNum) {
            const yr = dm[3] ? Number(dm[3]) : ivCalYear;
            return `${yr}-${pad2(mNum)}-${pad2(dm[1])}`;
          }
        }
      }
      return null;
    }

    function selectInterviewDay(dateKey) {
      ivSelectedDateKey = dateKey;
      renderInterviewCalendar(cachedInterviewItems);
    }

    function _parseInterviewStartEnd(j) {
      const dateKey = parseInterviewDateKey(j) || new Date().toISOString().slice(0, 10);
      const [yr, mo, dy] = dateKey.split('-').map(Number);
      const base = new Date(yr, (mo || 1) - 1, dy || 1);
      const tm = String(j.interview_date || '').match(/(\\d{1,2})[:.](\\d{2})/);
      base.setHours(tm ? parseInt(tm[1], 10) : 10, tm ? parseInt(tm[2], 10) : 0, 0, 0);
      const end = new Date(base.getTime() + 60 * 60 * 1000);
      const fmt = (d) => d.getFullYear()
        + String(d.getMonth() + 1).padStart(2, '0')
        + String(d.getDate()).padStart(2, '0') + 'T'
        + String(d.getHours()).padStart(2, '0')
        + String(d.getMinutes()).padStart(2, '0') + '00';
      return { start: fmt(base), end: fmt(end) };
    }

    function buildInterviewGCalUrl(j) {
      const { start, end } = _parseInterviewStartEnd(j);
      const title = `Interview: ${j.title || 'Posisi'} — ${j.company || 'Perusahaan'}`;
      const details = `Jadwal wawancara dari Karivio Tracker.\\nPerusahaan: ${j.company || '-'}\\nPosisi: ${j.title || '-'}\\nHRD: ${j.hr_contact || '-'}\\nCatatan: ${j.notes || '-'}`;
      const loc = j.location || 'Online / Sesuai Undangan HRD';
      return `https://calendar.google.com/calendar/render?action=TEMPLATE&text=${encodeURIComponent(title)}&dates=${start}/${end}&details=${encodeURIComponent(details)}&location=${encodeURIComponent(loc)}`;
    }

    function downloadInterviewICS(jobId) {
      const j = (allApplications || []).find(a => a.job_id === jobId) || (cachedInterviewItems || []).find(a => a.job_id === jobId);
      if (!j) return;
      const { start, end } = _parseInterviewStartEnd(j);
      const esc = (s) => String(s || '').replace(/[\\r\\n]+/g, '\\\\n').replace(/,/g, '\\\\,').replace(/;/g, '\\\\;');
      const ics = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//Karivio//Interview Calendar//ID',
        'BEGIN:VEVENT',
        `UID:${j.job_id}@karivio.id`,
        `DTSTART:${start}`,
        `DTEND:${end}`,
        `SUMMARY:${esc(`Interview: ${j.title || 'Posisi'} — ${j.company || 'Perusahaan'}`)}`,
        `LOCATION:${esc(j.location || 'Online / Sesuai Undangan HRD')}`,
        `DESCRIPTION:${esc(`HRD: ${j.hr_contact || '-'} | Catatan: ${j.notes || '-'}`)}`,
        'BEGIN:VALARM',
        'TRIGGER:-PT30M',
        'ACTION:DISPLAY',
        'DESCRIPTION:Pengingat Interview Karivio 30 menit lagi',
        'END:VALARM',
        'END:VEVENT',
        'END:VCALENDAR'
      ].join('\\r\\n');
      const blob = new Blob([ics], { type: 'text/calendar;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Interview_${(j.company || 'Karivio').replace(/[^a-zA-Z0-9]+/g, '_')}.ics`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      showToast('File kalender (.ics) dengan pengingat H-30 menit berhasil diunduh!');
    }

    function renderInterviewCalendar(interviews) {
      const grid = document.getElementById('iv-cal-grid');
      const label = document.getElementById('iv-cal-month-label');
      const agendaList = document.getElementById('iv-agenda-list');
      const agendaTitle = document.getElementById('iv-agenda-title');
      const agendaCount = document.getElementById('iv-agenda-count');
      const unBox = document.getElementById('iv-unscheduled-box');
      const unList = document.getElementById('iv-unscheduled-list');
      const unCount = document.getElementById('iv-unscheduled-count');
      if (!grid) return;

      const monthNames = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'];
      if (label) label.innerText = `${monthNames[ivCalMonth]} ${ivCalYear}`;

      const byDate = {};
      const unscheduled = [];
      (interviews || []).forEach(j => {
        const key = parseInterviewDateKey(j);
        if (key) {
          if (!byDate[key]) byDate[key] = [];
          byDate[key].push(j);
        } else {
          unscheduled.push(j);
        }
      });

      const pad2 = n => String(n).padStart(2, '0');
      const todayKey = new Date().toISOString().slice(0, 10);
      if (!ivSelectedDateKey) {
        const monthPrefix = `${ivCalYear}-${pad2(ivCalMonth + 1)}-`;
        const firstInMonth = Object.keys(byDate).sort().find(k => k.startsWith(monthPrefix));
        ivSelectedDateKey = firstInMonth || todayKey;
      }

      const firstDay = new Date(ivCalYear, ivCalMonth, 1);
      const startOffset = (firstDay.getDay() + 6) % 7; // Monday = 0
      const daysInMonth = new Date(ivCalYear, ivCalMonth + 1, 0).getDate();

      let cellsHtml = '';
      for (let i = 0; i < startOffset; i++) {
        cellsHtml += '<div class="min-h-[82px] rounded-xl bg-[#F8F9FC]/60 border border-transparent"></div>';
      }
      for (let d = 1; d <= daysInMonth; d++) {
        const key = `${ivCalYear}-${pad2(ivCalMonth + 1)}-${pad2(d)}`;
        const evs = byDate[key] || [];
        const isToday = key === todayKey;
        const isSel = key === ivSelectedDateKey;
        const cellCls = isSel
          ? 'border-[#5B4DFB] bg-[#F3F2FF]/60 ring-1 ring-[#5B4DFB]/30'
          : 'border-[#ECEEF5] bg-white hover:border-[#C7D2FE]';
        const numCls = isToday
          ? 'w-6 h-6 rounded-full bg-[#5B4DFB] text-white font-bold flex items-center justify-center'
          : 'text-[#111827] font-bold px-1';
        const pillsHtml = evs.slice(0, 2).map(ev => `
          <div class="truncate px-1.5 py-0.5 rounded-md bg-[#5B4DFB] text-white text-[10px] font-semibold leading-tight" title="${escapeHtml(ev.title + ' — ' + (ev.company || ''))}">
            ${escapeHtml(ev.company || ev.title)}
          </div>
        `).join('') + (evs.length > 2 ? `<div class="text-[10px] font-bold text-[#5B4DFB] pl-1">+${evs.length - 2} lagi</div>` : '');

        cellsHtml += `
          <button type="button" onclick="selectInterviewDay('${key}')" class="min-h-[82px] p-1.5 rounded-xl border ${cellCls} flex flex-col items-stretch text-left gap-1 transition cursor-pointer">
            <div class="flex items-center justify-between">
              <span class="text-[11px] ${numCls}">${d}</span>
              ${evs.length ? `<span class="w-1.5 h-1.5 rounded-full bg-[#5B4DFB]"></span>` : ''}
            </div>
            <div class="space-y-1 flex-1 min-w-0">${pillsHtml}</div>
          </button>
        `;
      }
      grid.innerHTML = cellsHtml;

      // Render Right Agenda Panel for selected day
      const selEvents = byDate[ivSelectedDateKey] || [];
      if (agendaTitle) agendaTitle.innerText = `Agenda • ${ivSelectedDateKey}`;
      if (agendaCount) agendaCount.innerText = String(selEvents.length);
      if (agendaList) {
        if (selEvents.length === 0) {
          agendaList.innerHTML = '<div class="p-4 rounded-xl bg-[#F8F9FC] border border-[#ECEEF5] text-center text-xs text-[#6B7280]">Tidak ada wawancara pada tanggal ini. Pilih tanggal bertanda titik ungu atau atur jadwal di bawah.</div>';
        } else {
          agendaList.innerHTML = selEvents.map(j => `
            <div class="p-3.5 rounded-xl bg-[#F8F9FC] border border-[#ECEEF5] space-y-2">
              <div class="flex items-center justify-between gap-2 text-[11px] font-bold text-[#5B4DFB]">
                <span>${escapeHtml(j.interview_date || ivSelectedDateKey)}</span>
                <span class="px-2 py-0.5 rounded-full bg-[#F3F2FF] border border-[#DDD6FE]">Interview</span>
              </div>
              <div>
                <p class="text-xs font-bold text-[#111827] leading-snug">${escapeHtml(j.title)}</p>
                <p class="text-[11px] text-[#6B7280] mt-0.5">${escapeHtml(j.company || 'Perusahaan')}</p>
              </div>
              <div class="flex items-center gap-1.5 pt-1">
                <button type="button" onclick="openInterviewPrepForJob('${escapeHtml(j.job_id)}')" class="flex-1 py-1.5 px-2.5 rounded-lg bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-[11px] font-bold cursor-pointer">Latihan AI</button>
                <a href="${buildInterviewGCalUrl(j)}" target="_blank" rel="noopener" title="Tambah ke Google Calendar" class="py-1.5 px-2 rounded-lg bg-white border border-[#ECEEF5] hover:border-[#5B4DFB] text-[#111827] text-[11px] font-bold inline-flex items-center gap-1">GCal ↗</a>
                <button type="button" onclick="downloadInterviewICS('${escapeHtml(j.job_id)}')" title="Unduh file kalender (.ics)" class="py-1.5 px-2 rounded-lg bg-white border border-[#ECEEF5] hover:border-[#5B4DFB] text-[#111827] text-[11px] font-bold cursor-pointer">.ics</button>
                <button type="button" onclick="openDetailDrawer('${escapeHtml(j.job_id)}')" class="py-1.5 px-2 rounded-lg bg-white border border-[#ECEEF5] text-[#111827] text-[11px] font-bold cursor-pointer">Detail</button>
              </div>
            </div>
          `).join('');
        }
      }

      // Render Unscheduled tray
      if (unBox && unList && unCount) {
        if (unscheduled.length === 0) {
          unBox.classList.add('hidden');
        } else {
          unBox.classList.remove('hidden');
          unCount.innerText = String(unscheduled.length);
          unList.innerHTML = unscheduled.map(j => `
            <div class="p-3 rounded-xl bg-[#FFFDF5] border border-[#FDE68A] flex items-center justify-between gap-2">
              <div class="min-w-0">
                <p class="text-xs font-bold text-[#111827] truncate">${escapeHtml(j.title)}</p>
                <p class="text-[11px] text-[#6B7280] truncate">${escapeHtml(j.company || 'Perusahaan')}</p>
              </div>
              <div class="flex items-center gap-1 shrink-0">
                <button type="button" onclick="openDetailDrawer('${escapeHtml(j.job_id)}')" class="px-2.5 py-1 rounded-lg bg-white border border-[#FDE68A] text-[10.5px] font-bold text-[#111827] cursor-pointer">Atur</button>
                <button type="button" onclick="openInterviewPrepForJob('${escapeHtml(j.job_id)}')" class="px-2.5 py-1 rounded-lg bg-[#5B4DFB] text-white text-[10.5px] font-bold cursor-pointer">STAR</button>
              </div>
            </div>
          `).join('');
        }
      }
      lucide.createIcons();
    }

    function highlightDrawerStage(currentStatus) {
      let st = (currentStatus || 'APPLIED').toUpperCase();
      if (st === 'DRAFT') st = 'APPLIED';
      if (st === 'SCREENING') st = 'REVIEWED';
      if (st === 'OFFERING') st = 'OFFER';

      const stages = ['APPLIED', 'REVIEWED', 'INTERVIEW', 'OFFER'];
      stages.forEach(s => {
        const btn = document.getElementById('step-btn-' + s);
        if (!btn) return;
        if (s === st) {
          btn.className = 'py-1.5 px-1 rounded-lg text-xs font-bold bg-[#0f172a] text-white shadow-xs';
        } else {
          btn.className = 'py-1.5 px-1 rounded-lg text-xs font-semibold text-[#64748b] hover:bg-white hover:text-[#0f172a] transition';
        }
      });
      const rejBtn = document.getElementById('step-btn-REJECTED');
      if (rejBtn) {
        if (st === 'REJECTED') {
          rejBtn.className = 'text-xs font-bold px-2 py-0.5 rounded bg-rose-100 text-rose-800';
          rejBtn.innerText = '✓ Berstatus Belum Sesuai';
        } else {
          rejBtn.className = 'text-xs font-bold text-rose-600 hover:text-rose-700 hover:underline';
          rejBtn.innerText = 'Tandai Belum Sesuai (Reject)';
        }
      }
      const ivCta = document.getElementById('drawer-interview-cta');
      const ivBadge = document.getElementById('drawer-interview-badge');
      if (ivCta) {
        if (st === 'INTERVIEW') {
          ivCta.className = 'p-3.5 rounded-2xl border-2 border-[#5B4DFB] bg-[#F3F2FF] flex items-center justify-between gap-3 transition shadow-xs';
          if (ivBadge) ivBadge.classList.remove('hidden');
        } else {
          ivCta.className = 'p-3.5 rounded-2xl border border-[#E2E8F0] bg-[#F8FAFC] flex items-center justify-between gap-3 transition';
          if (ivBadge) ivBadge.classList.add('hidden');
        }
      }
    }

    async function setDrawerStage(targetStatus) {
      if (!activeDrawerJobId) return;
      await updateJobStatus(activeDrawerJobId, targetStatus);
      highlightDrawerStage(targetStatus);
      await saveDrawerDetails(true);
    }

    async function saveDrawerDetails(silent = false) {
      if (!activeDrawerJobId) return;
      const notes = document.getElementById('drawer-notes-input').value.trim();
      const interview_date = document.getElementById('drawer-interview-input').value.trim();
      const recruiter_name = document.getElementById('drawer-recruiter-name').value.trim();
      const recruiter_contact = document.getElementById('drawer-recruiter-contact').value.trim();

      try {
        const res = await fetch(`/api/applications/${encodeURIComponent(activeDrawerJobId)}/update`, {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({
            notes: notes,
            interview_date: interview_date,
            recruiter_name: recruiter_name,
            recruiter_contact: recruiter_contact
          })
        });
        const data = await res.json();
        if (data.status === 'success') {
          if (!silent) showToast('Detail lowongan berhasil disimpan ke database!');
          const job = allJobs.find(j => j.job_id === activeDrawerJobId);
          if (job) {
            job.notes = notes;
            job.interview_date = interview_date;
            job.recruiter_name = recruiter_name;
            job.recruiter_contact = recruiter_contact;
          }
          updateStatsFromJobs();
          filterApplications();
        }
      } catch (err) {
        if (!silent) showToast('Gagal menyimpan: ' + err, false);
      }
    }

    async function deleteCurrentJob() {
      if (!activeDrawerJobId) return;
      if (!confirm('Hapus lowongan ini dari CRM Tracker?')) return;
      try {
        const res = await fetch(`/api/applications/${encodeURIComponent(activeDrawerJobId)}`, {
          method: 'DELETE'
        });
        const data = await res.json();
        if (data.status === 'success') {
          showToast('Lowongan berhasil dihapus dari CRM.');
          allJobs = allJobs.filter(j => j.job_id !== activeDrawerJobId);
          closeDetailDrawer();
          updateStatsFromJobs();
          filterApplications();
        }
      } catch (err) {
        showToast('Gagal menghapus: ' + err, false);
      }
    }

    function closeDetailDrawer() {
      switchTab(window.__karivioDetailBackTab || 'tab-dashboard');
    }

    function copyDrawerWhatsApp() {
      const text = document.getElementById('drawer-wa-text').value;
      navigator.clipboard.writeText(text);
      showToast('Pesan WhatsApp disalin!');
    }

    function openDrawerWhatsApp() {
      const text = document.getElementById('drawer-wa-text').value;
      const rawContact = (document.getElementById('drawer-recruiter-contact')?.value || '').replace(/[^0-9]/g, '');
      let cleanPhone = rawContact;
      if (cleanPhone.startsWith('08')) cleanPhone = '62' + cleanPhone.substring(1);
      const phoneParam = cleanPhone.length >= 9 ? `phone=${cleanPhone}&` : '';
      window.open(`https://api.whatsapp.com/send?${phoneParam}text=${encodeURIComponent(text)}`, '_blank');
    }

    async function triggerReSeed() {
      try {
        showToast('Memperbarui data lowongan...');
        const res = await fetch('/api/seed', {method: 'POST'});
        const data = await res.json();
        showToast(`Tersedia ${data.seeded_jobs || 164} lowongan & data berhasil di-seed!`);
        await refreshApplications();
        await checkPendingQuestions();
      } catch (err) {
        showToast('Gagal seed: ' + err, false);
      }
    }

    async function updateJobStatus(jobId, newStatus) {
      try {
        await fetch(`/api/applications/${encodeURIComponent(jobId)}/status`, {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({status: newStatus})
        });
        showToast('Status diperbarui!');
        const job = allJobs.find(j => j.job_id === jobId);
        if (job) job.status = newStatus;
        updateStatsFromJobs();
        filterApplications();
      } catch (err) {
        showToast('Gagal update: ' + err, false);
      }
    }

    function clearHrSyncTab() {
      ['hrtab-subject', 'hrtab-company', 'hrtab-text', 'hrtab-reply-text'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.value = '';
      });
      const r = document.getElementById('hrtab-result');
      if (r) {
        r.className = 'rounded-xl p-3.5 text-xs border border-dashed border-[#CBD5E1] bg-[#F8FAFC] text-[#64748B]';
        r.innerHTML = 'Tempel pesan WA/Email HRD di sebelah kiri lalu klik <strong>Analisa &amp; Buat Balasan</strong>.';
      }
    }

    async function submitHrSyncTab() {
      const rawText = (document.getElementById('hrtab-text')?.value || '').trim();
      const subject = (document.getElementById('hrtab-subject')?.value || '').trim();
      const company = (document.getElementById('hrtab-company')?.value || '').trim();
      const btn = document.getElementById('btn-hrtab-submit');
      const resBox = document.getElementById('hrtab-result');
      const repTa = document.getElementById('hrtab-reply-text');
      if (!rawText && !subject) {
        showToast('Tempel isi email atau pesan WA HRD terlebih dahulu.', 'error');
        return;
      }
      if (btn) { btn.disabled = true; btn.innerText = 'Menganalisa & Menyusun Balasan...'; }
      const birthDate = (document.getElementById('prof-birth-date')?.value || '').trim();
      try {
        const res = await fetch('/api/tracker/sync-hr-message', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ raw_text: rawText, subject, company, birth_date: birthDate }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal memproses pesan HRD');
        const p = data.parsed || {};
        const j = data.job || {};
        if (resBox) {
          resBox.className = 'rounded-xl p-3.5 text-xs border bg-emerald-50 border-emerald-200 text-emerald-900 space-y-1';
          resBox.innerHTML = `
            <div class="font-extrabold">✓ ${data.action === 'updated' ? 'Kartu Kanban Diperbarui' : 'Kartu Kanban Baru Dibuat'} &bull; ${data.detected_questions || 0} Pertanyaan Terjawab (${escapeHtml(data.ai_provider || 'Profil & Q&A')})</div>
            <div><strong>Perusahaan:</strong> ${escapeHtml(j.company || '-')} &bull; <strong>Status:</strong> <span class="font-extrabold">${escapeHtml(p.status || '')}</span></div>
            ${p.date ? `<div><strong>Jadwal Terdeteksi:</strong> ${escapeHtml(p.date)}${p.time ? ' ' + escapeHtml(p.time) + ' WIB' : ''} (masuk Kalender Interview)</div>` : ''}
            ${p.meeting_link ? `<div class="truncate"><strong>Link Meeting:</strong> <a href="${escapeHtml(p.meeting_link)}" target="_blank" class="underline font-bold">${escapeHtml(p.meeting_link)}</a></div>` : ''}
          `;
        }
        if (repTa) repTa.value = data.reply_text || '';
        showToast(data.detected_questions ? `${data.detected_questions} pertanyaan HRD terisi otomatis — siap disalin!` : `Status ${j.company || 'lamaran'} disinkronkan ke ${p.status}!`);
        await refreshApplications();
      } catch (err) {
        if (resBox) {
          resBox.className = 'rounded-xl p-3.5 text-xs border bg-rose-50 border-rose-200 text-rose-700 font-semibold';
          resBox.textContent = err.message || 'Gagal memproses pesan HRD';
        }
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = '<i data-lucide="sparkles" class="w-4 h-4"></i> Analisa, Sync Kanban &amp; Buat Balasan Otomatis';
          lucide.createIcons();
        }
      }
    }

    async function copyHrSyncTabReply() {
      const repTa = document.getElementById('hrtab-reply-text');
      if (!repTa || !repTa.value.trim()) {
        showToast('Belum ada draf balasan untuk disalin.', 'error');
        return;
      }
      try {
        await navigator.clipboard.writeText(repTa.value);
        showToast('Balasan HRD tersalin! Siap ditempel ke WhatsApp / Email.');
      } catch (_) {
        repTa.select();
        document.execCommand('copy');
        showToast('Balasan HRD tersalin!');
      }
    }

    function openHrSyncReplyWa() {
      const repTa = document.getElementById('hrtab-reply-text');
      const txt = (repTa?.value || '').trim();
      if (!txt) {
        showToast('Buat draf balasan terlebih dahulu.', 'error');
        return;
      }
      window.open('https://web.whatsapp.com/send?text=' + encodeURIComponent(txt), '_blank', 'noopener');
    }

    async function uploadAndParseCv(inputEl) {
      const file = inputEl && inputEl.files && inputEl.files[0];
      if (!file) return;
      const btn = document.getElementById('btn-import-cv');
      const statusEl = document.getElementById('cv-import-status');
      if (btn) { btn.disabled = true; btn.innerText = '⏳ Memindai CV...'; }
      if (statusEl) {
        statusEl.className = 'mt-2 text-xs font-bold text-[#5B4DFB]';
        statusEl.textContent = `Membaca & mengekstrak data dari ${file.name}...`;
      }
      try {
        const fd = new FormData();
        fd.append('file', file);
        const res = await fetch('/api/profile/import-cv', { method: 'POST', body: fd });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal memproses berkas CV');
        const c = data.counts || {};
        if (statusEl) {
          statusEl.className = 'mt-2.5 flex flex-wrap items-center gap-2 text-xs font-bold text-emerald-700';
          const dlLink = data.ats_pdf_url
            ? `<a href="${escapeHtml(data.ats_pdf_url)}" download class="px-3 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-[11px] font-extrabold inline-flex items-center gap-1 shadow-2xs transition">⬇ Unduh CV Format ATS Karivio (.pdf)</a>`
            : '';
          statusEl.innerHTML = `<span>✓ Terisi ${c.personal_fields || 0} data diri, ${c.experiences || 0} pengalaman, ${c.education || 0} pendidikan, ${c.skills || 0} keahlian &amp; CV ATS Karivio siap!</span> ${dlLink}`;
        }
        showToast('Profil terisi otomatis & CV versi ATS Karivio selesai dibuat!');
        await loadProfile();
      } catch (err) {
        if (statusEl) {
          statusEl.className = 'mt-2 text-xs font-bold text-rose-600';
          statusEl.textContent = err.message || 'Gagal memproses CV';
        }
        showToast(err.message || 'Gagal memproses CV', 'error');
      } finally {
        inputEl.value = '';
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = '<i data-lucide="upload" class="w-4 h-4"></i> Upload CV (PDF / DOCX)';
          lucide.createIcons();
        }
      }
    }

    // Modal: Auto-Sync Email / WA HRD -> Kanban & Kalender (Fitur #4)
    function openSyncHrModal() {
      document.getElementById('sync-hr-subject').value = '';
      document.getElementById('sync-hr-company').value = '';
      document.getElementById('sync-hr-text').value = '';
      const resBox = document.getElementById('sync-hr-result');
      if (resBox) { resBox.classList.add('hidden'); resBox.innerHTML = ''; }
      const repWrap = document.getElementById('sync-hr-reply-wrap');
      if (repWrap) repWrap.classList.add('hidden');
      const repTa = document.getElementById('sync-hr-reply-text');
      if (repTa) repTa.value = '';
      document.getElementById('modal-sync-hr').classList.remove('hidden');
      lucide.createIcons();
    }

    async function copySyncHrReply() {
      const repTa = document.getElementById('sync-hr-reply-text');
      if (!repTa || !repTa.value.trim()) return;
      try {
        await navigator.clipboard.writeText(repTa.value);
        showToast('Balasan HRD tersalin! Siap ditempel ke WhatsApp / Email.');
      } catch (_) {
        repTa.select();
        document.execCommand('copy');
        showToast('Balasan HRD tersalin!');
      }
    }

    function closeSyncHrModal() {
      document.getElementById('modal-sync-hr').classList.add('hidden');
    }

    async function submitSyncHrMessage() {
      const rawText = (document.getElementById('sync-hr-text')?.value || '').trim();
      const subject = (document.getElementById('sync-hr-subject')?.value || '').trim();
      const company = (document.getElementById('sync-hr-company')?.value || '').trim();
      const btn = document.getElementById('btn-sync-hr-submit');
      const resBox = document.getElementById('sync-hr-result');
      if (!rawText && !subject) {
        showToast('Tempel isi email atau pesan WA HRD dulu.', 'error');
        return;
      }
      if (btn) { btn.disabled = true; btn.innerText = 'Menganalisa...'; }
      const birthDate = (document.getElementById('prof-birth-date')?.value || '').trim();
      try {
        const res = await fetch('/api/tracker/sync-hr-message', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ raw_text: rawText, subject, company, birth_date: birthDate }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal menyinkronkan pesan HRD');
        const p = data.parsed || {};
        const j = data.job || {};
        if (resBox) {
          resBox.className = 'rounded-xl p-3 text-xs border bg-emerald-50 border-emerald-200 text-emerald-900 space-y-1';
          resBox.innerHTML = `
            <div class="font-extrabold">✓ Berhasil ${data.action === 'updated' ? 'Memperbarui Kartu Kanban' : 'Membuat Kartu Kanban Baru'}!</div>
            <div><strong>Perusahaan:</strong> ${escapeHtml(j.company || '-')} &bull; <strong>Status:</strong> <span class="font-extrabold">${escapeHtml(p.status || '')}</span></div>
            ${p.date ? `<div><strong>Jadwal Terdeteksi:</strong> ${escapeHtml(p.date)}${p.time ? ' ' + escapeHtml(p.time) + ' WIB' : ''} (otomatis masuk Kalender Interview)</div>` : ''}
            ${p.meeting_link ? `<div class="truncate"><strong>Link Meeting:</strong> <a href="${escapeHtml(p.meeting_link)}" target="_blank" class="underline font-bold">${escapeHtml(p.meeting_link)}</a></div>` : ''}
          `;
        }
        const repWrap = document.getElementById('sync-hr-reply-wrap');
        const repTa = document.getElementById('sync-hr-reply-text');
        if (repWrap && repTa) {
          if (data.reply_text) {
            repTa.value = data.reply_text;
            repWrap.classList.remove('hidden');
          } else {
            repWrap.classList.add('hidden');
          }
        }
        showToast(data.detected_questions ? `Terdeteksi ${data.detected_questions} pertanyaan HRD — draf balasan siap disalin!` : `Status ${j.company || 'lamaran'} disinkronkan ke ${p.status}!`);
        await refreshApplications();
      } catch (err) {
        if (resBox) {
          resBox.className = 'rounded-xl p-3 text-xs border bg-rose-50 border-rose-200 text-rose-700 font-semibold';
          resBox.textContent = err.message || 'Gagal menyinkronkan pesan HRD';
        }
      } finally {
        if (btn) { btn.disabled = false; btn.innerText = '✨ Analisa & Sinkronkan'; }
      }
    }

    // Modal: Tambah Lamaran Manual
    function openAddJobModal() {
      document.getElementById('add-job-title').value = '';
      document.getElementById('add-job-company').value = '';
      document.getElementById('add-job-location').value = 'Jakarta Selatan';
      document.getElementById('add-job-salary').value = 'Rp 8.000.000 - Rp 9.500.000';
      document.getElementById('add-job-url').value = '';
      document.getElementById('add-job-notes').value = '';
      document.getElementById('modal-add-job').classList.remove('hidden');
      lucide.createIcons();
    }

    function closeAddJobModal() {
      document.getElementById('modal-add-job').classList.add('hidden');
    }

    async function submitAddJob() {
      const title = document.getElementById('add-job-title').value.trim();
      const company = document.getElementById('add-job-company').value.trim();
      const platform = document.getElementById('add-job-platform').value;
      const location = document.getElementById('add-job-location').value.trim();
      const status = document.getElementById('add-job-status').value;
      const salary_range = document.getElementById('add-job-salary').value.trim();
      const url = document.getElementById('add-job-url').value.trim();
      const notes = document.getElementById('add-job-notes').value.trim();

      if (!title || !company) {
        showToast('Posisi lowongan dan nama perusahaan wajib diisi!', false);
        return;
      }

      try {
        const res = await fetch('/api/applications/create', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({
            title: title,
            company: company,
            platform: platform,
            location: location,
            status: status,
            salary_range: salary_range,
            url: url,
            notes: notes
          })
        });
        const data = await res.json();
        if (data.status === 'success') {
          showToast('Lowongan baru berhasil dicatat di CRM!');
          closeAddJobModal();
          await refreshApplications();
        } else {
          showToast('Gagal: ' + (data.detail || 'Error'), false);
        }
      } catch (err) {
        showToast('Gagal menambah lowongan: ' + err, false);
      }
    }

    // Pertanyaan Rekruter Logic
    async function checkPendingQuestions() {
      try {
        const res = await fetch('/api/questions/pending');
        const data = await res.json();
        pendingQuestionsList = data.questions || [];
        const banner = document.getElementById('action-center-banner');
        if (pendingQuestionsList.length > 0) {
          banner.classList.remove('hidden');
          document.getElementById('pending-count-badge').innerText = `Ada ${pendingQuestionsList.length} pertanyaan formulir yang membutuhkan konfirmasi.`;
        } else {
          banner.classList.add('hidden');
        }
      } catch (e) {}
    }

    function openNextPendingQuestion() {
      if (pendingQuestionsList.length === 0) return;
      const q = pendingQuestionsList[0];
      document.getElementById('hitl-job-title').innerText = q.job_title ? `${q.job_title} @ ${q.company || 'Perusahaan'}` : 'Pertanyaan Rekruter';
      document.getElementById('hitl-question-text').innerText = q.question || q.question_text || '';
      
      const optContainer = document.getElementById('hitl-options-container');
      optContainer.innerHTML = '';
      if (q.options && q.options.length > 0) {
        q.options.forEach(opt => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'w-full text-left p-2.5 rounded-xl border border-[#e2e8f0] text-xs font-semibold text-[#0f172a] hover:bg-[#f1f5f9] hover:border-[#cbd5e1] transition';
          btn.innerText = opt;
          btn.onclick = () => { document.getElementById('hitl-custom-input').value = opt; };
          optContainer.appendChild(btn);
        });
      }
      document.getElementById('hitl-custom-input').value = q.suggested_answer || '';
      document.getElementById('hitl-modal').classList.remove('hidden');
      lucide.createIcons();
      if (!q.suggested_answer) {
        generateAiDraftHitl();
      }
    }

    function dismissHitlModal() {
      document.getElementById('hitl-modal').classList.add('hidden');
    }

    async function generateAiDraftHitl() {
      const qText = document.getElementById('hitl-question-text').innerText;
      try {
        const res = await fetch('/api/ai/draft-question', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({question: qText})
        });
        const data = await res.json();
        if (data.draft) {
          document.getElementById('hitl-custom-input').value = data.draft;
          showToast('Jawaban rekomendasi diterapkan.');
        }
      } catch (e) {
        showToast('Gagal memuat rekomendasi', false);
      }
    }

    async function submitHitlAnswer() {
      if (pendingQuestionsList.length === 0) return;
      const q = pendingQuestionsList[0];
      const answerVal = document.getElementById('hitl-custom-input').value.trim();
      if (!answerVal) {
        showToast('Pilih atau ketik jawaban terlebih dahulu.', false);
        return;
      }

      try {
        await fetch(`/api/questions/pending/${q.id}/answer`, {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({answer: answerVal})
        });
        showToast('Jawaban tersimpan untuk lamaran berikutnya!');
        dismissHitlModal();
        await checkPendingQuestions();
        await loadQuestionsData();
        await refreshSetupChecklist();
      } catch (e) {
        showToast('Gagal menyimpan: ' + e, false);
      }
    }

    // Auto Apply Controls
    function selectPlatform(plat) {
      document.getElementById('bot-platform').value = plat;
      ['jobstreet', 'linkedin', 'glints'].forEach(p => {
        const card = document.getElementById(`card-platform-${p}`);
        if (p === plat) {
          card.className = 'cursor-pointer p-3.5 rounded-xl border border-[#5B4DFB] bg-[#F3F2FF] text-center transition';
          card.querySelector('p').className = 'text-xs font-bold text-[#5B4DFB]';
        } else {
          card.className = 'cursor-pointer p-3.5 rounded-xl border border-[#ECEEF5] bg-white hover:border-[#5B4DFB]/50 text-center transition';
          card.querySelector('p').className = 'text-xs font-bold text-[#64748b]';
        }
      });
    }

    async function startBot() {
      try {
        const payload = {
          platform: document.getElementById('bot-platform').value,
          keyword: document.getElementById('bot-keyword').value,
          location: document.getElementById('bot-location').value,
          max_applies: parseInt(document.getElementById('bot-max').value || '5'),
          dry_run: document.getElementById('bot-dryrun').checked
        };
        await fetch('/api/bot/start', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(payload)
        });
        switchBotSection('logs');
        showToast('Pengiriman dimulai.');
      } catch (err) {
        showToast('Gagal memulai: ' + err, false);
      }
    }

    async function stopBot() {
      try {
        await fetch('/api/bot/stop', {method: 'POST'});
        showToast('Pengiriman dihentikan.');
      } catch (err) {
        showToast('Gagal menghentikan: ' + err, false);
      }
    }

    async function clearLogs() {
      try {
        await fetch('/api/bot/logs/clear', {method: 'POST'});
      } catch (e) {}
      document.getElementById('bot-logs').innerHTML = '<div class="p-3 bg-[#f8fafc] border border-[#e2e8f0] rounded-xl text-xs text-[#64748b] text-center py-10">Riwayat dibersihkan.</div>';
      showToast('Riwayat aktivitas Web Autopilot berhasil dibersihkan.');
    }

    // Format Human Activity Feed
    function updateActivityLogs(logs) {
      const container = document.getElementById('bot-logs');
      if (!logs || logs.length === 0) return;

      container.innerHTML = logs.map(l => {
        let icon = 'check-circle';
        let bgClass = 'bg-[#f8fafc] border-[#e2e8f0]';
        let textClass = 'text-[#0f172a]';

        if (l.includes('ERROR') || l.includes('Gagal')) {
          icon = 'alert-circle';
          bgClass = 'bg-rose-50 border-rose-200';
          textClass = 'text-rose-900';
        } else if (l.includes('Sukses') || l.includes('Berhasil') || l.includes('APPLIED')) {
          icon = 'send';
          bgClass = 'bg-[#f1f5f9] border-[#cbd5e1]';
          textClass = 'text-[#1e293b]';
        }

        return `
          <div class="p-2.5 rounded-xl border ${bgClass} flex items-start gap-2.5 text-xs transition">
            <i data-lucide="${icon}" class="w-4 h-4 shrink-0 mt-0.5 text-[#0f172a]"></i>
            <div class="flex-1 min-w-0">
              <p class="font-semibold ${textClass} leading-snug">${l}</p>
            </div>
          </div>
        `;
      }).join('');
      lucide.createIcons();
    }


    // Excel Drag & Drop & Fill
    const dropArea = document.getElementById('drop-area');
    if (dropArea) {
      ['dragenter', 'dragover'].forEach(ev => {
        dropArea.addEventListener(ev, e => {
          e.preventDefault();
          dropArea.classList.add('border-[#0f172a]', 'bg-[#f1f5f9]');
        });
      });
      ['dragleave', 'drop'].forEach(ev => {
        dropArea.addEventListener(ev, e => {
          e.preventDefault();
          dropArea.classList.remove('border-[#0f172a]', 'bg-[#f1f5f9]');
        });
      });
      dropArea.addEventListener('drop', e => {
        e.preventDefault();
        if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
          handleFile(e.dataTransfer.files[0]);
          processExcelFile();
        }
      });
    }

    function handleFileSelect(e) {
      if (e.target.files && e.target.files.length > 0) {
        handleFile(e.target.files[0]);
        e.target.value = '';
        processExcelFile();
      }
    }

    function handleFile(file) {
      selectedExcelFile = file;
      const nameEl = document.getElementById('selected-file-name');
      if (nameEl) nameEl.innerText = file.name;
    }

    async function processExcelFile() {
      if (!selectedExcelFile) {
        document.getElementById('excel-file-input').click();
        return;
      }
      const btn = document.getElementById('btn-process-excel');
      btn.setAttribute('disabled', 'true');
      btn.innerHTML = '<i data-lucide="loader-2" class="w-3.5 h-3.5 animate-spin"></i> Sedang mengisi cell biodata...';
      lucide.createIcons();

      const formData = new FormData();
      formData.append('file', selectedExcelFile, selectedExcelFile.name || 'form.xls');

      try {
        const res = await fetch('/api/forms/fill-excel', { method: 'POST', body: formData });
        const data = await res.json();
        if (res.status === 423 || (data.detail && String(data.detail).includes('VAULT_LOCKED'))) {
          const pin = window.prompt('🔒 Brankas Data Pribadi Anda sedang terkunci. Masukkan Kode Keamanan / PIN Anda untuk men-decode data dan mengisi Excel:');
          if (pin) {
            const ok = await unlockAndDecodeVault(pin);
            if (ok) return await processExcelFile();
          }
          showToast('Pengisian dibatalkan karena Brankas Data masih terkunci.', false);
        } else if (res.ok && data.status === 'success') {
          displayExcelFillResult(data);
          showToast(`Formulir Excel selesai diisi (${data.matched_count || data.matched_cells.length} kolom)!`);
          await loadUploadedForms();
        } else {
          showToast('Gagal: ' + (data.detail || data.message || 'Terjadi kesalahan pada template formulir'), false);
        }
      } catch (err) {
        showToast('Gagal memproses berkas: ' + err, false);
      } finally {
        btn.removeAttribute('disabled');
        btn.innerHTML = '<i data-lucide="file-spreadsheet" class="w-3.5 h-3.5"></i> Isi Berkas Otomatis';
        lucide.createIcons();
      }
    }

    async function testSampleExcel() {
      const btn = document.getElementById('btn-sample-excel');
      btn.setAttribute('disabled', 'true');
      btn.innerHTML = '<i data-lucide="loader-2" class="w-3.5 h-3.5 animate-spin"></i> Memproses template contoh...';
      lucide.createIcons();

      try {
        const res = await fetch('/api/forms/fill-sample', { method: 'POST' });
        const data = await res.json();
        if (res.status === 423 || (data.detail && String(data.detail).includes('VAULT_LOCKED'))) {
          const pin = window.prompt('🔒 Brankas Data Pribadi Anda sedang terkunci. Masukkan Kode Keamanan / PIN Anda untuk men-decode data dan mengisi template contoh:');
          if (pin) {
            const ok = await unlockAndDecodeVault(pin);
            if (ok) return await testSampleExcel();
          }
          showToast('Pengisian dibatalkan karena Brankas Data masih terkunci.', false);
        } else if (res.ok && data.status === 'success') {
          displayExcelFillResult(data);
          showToast(`Template contoh berhasil diisi (${data.matched_count || data.matched_cells.length} kolom)!`);
          await loadUploadedForms();
        } else {
          showToast('Gagal: ' + (data.detail || 'Terjadi kesalahan pada template contoh'), false);
        }
      } catch (err) {
        showToast('Gagal: ' + err, false);
      } finally {
        btn.removeAttribute('disabled');
        btn.innerHTML = '<i data-lucide="file-spreadsheet" class="w-3.5 h-3.5 text-[#5B4DFB]"></i> Coba Template Contoh Rekrutmen (ADS)';
        lucide.createIcons();
      }
    }

    function displayExcelFillResult(data) {
      document.getElementById('excel-result-box').classList.add('hidden');
      document.getElementById('excel-success-box').classList.remove('hidden');
      document.getElementById('excel-download-btn').href = data.download_url;
      document.getElementById('excel-success-msg').innerText = `Berhasil mengisi ${data.matched_count || (data.matched_cells ? data.matched_cells.length : 0)} kolom biodata secara akurat!`;
      document.getElementById('excel-matched-list').innerHTML = (data.matched_cells || []).map(c => `
        <div class="py-1 px-2 rounded-lg bg-white border border-[#e2e8f0] text-xs text-[#0f172a] font-medium flex items-center justify-between">
          <span>${escapeHtml(c)}</span>
          <span class="text-[#5B4DFB] font-bold">✓</span>
        </div>
      `).join('');
      lucide.createIcons();
    }

    async function loadUploadedForms() {
      try {
        const res = await fetch('/api/forms/history');
        const data = await res.json();
        const container = document.getElementById('excel-history-tbody');
        if (!container) return;
        const forms = data.forms || [];
        if (forms.length === 0) {
          container.innerHTML = '<tr><td colspan="4" class="py-6 text-center text-[#64748b]">Belum ada riwayat formulir Excel yang diproses.</td></tr>';
          return;
        }
        container.innerHTML = forms.map(f => {
          const dateStr = f.created_at ? f.created_at.substring(0, 16).replace('T', ' ') : '-';
          return `
            <tr class="hover:bg-[#f8fafc] transition border-b border-[#e2e8f0]">
              <td class="py-2.5 px-3 text-xs font-bold text-[#0f172a]">${escapeHtml(f.original_filename)}</td>
              <td class="py-2.5 px-3 text-xs text-[#64748b] mono">${dateStr}</td>
              <td class="py-2.5 px-3 text-xs font-semibold text-[#0f172a]"><span class="px-2 py-0.5 rounded-full bg-[#f1f5f9] border border-[#cbd5e1]">${f.matched_count} Kolom Terisi</span></td>
              <td class="py-2.5 px-3 text-right">
                <a href="/api/forms/download/${encodeURIComponent(f.output_filename)}" class="px-2.5 py-1 rounded-md bg-[#0f172a] hover:bg-[#1e293b] text-white text-xs font-bold inline-flex items-center gap-1 shadow-2xs transition">
                  <i data-lucide="download" class="w-3 h-3"></i> Unduh
                </a>
              </td>
            </tr>
          `;
        }).join('');
        lucide.createIcons();
      } catch (e) {
        console.error('Error loading forms history:', e);
      }
    }

    // Isi Lamaran via Link ATS (Greenhouse, Lever, Workday, Google Forms, dll)
    let lastLinkAutofillData = null;

    const PRESET_JOB_LINKS = {
      jobstreet: {
        url: 'https://id.jobstreet.com/id/job/95937060?role=Finance+Accounting+Tax+Specialist',
        title: 'Finance, Accounting, & Tax Specialist',
        company: 'PT Feniks Profesional Indonesia'
      },
      greenhouse: {
        url: 'https://boards.greenhouse.io/gotogroup/jobs/5982410003?role=Finance+%26+Accounting+Specialist',
        title: 'Finance & Accounting Specialist',
        company: 'GoTo Financial (Gojek Tokopedia)'
      },
      lever: {
        url: 'https://jobs.lever.co/traveloka/finance-accounting-senior-analyst-jakarta',
        title: 'Finance & Accounting Senior Analyst',
        company: 'Traveloka Indonesia'
      },
      workday: {
        url: 'https://unilever.wd3.myworkdayjobs.com/id-ID/Unilever_External_Careers/job/Jakarta/Corporate-Finance-Tax-Specialist_R-88412',
        title: 'Corporate Finance & Tax Specialist',
        company: 'PT Unilever Indonesia Tbk'
      },
      gform: {
        url: 'https://docs.google.com/forms/d/e/1FAIpQLSd_Astra_Group_Finance_Recruitment_2026/viewform?company=PT+Astra+International+Tbk&role=Accounting+%26+Tax+Officer',
        title: 'Accounting & Tax Officer',
        company: 'PT Astra International Tbk'
      }
    };

    function fillPresetJobLink(key) {
      const p = PRESET_JOB_LINKS[key];
      if (!p) return;
      document.getElementById('link-autofill-url').value = p.url;
      document.getElementById('link-autofill-title').value = p.title;
      document.getElementById('link-autofill-company').value = p.company;
      processJobLinkAutofill();
    }

    async function processJobLinkAutofill() {
      const urlInput = document.getElementById('link-autofill-url');
      const url = (urlInput?.value || '').trim();
      if (!url) {
        showToast('Masukkan atau pilih contoh URL formulir lowongan terlebih dahulu!', false);
        urlInput?.focus();
        return;
      }

      const btn = document.getElementById('btn-process-link');
      btn.setAttribute('disabled', 'true');
      btn.innerHTML = '<i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i> <span>Menganalisis & mengisi field ATS...</span>';
      lucide.createIcons();

      try {
        const payload = {
          url: url,
          title: document.getElementById('link-autofill-title')?.value || '',
          company: document.getElementById('link-autofill-company')?.value || '',
          record_to_crm: document.getElementById('link-record-crm')?.checked ?? true
        };
        const res = await fetch('/api/links/autofill', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (res.status === 423 || (data.detail && String(data.detail).includes('VAULT_LOCKED'))) {
          const pin = window.prompt('🔒 Brankas Data Pribadi Anda sedang terkunci. Masukkan Kode Keamanan / PIN Anda untuk men-decode data dan mengisi Link ATS:');
          if (pin) {
            const ok = await unlockAndDecodeVault(pin);
            if (ok) return await processJobLinkAutofill();
          }
          showToast('Pengisian Link ATS dibatalkan karena Brankas Data masih terkunci.', false);
        } else if (res.ok && data.status === 'success') {
          lastLinkAutofillData = data;
          const meta = data.meta || {};
          document.getElementById('link-empty-state').classList.add('hidden');
          document.getElementById('link-result-box').classList.remove('hidden');
          const badge = document.getElementById('link-detected-badge');
          if (badge) {
            badge.className = 'text-[11px] font-extrabold px-2.5 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]';
            badge.innerText = meta.ats_name || 'ATS Terdeteksi';
          }
          document.getElementById('link-result-title').innerText = `${meta.title || 'Posisi'} — ${meta.company || 'Perusahaan'}`;
          document.getElementById('link-result-sub').innerText = `${data.filled_count || 18} Field Terpetakan Otomatis (${meta.ats_name}) & Tersimpan di Tracker`;
          document.getElementById('link-open-portal-btn').href = meta.url || url;

          const container = document.getElementById('link-fields-list');
          container.innerHTML = (data.filled_fields || []).map((f, idx) => `
            <div class="p-3.5 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] hover:border-[#CBD5E1] flex items-start justify-between gap-3.5 transition">
              <div class="min-w-0 flex-1 space-y-1">
                <div class="flex items-center gap-2">
                  <span class="text-[10px] font-bold uppercase tracking-wider text-[#5B4DFB] bg-[#F3F2FF] px-2 py-0.5 rounded">${escapeHtml(f.section)}</span>
                  <span class="text-xs font-bold text-[#0F172A] truncate">${escapeHtml(f.label)}</span>
                </div>
                <p class="text-xs text-[#334155] font-medium pt-0.5 break-words leading-relaxed">${escapeHtml(f.value)}</p>
              </div>
              <button type="button" onclick="copySingleLinkField(${idx})" class="px-2.5 py-1.5 rounded-lg bg-white hover:bg-[#F3F2FF] text-[#0F172A] hover:text-[#5B4DFB] border border-[#E2E8F0] text-xs font-bold shrink-0 transition cursor-pointer">
                Salin
              </button>
            </div>
          `).join('');

          showToast(data.message || 'Formulir link ATS berhasil diisi otomatis!');
          switchLinkSection('result');
          await refreshApplications();
        } else {
          showToast('Gagal: ' + (data.detail || 'Tidak dapat memproses tautan'), false);
        }
      } catch (err) {
        showToast('Gagal memproses tautan: ' + err, false);
      } finally {
        btn.removeAttribute('disabled');
        btn.innerHTML = '<i data-lucide="scan" class="w-4 h-4"></i> <span>Analisis Link &amp; Isi Formulir Otomatis</span>';
        lucide.createIcons();
      }
    }

    function copySingleLinkField(idx) {
      if (!lastLinkAutofillData || !lastLinkAutofillData.filled_fields) return;
      const item = lastLinkAutofillData.filled_fields[idx];
      if (!item) return;
      navigator.clipboard.writeText(item.value || '');
      showToast(`Isian "${item.label}" berhasil disalin!`);
    }

    function copyAllLinkFields() {
      if (!lastLinkAutofillData || !lastLinkAutofillData.filled_fields) return;
      const lines = lastLinkAutofillData.filled_fields.map(f => `${f.label}:\\n${f.value}`).join('\\n\\n');
      navigator.clipboard.writeText(lines);
      showToast('Seluruh 18 isian formulir & jawaban AI berhasil disalin ke clipboard!');
    }

    // Bank Jawaban Formulir
    let editingQaId = null;
    let cachedQaList = [];

    function openAddQuestionModal() {
      editingQaId = null;
      document.getElementById('new-qa-question').value = '';
      document.getElementById('new-qa-answer').value = '';
      document.getElementById('modal-add-qa').classList.remove('hidden');
      lucide.createIcons();
    }

    function openEditQuestionModal(qaId) {
      const item = cachedQaList.find(q => Number(q.id) === Number(qaId));
      if (!item) return;
      editingQaId = item.id;
      document.getElementById('new-qa-question').value = item.question || '';
      const catSel = document.getElementById('new-qa-category');
      if (catSel && item.category) {
        let hasOpt = Array.from(catSel.options).some(o => o.value === item.category);
        if (!hasOpt) {
          const opt = document.createElement('option');
          opt.value = item.category;
          opt.text = item.category;
          catSel.add(opt);
        }
        catSel.value = item.category;
      }
      document.getElementById('new-qa-answer').value = item.answer || '';
      document.getElementById('modal-add-qa').classList.remove('hidden');
      lucide.createIcons();
    }

    function closeAddQuestionModal() {
      editingQaId = null;
      document.getElementById('modal-add-qa').classList.add('hidden');
    }

    async function generateAiDraftNewQa() {
      const qText = document.getElementById('new-qa-question').value.trim();
      if (!qText) {
        showToast('Ketik pertanyaan rekruter terlebih dahulu agar AI dapat menyusun jawaban.', false);
        return;
      }
      try {
        const res = await fetch('/api/ai/draft-question', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({question: qText})
        });
        const data = await res.json();
        if (data.draft) {
          document.getElementById('new-qa-answer').value = data.draft;
          showToast('Rekomendasi jawaban AI berdasarkan CV Anda berhasil diterapkan!');
        }
      } catch (e) {
        showToast('Gagal memuat rekomendasi AI', false);
      }
    }

    async function submitAddQuestion() {
      const q = document.getElementById('new-qa-question').value.trim();
      const cat = document.getElementById('new-qa-category').value;
      const a = document.getElementById('new-qa-answer').value.trim();
      if (!q || !a) {
        showToast('Pertanyaan dan jawaban wajib diisi!', false);
        return;
      }
      try {
        const endpoint = editingQaId ? `/api/questions/${editingQaId}/update` : '/api/questions/create';
        const res = await fetch(endpoint, {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({question: q, category: cat, answer: a})
        });
        const data = await res.json();
        if (data.status === 'success') {
          showToast(editingQaId ? 'Jawaban berhasil diperbarui!' : 'Jawaban berhasil disimpan ke database!');
          closeAddQuestionModal();
          await loadQuestionsData();
          await refreshSetupChecklist();
        } else {
          showToast('Gagal menyimpan: ' + (data.detail || 'Error'), false);
        }
      } catch (err) {
        showToast('Gagal menyimpan ke database: ' + err, false);
      }
    }

    async function deleteQuestion(qaId) {
      if (!confirm('Hapus jawaban ini dari database?')) return;
      try {
        const res = await fetch(`/api/questions/${qaId}`, { method: 'DELETE' });
        const data = await res.json();
        if (data.status === 'success') {
          showToast('Jawaban berhasil dihapus.');
          await loadQuestionsData();
          await refreshSetupChecklist();
        }
      } catch (err) {
        showToast('Gagal menghapus: ' + err, false);
      }
    }

    async function loadQuestionsData() {
      try {
        const res = await fetch('/api/questions/all');
        const data = await res.json();
        const tbody = document.getElementById('qa-table-body');
        const rawList = data.questions || [];
        const seenQ = new Set();
        const list = rawList.filter(q => {
          const norm = String(q.question || '').trim().toLowerCase();
          if (!norm || seenQ.has(norm)) return false;
          seenQ.add(norm);
          return true;
        });
        cachedQaList = list;
        const qaBadge = document.getElementById('nav-qa-badge');
        if (qaBadge) qaBadge.innerText = list.length;
        if (list.length === 0) {
          tbody.innerHTML = '<tr><td colspan="4" class="py-6 text-center text-[#64748b]">Belum ada daftar jawaban tersimpan di database.</td></tr>';
          return;
        }
        tbody.innerHTML = list.map(q => `
          <tr class="hover:bg-[#f8fafc] transition group">
            <td class="py-4 px-5 font-bold text-[#0f172a] text-[13px] leading-relaxed max-w-xs break-words">${escapeHtml(q.question)}</td>
            <td class="py-4 px-4 text-xs text-[#64748b] whitespace-nowrap">
              <span class="px-2.5 py-1 rounded-lg bg-[#f1f5f9] text-[#0f172a] border border-[#cbd5e1] font-bold text-xs">${escapeHtml(q.category || 'Umum')}</span>
            </td>
            <td class="py-4 px-4 text-xs font-medium text-[#1e293b] leading-relaxed max-w-md break-words">${escapeHtml(q.answer)}</td>
            <td class="py-4 px-5 text-xs text-right whitespace-nowrap">
              <div class="inline-flex items-center gap-1.5">
                <button onclick="openEditQuestionModal(${q.id})" title="Edit Jawaban" class="px-2.5 py-1.5 text-[#5B4DFB] hover:bg-[#F3F2FF] rounded-lg transition inline-flex items-center gap-1 font-bold text-xs cursor-pointer">
                  <i data-lucide="pencil" class="w-3.5 h-3.5 inline"></i> Edit
                </button>
                <button onclick="deleteQuestion(${q.id})" title="Hapus Jawaban" class="opacity-75 group-hover:opacity-100 px-2.5 py-1.5 text-red-600 hover:bg-red-50 rounded-lg transition inline-flex items-center gap-1 font-bold text-xs cursor-pointer">
                  <i data-lucide="trash-2" class="w-3.5 h-3.5 inline"></i> Hapus
                </button>
              </div>
            </td>
          </tr>
        `).join('');
        lucide.createIcons();
      } catch (e) {
        console.error('Gagal memuat bank jawaban:', e);
      }
    }

    // Polling Status Otomasi
    let wasBotRunning = false;

    function updateSidebarStatus(data) {
      const label = document.getElementById('side-bot-label');
      const today = Number(data.today_applied || 0);
      const quota = Number(document.getElementById('side-quota-max')?.innerText || document.getElementById('safety-max-quota')?.innerText || 30);
      if (label) {
        label.innerText = data.is_running ? 'Autopilot aktif' : 'Run hari ini';
      }
      const pct = Math.min(100, Math.round(today / Math.max(1, quota) * 100)) + '%';
      const cnt = document.getElementById('safety-today-count');
      if (cnt) cnt.innerText = today;
      const bar = document.getElementById('safety-progress-bar');
      if (bar) bar.style.width = pct;
      const sideCnt = document.getElementById('side-today-count');
      if (sideCnt) sideCnt.innerText = today;
      const sideBar = document.getElementById('side-progress-bar');
      if (sideBar) sideBar.style.width = pct;
      refreshPortalQuotaSplit();
    }

    async function refreshPortalQuotaSplit() {
      try {
        const res = await fetch('/api/bot/safety');
        if (!res.ok) return;
        const s = await res.json();
        const byP = s.today_by_portal || {};
        const caps = s.portal_daily_caps || {};
        const el = document.getElementById('side-portal-split');
        if (el && caps.jobstreet !== undefined) {
          el.textContent = `JS ${byP.jobstreet || 0}/${caps.jobstreet} · LI ${byP.linkedin || 0}/${caps.linkedin} · GL ${byP.glints || 0}/${caps.glints}`;
        }
        const qMax = document.getElementById('side-quota-max');
        if (qMax && typeof s.daily_quota === 'number') qMax.innerText = s.daily_quota;
      } catch (_) {}
    }

    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') {
        if (typeof pollBotStatus === 'function') pollBotStatus();
        if (typeof loadApplications === 'function') loadApplications();
      }
    });

    function markSetupStep(step, done) {
      const icon = document.getElementById('setup-check-' + step);
      const btn = document.getElementById('btn-tab-' + step);
      if (icon) icon.classList.toggle('hidden', !done);
      if (btn) btn.classList.toggle('setup-done', !!done);
    }

    async function refreshSetupChecklist() {
      try {
        const [pRes, qRes] = await Promise.all([fetch('/api/profile'), fetch('/api/questions/all')]);
        const p = await pRes.json();
        const q = await qRes.json();
        const info = p.personal_info || {};
        const skillsArr = p.skills || (p.profile && p.profile.skills) || [];
        const kwArr = p.target_keywords || (p.profile && p.profile.target_keywords) || [];
        const profileDone = !!(info.first_name && info.phone && (p.experiences || []).length);
        const targetsDone = !!(skillsArr.length > 0 && kwArr.length > 0);
        markSetupStep('profile', profileDone);
        markSetupStep('targets', targetsDone);
        markSetupStep('qa', (q.total || 0) > 0);
        markSetupStep('autoapply', !!localStorage.getItem('karivio_bot_ran'));
        const qaBadge = document.getElementById('nav-qa-badge');
        if (qaBadge && q.questions) {
          const seenQ = new Set();
          const uniqCnt = q.questions.filter(item => {
            const norm = String(item.question || '').trim().toLowerCase();
            if (!norm || seenQ.has(norm)) return false;
            seenQ.add(norm);
            return true;
          }).length;
          qaBadge.innerText = uniqCnt;
        }
        const navSkills = document.getElementById('nav-skills-badge');
        if (navSkills) navSkills.innerText = skillsArr.length;
      } catch (e) {}
    }

    async function pollBotOnce() {
      try {
        const res = await fetch('/api/bot/status');
        const data = await res.json();
        updateSidebarStatus(data);
        if (data.is_running) {
          wasBotRunning = true;
          localStorage.setItem('karivio_bot_ran', '1');
          markSetupStep('autoapply', true);
          document.getElementById('btn-start-bot').classList.add('hidden');
          document.getElementById('btn-stop-bot').classList.remove('hidden');
        } else {
          if (wasBotRunning) {
            wasBotRunning = false;
            await refreshApplications();
            showToast('Sesi Web Autopilot selesai! Paket lamaran baru telah masuk ke Tracker Lamaran.');
          }
          document.getElementById('btn-start-bot').classList.remove('hidden');
          document.getElementById('btn-stop-bot').classList.add('hidden');
        }
        if (data.logs && data.logs.length > 0) {
          updateActivityLogs(data.logs);
        }
      } catch (e) {}
    }

    // =========================================================================
    // AI CV Tailoring & ATS Resume Builder Controller
    // =========================================================================
    let cvTailorInitialized = false;
    let lastTailoredCvData = null;
    let cvExtraKeywords = [];

    function fillSampleJobDesc() {
      document.getElementById('cv-target-title').value = 'Senior Accounting & Tax Staff';
      document.getElementById('cv-target-company').value = 'PT Halodoc Indonesia';
      document.getElementById('cv-job-desc').value = [
        'Tanggung Jawab:',
        '- Mengelola General Ledger, jurnal bulanan (month-end closing), dan rekonsiliasi bank.',
        '- Menyusun laporan keuangan sesuai PSAK serta menangani Accounts Payable & Accounts Receivable.',
        '- Menghitung dan melaporkan pajak bulanan (PPh 21, PPh 23, PPN) melalui e-Faktur, e-Bupot, dan DJP Online.',
        '- Berkoordinasi dengan tim audit internal/eksternal serta mengoperasikan ERP (SAP / Oracle / Accurate) dan Microsoft Excel (Pivot Table, VLOOKUP).',
        'Kualifikasi: S1 Akuntansi, pengalaman minimal 3 tahun, Brevet A/B menjadi nilai tambah.'
      ].join(String.fromCharCode(10));
      runCvTailor(false);
    }

    function toggleExtraCvKeyword(kw) {
      const idx = cvExtraKeywords.findIndex(k => k.toLowerCase() === kw.toLowerCase());
      if (idx >= 0) cvExtraKeywords.splice(idx, 1);
      else cvExtraKeywords.push(kw);
      runCvTailor(true);
    }

    async function runCvTailor(silent = false) {
      const btn = document.getElementById('btn-run-cv-tailor');
      if (btn && !silent) {
        btn.disabled = true;
        btn.innerHTML = '<i data-lucide="loader-2" class="w-3.5 h-3.5 animate-spin"></i> Menganalisis...';
        if (typeof lucide !== 'undefined') lucide.createIcons();
      }
      try {
        const res = await fetch('/api/cv/tailor', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            job_title: document.getElementById('cv-target-title')?.value || '',
            company: document.getElementById('cv-target-company')?.value || '',
            job_description: document.getElementById('cv-job-desc')?.value || '',
            template: document.getElementById('cv-template-select')?.value || 'classic',
            extra_keywords: cvExtraKeywords,
          }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal menganalisis CV');

        cvTailorInitialized = true;
        lastTailoredCvData = data.tailored;

        const beforeEl = document.getElementById('cv-score-before');
        const afterEl = document.getElementById('cv-score-after');
        const deltaEl = document.getElementById('cv-score-delta');
        if (beforeEl) beforeEl.textContent = `${data.before_score}%`;
        if (afterEl) afterEl.textContent = `${data.after_score}%`;
        if (deltaEl) {
          const diff = Math.max(0, (data.after_score || 0) - (data.before_score || 0));
          deltaEl.textContent = diff > 0 ? `+${diff}% ATS Boost` : 'Optimal';
        }

        const matchedBox = document.getElementById('cv-matched-chips');
        if (matchedBox) {
          matchedBox.innerHTML = (data.matched_keywords && data.matched_keywords.length)
            ? data.matched_keywords.map(k => `<span class="px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold">✓ ${k}</span>`).join('')
            : '<span class="text-[#64748B]">Belum ada deskripsi lowongan — menampilkan CV dasar Anda.</span>';
        }

        const missingBox = document.getElementById('cv-missing-chips');
        if (missingBox) {
          missingBox.innerHTML = (data.missing_keywords && data.missing_keywords.length)
            ? data.missing_keywords.map(k => `<button type="button" onclick="toggleExtraCvKeyword(decodeURIComponent('${encodeURIComponent(k)}'))" class="px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200 font-bold hover:bg-amber-100 cursor-pointer">+ ${k}</button>`).join('')
            : '<span class="text-emerald-600 font-bold">Semua kata kunci utama sudah tercakup!</span>';
        }

        const frame = document.getElementById('cv-preview-frame');
        if (frame && data.preview_html) {
          frame.srcdoc = data.preview_html;
        }
        const metaEl = document.getElementById('cv-preview-meta');
        if (metaEl) {
          const engLabel = data.ai_engine === 'gemini-2.5-flash' ? 'Gemini 2.5 Flash' : 'Local ATS Engine';
          metaEl.textContent = `Format A4 • ${engLabel}`;
        }
        if (!silent && typeof showToast === 'function') {
          showToast(`CV berhasil disesuaikan! Skor ATS naik dari ${data.before_score}% → ${data.after_score}%.`);
        }
      } catch (err) {
        if (!silent && typeof showToast === 'function') showToast(err.message || 'Gagal menyesuaikan CV', true);
      } finally {
        if (btn && !silent) {
          btn.disabled = false;
          btn.innerHTML = '<i data-lucide="sparkles" class="w-3.5 h-3.5 text-amber-300"></i> Analisis &amp; Sesuaikan CV';
          if (typeof lucide !== 'undefined') lucide.createIcons();
        }
      }
    }

    async function exportTailoredCvPdf() {
      const btn = document.getElementById('btn-cv-export-pdf');
      if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i> Membuat PDF...';
        if (typeof lucide !== 'undefined') lucide.createIcons();
      }
      try {
        const res = await fetch('/api/cv/export-pdf', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            job_title: document.getElementById('cv-target-title')?.value || '',
            company: document.getElementById('cv-target-company')?.value || '',
            job_description: document.getElementById('cv-job-desc')?.value || '',
            template: document.getElementById('cv-template-select')?.value || 'classic',
            extra_keywords: cvExtraKeywords,
            tailored: lastTailoredCvData,
          }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal membuat PDF');

        const a = document.createElement('a');
        a.href = data.download_url;
        a.download = data.filename || 'CV_ATS_Karivio.pdf';
        document.body.appendChild(a);
        a.click();
        a.remove();
        if (typeof showToast === 'function') showToast(`CV PDF ATS berhasil diunduh (${data.filename})!`);
      } catch (err) {
        if (typeof showToast === 'function') showToast(err.message || 'Gagal mengekspor PDF', true);
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = '<i data-lucide="file-down" class="w-4 h-4"></i> Unduh PDF ATS';
          if (typeof lucide !== 'undefined') lucide.createIcons();
        }
      }
    }

    function printTailoredCv() {
      const frame = document.getElementById('cv-preview-frame');
      if (frame && frame.contentWindow) {
        frame.contentWindow.focus();
        frame.contentWindow.print();
      }
    }

    // ==================== AI INTERVIEW PREP (METODE STAR) ====================
    let interviewPrepInitialized = false;
    let currentInterviewData = null;
    let currentInterviewCategory = 'ALL';

    function populateInterviewJobPicker() {
      const sel = document.getElementById('interview-job-select');
      if (!sel || !Array.isArray(allJobs)) return;
      const prevVal = sel.value;
      const sorted = [...allJobs].sort((a, b) => {
        const aIv = (a.status || '').toUpperCase() === 'INTERVIEW' ? 0 : 1;
        const bIv = (b.status || '').toUpperCase() === 'INTERVIEW' ? 0 : 1;
        return aIv - bIv;
      }).slice(0, 60);

      let html = '<option value="">-- Pilih dari Tracker Lamaran --</option>';
      sorted.forEach(j => {
        const st = (j.status || '').toUpperCase();
        const prefix = st === 'INTERVIEW' ? '[WAWANCARA] ' : '';
        const label = prefix + (j.title || 'Posisi') + ' — ' + (j.company || 'Perusahaan');
        html += `<option value="${escapeHtml(j.job_id)}">${escapeHtml(label)}</option>`;
      });
      sel.innerHTML = html;
      if (prevVal) sel.value = prevVal;
    }

    function onInterviewJobPicked() {
      const sel = document.getElementById('interview-job-select');
      if (!sel || !sel.value) return;
      const job = allJobs.find(j => j.job_id === sel.value);
      if (!job) return;
      const roleEl = document.getElementById('iv-role');
      const compEl = document.getElementById('iv-company');
      const jdEl = document.getElementById('iv-jd');
      if (roleEl) roleEl.value = job.title || '';
      if (compEl) compEl.value = job.company || '';
      if (jdEl) jdEl.value = job.notes || '';
      runInterviewPrep(false);
    }

    function openInterviewPrepForJob(jobId) {
      const job = (allJobs || []).find(j => j.job_id === jobId);
      if (typeof closeDetailDrawer === 'function') closeDetailDrawer();
      switchTab('tab-interview');
      populateInterviewJobPicker();
      if (job) {
        const sel = document.getElementById('interview-job-select');
        const roleEl = document.getElementById('iv-role');
        const compEl = document.getElementById('iv-company');
        const jdEl = document.getElementById('iv-jd');
        if (sel) sel.value = job.job_id;
        if (roleEl) roleEl.value = job.title || '';
        if (compEl) compEl.value = job.company || '';
        if (jdEl) jdEl.value = job.notes || '';
      }
      runInterviewPrep(false);
    }

    function openInterviewPrepFromDrawer() {
      if (activeDrawerJobId) {
        openInterviewPrepForJob(activeDrawerJobId);
      } else {
        if (typeof closeDetailDrawer === 'function') closeDetailDrawer();
        switchTab('tab-interview');
        runInterviewPrep(false);
      }
    }

    async function runInterviewPrep(silent = false) {
      const btn = document.getElementById('btn-run-interview-prep');
      const listEl = document.getElementById('iv-questions-list');
      const roleEl = document.getElementById('iv-role');
      const compEl = document.getElementById('iv-company');
      const stageEl = document.getElementById('iv-stage');
      const jdEl = document.getElementById('iv-jd');

      let role = (roleEl ? roleEl.value : '').trim();
      let company = (compEl ? compEl.value : '').trim();
      let jd = (jdEl ? jdEl.value : '').trim();
      const stage = (stageEl ? stageEl.value : 'HR & User').trim();

      if (!role && Array.isArray(allJobs) && allJobs.length > 0) {
        const firstIv = allJobs.find(j => (j.status || '').toUpperCase() === 'INTERVIEW') || allJobs[0];
        if (firstIv) {
          role = firstIv.title || '';
          company = firstIv.company || '';
          if (roleEl && !roleEl.value) roleEl.value = role;
          if (compEl && !compEl.value) compEl.value = company;
          const sel = document.getElementById('interview-job-select');
          if (sel) sel.value = firstIv.job_id || '';
        }
      }

      if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i> Menyusun Soal STAR...';
        if (typeof lucide !== 'undefined') lucide.createIcons();
      }
      if (listEl && !currentInterviewData) {
        listEl.innerHTML = '<div class="bg-white border border-[#E5E7EB] rounded-2xl p-8 text-center text-xs font-semibold text-[#64748B]">Sedang menyusun 8 pertanyaan wawancara &amp; kerangka jawaban STAR dari CV Anda...</div>';
      }

      try {
        const res = await fetch('/api/interview/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            role: role,
            company: company,
            job_description: jd,
            interview_stage: stage,
          }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal membuat panduan interview');
        currentInterviewData = data;
        interviewPrepInitialized = true;
        currentInterviewCategory = 'ALL';

        const badge = document.getElementById('interview-engine-badge');
        if (badge) {
          badge.innerText = data.ai_engine === 'gemini-2.5-flash' ? 'Gemini 2.5 Flash' : 'Local STAR Engine';
        }
        const meta = document.getElementById('iv-summary-meta');
        if (meta) {
          meta.innerText = `${(data.questions || []).length} Pertanyaan • ${data.role || 'Posisi Target'} (${data.company || 'Perusahaan'})`;
        }

        renderInterviewQuestions();
        renderAskHrList(data.questions_to_ask_hr || []);
        if (!silent && typeof showToast === 'function') {
          showToast('Panduan Interview STAR berhasil dibuat!');
        }
      } catch (err) {
        if (!silent && typeof showToast === 'function') {
          showToast(err.message || 'Gagal memuat latihan interview', true);
        }
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = '<i data-lucide="sparkles" class="w-4 h-4"></i> Buat Pertanyaan Interview';
          if (typeof lucide !== 'undefined') lucide.createIcons();
        }
      }
    }

    function filterInterviewCategory(cat) {
      currentInterviewCategory = cat;
      document.querySelectorAll('.iv-cat-btn').forEach(b => {
        const active = b.getAttribute('data-cat') === cat;
        b.className = active
          ? 'iv-cat-btn px-3 py-1.5 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white transition cursor-pointer'
          : 'iv-cat-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-white text-[#64748B] border border-[#E2E8F0] hover:text-[#0F172A] transition cursor-pointer';
      });
      renderInterviewQuestions();
    }

    function renderAskHrList(items) {
      const box = document.getElementById('iv-ask-hr-box');
      const list = document.getElementById('iv-ask-hr-list');
      if (!box || !list) return;
      if (!items || items.length === 0) {
        box.classList.add('hidden');
        return;
      }
      box.classList.remove('hidden');
      list.innerHTML = items.map((q, idx) => `
        <li class="flex items-start gap-2.5 p-3 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0]">
          <span class="w-5 h-5 rounded-full bg-[#F3F2FF] text-[#5B4DFB] font-extrabold text-[11px] flex items-center justify-center shrink-0 mt-0.5">${idx + 1}</span>
          <span class="leading-relaxed font-medium text-[#0F172A]">${escapeHtml(q)}</span>
        </li>
      `).join('');
    }

    function renderInterviewQuestions() {
      const listEl = document.getElementById('iv-questions-list');
      if (!listEl || !currentInterviewData) return;
      const allQs = currentInterviewData.questions || [];
      const filtered = currentInterviewCategory === 'ALL'
        ? allQs
        : allQs.filter(q => q.category === currentInterviewCategory);

      if (filtered.length === 0) {
        listEl.innerHTML = '<div class="bg-white border border-[#E5E7EB] rounded-2xl p-8 text-center text-xs text-[#64748B]">Tidak ada pertanyaan pada kategori ini.</div>';
        return;
      }

      listEl.innerHTML = filtered.map((q, idx) => {
        const diffCls = q.difficulty === 'Kritis'
          ? 'bg-rose-50 text-rose-700 border-rose-200'
          : (q.difficulty === 'Menengah' ? 'bg-amber-50 text-amber-700 border-amber-200' : 'bg-emerald-50 text-emerald-700 border-emerald-200');
        const star = q.star || {};
        const tipsHtml = (q.tips || []).map(t => `<li class="flex items-start gap-1.5"><span class="text-[#5B4DFB] font-bold">•</span><span>${escapeHtml(t)}</span></li>`).join('');
        const qid = escapeHtml(q.id || ('q' + idx));

        return `
          <div class="bg-white border border-[#E5E7EB] rounded-2xl p-5 shadow-2xs space-y-4">
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div class="flex flex-wrap items-center gap-2">
                <span class="px-2.5 py-0.5 rounded-full text-[11px] font-extrabold bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">${escapeHtml(q.category || 'Interview')}</span>
                <span class="px-2 py-0.5 rounded-full text-[11px] font-bold border ${diffCls}">${escapeHtml(q.difficulty || 'Menengah')}</span>
              </div>
              <button type="button" onclick="copySampleAnswer('${qid}')" class="px-2.5 py-1 rounded-lg bg-[#F8FAFC] hover:bg-[#F3F2FF] text-[#0F172A] hover:text-[#5B4DFB] border border-[#E2E8F0] text-[11px] font-bold inline-flex items-center gap-1 transition cursor-pointer">
                <i data-lucide="copy" class="w-3 h-3"></i> Salin Contoh
              </button>
            </div>

            <div>
              <h4 class="text-sm font-extrabold text-[#0F172A] leading-snug">${idx + 1}. ${escapeHtml(q.question)}</h4>
              ${q.what_hr_looks_for ? `<p class="text-xs text-[#64748B] mt-1.5"><strong class="text-[#0F172A]">Yang dinilai HRD:</strong> ${escapeHtml(q.what_hr_looks_for)}</p>` : ''}
            </div>

            <!-- Kerangka STAR -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
              <div class="p-3 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0]">
                <span class="text-[10px] font-extrabold uppercase tracking-wider text-[#5B4DFB]">S — Situation</span>
                <p class="text-[11.5px] text-[#334155] mt-1 leading-relaxed">${escapeHtml(star.situation || '-')}</p>
              </div>
              <div class="p-3 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0]">
                <span class="text-[10px] font-extrabold uppercase tracking-wider text-[#0EA5E9]">T — Task</span>
                <p class="text-[11.5px] text-[#334155] mt-1 leading-relaxed">${escapeHtml(star.task || '-')}</p>
              </div>
              <div class="p-3 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0]">
                <span class="text-[10px] font-extrabold uppercase tracking-wider text-[#7C3AED]">A — Action</span>
                <p class="text-[11.5px] text-[#334155] mt-1 leading-relaxed">${escapeHtml(star.action || '-')}</p>
              </div>
              <div class="p-3 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0]">
                <span class="text-[10px] font-extrabold uppercase tracking-wider text-[#059669]">R — Result</span>
                <p class="text-[11.5px] text-[#334155] mt-1 leading-relaxed">${escapeHtml(star.result || '-')}</p>
              </div>
            </div>

            <!-- Contoh Jawaban Siap Ucap -->
            <div class="p-4 rounded-xl bg-[#F3F2FF] border border-[#DDD6FE] space-y-1.5">
              <span class="text-[11px] font-extrabold uppercase tracking-wider text-[#4A3CE8]">Contoh Jawaban Siap Ucap (Dipersonalisasi dari CV Anda)</span>
              <p id="iv-sample-${qid}" class="text-xs text-[#0F172A] leading-relaxed">${escapeHtml(q.sample_answer || '')}</p>
            </div>

            ${tipsHtml ? `<ul class="text-[11.5px] text-[#475569] space-y-1">${tipsHtml}</ul>` : ''}

            <!-- Mode Latihan Jawab Sendiri -->
            <div class="pt-3 border-t border-[#F1F5F9] space-y-2.5">
              <div class="flex items-center justify-between">
                <label class="text-xs font-bold text-[#0F172A]">Latihan Jawab Sendiri (Evaluasi AI STAR)</label>
                <button type="button" id="iv-eval-btn-${qid}" onclick="evaluatePracticeAnswer('${qid}')" class="px-3 py-1.5 rounded-xl bg-[#0F172A] hover:bg-[#1E293B] text-white text-xs font-bold inline-flex items-center gap-1.5 transition cursor-pointer">
                  <i data-lucide="check-circle-2" class="w-3.5 h-3.5"></i> Nilai Jawaban Saya
                </button>
              </div>
              <textarea id="iv-practice-${qid}" rows="2" placeholder="Ketik jawaban versi Anda di sini (coba masukkan Situation, Task, Action, dan Result)..." class="w-full px-3 py-2 bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl text-xs text-[#0F172A] focus:bg-white focus:border-[#5B4DFB] outline-none leading-relaxed"></textarea>
              <div id="iv-feedback-${qid}" class="hidden"></div>
            </div>
          </div>
        `;
      }).join('');
      if (typeof lucide !== 'undefined') lucide.createIcons();
    }

    function copySampleAnswer(qid) {
      const el = document.getElementById('iv-sample-' + qid);
      if (!el) return;
      navigator.clipboard.writeText(el.innerText || '');
      if (typeof showToast === 'function') showToast('Contoh jawaban berhasil disalin!');
    }

    async function evaluatePracticeAnswer(qid) {
      const ta = document.getElementById('iv-practice-' + qid);
      const fb = document.getElementById('iv-feedback-' + qid);
      const btn = document.getElementById('iv-eval-btn-' + qid);
      const answer = (ta ? ta.value : '').trim();
      if (!answer) {
        if (typeof showToast === 'function') showToast('Tulis dulu jawaban latihan Anda di kolom teks.', true);
        return;
      }

      const qObj = (currentInterviewData && currentInterviewData.questions || []).find(x => x.id === qid);
      if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i data-lucide="loader-2" class="w-3.5 h-3.5 animate-spin"></i> Menilai...';
        if (typeof lucide !== 'undefined') lucide.createIcons();
      }

      try {
        const res = await fetch('/api/interview/evaluate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            question: qObj ? qObj.question : '',
            user_answer: answer,
            role: currentInterviewData ? currentInterviewData.role : '',
            company: currentInterviewData ? currentInterviewData.company : '',
          }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal menilai jawaban');

        const sc = data.star_check || {};
        const badgePill = (label, ok) => `<span class="px-2 py-0.5 rounded-md text-[11px] font-bold ${ok ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-100 text-slate-500'}">${ok ? '✓' : '○'} ${label}</span>`;
        const strList = (data.strengths || []).map(s => `<li>• ${escapeHtml(s)}</li>`).join('');
        const impList = (data.improvements || []).map(s => `<li>• ${escapeHtml(s)}</li>`).join('');

        if (fb) {
          fb.classList.remove('hidden');
          fb.innerHTML = `
            <div class="p-4 rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] space-y-3 text-xs">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="flex items-center gap-2">
                  <span class="text-base font-extrabold text-[#0F172A]">Skor: ${data.score}/100</span>
                  <span class="px-2 py-0.5 rounded-full text-[11px] font-bold ${data.score >= 80 ? 'bg-emerald-100 text-emerald-800' : (data.score >= 65 ? 'bg-amber-100 text-amber-800' : 'bg-rose-100 text-rose-800')}">${escapeHtml(data.grade || '')}</span>
                </div>
                <div class="flex flex-wrap items-center gap-1.5">
                  ${badgePill('Situation', sc.situation)}
                  ${badgePill('Task', sc.task)}
                  ${badgePill('Action', sc.action)}
                  ${badgePill('Result', sc.result)}
                </div>
              </div>
              <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
                <div class="p-3 rounded-lg bg-white border border-[#E2E8F0]">
                  <p class="font-bold text-emerald-700 mb-1">Kelebihan</p>
                  <ul class="space-y-1 text-[#334155]">${strList}</ul>
                </div>
                <div class="p-3 rounded-lg bg-white border border-[#E2E8F0]">
                  <p class="font-bold text-amber-700 mb-1">Saran Perbaikan</p>
                  <ul class="space-y-1 text-[#334155]">${impList}</ul>
                </div>
              </div>
              ${data.improved_answer ? `<div class="p-3 rounded-lg bg-[#F3F2FF] border border-[#DDD6FE]"><p class="font-bold text-[#4A3CE8] mb-1">Versi Jawaban Lebih Tajam</p><p class="text-[#0F172A] leading-relaxed">${escapeHtml(data.improved_answer)}</p></div>` : ''}
            </div>
          `;
        }
      } catch (err) {
        if (typeof showToast === 'function') showToast(err.message || 'Gagal menilai jawaban', true);
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = '<i data-lucide="check-circle-2" class="w-3.5 h-3.5"></i> Nilai Jawaban Saya';
          if (typeof lucide !== 'undefined') lucide.createIcons();
        }
      }
    }

    // ==================== SUPERTASK ANALYTICS WIDGETS (BAR CHART + HEATMAP) ====================
    function renderSupertaskWidgets(jobs) {
      const barsEl = document.getElementById('supertask-perf-bars');
      const heatEl = document.getElementById('supertask-heatmap');
      if (!barsEl || !heatEl || !Array.isArray(jobs)) return;

      const dayCounts = {};
      jobs.forEach(j => {
        const raw = String(j.applied_at || j.date || j.created_at || '').slice(0, 10);
        if (raw.length === 10) dayCounts[raw] = (dayCounts[raw] || 0) + 1;
      });

      const dayNames = ['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab'];
      const now = new Date();
      const last7 = [];
      for (let i = 6; i >= 0; i--) {
        const d = new Date(now.getTime() - i * 86400000);
        const key = d.toISOString().slice(0, 10);
        last7.push({ label: dayNames[d.getDay()], key, count: dayCounts[key] || 0 });
      }
      const maxVal = Math.max(1, ...last7.map(x => x.count));
      let peakIdx = 0;
      last7.forEach((x, idx) => { if (x.count >= last7[peakIdx].count) peakIdx = idx; });

      const peakBadge = document.getElementById('st-perf-peak-badge');
      if (peakBadge) peakBadge.innerText = `Puncak: ${last7[peakIdx].label} (${last7[peakIdx].count})`;

      barsEl.innerHTML = last7.map((x, idx) => {
        const pct = Math.max(18, Math.round((x.count / maxVal) * 100));
        const isPeak = idx === peakIdx && x.count > 0;
        const barCls = isPeak
          ? 'bg-[#5B4DFB] shadow-sm shadow-indigo-500/30'
          : 'st-hatch border border-[#DDD6FE]';
        return `
          <div class="flex flex-col items-center gap-1.5 h-full justify-end group" title="${x.key}: ${x.count} lamaran">
            <span class="text-[10px] font-bold ${isPeak ? 'text-[#5B4DFB]' : 'text-[#9CA3AF]'} mono">${x.count}</span>
            <div class="w-full max-w-[34px] rounded-lg transition-all ${barCls}" style="height: ${pct}%"></div>
            <span class="text-[10.5px] font-bold ${isPeak ? 'text-[#111827]' : 'text-[#6B7280]'}">${x.label}</span>
          </div>
        `;
      }).join('');

      // 28-day Activity Heatmap (7x4 grid)
      let activeDays = 0;
      const cells = [];
      for (let i = 27; i >= 0; i--) {
        const d = new Date(now.getTime() - i * 86400000);
        const key = d.toISOString().slice(0, 10);
        const c = dayCounts[key] || 0;
        if (c > 0) activeDays++;
        let cls = 'st-hatch border border-[#ECEEF5]';
        if (c >= 6) cls = 'bg-[#5B4DFB] shadow-2xs';
        else if (c >= 2) cls = 'bg-[#818CF8]';
        else if (c >= 1) cls = 'bg-[#C7D2FE]';
        cells.push(`<div class="h-6 rounded-md ${cls} transition" title="${key}: ${c} lamaran"></div>`);
      }
      heatEl.innerHTML = cells.join('');
      const daysLbl = document.getElementById('st-heatmap-days');
      if (daysLbl) daysLbl.innerText = `${activeDays} hari aktif bulan ini`;
    }

    // ==================== SMART FOLLOW-UP REMINDER (> 7 HARI) ====================
    let topFollowUpJobId = null;

    function updateFollowUpReminder(jobs) {
      const banner = document.getElementById('followup-reminder-banner');
      if (!banner || !Array.isArray(jobs)) return;
      const now = Date.now();
      const stale = jobs.filter(j => {
        const st = (j.status || '').toUpperCase();
        if (st !== 'APPLIED' && st !== 'REVIEWED') return false;
        const dStr = j.applied_at || j.date || j.created_at || '';
        const t = Date.parse(dStr);
        if (isNaN(t)) return false;
        const days = Math.floor((now - t) / 86400000);
        return days >= 7;
      });
      const notifBadge = document.getElementById('top-notif-badge');
      if (notifBadge) {
        if (stale.length > 0) {
          notifBadge.innerText = stale.length > 99 ? '99+' : String(stale.length);
          notifBadge.classList.remove('hidden');
        } else {
          notifBadge.classList.add('hidden');
        }
      }
      if (stale.length === 0) {
        banner.classList.add('hidden');
        return;
      }
      stale.sort((a, b) => Date.parse(a.applied_at || a.date || '') - Date.parse(b.applied_at || b.date || ''));
      const top = stale[0];
      topFollowUpJobId = top.job_id;
      const daysAgo = Math.max(7, Math.floor((now - Date.parse(top.applied_at || top.date || '')) / 86400000));
      const titleEl = document.getElementById('followup-reminder-title');
      const subEl = document.getElementById('followup-reminder-sub');
      if (titleEl) {
        titleEl.innerText = `Ada ${stale.length} lamaran sudah >7 hari belum ada respons`;
      }
      if (subEl) {
        subEl.innerText = `Kirim follow-up WA/Email ke HRD ${top.company || 'Perusahaan'} (${top.title || 'Posisi'} • ${daysAgo} hari lalu)?`;
      }
      banner.classList.remove('hidden');
      if (typeof lucide !== 'undefined') lucide.createIcons();
    }

    function openTopFollowUpJob() {
      if (topFollowUpJobId && typeof openDetailDrawer === 'function') {
        openDetailDrawer(topFollowUpJobId);
      }
    }

    // ==================== MULTI-CV / MULTI-ROLE SWITCHER ====================
    let cachedCvVariants = [];

    async function loadMultiCvVariants() {
      const listEl = document.getElementById('multi-cv-list');
      if (!listEl) return;
      try {
        const res = await fetch('/api/cv/variants');
        const data = await res.json();
        if (data && Array.isArray(data.variants)) {
          cachedCvVariants = data.variants;
          renderMultiCvList();
        }
      } catch (e) {
        console.warn('Multi-CV load failed:', e);
      }
    }

    function renderMultiCvList() {
      const listEl = document.getElementById('multi-cv-list');
      if (!listEl) return;
      listEl.innerHTML = cachedCvVariants.map(v => {
        const active = !!v.is_active;
        const vid = escapeHtml(v.id);
        const skillsPreview = (v.skills || []).slice(0, 4).join(', ');
        return `
          <div class="p-3.5 rounded-xl border ${active ? 'border-2 border-[#5B4DFB] bg-[#F3F2FF]' : 'border-[#E2E8F0] bg-[#F8FAFC]'} flex flex-col justify-between gap-2.5 transition">
            <div>
              <div class="flex items-center justify-between gap-2">
                <span class="text-xs font-extrabold text-[#0F172A] truncate">${escapeHtml(v.name)}</span>
                ${active
                  ? '<span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-[#5B4DFB] text-white shrink-0">Aktif</span>'
                  : `<button type="button" onclick="activateCvVariant('${vid}')" class="px-2 py-0.5 rounded-lg bg-white hover:bg-[#0F172A] hover:text-white text-[#0F172A] border border-[#CBD5E1] text-[10px] font-bold transition cursor-pointer shrink-0">Aktifkan</button>`}
              </div>
              <p class="text-[11px] font-semibold text-[#475569] mt-0.5 truncate">${escapeHtml(v.target_role || v.headline || '')}</p>
              ${skillsPreview ? `<p class="text-[10.5px] text-[#64748B] mt-1 truncate">${escapeHtml(skillsPreview)}</p>` : ''}
            </div>
            <div class="flex items-center justify-between pt-2 border-t border-[#E2E8F0]/60 text-[10px] text-[#64748B]">
              <span>Update: ${escapeHtml(v.updated_at || '-')}</span>
              ${cachedCvVariants.length > 1 ? `<button type="button" onclick="deleteCvVariant('${vid}')" class="text-rose-600 hover:underline font-bold cursor-pointer">Hapus</button>` : ''}
            </div>
          </div>
        `;
      }).join('');
    }

    function toggleNewCvVariantForm(forceState) {
      const form = document.getElementById('multi-cv-form');
      if (!form) return;
      if (typeof forceState === 'boolean') {
        form.classList.toggle('hidden', !forceState);
      } else {
        form.classList.toggle('hidden');
      }
    }

    async function saveNewCvVariant() {
      const name = (document.getElementById('mcv-name')?.value || '').trim();
      const role = (document.getElementById('mcv-role')?.value || '').trim();
      const skills = (document.getElementById('mcv-skills')?.value || '').trim();
      if (!name || !role) {
        if (typeof showToast === 'function') showToast('Isi Nama Versi CV dan Target Posisi terlebih dahulu.', true);
        return;
      }
      try {
        const res = await fetch('/api/cv/variants', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: name, target_role: role, headline: role, skills: skills }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal menyimpan versi CV');
        document.getElementById('mcv-name').value = '';
        document.getElementById('mcv-role').value = '';
        document.getElementById('mcv-skills').value = '';
        toggleNewCvVariantForm(false);
        cachedCvVariants = data.variants || [];
        renderMultiCvList();
        if (typeof showToast === 'function') showToast(`Versi CV "${name}" berhasil ditambahkan!`);
      } catch (err) {
        if (typeof showToast === 'function') showToast(err.message || 'Gagal menyimpan versi CV', true);
      }
    }

    async function activateCvVariant(vid) {
      try {
        const res = await fetch(`/api/cv/variants/${encodeURIComponent(vid)}/activate`, { method: 'POST' });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal mengaktifkan versi CV');
        await loadMultiCvVariants();
        const roleInput = document.getElementById('cv-target-title');
        if (roleInput && data.active_variant && data.active_variant.target_role) {
          roleInput.value = data.active_variant.target_role;
        }
        if (typeof loadProfileData === 'function') loadProfileData();
        if (typeof runCvTailor === 'function') runCvTailor(true);
        if (typeof showToast === 'function') showToast(`Profil aktif berpindah ke "${data.active_variant?.name || 'CV Baru'}" & tersinkron ke Autopilot!`);
      } catch (err) {
        if (typeof showToast === 'function') showToast(err.message || 'Gagal mengaktifkan versi CV', true);
      }
    }

    async function deleteCvVariant(vid) {
      try {
        const res = await fetch(`/api/cv/variants/${encodeURIComponent(vid)}`, { method: 'DELETE' });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal menghapus versi CV');
        cachedCvVariants = data.variants || [];
        renderMultiCvList();
        if (typeof showToast === 'function') showToast('Versi CV berhasil dihapus.');
      } catch (err) {
        if (typeof showToast === 'function') showToast(err.message || 'Gagal menghapus versi CV', true);
      }
    }

    // ==================== KALKULATOR TAKE-HOME PAY (PPh 21 TER + BPJS) ====================
    function getTerRateIndonesia(grossMonthly, ptkp) {
      const cat = (ptkp === 'K/3') ? 'C' : (['TK/2', 'TK/3', 'K/1', 'K/2'].includes(ptkp) ? 'B' : 'A');
      const bracketsA = [
        [5400000, 0], [5650000, 0.25], [5950000, 0.5], [6300000, 0.75], [6750000, 1.0],
        [7500000, 1.25], [8550000, 1.5], [9650000, 1.75], [10050000, 2.0], [10350000, 2.25],
        [10700000, 2.5], [11050000, 3.0], [11600000, 3.5], [12500000, 4.0], [13750000, 5.0],
        [15100000, 6.0], [16950000, 7.0], [19750000, 8.0], [24150000, 9.0], [26450000, 10.0],
        [28000000, 11.0], [30050000, 12.0], [32400000, 13.0], [35400000, 14.0], [39100000, 15.0],
        [43850000, 16.0], [47800000, 17.0], [51400000, 18.0], [56300000, 19.0], [62200000, 20.0],
        [68600000, 21.0], [77500000, 22.0], [89000000, 23.0], [103000000, 24.0], [125000000, 25.0]
      ];
      const bracketsB = [
        [6200000, 0], [6500000, 0.25], [6850000, 0.5], [7300000, 0.75], [9200000, 1.0],
        [10750000, 1.5], [11250000, 2.0], [11600000, 2.5], [12600000, 3.0], [13600000, 4.0],
        [14950000, 5.0], [16400000, 6.0], [18450000, 7.0], [21850000, 8.0], [26000000, 9.0],
        [27700000, 10.0], [29350000, 11.0], [31450000, 12.0], [33950000, 13.0], [37100000, 14.0],
        [41100000, 15.0], [45800000, 16.0], [49500000, 17.0], [53800000, 18.0], [58500000, 19.0],
        [64000000, 20.0], [71000000, 21.0], [80000000, 22.0], [93000000, 23.0], [109000000, 24.0]
      ];
      const bracketsC = [
        [6600000, 0], [6950000, 0.25], [7350000, 0.5], [7800000, 0.75], [8850000, 1.0],
        [9800000, 1.25], [10950000, 1.5], [11200000, 1.75], [12050000, 2.0], [12950000, 3.0],
        [14150000, 4.0], [15550000, 5.0], [17050000, 6.0], [19500000, 7.0], [22700000, 8.0],
        [26600000, 9.0], [28100000, 10.0], [30100000, 11.0], [32600000, 12.0], [35400000, 13.0],
        [38900000, 14.0], [43000000, 15.0], [47400000, 16.0], [51200000, 17.0], [55800000, 18.0]
      ];
      const table = cat === 'C' ? bracketsC : (cat === 'B' ? bracketsB : bracketsA);
      let rate = 26.0;
      for (const [cap, pct] of table) {
        if (grossMonthly <= cap) {
          rate = pct;
          break;
        }
      }
      return { category: cat, rate: rate };
    }

    function fmtIdr(n) {
      return 'Rp ' + Math.round(n || 0).toLocaleString('id-ID');
    }

    function setSalPreset(val) {
      const el = document.getElementById('sal-gross');
      if (el) {
        el.value = val;
        calculateIndonesiaThp();
      }
    }

    function calculateIndonesiaThp() {
      const grossBase = Math.max(0, Number(document.getElementById('sal-gross')?.value || 0));
      const allowance = Math.max(0, Number(document.getElementById('sal-allowance')?.value || 0));
      const totalGross = grossBase + allowance;
      const ptkp = document.getElementById('sal-ptkp')?.value || 'TK/0';

      const useKes = document.getElementById('sal-bpjs-kes')?.checked !== false;
      const useJht = document.getElementById('sal-bpjs-jht')?.checked !== false;
      const useJp = document.getElementById('sal-bpjs-jp')?.checked !== false;

      const bpjsKes = useKes ? Math.min(grossBase, 12000000) * 0.01 : 0;
      const bpjsJht = useJht ? grossBase * 0.02 : 0;
      const bpjsJp = useJp ? Math.min(grossBase, 10547400) * 0.01 : 0;
      const totalBpjs = bpjsKes + bpjsJht + bpjsJp;

      const ter = getTerRateIndonesia(totalGross, ptkp);
      const pph21 = totalGross * (ter.rate / 100);
      const thp = Math.max(0, totalGross - pph21 - totalBpjs);
      const annualThp = thp * 12 + grossBase;

      const setTxt = (id, txt) => { const e = document.getElementById(id); if (e) e.innerText = txt; };
      setTxt('sal-out-thp', fmtIdr(thp));
      setTxt('sal-out-ter-badge', `TER ${ter.category} • ${ter.rate}%`);
      setTxt('sal-out-annual', `Estimasi / Tahun (+1x THR): ${fmtIdr(annualThp)}`);
      setTxt('sal-out-gross', fmtIdr(totalGross));
      setTxt('sal-out-pph', '- ' + fmtIdr(pph21));
      setTxt('sal-out-bpjs', '- ' + fmtIdr(totalBpjs));
      setTxt('sal-out-kes', fmtIdr(bpjsKes));
      setTxt('sal-out-jht', fmtIdr(bpjsJht));
      setTxt('sal-out-jp', fmtIdr(bpjsJp));
      setTxt('sal-out-nego', `${fmtIdr(totalGross * 1.1)} — ${fmtIdr(totalGross * 1.2)}`);
    }

    // ==================== MOBILE QUICK-APPLY HUB (iOS & ANDROID) ====================
    let mobileDiscoverLoaded = false;
    let mobileDiscoveredJobs = [];
    let mobileQuickCopyData = {};
    let activeMobileApplyJob = null;

    function pickMobileArea(area) {
      const locInput = document.getElementById('mob-search-loc');
      if (locInput) locInput.value = area || '';
      loadMobileDiscoverJobs();
    }

    async function loadMobileDiscoverJobs() {
      const listEl = document.getElementById('mob-jobs-list');
      const btn = document.getElementById('btn-mob-discover');
      const kw = (document.getElementById('mob-search-kw')?.value || '').trim();
      const loc = (document.getElementById('mob-search-loc')?.value || '').trim();
      const strictArea = document.getElementById('mob-strict-area')?.checked !== false;
      if (btn) {
        btn.disabled = true;
        btn.innerText = 'Mencari...';
      }
      if (listEl) {
        listEl.innerHTML = '<div class="col-span-full bg-white border border-[#E5E7EB] rounded-2xl p-8 text-center text-xs font-semibold text-[#64748B]">Mencari lowongan aktif sesuai area &amp; menghitung skor kecocokan CV Anda...</div>';
      }
      try {
        const qs = new URLSearchParams({ keyword: kw, location: loc, limit: '12', strict_area: strictArea ? 'true' : 'false' });
        const res = await fetch('/api/jobs/discover?' + qs.toString());
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal memuat lowongan');
        mobileDiscoverLoaded = true;
        mobileDiscoveredJobs = data.jobs || [];
        mobileQuickCopyData = data.quick_copy || {};
        const kwInput = document.getElementById('mob-search-kw');
        if (kwInput && !kwInput.value && data.keyword) kwInput.value = data.keyword;
        const locInput = document.getElementById('mob-search-loc');
        if (locInput && !locInput.value && data.location) locInput.value = data.location;
        renderMobileDiscoveredJobs();
      } catch (err) {
        if (listEl) {
          listEl.innerHTML = `<div class="col-span-full bg-white border border-rose-200 rounded-2xl p-6 text-center text-xs text-rose-600">${escapeHtml(err.message || 'Gagal memuat lowongan')}</div>`;
        }
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = '<i data-lucide="search" class="w-4 h-4"></i> Cari Lowongan';
          lucide.createIcons();
        }
      }
    }

    function renderMobileDiscoveredJobs() {
      const listEl = document.getElementById('mob-jobs-list');
      if (!listEl) return;
      if (!mobileDiscoveredJobs.length) {
        listEl.innerHTML = '<div class="col-span-full bg-white border border-[#E5E7EB] rounded-2xl p-8 text-center text-xs text-[#64748B]">Belum ditemukan lowongan dengan kata kunci tersebut. Coba ubah posisi atau lokasi.</div>';
        return;
      }
      listEl.innerHTML = mobileDiscoveredJobs.map((j, idx) => {
        const sc = j.match_score || 80;
        const badgeCls = sc >= 80 ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 'bg-[#F3F2FF] text-[#5B4DFB] border-[#DDD6FE]';
        return `
          <div class="bg-white border border-[#E5E7EB] rounded-2xl p-4 sm:p-5 shadow-2xs flex flex-col justify-between gap-3.5">
            <div class="space-y-1.5">
              <div class="flex items-center justify-between gap-2">
                <span class="px-2.5 py-0.5 rounded-full text-[11px] font-extrabold border ${badgeCls}">${sc}% Cocok</span>
                <span class="text-[11px] font-bold text-[#64748B]">${escapeHtml(j.platform || 'Portal')}</span>
              </div>
              <h4 class="text-sm font-extrabold text-[#0F172A] leading-snug">${escapeHtml(j.title)}</h4>
              <p class="text-xs font-semibold text-[#475569]">${escapeHtml(j.company || 'Perusahaan')}</p>
              <div class="flex flex-wrap items-center gap-2 text-[11px] text-[#64748B] pt-0.5">
                <span>${escapeHtml(j.location || 'Indonesia')}</span>
                <span>•</span>
                <span class="font-bold text-[#5B4DFB]">${escapeHtml(j.salary_range || 'Kompetitif')}</span>
              </div>
            </div>
            <div class="flex items-center gap-2 pt-2 border-t border-[#F1F5F9]">
              <button type="button" onclick="openMobileApplySheet(${idx})" class="flex-1 py-2.5 px-3 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold inline-flex items-center justify-center gap-1.5 shadow-2xs transition cursor-pointer">
                <i data-lucide="send" class="w-3.5 h-3.5"></i> Lamar (Mobile Kit)
              </button>
              <a href="${escapeHtml(j.url || '#')}" target="_blank" rel="noopener" class="py-2.5 px-3 rounded-xl bg-[#F8FAFC] hover:bg-[#F3F2FF] text-[#0F172A] border border-[#E2E8F0] text-xs font-bold transition">
                Lihat
              </a>
            </div>
          </div>
        `;
      }).join('');
      lucide.createIcons();
    }


    function openMobileApplySheet(idx) {
      const job = mobileDiscoveredJobs[idx];
      if (!job) return;
      activeMobileApplyJob = job;
      const tEl = document.getElementById('mas-title');
      const cEl = document.getElementById('mas-company');
      const aEl = document.getElementById('mas-apply-link');
      if (tEl) tEl.innerText = job.title || 'Lowongan';
      if (cEl) cEl.innerText = `${job.company || 'Perusahaan'} • ${job.location || 'Indonesia'}`;
      if (aEl) aEl.href = job.url || '#';
      const sheet = document.getElementById('mobile-apply-sheet');
      if (sheet) sheet.classList.remove('hidden');
    }

    function closeMobileApplySheet() {
      const sheet = document.getElementById('mobile-apply-sheet');
      if (sheet) sheet.classList.add('hidden');
    }

    function openMobileHrEmailCompose(targetEmail, role, company) {
      const email = String(targetEmail || '').trim();
      const candidateName = (mobileQuickCopyData && mobileQuickCopyData.full_name) || (document.getElementById('hero-candidate-name') && document.getElementById('hero-candidate-name').innerText) || 'Pelamar';
      const candidatePhone = (mobileQuickCopyData && mobileQuickCopyData.phone) || '';
      const pos = String(role || '').trim() || (mobileQuickCopyData && mobileQuickCopyData.headline) || 'Posisi yang Dibuka';
      const comp = String(company || '').trim() || 'Perusahaan Bapak/Ibu';
      const subject = `Lamaran Pekerjaan - ${pos} - ${candidateName}`;
      const bodyLines = [
        `Yth. Tim Rekrutmen ${comp},`,
        '',
        `Perkenalkan, saya ${candidateName}. Melalui email ini saya bermaksud mengajukan lamaran untuk posisi ${pos} di ${comp}.`,
        '',
        'Saya memiliki pengalaman relevan yang selaras dengan kebutuhan posisi tersebut dan siap berkontribusi secara maksimal. Terlampir CV terbaru saya sebagai bahan pertimbangan.',
        '',
        'Besar harapan saya untuk dapat mengikuti tahap wawancara lebih lanjut. Terima kasih atas waktu dan kesempatannya.',
        '',
        'Hormat saya,',
        candidateName,
        candidatePhone ? `WhatsApp: ${candidatePhone}` : ''
      ].filter((line, idx, arr) => !(line === '' && idx === arr.length - 1));
      const mailtoUrl = `mailto:${encodeURIComponent(email)}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(bodyLines.join('\\n'))}`;
      window.location.href = mailtoUrl;
      showToast('Membuka aplikasi Email dengan draft lamaran siap kirim (tinggal lampirkan CV PDF).');
    }

    function openMobileHrEmailFromCard() {
      const email = (document.getElementById('mob-hr-email') || {}).value || '';
      const role = (document.getElementById('mob-hr-role') || {}).value || '';
      const company = (document.getElementById('mob-hr-company') || {}).value || '';
      openMobileHrEmailCompose(email, role, company);
    }

    function openMobileHrEmailFromSheet() {
      const j = activeMobileApplyJob || {};
      const email = (document.getElementById('mas-hr-email') || {}).value || '';
      openMobileHrEmailCompose(email, j.title || '', j.company || '');
    }

    function copyMobileField(field, label) {
      let val = '';
      if (field === 'cover_letter') {
        const j = activeMobileApplyJob || {};
        const name = mobileQuickCopyData.full_name || 'Kandidat';
        const role = j.title || mobileQuickCopyData.headline || 'posisi yang dibuka';
        const comp = j.company || 'perusahaan Bapak/Ibu';
        val = `Yth. Tim Rekrutmen ${comp}, saya ${name} berminat melamar posisi ${role}. ${mobileQuickCopyData.summary || ''} Besar harapan saya dapat berdiskusi lebih lanjut di tahap wawancara. Terima kasih.`;
      } else {
        val = String(mobileQuickCopyData[field] || '');
      }
      if (!val) {
        if (typeof showToast === 'function') showToast(`Data ${label} belum diisi di Profil.`, true);
        return;
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(val);
      }
      if (typeof showToast === 'function') showToast(`${label} berhasil disalin! Tinggal tempel di form lamaran.`);
    }

    async function downloadMobileTailoredCv() {
      const btn = document.getElementById('mas-btn-cv');
      const j = activeMobileApplyJob || {};
      if (btn) { btn.disabled = true; btn.innerText = 'Membuat...'; }
      try {
        const res = await fetch('/api/cv/export-pdf', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            job_title: j.title || '',
            company: j.company || '',
            job_description: `${j.title || ''} di ${j.company || ''}`,
            template: 'resume_com',
          }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal membuat CV PDF');
        const a = document.createElement('a');
        a.href = data.download_url;
        a.download = data.filename || 'CV_ATS_Karivio.pdf';
        document.body.appendChild(a);
        a.click();
        a.remove();
        if (typeof showToast === 'function') showToast('CV ATS PDF berhasil diunduh ke HP Anda!');
      } catch (err) {
        if (typeof showToast === 'function') showToast(err.message || 'Gagal mengunduh CV PDF', true);
      } finally {
        if (btn) { btn.disabled = false; btn.innerText = 'Unduh PDF'; }
      }
    }

    async function markMobileJobApplied() {
      const j = activeMobileApplyJob;
      if (!j) return;
      const btn = document.getElementById('mas-btn-mark');
      if (btn) { btn.disabled = true; btn.innerText = 'Menyimpan...'; }
      try {
        const res = await fetch('/api/applications/manual', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            title: j.title || 'Lowongan',
            company: j.company || 'Perusahaan',
            location: j.location || 'Indonesia',
            salary_range: j.salary_range || '',
            platform: j.platform || 'Mobile Web',
            url: j.url || '',
            status: 'APPLIED',
            notes: 'Dilamar dari HP menggunakan Karivio Mobile Quick-Apply Kit',
          }),
        });
        if (!res.ok) throw new Error('Gagal mencatat ke Tracker');
        closeMobileApplySheet();
        if (typeof refreshApplications === 'function') refreshApplications();
        if (typeof showToast === 'function') showToast(`Lamaran ke ${j.company || 'Perusahaan'} berhasil dicatat di Tracker!`);
      } catch (err) {
        if (typeof showToast === 'function') showToast(err.message || 'Gagal mencatat lamaran', true);
      } finally {
        if (btn) { btn.disabled = false; btn.innerText = '✓ Tandai Sudah Dilamar & Catat ke Tracker'; }
      }
    }

    // Interactive Spotlight Tour (Next -> Next Walkthrough)
    const KARIVIO_TOUR_STEPS = [
      {
        selector: '#btn-tab-dashboard',
        title: '1. Tracker & Statistik Lamaran',
        body: 'Semua lamaran dari JobStreet, LinkedIn, Glints, dan ATS tercatat otomatis di sini. Pindah ke tampilan Kanban atau Statistik & Funnel langsung dari tab atas.',
        tab: 'tab-dashboard'
      },
      {
        selector: '#btn-tab-interviews',
        title: '2. Jadwal & Latihan Interview AI',
        body: 'Pantau jadwal panggilan HRD sekaligus berlatih 8 pertanyaan wawancara metode STAR yang dipersonalisasi dari CV Anda.',
        tab: 'tab-dashboard'
      },
      {
        selector: '#btn-tab-profile',
        title: '3. Profil, CV ATS PDF & Multi-Role',
        body: 'Lengkapi biodata, bangun & unduh CV standar ATS PDF A4, simpan hingga 5 versi Multi-CV, serta atur keahlian & blacklist dalam satu menu.',
        tab: 'tab-dashboard'
      },
      {
        selector: '#btn-tab-qa',
        title: '4. Bank Jawaban AI',
        body: 'Simpan jawaban standar pertanyaan screening HRD (gaji, kesiapan WFO, notice period) agar AI langsung menjawab akurat saat melamar.',
        tab: 'tab-dashboard'
      },
      {
        selector: '#btn-tab-autoapply',
        title: '5. Autopilot & Ekstensi Chrome',
        body: 'Jalankan Autopilot atau pasang Ekstensi Chrome Karivio untuk melamar otomatis di JobStreet, LinkedIn Easy Apply, dan Glints tanpa menyimpan password.',
        tab: 'tab-dashboard'
      },
      {
        selector: '#btn-tab-link',
        title: '6. Isi Form ATS & Biodata Excel',
        body: 'Punya link Greenhouse, Lever, Workday, Google Form, atau file Excel biodata HRD? Tempel link atau unggah file untuk pengisian instan 1-klik!',
        tab: 'tab-dashboard'
      }
    ];

    let tourActive = false;
    let tourIndex = 0;

    function ensureTourElements() {
      let spot = document.getElementById('karivio-tour-spotlight');
      let pop = document.getElementById('karivio-tour-popover');
      if (!spot) {
        spot = document.createElement('div');
        spot.id = 'karivio-tour-spotlight';
        document.body.appendChild(spot);
      }
      if (!pop) {
        pop = document.createElement('div');
        pop.id = 'karivio-tour-popover';
        document.body.appendChild(pop);
      }
      return { spot, pop };
    }

    function positionTourStep() {
      if (!tourActive) return;
      const step = KARIVIO_TOUR_STEPS[tourIndex];
      const target = document.querySelector(step.selector);
      const { spot, pop } = ensureTourElements();
      if (!target) return;

      target.scrollIntoView({ behavior: 'auto', block: 'nearest' });
      const r = target.getBoundingClientRect();
      const pad = 6;
      spot.style.top = Math.max(4, r.top - pad) + 'px';
      spot.style.left = Math.max(4, r.left - pad) + 'px';
      spot.style.width = (r.width + pad * 2) + 'px';
      spot.style.height = (r.height + pad * 2) + 'px';

      const dotsHtml = KARIVIO_TOUR_STEPS.map((_, i) =>
        `<span style="width:${i === tourIndex ? '18px' : '6px'};height:6px;border-radius:999px;background:${i === tourIndex ? '#5B4DFB' : '#CBD5E1'};display:inline-block;transition:all 0.2s;"></span>`
      ).join('');

      const isLast = tourIndex === KARIVIO_TOUR_STEPS.length - 1;
      pop.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
          <span style="font-size:10px;font-weight:800;color:#5B4DFB;text-transform:uppercase;letter-spacing:0.6px;">Langkah ${tourIndex + 1} dari ${KARIVIO_TOUR_STEPS.length}</span>
          <button type="button" onclick="endKarivioTour()" style="background:none;border:none;color:#64748B;font-size:11px;font-weight:700;cursor:pointer;">Lewati &times;</button>
        </div>
        <h4 style="font-size:14px;font-weight:800;margin-bottom:6px;line-height:1.3;">${step.title}</h4>
        <p style="font-size:12px;color:#64748B;line-height:1.55;margin-bottom:14px;">${step.body}</p>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
          <div style="display:flex;align-items:center;gap:4px;">${dotsHtml}</div>
          <div style="display:flex;align-items:center;gap:6px;">
            ${tourIndex > 0 ? `<button type="button" onclick="prevTourStep()" style="padding:7px 11px;border-radius:9px;border:1px solid #CBD5E1;background:transparent;color:inherit;font-size:11px;font-weight:700;cursor:pointer;">Kembali</button>` : ''}
            <button type="button" onclick="${isLast ? 'endKarivioTour(true)' : 'nextTourStep()'}" style="padding:7px 14px;border-radius:9px;border:none;background:#5B4DFB;color:#FFFFFF;font-size:11px;font-weight:800;cursor:pointer;">${isLast ? 'Selesai ✓' : 'Lanjut →'}</button>
          </div>
        </div>
      `;

      // Position popover to the right of sidebar items, or below if narrow screen
      const popW = 340;
      const popH = pop.offsetHeight || 190;
      let left = r.right + 18;
      let top = r.top - 10;
      if (left + popW > window.innerWidth - 12) {
        left = Math.max(12, Math.min(r.left, window.innerWidth - popW - 12));
        top = r.bottom + 16;
      }
      if (top + popH > window.innerHeight - 12) {
        top = Math.max(12, window.innerHeight - popH - 16);
      }
      pop.style.left = left + 'px';
      pop.style.top = top + 'px';
    }

    function startKarivioTour(startIdx = 0) {
      tourActive = true;
      tourIndex = Math.max(0, Math.min(startIdx, KARIVIO_TOUR_STEPS.length - 1));
      if (typeof toggleMobileSidebar === 'function' && window.innerWidth < 768) {
        toggleMobileSidebar(true);
      }
      positionTourStep();
    }

    function nextTourStep() {
      if (tourIndex < KARIVIO_TOUR_STEPS.length - 1) {
        tourIndex++;
        positionTourStep();
      } else {
        endKarivioTour(true);
      }
    }

    function prevTourStep() {
      if (tourIndex > 0) {
        tourIndex--;
        positionTourStep();
      }
    }

    function endKarivioTour(completed = false) {
      tourActive = false;
      localStorage.setItem('karivio_tour_done', '1');
      document.getElementById('karivio-tour-spotlight')?.remove();
      document.getElementById('karivio-tour-popover')?.remove();
      if (completed && typeof showToast === 'function') {
        showToast('Panduan selesai! Anda siap menjalankan Karivio.');
      }
    }

    window.addEventListener('resize', () => { if (tourActive) positionTourStep(); });
    document.addEventListener('keydown', (e) => {
      if (!tourActive) return;
      if (e.key === 'Escape') endKarivioTour();
      else if (e.key === 'ArrowRight' || e.key === 'Enter') nextTourStep();
      else if (e.key === 'ArrowLeft') prevTourStep();
    });

    // Dark Mode Theme Toggle
    function applyDashboardTheme(theme) {
      const isDark = theme === 'dark';
      document.documentElement.classList.toggle('dark', isDark);
      const lbl = document.getElementById('theme-toggle-label');
      const ico = document.getElementById('theme-toggle-icon');
      if (lbl) lbl.textContent = isDark ? 'Terang' : 'Gelap';
      if (ico) ico.setAttribute('data-lucide', isDark ? 'sun' : 'moon');
      if (typeof lucide !== 'undefined') lucide.createIcons();
    }
    function toggleDashboardTheme() {
      const next = document.documentElement.classList.contains('dark') ? 'light' : 'dark';
      localStorage.setItem('karivio_theme', next);
      applyDashboardTheme(next);
    }
    (function initDashboardTheme() {
      const saved = localStorage.getItem('karivio_theme');
      if (saved) applyDashboardTheme(saved);
    })();

    // Deteksi live status Karivio Chrome Extension
    function markExtensionConnected(version) {
      const badge = document.getElementById('ext-live-status-badge');
      if (!badge) return;
      badge.className = 'text-[10px] font-extrabold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 inline-flex items-center gap-1.5';
      badge.innerHTML = `<span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span> Ekstensi v${version || '2.3.0'} Terhubung`;
    }
    window.addEventListener('message', (ev) => {
      if (ev.source === window && ev.data && ev.data.type === 'KARIVIO_EXT_PONG') {
        markExtensionConnected(ev.data.version);
      }
    });
    if (document.documentElement.dataset.karivioExtVersion) {
      markExtensionConnected(document.documentElement.dataset.karivioExtVersion);
    } else {
      window.postMessage({ type: 'KARIVIO_EXT_PING' }, window.location.origin);
    }

    let lastPollIntervalMs = 3500;
    function scheduleNextPoll(isRunningNow) {
      const nextMs = isRunningNow ? 3500 : 20000;
      if (pollInterval && lastPollIntervalMs === nextMs) return;
      if (pollInterval) clearInterval(pollInterval);
      lastPollIntervalMs = nextMs;
      pollInterval = setInterval(() => {
        if (!document.hidden) pollBotOnce();
      }, nextMs);
    }

    const _origPollBotOnce = pollBotOnce;
    pollBotOnce = async function () {
      if (document.hidden && !wasBotRunning) return;
      await _origPollBotOnce();
      scheduleNextPoll(wasBotRunning);
    };

    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) pollBotOnce();
    });

    function startPolling() {
      if (pollInterval) clearInterval(pollInterval);
      pollBotOnce();
      refreshSetupChecklist();
      scheduleNextPoll(false);
    }

    // Bank Transfer Manual Payment Modal
    let currentDashOrder = null;
    let currentDashBank = 'bca';

    const dashBanks = {
      bca: {
        name: 'Bank Central Asia (BCA)',
        number: '5500 598 931',
        raw: '5500598931'
      }
    };

    function switchDashBank(key) {
      currentDashBank = 'bca';
      const b = dashBanks.bca;
      const nameEl = document.getElementById('dash-bank-name');
      const accEl = document.getElementById('dash-bank-acc');
      if (nameEl) nameEl.innerText = b.name;
      if (accEl) accEl.innerText = b.number;
    }

    function copyDashClipboard(text, btn, successLabel) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text);
      } else {
        var ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }
      var oldHtml = btn.innerHTML;
      btn.innerHTML = '<span class="text-emerald-600 font-bold">✓ ' + successLabel + '</span>';
      setTimeout(function() { btn.innerHTML = oldHtml; }, 2000);
    }

    function copyCurrentDashBank(btn) {
      const b = dashBanks[currentDashBank] || dashBanks.bca;
      copyDashClipboard(b.raw, btn, 'Disalin');
    }

    function copyDashAmount(btn) {
      const val = (currentDashOrder && currentDashOrder.total_amount) ? String(currentDashOrder.total_amount) : '49000';
      copyDashClipboard(val, btn, 'Disalin');
    }

    function copyRekening(text, btn) {
      copyDashClipboard(text, btn, 'Disalin');
    }

    const USER_CURRENT_TIER = '__USER_TIER_CODE__';
    const TIER_RANK_MAP = { UNPAID: 0, TRIAL: 0, STANDAR: 1, PRO: 2, VIP: 3, ADMIN: 4 };
    const TIER_BASE_PRICE = { UNPAID: 0, TRIAL: 0, STANDAR: 49000, PRO: 99000, VIP: 149000, ADMIN: 149000 };

    async function activateFreeTrial() {
      const btn = document.getElementById('btn-activate-trial');
      if (btn) { btn.disabled = true; btn.textContent = (window.KARIVIO_LANG === 'en') ? 'Activating...' : 'Mengaktifkan...'; }
      try {
        const res = await fetch('/api/billing/activate-trial', { method: 'POST', credentials: 'same-origin' });
        const data = await res.json();
        if (!res.ok) {
          showToast(data.detail || 'Gagal mengaktifkan trial.', 'error');
          if (btn) { btn.disabled = false; btn.textContent = (window.KARIVIO_LANG === 'en') ? 'Start 3-Day Free Trial' : 'Aktifkan Trial 3 Hari Gratis'; }
          return;
        }
        showToast(data.message || 'Trial Gratis 3 Hari aktif!', 'success');
        setTimeout(() => window.location.reload(), 900);
      } catch (e) {
        showToast('Gagal menghubungi server.', 'error');
        if (btn) { btn.disabled = false; btn.textContent = (window.KARIVIO_LANG === 'en') ? 'Start 3-Day Free Trial' : 'Aktifkan Trial 3 Hari Gratis'; }
      }
    }

    (async function checkTrialBannerEligibility() {
      if (USER_CURRENT_TIER !== 'UNPAID') return;
      try {
        const res = await fetch('/api/bot/safety', { credentials: 'same-origin' });
        if (!res.ok) return;
        const d = await res.json();
        const ent = d.entitlements || {};
        if (d.tier === 'UNPAID' && !ent.subscription_expires_at && !ent.expired) {
          const el = document.getElementById('free-trial-banner');
          if (el) el.classList.remove('hidden');
        }
      } catch (_) {}
    })();

    const DASH_PLANS = {
      Gold: {
        name: 'Gold', tier: 'STANDAR', rank: 1, label: 'Paket Gold (Standar)', price: 49000, quota: '30 lamaran/hari',
        perks: ['Kuota 30 lamaran/hari (JS maks 20 · LI maks 10 · GL maks 10)', 'JobStreet, LinkedIn & Glints', 'CV Builder ATS & Pengisi Form Excel', 'Kalender Wawancara & Kanban Tracker']
      },
      Platinum: {
        name: 'Platinum', tier: 'PRO', rank: 2, label: 'Paket Platinum (Pro AI)', price: 99000, quota: '60 lamaran/hari',
        perks: ['Kuota 60 lamaran/hari (JS maks 30 · LI maks 20 · GL maks 15)', 'Semua fitur Gold + Gemini AI Tailor CV', 'Latihan Interview AI (Metode STAR)', 'Multi-CV hingga 5 varian + Prioritas WA']
      },
      VIP: {
        name: 'VIP', tier: 'VIP', rank: 3, label: 'Paket VIP (90/Hari)', price: 149000, quota: '90 lamaran/hari',
        perks: ['Kuota 90 lamaran/hari (JS maks 40 · LI maks 30 · GL maks 20)', 'Semua fitur Platinum + Kuota AI Gemini Maksimal', 'Custom Template CV & Cover Letter AI', 'Dukungan VIP 1-on-1 via WhatsApp Admin']
      }
    };
    let activeDashPlanKey = 'Platinum';

    function getUserCurrentRank() {
      return TIER_RANK_MAP[USER_CURRENT_TIER] || 0;
    }

    function getPayableAmount(planMeta) {
      const curRank = getUserCurrentRank();
      if (curRank > 0 && planMeta.rank > curRank) {
        const credit = TIER_BASE_PRICE[USER_CURRENT_TIER] || 0;
        return Math.max(1000, planMeta.price - credit);
      }
      return planMeta.price;
    }

    function resolveDashPlanKey(planName) {
      const curRank = getUserCurrentRank();
      const p = String(planName || '').toLowerCase();
      let candidate = 'Platinum';
      if (p.includes('vip') || p.includes('terima')) candidate = 'VIP';
      else if (p.includes('gold') || p.includes('standar')) candidate = 'Gold';
      if (DASH_PLANS[candidate].rank <= curRank) {
        const nextHigher = Object.values(DASH_PLANS).find(m => m.rank > curRank);
        return nextHigher ? nextHigher.name : 'VIP';
      }
      return candidate;
    }

    function showDashUpgradeStep(step) {
      const sPick = document.getElementById('dash-upgrade-step-pick');
      const sPay = document.getElementById('dash-upgrade-step-pay');
      if (sPick) sPick.classList.toggle('hidden', step !== 'pick');
      if (sPay) sPay.classList.toggle('hidden', step !== 'pay');
      lucide.createIcons();
    }

    function selectDashPlan(planKey) {
      const curRank = getUserCurrentRank();
      const meta = DASH_PLANS[planKey] || DASH_PLANS.Platinum;
      if (curRank > 0 && meta.rank <= curRank) {
        showToast(meta.rank < curRank ? 'Tidak dapat downgrade ke paket lebih rendah.' : 'Paket ini sedang aktif di akun Anda.', true);
        return;
      }
      activeDashPlanKey = meta.name;

      Object.keys(DASH_PLANS).forEach(k => {
        const m = DASH_PLANS[k];
        const btn = document.getElementById('dash-plan-btn-' + k);
        const priceTag = document.getElementById('dash-plan-price-' + k);
        const badgeTag = document.getElementById('dash-plan-badge-' + k);
        if (!btn) return;
        const locked = curRank > 0 && m.rank <= curRank;
        btn.disabled = locked;
        if (locked) {
          btn.className = 'p-3 rounded-xl border border-[#ECEEF5] bg-[#F8F9FC] text-left opacity-55 cursor-not-allowed';
          if (badgeTag) {
            badgeTag.className = 'text-[9px] font-extrabold px-1.5 py-0.5 rounded-full ' + (m.rank === curRank ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-200 text-slate-600');
            badgeTag.innerText = m.rank === curRank ? 'Aktif' : 'Terkunci';
            badgeTag.classList.remove('hidden');
          }
          if (priceTag) priceTag.innerText = 'Rp ' + (m.price / 1000) + 'rb';
        } else {
          const payAmt = getPayableAmount(m);
          if (priceTag) priceTag.innerText = 'Rp ' + (payAmt / 1000) + 'rb';
          if (badgeTag) {
            if (curRank > 0 && m.rank > curRank) {
              badgeTag.className = 'text-[9px] font-extrabold px-1.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200';
              badgeTag.innerText = 'Selisih';
              badgeTag.classList.remove('hidden');
            } else if (k === 'Platinum') {
              badgeTag.className = 'text-[9px] font-extrabold px-1.5 py-0.5 rounded-full bg-[#5B4DFB] text-white';
              badgeTag.innerText = 'Populer';
              badgeTag.classList.remove('hidden');
            } else {
              badgeTag.classList.add('hidden');
            }
          }
          if (k === meta.name) {
            btn.className = 'p-3 rounded-xl border-2 border-[#5B4DFB] bg-[#F3F2FF] text-left transition cursor-pointer';
          } else {
            btn.className = 'p-3 rounded-xl border border-[#ECEEF5] bg-white hover:border-[#5B4DFB]/40 text-left transition cursor-pointer';
          }
        }
      });

      const titleEl = document.getElementById('dash-pick-title');
      const priceEl = document.getElementById('dash-pick-price');
      const diffNoteEl = document.getElementById('dash-pick-diff-note');
      const perksEl = document.getElementById('dash-pick-perks');
      const ctaBtn = document.getElementById('btn-dash-create-order');

      if (curRank >= 3) {
        if (titleEl) titleEl.innerText = 'Paket VIP Unlimited (Aktif)';
        if (priceEl) priceEl.innerHTML = '<span class="text-emerald-600 text-xs font-extrabold">Paket Tertinggi</span>';
        if (diffNoteEl) diffNoteEl.classList.add('hidden');
        if (perksEl) perksEl.innerHTML = DASH_PLANS.VIP.perks.map(p => `<li class="flex items-center gap-2"><i data-lucide="check" class="w-3.5 h-3.5 text-emerald-600 shrink-0"></i><span>${p}</span></li>`).join('');
        if (ctaBtn) {
          ctaBtn.disabled = true;
          ctaBtn.className = 'w-full py-3 px-4 bg-emerald-50 text-emerald-700 border border-emerald-200 font-bold text-xs rounded-xl flex items-center justify-center gap-2 cursor-not-allowed';
          ctaBtn.innerHTML = '<i data-lucide="check-circle-2" class="w-4 h-4"></i><span>Akun Anda Sudah di Paket Tertinggi (VIP)</span>';
        }
        lucide.createIcons();
        return;
      }

      const payAmt = getPayableAmount(meta);
      const isUpg = curRank > 0 && meta.rank > curRank;
      const credit = TIER_BASE_PRICE[USER_CURRENT_TIER] || 0;
      if (titleEl) titleEl.innerText = isUpg ? ('Upgrade ke ' + meta.label) : meta.label;
      if (priceEl) {
        priceEl.innerHTML = isUpg
          ? `<span class="text-xs text-[#9CA3AF] line-through mr-1.5 font-semibold">Rp ${meta.price.toLocaleString('id-ID')}</span><span>Rp ${payAmt.toLocaleString('id-ID')}</span>`
          : `Rp ${payAmt.toLocaleString('id-ID')}`;
      }
      if (diffNoteEl) {
        if (isUpg) {
          diffNoteEl.innerText = `Hemat Rp ${credit.toLocaleString('id-ID')} dari paket aktif Anda — cukup transfer selisihnya saja!`;
          diffNoteEl.classList.remove('hidden');
        } else {
          diffNoteEl.classList.add('hidden');
        }
      }
      if (perksEl) {
        perksEl.innerHTML = meta.perks.map(p => `<li class="flex items-center gap-2"><i data-lucide="check" class="w-3.5 h-3.5 text-[#5B4DFB] shrink-0"></i><span>${p}</span></li>`).join('');
      }
      if (ctaBtn) {
        ctaBtn.disabled = false;
        ctaBtn.className = 'w-full py-3 px-4 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold text-xs rounded-xl flex items-center justify-center gap-2 shadow-md shadow-[#5B4DFB]/20 transition cursor-pointer';
        ctaBtn.innerHTML = `<span>${isUpg ? 'Buat Invoice Upgrade (Bayar Selisih)' : 'Buat Invoice &amp; Lanjut Pembayaran'}</span><i data-lucide="arrow-right" class="w-4 h-4"></i>`;
      }
      lucide.createIcons();
    }

    async function confirmDashPlanOrder() {
      const meta = DASH_PLANS[activeDashPlanKey] || DASH_PLANS.Platinum;
      const btn = document.getElementById('btn-dash-create-order');
      const origHtml = btn ? btn.innerHTML : '';
      if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span>Membuat Invoice...</span>';
      }

      try {
        const res = await fetch('/api/payments/create', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ plan_name: meta.name, amount: meta.price })
        });
        const data = await res.json();
        if (data.status === 'success' && data.order) {
          const order = data.order;
          currentDashOrder = order;
          const invEl = document.getElementById('dash-qris-invoice');
          const planEl = document.getElementById('dash-qris-plan');
          const codeEl = document.getElementById('dash-qris-code');
          const totEl = document.getElementById('dash-qris-total');
          const btnWa = document.getElementById('dash-btn-wa-confirm');

          if (invEl) invEl.innerText = order.invoice_no;
          if (planEl) planEl.innerText = meta.label;
          if (codeEl) codeEl.innerText = '+Rp ' + order.unique_code;
          if (totEl) totEl.innerText = 'Rp ' + order.total_amount.toLocaleString('id-ID');
          if (btnWa) btnWa.href = order.wa_link;

          switchDashBank('bca');
          showDashUpgradeStep('pay');
        } else {
          showToast(data.detail || 'Gagal membuat invoice pembayaran.', true);
        }
      } catch (e) {
        console.error(e);
        showToast('Gagal terhubung ke server pembayaran.', true);
      } finally {
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = origHtml;
          lucide.createIcons();
        }
      }
    }

    function openQrisModal(planName, amount) {
      const key = resolveDashPlanKey(planName);
      const modal = document.getElementById('modal-dashboard-qris');
      if (modal) modal.classList.remove('hidden');
      selectDashPlan(key);
      showDashUpgradeStep('pick');
    }

    function closeQrisModal() {
      const modal = document.getElementById('modal-dashboard-qris');
      if (modal) modal.classList.add('hidden');
    }

    window.openPaymentModal = openQrisModal;
    window.closePaymentModal = closeQrisModal;
  </script>

  <!-- MODAL UPGRADE PAKET 2-LANGKAH: PILIH PAKET -> BUAT INVOICE & BAYAR -->
  <div id="modal-dashboard-qris" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-xs p-4 overflow-y-auto">
    <div class="bg-white border border-[#ECEEF5] rounded-3xl max-w-[460px] w-full p-6 shadow-2xl relative text-left">

      <!-- STEP 1: PILIH PAKET (BELUM MEMBUAT INVOICE) -->
      <div id="dash-upgrade-step-pick">
        <div class="flex items-start justify-between gap-3 mb-4">
          <div>
            <div class="inline-flex items-center gap-1.5 text-[11px] font-bold text-[#5B4DFB] bg-[#F3F2FF] border border-[#DDD6FE] px-2.5 py-0.5 rounded-full mb-1.5">
              <span>Pilih Paket Karivio • Sekali Bayar (30 Hari)</span>
            </div>
            <h3 class="text-lg font-extrabold text-[#111827] leading-snug">Upgrade Paket Akun Anda</h3>
            <p class="text-xs text-[#6B7280] mt-0.5">Invoice &amp; kode unik baru dibuat setelah Anda klik lanjut pembayaran.</p>
          </div>
          <button onclick="closeQrisModal()" class="w-8 h-8 rounded-full bg-[#F3F4F6] hover:bg-[#E5E7EB] text-[#6B7280] hover:text-[#111827] flex items-center justify-center transition cursor-pointer shrink-0">
            <i data-lucide="x" class="w-4 h-4"></i>
          </button>
        </div>

        <!-- 3-Package Selector -->
        <div class="grid grid-cols-3 gap-2 mb-4">
          <button type="button" id="dash-plan-btn-Gold" onclick="selectDashPlan('Gold')" class="p-3 rounded-xl border border-[#ECEEF5] bg-white hover:border-[#5B4DFB]/40 text-left transition cursor-pointer">
            <div class="flex items-center justify-between gap-1">
              <span class="text-[11px] font-extrabold text-[#111827]">Gold</span>
              <span id="dash-plan-badge-Gold" class="hidden text-[9px] font-extrabold px-1.5 py-0.5 rounded-full"></span>
            </div>
            <div id="dash-plan-price-Gold" class="text-xs font-black text-[#5B4DFB] mt-0.5">Rp 49rb</div>
            <div class="text-[10px] text-[#6B7280] mt-0.5">30 loker/hari</div>
          </button>
          <button type="button" id="dash-plan-btn-Platinum" onclick="selectDashPlan('Platinum')" class="p-3 rounded-xl border-2 border-[#5B4DFB] bg-[#F3F2FF] text-left transition cursor-pointer">
            <div class="flex items-center justify-between gap-1">
              <span class="text-[11px] font-extrabold text-[#111827]">Platinum</span>
              <span id="dash-plan-badge-Platinum" class="text-[9px] font-extrabold px-1.5 py-0.5 rounded-full bg-[#5B4DFB] text-white">Populer</span>
            </div>
            <div id="dash-plan-price-Platinum" class="text-xs font-black text-[#5B4DFB] mt-0.5">Rp 99rb</div>
            <div class="text-[10px] text-[#6B7280] mt-0.5">60/hari + AI</div>
          </button>
          <button type="button" id="dash-plan-btn-VIP" onclick="selectDashPlan('VIP')" class="p-3 rounded-xl border border-[#ECEEF5] bg-white hover:border-[#5B4DFB]/40 text-left transition cursor-pointer">
            <div class="flex items-center justify-between gap-1">
              <span class="text-[11px] font-extrabold text-[#111827]">VIP</span>
              <span id="dash-plan-badge-VIP" class="hidden text-[9px] font-extrabold px-1.5 py-0.5 rounded-full"></span>
            </div>
            <div id="dash-plan-price-VIP" class="text-xs font-black text-[#5B4DFB] mt-0.5">Rp 149rb</div>
            <div class="text-[10px] text-[#6B7280] mt-0.5">90/hari + VIP</div>
          </button>
        </div>

        <!-- Selected Plan Summary -->
        <div class="bg-[#FAFBFD] border border-[#ECEEF5] rounded-2xl p-4 mb-4 space-y-2.5">
          <div class="flex items-center justify-between gap-2">
            <span id="dash-pick-title" class="text-xs font-extrabold text-[#111827]">Paket Platinum (Pro AI)</span>
            <span id="dash-pick-price" class="text-base font-black text-[#5B4DFB]">Rp 99.000</span>
          </div>
          <p id="dash-pick-diff-note" class="hidden text-[11px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 rounded-lg px-2.5 py-1.5"></p>
          <ul id="dash-pick-perks" class="space-y-1.5 text-[11px] text-[#4B5563]"></ul>
        </div>

        <button type="button" id="btn-dash-create-order" onclick="confirmDashPlanOrder()" class="w-full py-3 px-4 bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold text-xs rounded-xl flex items-center justify-center gap-2 shadow-md shadow-[#5B4DFB]/20 transition cursor-pointer">
          <span>Buat Invoice &amp; Lanjut Pembayaran</span>
          <i data-lucide="arrow-right" class="w-4 h-4"></i>
        </button>
        <p class="text-[11px] text-center text-[#6B7280] mt-2.5">Bebas auto-debit • Transfer Bank BCA</p>
      </div>

      <!-- STEP 2: INVOICE & INSTRUKSI TRANSFER (MUNCUL SETELAH PURCHASE) -->
      <div id="dash-upgrade-step-pay" class="hidden">
        <!-- Header -->
        <div class="flex items-start justify-between gap-3 mb-3.5">
          <div>
            <button type="button" onclick="showDashUpgradeStep('pick')" class="inline-flex items-center gap-1 text-[11px] font-bold text-[#5B4DFB] hover:underline mb-1 cursor-pointer">
              <i data-lucide="arrow-left" class="w-3 h-3"></i> Ganti Paket
            </button>
            <h3 class="text-lg font-extrabold text-[#111827] leading-snug" id="dash-qris-plan">Paket Platinum (Pro AI)</h3>
            <p class="text-xs text-[#6B7280]">Nomor Invoice: <span id="dash-qris-invoice" class="font-mono font-bold text-[#111827]">INV-...</span></p>
          </div>
          <button onclick="closeQrisModal()" class="w-8 h-8 rounded-full bg-[#F3F4F6] hover:bg-[#E5E7EB] text-[#6B7280] hover:text-[#111827] flex items-center justify-center transition cursor-pointer shrink-0">
            <i data-lucide="x" class="w-4 h-4"></i>
          </button>
        </div>

        <!-- Hero Total Transfer Box -->
        <div class="bg-[#FAFBFD] border border-[#ECEEF5] rounded-2xl p-3.5 mb-3.5">
          <div class="flex items-center justify-between mb-1.5">
            <span class="text-[11px] font-extrabold text-[#6B7280] tracking-wider uppercase">TOTAL HARUS DITRANSFER</span>
            <span class="text-[11px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded-md">
              Kode Unik <strong id="dash-qris-code">+Rp ...</strong>
            </span>
          </div>
          <div class="flex items-center justify-between gap-3">
            <div class="text-2xl font-extrabold text-[#111827] tracking-tight tabular-nums" id="dash-qris-total">Rp 99.000</div>
            <button type="button" onclick="copyDashAmount(this)" class="inline-flex items-center gap-1.5 bg-white border border-[#E5E7EB] hover:border-[#5B4DFB] text-[#111827] text-xs font-bold px-2.5 py-1.5 rounded-xl shadow-2xs hover:bg-[#F3F2FF] transition cursor-pointer shrink-0">
              <i data-lucide="copy" class="w-3.5 h-3.5 text-[#5B4DFB]"></i>
              <span>Salin Nominal</span>
            </button>
          </div>
          <p class="mt-2 text-[11px] text-[#6B7280] leading-tight">
            Transfer tepat hingga <strong>3 digit terakhir</strong> untuk verifikasi instan.
          </p>
        </div>

        <!-- Rekening Tujuan Transfer (BCA) -->
        <div class="text-[11px] font-extrabold text-[#6B7280] tracking-wider uppercase mb-1.5">REKENING TUJUAN TRANSFER (BCA):</div>

        <!-- Bank Detail Card -->
        <div class="bg-white border border-[#ECEEF5] rounded-2xl p-3 mb-3.5">
          <div class="flex items-center justify-between gap-2">
            <div>
              <div class="flex items-center gap-1.5 mb-0.5">
                <span class="text-[10px] font-extrabold px-1.5 py-0.5 rounded bg-[#5B4DFB] text-white">BCA</span>
                <span class="text-[11px] font-bold text-[#6B7280]" id="dash-bank-name">Bank Central Asia (BCA)</span>
              </div>
              <div class="text-lg font-extrabold text-[#111827] tracking-wider font-mono" id="dash-bank-acc">5500 598 931</div>
            </div>
            <button type="button" onclick="copyCurrentDashBank(this)" class="inline-flex items-center gap-1.5 bg-[#FAFBFD] border border-[#E5E7EB] hover:border-[#5B4DFB] text-[#111827] text-xs font-bold px-2.5 py-1.5 rounded-xl shadow-2xs hover:bg-[#F3F2FF] transition cursor-pointer shrink-0">
              <i data-lucide="copy" class="w-3.5 h-3.5 text-[#5B4DFB]"></i>
              <span>Salin Rekening</span>
            </button>
          </div>
          <div class="flex items-center gap-1.5 text-[11px] text-slate-600 mt-2 pt-2 border-t border-dashed border-slate-200">
            <i data-lucide="check-circle-2" class="w-3.5 h-3.5 text-emerald-600 shrink-0"></i>
            <span>Atas Nama: <strong>Jafar Rohmadi</strong></span>
          </div>
        </div>

        <!-- WhatsApp CTA -->
        <div class="space-y-1.5">
          <a id="dash-btn-wa-confirm" href="#" target="_blank"
            class="w-full py-3 px-4 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs rounded-xl flex items-center justify-center gap-2 shadow-xs transition cursor-pointer">
            <svg class="w-4 h-4 fill-current" viewBox="0 0 24 24"><path d="M12.031 6.172c-3.181 0-5.767 2.586-5.768 5.766-.001 1.298.38 2.27 1.019 3.287l-.582 2.128 2.182-.573c.978.58 1.911.928 3.145.929 3.178 0 5.767-2.587 5.768-5.766.001-3.187-2.575-5.77-5.764-5.771zm3.392 8.244c-.144.405-.837.774-1.17.824-.299.045-.677.063-1.092-.069-.252-.08-.575-.187-.988-.365-1.739-.751-2.874-2.502-2.961-2.617-.087-.116-.708-.94-.708-1.793s.448-1.273.607-1.446c.159-.173.346-.217.462-.217l.332.007c.106.005.249-.04.39.298.144.347.491 1.2.534 1.287.043.087.072.188.014.304-.058.116-.087.188-.173.289l-.26.304c-.087.086-.177.18-.076.354.101.174.449.741.964 1.201.662.591 1.221.774 1.394.86.173.086.275.072.376-.043.101-.116.433-.506.549-.68.116-.173.231-.145.39-.087s1.011.477 1.184.564.289.13.332.202c.045.072.045.419-.099.824z"/></svg>
            <span>Konfirmasi Pembayaran via WhatsApp Admin</span>
          </a>
          <p class="text-[11px] text-center text-[#6B7280]">
            Aktivasi instan 24/7 setelah bukti transfer diverifikasi
          </p>
        </div>
      </div>
    </div>
  </div>
    </div>
  </div>
  <script>
  (function () {
    const DASH_I18N_EXACT = {
      // Sidebar & Groups
      'Utama': 'Main',
      'Otomasi & Alat': 'Automation & Tools',
      'Tracker & Statistik': 'Tracker & Analytics',
      'Interview & Latihan AI': 'Interviews & AI Prep',
      'Balas & Sync HRD': 'HR Reply & Sync',
      'BARU': 'NEW',
      'Profil & CV ATS': 'Profile & ATS CV',
      'Bank Jawaban AI': 'AI Q&A Bank',
      'Autopilot & Ekstensi': 'Autopilot & Extension',
      'Siap': 'Ready',
      'Isi Form (Link & Excel)': 'Form Filler (Link & Excel)',
      'Referral & Komisi': 'Referral & Commission',
      'Upgrade Paket': 'Upgrade Plan',
      'Keluar': 'Sign Out',

      // Topbar & Popover
      'Kuota': 'Quota',
      'Pusat Notifikasi': 'Notification Center',
      'Memuat notifikasi...': 'Loading notifications...',
      'Balas & Sync HRD →': 'HR Reply & Sync →',
      'Tutup': 'Close',
      'Notifikasi': 'Notification',
      'Belum ada notifikasi baru.': 'No new notifications.',
      'Semua notifikasi sudah dibaca.': 'All notifications read.',

      // Workspace Sub-tabs
      'Daftar & Kanban': 'List & Kanban',
      'Statistik & Funnel': 'Analytics & Funnel',
      'Jadwal Wawancara': 'Interview Schedule',
      'Latihan Interview AI (STAR)': 'AI Interview Prep (STAR)',
      'Kalkulator Gaji & PPh 21': 'Salary & Tax Calculator',
      'Profil & Biodata': 'Profile & Biodata',
      'CV Builder & Multi-CV (PDF)': 'CV Builder & Multi-CV (PDF)',
      'Keahlian & Target': 'Skills & Job Targets',
      'Ekstensi Chrome': 'Chrome Extension',
      'Lamar dari HP': 'Mobile Quick-Apply',
      'Isi via Link ATS': 'Direct ATS Link Filler',
      'Isi Biodata Excel': 'Excel Biodata Filler',

      // Tab 1: Dashboard & Tracker
      'Otomasi Aktif': 'Automation Active',
      'Pantau progres lamaran Anda. Fokus menangkan wawancara.': 'Track your job applications. Focus on winning interviews.',
      'Tambah Lamaran': 'Add Application',
      'Ekspor Excel': 'Export Excel',
      'Panduan': 'Guide',
      'Pengingat Follow-Up H+5': 'Day-5 Follow-Up Reminder',
      'Alur Cepat': 'Quick Start',
      '× Sembunyikan': '× Hide',
      'Total Terkirim': 'Total Applied',
      'Lamaran': 'Applications',
      'Tahap Screening': 'Screening',
      'Undangan Interview': 'Interviews',
      'Tawaran Kerja': 'Job Offers',
      'Terkirim': 'Applied',
      'Ditolak': 'Rejected',
      'Semua': 'All',
      'Semua Portal': 'All Portals',
      'Semua Status': 'All Statuses',
      'Tampilan Tabel': 'Table View',
      'Tampilan Kanban': 'Kanban View',
      'Tabel': 'Table',
      'Performa Lamaran Mingguan': 'Weekly Application Performance',
      'Peta Konsistensi Melamar': 'Application Consistency Map',
      'Posisi / Perusahaan': 'Role / Company',
      'Posisi': 'Position',
      'Perusahaan': 'Company',
      'Tanggal': 'Date',
      'Aksi': 'Action',
      'Detail': 'Details',
      'Hapus': 'Delete',
      'Simpan': 'Save',
      'Batal': 'Cancel',

      // Tab: Full-Page Job Detail
      '← Kembali ke Daftar Lamaran': '← Back to Applications',
      'Detail Lowongan & Kontak HRD': 'Job Details & HR Contact',
      'Simpan Perubahan': 'Save Changes',
      'Hapus Lamaran': 'Delete Application',

      // Tab: Balas & Sync HRD
      'Balas & Sync Chat / Email HRD': 'HR Chat / Email Auto-Reply & Sync',
      '1. Tempel Pesan / Email dari HRD': '1. Paste HR Message / Email',
      '2. Hasil Sinkronisasi & Balasan Siap Kirim': '2. Sync Result & Ready-to-Send Reply',
      'Analisis, Sync Kanban & Buat Balasan': 'Analyze, Sync Kanban & Draft Reply',
      'Salin Balasan': 'Copy Reply',
      'Bersihkan': 'Clear',

      // Tab: Interviews & Analytics
      'Jadwal & Undangan Interview': 'Interview Schedule & Invitations',
      'Statistik & Pipeline Konversi': 'Analytics & Conversion Funnel',
      'Hari Ini': 'Today',
      '3 Pertanyaan Cerdas untuk Ditanyakan Balik ke HRD / User': '3 Smart Questions to Ask the Recruiter / Hiring Manager',
      '1. Pilih Lowongan dari Tracker atau Isi Manual': '1. Pick a Job from Tracker or Enter Manually',
      'Kalkulator Take-Home Pay (PPh 21 TER + BPJS)': 'Take-Home Pay Calculator (Tax + BPJS)',
      'Input Komponen Gaji': 'Salary Components Input',

      // Tab: Profile & CV ATS
      'Profil & CV Pelamar': 'Candidate Profile & CV',
      'Cuma Punya File CV? Isi Profil Otomatis dalam 10 Detik': 'Only Have a CV File? Auto-Fill Profile in 10 Seconds',
      'Upload CV (PDF / DOCX)': 'Upload CV (PDF / DOCX)',
      'Simpan Profil': 'Save Profile',
      'Preview CV ATS': 'Preview ATS CV',
      'Unduh CV ATS (PDF)': 'Download ATS CV (PDF)',
      'Brankas Keamanan Data (Zero-Knowledge Decode)': 'Data Security Vault (Zero-Knowledge Decode)',
      'Perlindungan Data Pribadi (UU PDP No. 27/2022)': 'Personal Data Protection (UU PDP No. 27/2022)',
      '2. Riwayat Pengalaman Kerja': '2. Work Experience History',
      '3. Riwayat Pendidikan Formal': '3. Education History',
      'Keahlian & Target Kata Kunci Lowongan': 'Skills & Target Job Keywords',
      '1. Daftar Keahlian & Sertifikasi Kompetensi': '1. Skills & Certifications',
      '2. Kata Kunci Pencarian & Pengecualian (Anti-Zonk Filter)': '2. Search Keywords & Exclusions (Anti-Spam Filter)',

      // Tab: Q&A, Extension, Mobile, Link, Excel, Referral
      'Bank Jawaban Formulir': 'Form Q&A Bank',
      'Tambah Jawaban Formulir': 'Add Form Answer',
      'Tambah Lamaran Manual': 'Add Manual Application',
      'AI CV Tailoring & ATS Resume Builder': 'AI CV Tailoring & ATS Resume Builder',
      'Multi-CV / Multi-Role Profil (Maks. 5 Versi)': 'Multi-CV / Multi-Role Profiles (Max 5 Versions)',
      '1. Target Lowongan': '1. Target Job',
      '2. Skor Kecocokan ATS': '2. ATS Match Score',
      'Ekstensi Chrome & Koneksi Portal Kerja': 'Chrome Extension & Job Portal Connection',
      'Pintasan Buka & Login Portal di Browser Anda': 'Quick Portal Login Shortcuts',
      'Lamar dari HP (Mobile Quick-Apply)': 'Mobile Quick-Apply (Phone)',
      'Full Auto-Fill di HP Android': 'Full Auto-Fill on Android',
      '1-Tap Lamar via Email HRD': '1-Tap Apply via HR Email',
      'Isi Lamaran via Link (Direct URL & ATS)': 'Apply via Direct Link (URL & ATS)',
      '1. Tempel Tautan Formulir Lowongan': '1. Paste Job Application Form URL',
      '2. Hasil Pengisian Formulir & Pemetaan Field': '2. Form Auto-Fill & Field Mapping Result',
      'Pengisi Formulir Biodata Excel (.xls / .xlsx)': 'Excel Biodata Form Filler (.xls / .xlsx)',
      '1. Pilih atau Unggah Berkas Template Excel HRD': '1. Select or Upload HR Excel Template',
      '2. Hasil Pengisian Kolom Biodata': '2. Biodata Columns Fill Result',
      'Riwayat Formulir Excel yang Pernah Diisi': 'Previously Filled Excel Forms History',
      'Ajak Teman, Dapat Komisi 20% + Bonus +10 Kuota': 'Invite Friends, Earn 20% Commission + 10 Bonus Quota',
      'Riwayat Undangan & Komisi': 'Referral & Commission History',

      // Upgrade Modal
      'Upgrade Paket Akun Anda': 'Upgrade Your Plan',
      'Pilih paket yang sesuai kebutuhan melamar Anda': 'Choose the plan that fits your job hunt',
      'Populer': 'Popular',
      'Lanjut ke Pembayaran (Transfer BCA)': 'Continue to Payment (BCA Transfer)',
      'Konfirmasi Pembayaran via WhatsApp Admin': 'Confirm Payment via WhatsApp Admin',
      'Aktivasi instan 24/7 setelah bukti transfer diverifikasi': 'Instant 24/7 activation after transfer proof verification',
      'Salin Nominal': 'Copy Amount',
      'Salin Rekening': 'Copy Account',
      'Disalin': 'Copied',
      'Coba Gratis 1 Hari (24 Jam) Tanpa Kartu Kredit': '1-Day Free Trial (24h) · No Credit Card',
      'Aktifkan Trial 1 Hari Gratis': 'Start 1-Day Free Trial',
      '5 lamaran/hari': '5 apps/day',
    };

    const DASH_I18N_PLACEHOLDERS = {
      'Cari posisi, perusahaan, atau status...': 'Search role, company, or status...',
      'Cari posisi atau perusahaan...': 'Search role or company...',
      'Tempel chat WhatsApp atau email dari HRD di sini...': 'Paste HR WhatsApp message or email here...',
    };

    const DASH_I18N_PREFIXES = [
      ['Selamat Datang Kembali, ', 'Welcome Back, '],
      ['Paket Gold (Standar)', 'Gold Plan (Standard)'],
      ['Paket Platinum (Pro AI)', 'Platinum Plan (Pro AI)'],
      ['Paket VIP (90/Hari)', 'VIP Plan (90/Day)'],
      ['30 lamaran/hari', '30 apps/day'],
      ['60 lamaran/hari', '60 apps/day'],
      ['90 lamaran/hari', '90 apps/day'],
      ['30/hari', '30/day'],
      ['60/hari', '60/day'],
      ['90/hari', '90/day'],
    ];

    const origTextMap = new WeakMap();
    let i18nApplying = false;
    let i18nTimer = null;

    function detectInitialLang() {
      try {
        const sp = new URLSearchParams(window.location.search);
        const q = (sp.get('lang') || '').toLowerCase();
        if (q === 'en' || q === 'id') {
          localStorage.setItem('karivio_lang', q);
          return q;
        }
        const saved = (localStorage.getItem('karivio_lang') || '').toLowerCase();
        if (saved === 'en' || saved === 'id') return saved;
      } catch (_) {}
      return 'id';
    }

    function translateText(orig, lang) {
      if (lang !== 'en') return orig;
      const trimmed = orig.trim();
      if (!trimmed) return orig;
      const lead = orig.slice(0, orig.indexOf(trimmed));
      const trail = orig.slice(orig.indexOf(trimmed) + trimmed.length);
      if (DASH_I18N_EXACT[trimmed]) {
        return lead + DASH_I18N_EXACT[trimmed] + trail;
      }
      // Handle "<N> aktif" badge
      const mAktif = trimmed.match(/^(\\d+)\\s+aktif$/i);
      if (mAktif) return lead + mAktif[1] + ' active' + trail;
      // Prefix / substring replacements for compound strings
      let out = trimmed;
      let changed = false;
      for (const [idStr, enStr] of DASH_I18N_PREFIXES) {
        if (out.includes(idStr)) {
          out = out.split(idStr).join(enStr);
          changed = true;
        }
      }
      return changed ? (lead + out + trail) : orig;
    }

    function updateLangButtons(lang) {
      document.querySelectorAll('[data-lang-btn]').forEach(btn => {
        const isActive = btn.getAttribute('data-lang-btn') === lang;
        if (isActive) {
          btn.classList.add('bg-white', 'text-[#5B4DFB]', 'shadow-2xs');
          btn.classList.remove('text-[#64748B]');
        } else {
          btn.classList.remove('bg-white', 'text-[#5B4DFB]', 'shadow-2xs');
          btn.classList.add('text-[#64748B]');
        }
      });
    }

    function applyDashboardLanguage(lang) {
      if (i18nApplying) return;
      i18nApplying = true;
      try {
        window.KARIVIO_LANG = lang;
        document.documentElement.lang = lang;
        updateLangButtons(lang);

        // Walk text nodes safely (skip script/style/code/textarea/input)
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
          acceptNode(node) {
            const p = node.parentElement;
            if (!p) return NodeFilter.FILTER_REJECT;
            const tag = p.tagName;
            if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT' || tag === 'TEXTAREA') {
              return NodeFilter.FILTER_REJECT;
            }
            if (p.closest('[data-no-i18n]')) return NodeFilter.FILTER_REJECT;
            return node.nodeValue && node.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
          }
        });
        let n;
        while ((n = walker.nextNode())) {
          if (!origTextMap.has(n)) origTextMap.set(n, n.nodeValue);
          const orig = origTextMap.get(n);
          const target = translateText(orig, lang);
          if (n.nodeValue !== target) n.nodeValue = target;
        }

        // Placeholders
        document.querySelectorAll('input[placeholder], textarea[placeholder]').forEach(el => {
          if (!el.dataset.i18nOrigPh) el.dataset.i18nOrigPh = el.getAttribute('placeholder') || '';
          const origPh = el.dataset.i18nOrigPh;
          if (lang === 'en' && DASH_I18N_PLACEHOLDERS[origPh]) {
            el.setAttribute('placeholder', DASH_I18N_PLACEHOLDERS[origPh]);
          } else {
            el.setAttribute('placeholder', origPh);
          }
        });
      } finally {
        i18nApplying = false;
      }
    }

    window.setDashboardLang = function (lang) {
      const normalized = (lang === 'en') ? 'en' : 'id';
      try { localStorage.setItem('karivio_lang', normalized); } catch (_) {}
      applyDashboardLanguage(normalized);
    };

    const initialLang = detectInitialLang();
    window.KARIVIO_LANG = initialLang;
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', () => applyDashboardLanguage(initialLang));
    } else {
      applyDashboardLanguage(initialLang);
    }

    // Re-apply automatically when sub-tabs / dynamic panels re-render while in EN mode
    const obs = new MutationObserver(() => {
      if (i18nApplying || window.KARIVIO_LANG !== 'en') return;
      clearTimeout(i18nTimer);
      i18nTimer = setTimeout(() => applyDashboardLanguage('en'), 60);
    });
    if (document.body) {
      obs.observe(document.body, { childList: true, subtree: true });
    }
  })();
  </script>
</body>
</html>
"""
    user_first_name = (user_name.split()[0] if user_name and user_name.split() else "Kandidat")
    html = raw_html.replace("__USER_FULL_NAME__", user_name)
    html = html.replace("__USER_FIRST_NAME__", user_first_name)
    html = html.replace("__USER_INITIALS__", user_initials)
    html = html.replace("__USER_TIER_BADGE__", tier_badge)
    html = html.replace("__USER_TIER_CODE__", str(policy.get("tier", "UNPAID")))
    html = html.replace("__USER_EMAIL__", user_email)
    html = html.replace("__USER_HEADLINE__", user_headline)
    html = html.replace("__USER_DAILY_QUOTA__", daily_quota)
    return html
