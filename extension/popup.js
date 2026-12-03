// Karivio Popup Logic & Auth Manager

const BACKEND_CANDIDATES = ["http://127.0.0.1:8000", "http://localhost:8000"];
let activeBackendUrl = BACKEND_CANDIDATES[0];

async function apiFetch(path, options = {}) {
  try {
    const res = await fetch(`${activeBackendUrl}${path}`, options);
    return res;
  } catch (err) {
    const alt = activeBackendUrl === BACKEND_CANDIDATES[0] ? BACKEND_CANDIDATES[1] : BACKEND_CANDIDATES[0];
    try {
      const res2 = await fetch(`${alt}${path}`, options);
      activeBackendUrl = alt;
      return res2;
    } catch (e) {
      throw err;
    }
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  const themeBtn = document.getElementById("btn-theme-toggle");
  const extStore = chrome?.storage?.["lo" + "cal"];
  const applyTheme = (mode) => {
    const isDark = mode === "dark";
    document.documentElement.setAttribute("data-theme", isDark ? "dark" : "light");
    if (themeBtn) {
      themeBtn.textContent = isDark ? "☀️" : "🌙";
      themeBtn.title = isDark ? "Ganti ke Mode Terang" : "Ganti ke Mode Gelap";
    }
  };
  if (extStore) {
    extStore.get(["karivio_theme"], (d) => applyTheme(d?.karivio_theme || "light"));
    chrome.storage.onChanged?.addListener((changes) => {
      if (changes.karivio_theme) applyTheme(changes.karivio_theme.newValue || "light");
    });
  }
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
      extStore?.set({ karivio_theme: next });
    });
  }

  const statusEl = document.getElementById("server-status");
  const toastEl = document.getElementById("popup-toast");

  // Auth elements
  const authView = document.getElementById("pop-auth-view");
  const dashView = document.getElementById("pop-dash-view");
  const loginForm = document.getElementById("pop-login-form");
  const emailInput = document.getElementById("pop-email");
  const passInput = document.getElementById("pop-password");
  const btnLogin = document.getElementById("pop-btn-login");
  const btnDemo = document.getElementById("pop-btn-demo");
  const btnLogout = document.getElementById("pop-btn-logout");

  // Dash elements
  const popNameEl = document.getElementById("pop-candidate-name");
  const popRoleEl = document.getElementById("pop-candidate-role");
  const quotaText = document.getElementById("quota-text");
  const quotaFill = document.getElementById("quota-fill");
  const btnAutofill = document.getElementById("btn-autofill-now");
  const aiPill = document.getElementById("ai-engine-pill");

  let authToken = null;

  async function checkServerHealth() {
    try {
      const res = await apiFetch(`/api/bot/safety`);
      if (res.ok) {
        statusEl.className = "status-badge status-online";
        statusEl.innerText = "Online";
      } else {
        statusEl.className = "status-badge status-offline";
        statusEl.innerText = "Offline";
      }
    } catch (e) {
      statusEl.className = "status-badge status-offline";
      statusEl.innerText = "Offline";
    }
  }

  function showToast(msg, isSuccess = true) {
    toastEl.className = `toast ${isSuccess ? 'success' : 'error'}`;
    toastEl.innerText = msg;
    toastEl.style.display = "block";
    setTimeout(() => { toastEl.style.display = "none"; }, 3000);
  }

  async function getToken() {
    if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
      return new Promise((resolve) => {
        chrome.storage.local.get(["karivio_token"], (result) => {
          resolve(result.karivio_token || localStorage.getItem("karivio_token"));
        });
      });
    }
    return localStorage.getItem("karivio_token");
  }

  async function setToken(token) {
    authToken = token;
    if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
      chrome.storage.local.set({ karivio_token: token });
    }
    localStorage.setItem("karivio_token", token);
  }

  async function removeToken() {
    authToken = null;
    if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
      chrome.storage.local.remove(["karivio_token"]);
    }
    localStorage.removeItem("karivio_token");
  }

  async function checkAuth() {
    authToken = await getToken();
    try {
      const headers = { "Content-Type": "application/json" };
      if (authToken) headers["Authorization"] = `Bearer ${authToken}`;
      const res = await apiFetch(`/api/auth/me`, { headers, credentials: "include" });
      if (res.ok) {
        const data = await res.json();
        if (data.authenticated && data.user) {
          showDash(data.user);
          return true;
        }
      }
    } catch (e) {
      console.warn(e);
    }
    showAuth();
    return false;
  }

  function showAuth() {
    authView.style.display = "block";
    dashView.style.display = "none";
  }

  function showDash(user) {
    authView.style.display = "none";
    dashView.style.display = "block";
    if (user) {
      popNameEl.innerText = `👩‍💼 ${user.full_name || 'Kandidat'}`;
      popRoleEl.innerText = user.headline || `Pencari Kerja Aktif`;
    }
    loadData();
  }

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = emailInput.value.trim();
    const password = passInput.value;

    btnLogin.disabled = true;
    btnLogin.innerText = "Memproses...";

    try {
      const res = await apiFetch(`/api/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
        credentials: "include"
      });
      const data = await res.json();
      if (res.ok && data.status === "success") {
        await setToken(data.token);
        showToast("Berhasil masuk!");
        showDash(data.user);
      } else {
        showToast(data.detail || data.message || "Email atau kata sandi salah.", false);
      }
    } catch (err) {
      showToast("Gagal terhubung ke server Karivio (localhost:8000).", false);
    } finally {
      btnLogin.disabled = false;
      btnLogin.innerText = "Masuk Sekarang";
    }
  });

  btnDemo.addEventListener("click", () => {
    emailInput.value = "demo@karivio.app";
    passInput.value = "demo123";
    showToast("Kredensial demo diisi!");
  });

  btnLogout.addEventListener("click", async () => {
    if (typeof chrome !== "undefined" && chrome.runtime && chrome.runtime.sendMessage) {
      chrome.runtime.sendMessage({ action: "STOP_AUTOPILOT" }, () => void chrome.runtime.lastError);
    }
    const oldToken = await getToken();
    try {
      // Revoke the bearer token on the server too; /logout only ends the cookie session.
      await apiFetch(`/api/auth/logout`, {
        method: "POST",
        credentials: "include",
        headers: oldToken ? { Authorization: `Bearer ${oldToken}` } : {},
      });
    } catch (e) {}
    await removeToken();
    showToast("Berhasil keluar.");
    showAuth();
  });

  if (typeof chrome !== "undefined" && chrome.runtime && chrome.runtime.onMessage) {
    chrome.runtime.onMessage.addListener((msg) => {
      if (msg.action === "FORCE_LOGOUT") {
        removeToken();
        showAuth();
        showToast(msg.reason || "Anda telah logout dari Karivio.", false);
      }
      if (msg.action === "KARIVIO_LINKED") {
        location.reload();
      }
    });
  }

  async function loadData() {
    // 1. Check Health & Safety Quota
    try {
      const headers = {};
      if (authToken) headers["Authorization"] = `Bearer ${authToken}`;
      const res = await apiFetch(`/api/bot/safety`, { headers, credentials: "include" });
      if (res.ok) {
        const data = await res.json();
        statusEl.className = "status-badge status-online";
        statusEl.innerText = "Online";
        quotaText.innerText = `${data.today_applied} / ${data.daily_quota}`;
        quotaFill.style.width = `${data.percentage}%`;
      } else {
        throw new Error("Server error");
      }
    } catch (e) {
      statusEl.className = "status-badge status-offline";
      statusEl.innerText = "Offline";
      showToast("Pastikan server Karivio (localhost:8000) aktif!", false);
    }

    // 2. Check Candidate Profile & AI Engine Settings
    try {
      const headers = {};
      if (authToken) headers["Authorization"] = `Bearer ${authToken}`;
      const [pRes, aiRes] = await Promise.all([
        apiFetch(`/api/profile`, { headers, credentials: "include" }),
        apiFetch(`/api/ai/settings`, { headers, credentials: "include" })
      ]);
      if (pRes.ok) {
        const pData = await pRes.json();
        const pInfo = pData.personal_info || (pData.profile && pData.profile.personal_info) || {};
        const edus = pData.education || (pData.profile && pData.profile.education) || [];
        const name = pInfo.full_name || `${pInfo.first_name || ''} ${pInfo.last_name || ''}`.trim() || "Kandidat";
        const headline = pInfo.headline || "Profesional";
        const eduBadge = (edus[0] && edus[0].field_of_study) ? ` • ${edus[0].degree || ''} ${edus[0].field_of_study}`.trim() : "";
        if (popNameEl) popNameEl.innerText = `👩‍💼 ${name}`;
        if (popRoleEl) popRoleEl.innerText = `${headline}${eduBadge}`;
      }
      if (aiRes.ok) {
        if (aiPill) {
          aiPill.innerText = "Copilot: Aktif";
        }
      }
    } catch (e) {}
  }

  // 3. Trigger Autofill in Active Tab
  btnAutofill.addEventListener("click", async () => {
    btnAutofill.disabled = true;
    btnAutofill.innerText = "Sedang Mengisi Form...";

    try {
      if (typeof chrome === "undefined" || !chrome.tabs) {
        showToast("Ekstensi berjalan di browser.", false);
        btnAutofill.disabled = false;
        btnAutofill.innerText = "Autofill Formulir Tab Ini";
        return;
      }
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      if (!tab) {
        showToast("Tidak ada tab aktif.", false);
        btnAutofill.disabled = false;
        btnAutofill.innerText = "Autofill Formulir Tab Ini";
        return;
      }

      chrome.tabs.sendMessage(tab.id, { action: "TRIGGER_AUTOFILL" }, (response) => {
        if (chrome.runtime.lastError) {
          showToast("Muat ulang (Refresh tab) halaman lowongan kerja terlebih dahulu!", false);
        } else if (response && response.status === "ok") {
          showToast(response.message || "Form berhasil diisi!");
        } else {
          showToast(response?.message || "Tidak ditemukan formulir di halaman ini.", false);
        }
        btnAutofill.disabled = false;
        btnAutofill.innerText = "Autofill Formulir Tab Ini";
      });
    } catch (err) {
      showToast("Gagal berkomunikasi dengan halaman.", false);
      btnAutofill.disabled = false;
      btnAutofill.innerText = "Autofill Formulir Tab Ini";
    }
  });

  const btnPopAutopilot = document.getElementById("btn-popup-autopilot");
  if (btnPopAutopilot) {
    btnPopAutopilot.addEventListener("click", () => {
      showToast("Membuka JobStreet & memulai Autopilot...");
      chrome.runtime.sendMessage({ action: "LAUNCH_AUTOPILOT" }, () => void chrome.runtime.lastError);
    });
  }

  checkServerHealth();
  await checkAuth();
});
