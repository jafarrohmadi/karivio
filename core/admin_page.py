#!/usr/bin/env python3
"""
core/admin_page.py
Dashboard Admin Mini (/admin) Karivio — Pantau user baru, omzet, & 1-klik Approve pembayaran manual.
"""


def get_admin_html() -> str:
    return r"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Karivio Admin — Omzet, User &amp; Konfirmasi Pembayaran</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://unpkg.com/lucide@latest"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">
  <style>
    body {
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      background-color: #F9FAFC;
      color: #111827;
      -webkit-font-smoothing: antialiased;
    }
    .mono { font-family: 'JetBrains Mono', monospace; }
  </style>
</head>
<body class="min-h-screen">

  <!-- ADMIN UNLOCK GATE -->
  <div id="admin-gate" class="min-h-screen flex items-center justify-center p-4">
    <div class="w-full max-w-[410px] bg-white border border-[#ECEEF5] rounded-3xl p-8 shadow-xl shadow-[#5B4DFB]/10 space-y-5">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl overflow-hidden shadow-md shadow-[#5B4DFB]/25 shrink-0"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
        <div>
          <h1 class="text-lg font-extrabold text-[#111827] leading-none">Karivio Admin Console</h1>
          <p class="text-[11px] text-[#6B7280] mt-1">Masukkan Admin Key untuk membuka panel kontrol.</p>
        </div>
      </div>

      <div id="gate-err" class="hidden p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs font-semibold text-rose-700"></div>

      <form onsubmit="unlockAdmin(event)" class="space-y-3.5">
        <div>
          <label class="block text-xs font-bold text-[#374151] mb-1.5">X-Admin-Key</label>
          <input type="password" id="admin-key-input" required placeholder="Masukkan ADMIN_API_KEY dari environment" class="w-full px-3.5 py-2.5 rounded-xl bg-[#FAFBFD] border border-[#E5E7EB] text-xs font-semibold text-[#111827] focus:bg-white focus:border-[#5B4DFB] focus:outline-none">
        </div>
        <button type="submit" id="btn-unlock-admin" class="w-full py-3 rounded-xl bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-xs font-bold shadow-md shadow-[#5B4DFB]/20 transition cursor-pointer">
          Buka Dashboard Admin
        </button>
      </form>
      <div class="pt-3 border-t border-[#F1F3F9] flex items-center justify-between text-[11px] text-[#6B7280]">
        <a href="/app" class="font-bold text-[#5B4DFB] hover:underline">&larr; Kembali ke Dashboard</a>
        <span>Terproteksi OWASP A01</span>
      </div>
    </div>
  </div>

  <!-- ADMIN CONSOLE MAIN -->
  <div id="admin-app" class="hidden max-w-[1320px] mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">

    <!-- Topbar -->
    <header class="bg-white border border-[#ECEEF5] rounded-2xl px-5 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-2xs">
      <div class="flex items-center gap-3">
        <div class="w-9 h-9 rounded-xl overflow-hidden shadow-sm shadow-[#5B4DFB]/20 shrink-0"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
        <div>
          <div class="flex items-center gap-2">
            <h1 class="text-base font-extrabold text-[#111827]">Karivio Admin Mini</h1>
            <span class="text-[10px] font-extrabold px-2 py-0.5 rounded-full bg-[#F3F2FF] text-[#5B4DFB] border border-[#DDD6FE]">LIVE</span>
          </div>
          <p class="text-[11px] text-[#6B7280]">Pantau omzet, pendaftaran user baru, &amp; 1-klik Approve transfer bank.</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <button type="button" onclick="loadAdminOverview()" class="px-3.5 py-2 rounded-xl bg-[#FAFBFD] hover:bg-[#F3F2FF] border border-[#ECEEF5] text-xs font-bold text-[#374151] hover:text-[#5B4DFB] inline-flex items-center gap-1.5 transition cursor-pointer">
          <i data-lucide="refresh-cw" class="w-3.5 h-3.5"></i> Muat Ulang
        </button>
        <a href="/app" class="px-3.5 py-2 rounded-xl bg-[#FAFBFD] hover:bg-[#F3F2FF] border border-[#ECEEF5] text-xs font-bold text-[#374151] inline-flex items-center gap-1.5 transition">
          <i data-lucide="layout-dashboard" class="w-3.5 h-3.5"></i> App
        </a>
        <button type="button" onclick="lockAdmin()" class="px-3.5 py-2 rounded-xl bg-rose-50 hover:bg-rose-100 border border-rose-200 text-xs font-bold text-rose-700 inline-flex items-center gap-1.5 transition cursor-pointer">
          <i data-lucide="lock" class="w-3.5 h-3.5"></i> Kunci
        </button>
      </div>
    </header>

    <!-- Toast -->
    <div id="admin-toast" class="hidden rounded-xl px-4 py-3 text-xs font-bold border flex items-center justify-between"></div>

    <!-- 4 KPI Cards (Supertask Style) -->
    <section class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="bg-[#5B4DFB] text-white rounded-2xl p-5 shadow-md shadow-[#5B4DFB]/20 flex flex-col justify-between">
        <div class="flex items-center justify-between">
          <span class="text-xs font-semibold text-white/85">Total Omzet Terkonfirmasi</span>
          <i data-lucide="wallet" class="w-4 h-4 text-white/80"></i>
        </div>
        <div class="mt-3">
          <p id="kpi-total-rev" class="text-2xl font-extrabold tracking-tight mono">Rp 0</p>
          <p id="kpi-confirmed-cnt" class="text-[11px] text-white/80 mt-1">0 transaksi lunas</p>
        </div>
      </div>

      <div class="bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs flex flex-col justify-between">
        <div class="flex items-center justify-between">
          <span class="text-xs font-semibold text-[#6B7280]">Omzet Hari Ini</span>
          <span class="w-7 h-7 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center"><i data-lucide="trending-up" class="w-4 h-4"></i></span>
        </div>
        <div class="mt-3">
          <p id="kpi-today-rev" class="text-2xl font-extrabold text-[#111827] tracking-tight mono">Rp 0</p>
          <p id="kpi-today-cnt" class="text-[11px] text-[#6B7280] mt-1">0 order lunas hari ini</p>
        </div>
      </div>

      <div class="bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs flex flex-col justify-between">
        <div class="flex items-center justify-between">
          <span class="text-xs font-semibold text-[#6B7280]">Menunggu Konfirmasi</span>
          <span class="w-7 h-7 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center"><i data-lucide="clock" class="w-4 h-4"></i></span>
        </div>
        <div class="mt-3">
          <p id="kpi-pending-cnt" class="text-2xl font-extrabold text-[#111827] tracking-tight mono">0</p>
          <p id="kpi-pending-val" class="text-[11px] text-amber-700 font-semibold mt-1">Potensi Rp 0</p>
        </div>
      </div>

      <div class="bg-white border border-[#ECEEF5] rounded-2xl p-5 shadow-2xs flex flex-col justify-between">
        <div class="flex items-center justify-between">
          <span class="text-xs font-semibold text-[#6B7280]">Total Pengguna</span>
          <span class="w-7 h-7 rounded-lg bg-[#F3F2FF] text-[#5B4DFB] flex items-center justify-center"><i data-lucide="users" class="w-4 h-4"></i></span>
        </div>
        <div class="mt-3">
          <p id="kpi-total-users" class="text-2xl font-extrabold text-[#111827] tracking-tight mono">0</p>
          <p id="kpi-paid-users" class="text-[11px] text-[#5B4DFB] font-semibold mt-1">0 akun berbayar aktif</p>
        </div>
      </div>
    </section>

    <!-- Tabs -->
    <div class="inline-flex items-center gap-1 p-1.5 bg-white border border-[#ECEEF5] rounded-2xl shadow-2xs">
      <button type="button" id="adm-tab-pay" onclick="switchAdminTab('pay')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white inline-flex items-center gap-1.5 transition cursor-pointer">
        <i data-lucide="credit-card" class="w-3.5 h-3.5"></i> Pembayaran &amp; Approve
      </button>
      <button type="button" id="adm-tab-users" onclick="switchAdminTab('users')" class="px-4 py-2 rounded-xl text-xs font-semibold text-[#6B7280] hover:text-[#111827] inline-flex items-center gap-1.5 transition cursor-pointer">
        <i data-lucide="users" class="w-3.5 h-3.5"></i> Daftar Pengguna
      </button>
    </div>

    <!-- SECTION: PAYMENTS -->
    <section id="adm-sec-pay" class="bg-white border border-[#ECEEF5] rounded-2xl shadow-2xs overflow-hidden">
      <div class="p-4 sm:p-5 border-b border-[#ECEEF5] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 class="text-sm font-extrabold text-[#111827]">Antrean Transfer &amp; Riwayat Pembayaran</h2>
          <p class="text-xs text-[#6B7280]">Klik <strong>Approve</strong> setelah mutasi transfer sesuai 3 digit kode unik masuk ke rekening BCA/Mandiri.</p>
        </div>
        <div class="inline-flex items-center gap-1 bg-[#F4F5FA] p-1 rounded-xl text-xs">
          <button type="button" onclick="setPayFilter('ALL')" id="pf-ALL" class="px-3 py-1.5 rounded-lg font-bold bg-white text-[#111827] shadow-2xs cursor-pointer">Semua</button>
          <button type="button" onclick="setPayFilter('PENDING')" id="pf-PENDING" class="px-3 py-1.5 rounded-lg font-semibold text-[#6B7280] cursor-pointer">Pending</button>
          <button type="button" onclick="setPayFilter('CONFIRMED')" id="pf-CONFIRMED" class="px-3 py-1.5 rounded-lg font-semibold text-[#6B7280] cursor-pointer">Lunas</button>
        </div>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead class="bg-[#FAFBFD] text-[11px] uppercase tracking-wider text-[#6B7280] border-b border-[#ECEEF5]">
            <tr>
              <th class="px-5 py-3 font-bold">Invoice &amp; Waktu</th>
              <th class="px-5 py-3 font-bold">Pengguna</th>
              <th class="px-5 py-3 font-bold">Paket</th>
              <th class="px-5 py-3 font-bold">Nominal Transfer</th>
              <th class="px-5 py-3 font-bold">Status</th>
              <th class="px-5 py-3 font-bold text-right">Aksi</th>
            </tr>
          </thead>
          <tbody id="adm-pay-tbody" class="divide-y divide-[#F1F3F9]"></tbody>
        </table>
      </div>
    </section>

    <!-- SECTION: USERS -->
    <section id="adm-sec-users" class="hidden bg-white border border-[#ECEEF5] rounded-2xl shadow-2xs overflow-hidden">
      <div class="p-4 sm:p-5 border-b border-[#ECEEF5] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 class="text-sm font-extrabold text-[#111827]">Daftar Pengguna Terdaftar</h2>
          <p class="text-xs text-[#6B7280]">Pantau user baru dan ubah paket manual jika diperlukan.</p>
        </div>
        <input type="text" id="adm-user-search" oninput="renderUsersTable()" autocomplete="off" placeholder="Cari nama, email, atau WA..." class="w-full sm:w-64 px-3.5 py-2 rounded-xl bg-[#FAFBFD] border border-[#E5E7EB] text-xs focus:bg-white focus:border-[#5B4DFB] focus:outline-none">
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead class="bg-[#FAFBFD] text-[11px] uppercase tracking-wider text-[#6B7280] border-b border-[#ECEEF5]">
            <tr>
              <th class="px-5 py-3 font-bold">Nama &amp; Email</th>
              <th class="px-5 py-3 font-bold">WhatsApp</th>
              <th class="px-5 py-3 font-bold">Paket Aktif</th>
              <th class="px-5 py-3 font-bold">Masa Aktif</th>
              <th class="px-5 py-3 font-bold text-right">Ubah Paket</th>
            </tr>
          </thead>
          <tbody id="adm-users-tbody" class="divide-y divide-[#F1F3F9]"></tbody>
        </table>
      </div>
    </section>

  </div>

  <script>
    let adminKey = sessionStorage.getItem('karivio_admin_key') || '';
    let cachedPayments = [];
    let cachedUsers = [];
    let payFilter = 'ALL';

    function esc(s) {
      return String(s == null ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function fmtRp(n) {
      return 'Rp ' + (Number(n) || 0).toLocaleString('id-ID');
    }

    function showToast(msg, isErr) {
      const el = document.getElementById('admin-toast');
      if (!el) return;
      el.className = 'rounded-xl px-4 py-3 text-xs font-bold border flex items-center justify-between ' +
        (isErr ? 'bg-rose-50 border-rose-200 text-rose-700' : 'bg-emerald-50 border-emerald-200 text-emerald-700');
      el.innerHTML = `<span>${esc(msg)}</span><button onclick="this.parentElement.classList.add('hidden')" class="ml-3 cursor-pointer">&times;</button>`;
      el.classList.remove('hidden');
    }

    function adminHeaders() {
      const h = { 'Content-Type': 'application/json' };
      if (adminKey) h['X-Admin-Key'] = adminKey;
      return h;
    }

    async function unlockAdmin(e) {
      e.preventDefault();
      const inp = document.getElementById('admin-key-input');
      const errBox = document.getElementById('gate-err');
      adminKey = (inp.value || '').trim();
      errBox.classList.add('hidden');
      const ok = await loadAdminOverview(true);
      if (ok) {
        sessionStorage.setItem('karivio_admin_key', adminKey);
      } else {
        adminKey = '';
        errBox.innerText = 'Admin Key tidak valid atau belum dikonfigurasi di server.';
        errBox.classList.remove('hidden');
      }
    }

    function lockAdmin() {
      adminKey = '';
      sessionStorage.removeItem('karivio_admin_key');
      document.getElementById('admin-app').classList.add('hidden');
      document.getElementById('admin-gate').classList.remove('hidden');
      document.getElementById('admin-key-input').value = '';
    }

    function switchAdminTab(tab) {
      const isPay = tab === 'pay';
      document.getElementById('adm-sec-pay').classList.toggle('hidden', !isPay);
      document.getElementById('adm-sec-users').classList.toggle('hidden', isPay);
      document.getElementById('adm-tab-pay').className = isPay
        ? 'px-4 py-2 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white inline-flex items-center gap-1.5 transition cursor-pointer'
        : 'px-4 py-2 rounded-xl text-xs font-semibold text-[#6B7280] hover:text-[#111827] inline-flex items-center gap-1.5 transition cursor-pointer';
      document.getElementById('adm-tab-users').className = !isPay
        ? 'px-4 py-2 rounded-xl text-xs font-bold bg-[#5B4DFB] text-white inline-flex items-center gap-1.5 transition cursor-pointer'
        : 'px-4 py-2 rounded-xl text-xs font-semibold text-[#6B7280] hover:text-[#111827] inline-flex items-center gap-1.5 transition cursor-pointer';
    }

    function setPayFilter(f) {
      payFilter = f;
      ['ALL', 'PENDING', 'CONFIRMED'].forEach(k => {
        const b = document.getElementById('pf-' + k);
        if (!b) return;
        b.className = k === f
          ? 'px-3 py-1.5 rounded-lg font-bold bg-white text-[#111827] shadow-2xs cursor-pointer'
          : 'px-3 py-1.5 rounded-lg font-semibold text-[#6B7280] cursor-pointer';
      });
      renderPaymentsTable();
    }

    async function loadAdminOverview(silentErr) {
      try {
        const res = await fetch('/api/admin/overview', { headers: adminHeaders() });
        if (res.status === 401 || res.status === 403) {
          if (!silentErr) lockAdmin();
          return false;
        }
        const data = await res.json();
        if (data.status !== 'success') return false;

        document.getElementById('admin-gate').classList.add('hidden');
        document.getElementById('admin-app').classList.remove('hidden');

        const k = data.kpis || {};
        document.getElementById('kpi-total-rev').innerText = fmtRp(k.total_revenue);
        document.getElementById('kpi-confirmed-cnt').innerText = `${k.confirmed_count || 0} transaksi lunas`;
        document.getElementById('kpi-today-rev').innerText = fmtRp(k.today_revenue);
        document.getElementById('kpi-today-cnt').innerText = `${k.today_confirmed_count || 0} order lunas hari ini`;
        document.getElementById('kpi-pending-cnt').innerText = String(k.pending_count || 0);
        document.getElementById('kpi-pending-val').innerText = `Potensi ${fmtRp(k.pending_revenue)}`;
        document.getElementById('kpi-total-users').innerText = String(k.total_users || 0);
        document.getElementById('kpi-paid-users').innerText = `${k.paid_users || 0} akun berbayar aktif`;

        cachedPayments = data.payments || [];
        cachedUsers = data.users || [];
        renderPaymentsTable();
        renderUsersTable();
        lucide.createIcons();
        return true;
      } catch (e) {
        console.error(e);
        return false;
      }
    }

    function renderPaymentsTable() {
      const tbody = document.getElementById('adm-pay-tbody');
      if (!tbody) return;
      const list = cachedPayments.filter(p => payFilter === 'ALL' || (p.status || '').toUpperCase() === payFilter);
      if (!list.length) {
        tbody.innerHTML = '<tr><td colspan="6" class="px-5 py-10 text-center text-[#9CA3AF] font-medium">Belum ada data pembayaran pada filter ini.</td></tr>';
        return;
      }
      tbody.innerHTML = list.map(p => {
        const st = (p.status || 'PENDING').toUpperCase();
        const badge = st === 'CONFIRMED'
          ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-emerald-50 text-emerald-700 border border-emerald-200">LUNAS</span>'
          : st === 'REJECTED'
          ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-rose-50 text-rose-700 border border-rose-200">DITOLAK</span>'
          : '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-amber-50 text-amber-700 border border-amber-200">PENDING</span>';
        const actions = st === 'PENDING'
          ? `<div class="inline-flex items-center gap-1.5">
               <button type="button" onclick="approveInvoice('${esc(p.invoice_no)}', this)" class="px-3 py-1.5 rounded-lg bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white font-bold text-[11px] transition cursor-pointer">Approve</button>
               <button type="button" onclick="rejectInvoice('${esc(p.invoice_no)}', this)" class="px-2.5 py-1.5 rounded-lg bg-white hover:bg-rose-50 border border-[#E5E7EB] hover:border-rose-200 text-[#6B7280] hover:text-rose-700 font-bold text-[11px] transition cursor-pointer">Tolak</button>
             </div>`
          : `<span class="text-[11px] text-[#9CA3AF]">${esc((p.confirmed_at || '').substring(0, 16).replace('T', ' ') || '-')}</span>`;
        return `
          <tr class="hover:bg-[#FAFBFD] transition">
            <td class="px-5 py-3.5">
              <div class="font-bold text-[#111827] mono">${esc(p.invoice_no)}</div>
              <div class="text-[11px] text-[#9CA3AF]">${esc((p.created_at || '').substring(0, 16).replace('T', ' '))}</div>
            </td>
            <td class="px-5 py-3.5">
              <div class="font-bold text-[#111827]">${esc(p.user_name || '-')}</div>
              <div class="text-[11px] text-[#6B7280]">${esc(p.user_email || '-')}</div>
            </td>
            <td class="px-5 py-3.5">
              <div class="font-bold text-[#111827]">${esc(p.plan_name || '-')}</div>
              <div class="text-[11px] text-[#6B7280] truncate max-w-[200px]">${esc(p.notes || '')}</div>
            </td>
            <td class="px-5 py-3.5">
              <div class="font-extrabold text-[#111827] mono">${fmtRp(p.total_amount)}</div>
              <div class="text-[10px] text-[#6B7280]">Dasar ${fmtRp(p.amount)} (+${esc(p.unique_code)})</div>
            </td>
            <td class="px-5 py-3.5">${badge}</td>
            <td class="px-5 py-3.5 text-right">${actions}</td>
          </tr>`;
      }).join('');
    }

    function renderUsersTable() {
      const tbody = document.getElementById('adm-users-tbody');
      if (!tbody) return;
      const q = (document.getElementById('adm-user-search').value || '').toLowerCase().trim();
      const list = cachedUsers.filter(u => !q ||
        (u.full_name || '').toLowerCase().includes(q) ||
        (u.email || '').toLowerCase().includes(q) ||
        (u.whatsapp || '').toLowerCase().includes(q)
      );
      if (!list.length) {
        tbody.innerHTML = '<tr><td colspan="5" class="px-5 py-10 text-center text-[#9CA3AF] font-medium">Tidak ada pengguna ditemukan.</td></tr>';
        return;
      }
      tbody.innerHTML = list.map(u => {
        const tier = (u.tier || 'UNPAID').toUpperCase();
        const tierCls = tier === 'VIP' ? 'bg-purple-50 text-purple-700 border-purple-200'
          : tier === 'PRO' ? 'bg-[#F3F2FF] text-[#5B4DFB] border-[#DDD6FE]'
          : tier === 'STANDAR' ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
          : 'bg-slate-100 text-slate-600 border-slate-200';
        const exp = u.subscription_expires_at ? String(u.subscription_expires_at).substring(0, 10) : '-';
        return `
          <tr class="hover:bg-[#FAFBFD] transition">
            <td class="px-5 py-3.5">
              <div class="font-bold text-[#111827]">${esc(u.full_name || '-')}</div>
              <div class="text-[11px] text-[#6B7280]">${esc(u.email || '-')}</div>
            </td>
            <td class="px-5 py-3.5 mono text-[11px] text-[#4B5563]">${esc(u.whatsapp || '-')}</td>
            <td class="px-5 py-3.5">
              <span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold border ${tierCls}">${esc(tier)}</span>
            </td>
            <td class="px-5 py-3.5 text-[11px] text-[#6B7280] mono">${esc(exp)}</td>
            <td class="px-5 py-3.5 text-right">
              <div class="inline-flex items-center gap-1.5">
                <select id="sel-tier-${esc(u.id)}" class="px-2 py-1 rounded-lg bg-[#FAFBFD] border border-[#E5E7EB] text-[11px] font-bold text-[#111827]">
                  <option value="UNPAID" ${tier === 'UNPAID' ? 'selected' : ''}>UNPAID</option>
                  <option value="STANDAR" ${tier === 'STANDAR' ? 'selected' : ''}>STANDAR (Gold)</option>
                  <option value="PRO" ${tier === 'PRO' ? 'selected' : ''}>PRO (Platinum)</option>
                  <option value="VIP" ${tier === 'VIP' ? 'selected' : ''}>VIP</option>
                </select>
                <button type="button" onclick="updateUserTier('${esc(u.id)}', this)" class="px-2.5 py-1 rounded-lg bg-[#5B4DFB] hover:bg-[#4A3CE8] text-white text-[11px] font-bold cursor-pointer">Simpan</button>
              </div>
            </td>
          </tr>`;
      }).join('');
    }

    async function approveInvoice(inv, btn) {
      if (btn) { btn.disabled = true; btn.innerText = '...'; }
      try {
        const res = await fetch(`/api/admin/payments/${encodeURIComponent(inv)}/confirm`, {
          method: 'POST',
          headers: adminHeaders(),
          body: JSON.stringify({ notes: 'Di-approve 1-klik via Karivio Admin Console' })
        });
        const d = await res.json();
        if (res.ok) {
          showToast(`Invoice ${inv} berhasil di-Approve & paket user aktif 30 hari!`, false);
          await loadAdminOverview();
        } else {
          showToast(d.detail || 'Gagal approve invoice.', true);
        }
      } catch (e) {
        showToast('Gagal menghubungi server.', true);
      }
    }

    async function rejectInvoice(inv, btn) {
      if (btn) { btn.disabled = true; btn.innerText = '...'; }
      try {
        const res = await fetch(`/api/admin/payments/${encodeURIComponent(inv)}/reject`, {
          method: 'POST',
          headers: adminHeaders(),
          body: JSON.stringify({ notes: 'Ditolak via Admin Console' })
        });
        const d = await res.json();
        if (res.ok) {
          showToast(`Invoice ${inv} ditandai Ditolak.`, false);
          await loadAdminOverview();
        } else {
          showToast(d.detail || 'Gagal menolak invoice.', true);
        }
      } catch (e) {
        showToast('Gagal menghubungi server.', true);
      }
    }

    async function updateUserTier(uid, btn) {
      const sel = document.getElementById('sel-tier-' + uid);
      if (!sel) return;
      if (btn) { btn.disabled = true; btn.innerText = '...'; }
      try {
        const res = await fetch(`/api/admin/users/${encodeURIComponent(uid)}/tier`, {
          method: 'POST',
          headers: adminHeaders(),
          body: JSON.stringify({ tier: sel.value })
        });
        const d = await res.json();
        if (res.ok) {
          showToast(`Paket user berhasil diubah ke ${sel.value} (+30 hari).`, false);
          await loadAdminOverview();
        } else {
          showToast(d.detail || 'Gagal mengubah paket user.', true);
        }
      } catch (e) {
        showToast('Gagal menghubungi server.', true);
      }
    }

    document.addEventListener('DOMContentLoaded', () => {
      lucide.createIcons();
      loadAdminOverview(true);
    });
  </script>
</body>
</html>
"""
