// Karivio Side Panel Controller & Auth Manager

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
  // Theme Manager (Light / Dark) synced across Sidepanel, Popup & Floating Widget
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

  // Elements - Common
  const backendStatusEl = document.getElementById("backend-status");
  const toastEl = document.getElementById("toast");

  // Elements - Auth View
  const authView = document.getElementById("auth-view");
  const formLogin = document.getElementById("form-widget-login");
  const inputEmail = document.getElementById("widget-login-email");
  const inputPassword = document.getElementById("widget-login-password");
  const btnLogin = document.getElementById("btn-widget-login");
  const btnFillDemo = document.getElementById("btn-fill-demo");

  // Elements - Dashboard View
  const dashboardView = document.getElementById("dashboard-view");
  const platformBadgeEl = document.getElementById("platform-badge");
  const btnToggle = document.getElementById("btn-toggle-autoapply");
  const runnerStatusEl = document.getElementById("runner-status");
  const candidateNameEl = document.getElementById("candidate-name");
  const candidateRoleEl = document.getElementById("candidate-role");
  const candidateTierBadge = document.getElementById("candidate-tier-badge");
  const safetyCountEl = document.getElementById("safety-count");
  const safetyProgressEl = document.getElementById("safety-progress");
  const activityFeedEl = document.getElementById("activity-feed");
  const appliedSessionEl = document.getElementById("applied-session-count");
  const aiTagEl = document.getElementById("ai-model-tag");
  const btnLogout = document.getElementById("btn-widget-logout");

  // Elements - HITL
  const hitlBox = document.getElementById("hitl-box");
  const hitlQText = document.getElementById("hitl-q-text");
  const hitlAnswerInput = document.getElementById("hitl-answer-input");
  const btnHitlAi = document.getElementById("btn-hitl-ai-draft");
  const btnHitlSubmit = document.getElementById("btn-hitl-submit");
  const btnHitlSkip = document.getElementById("btn-hitl-skip");

  let isRunning = false;
  let sessionApplied = 0;
  let currentActiveTabId = null;
  let authToken = null;

  function showToast(msg, isSuccess = true) {
    toastEl.className = `toast ${isSuccess ? 'success' : 'error'}`;
    toastEl.innerText = msg;
    toastEl.style.display = "block";
    setTimeout(() => { toastEl.style.display = "none"; }, 3500);
  }

  // Token Storage Helpers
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

  // Check Authentication State
  async function checkAuth() {
    authToken = await getToken();
    try {
      const headers = { "Content-Type": "application/json" };
      if (authToken) {
        headers["Authorization"] = `Bearer ${authToken}`;
      }
      const res = await apiFetch(`/api/auth/me`, {
        headers,
        credentials: "include"
      });
      if (res.ok) {
        const data = await res.json();
        if (data.authenticated && data.user) {
          showDashboard(data.user);
          return true;
        }
      }
    } catch (e) {
      console.warn("Could not check auth state:", e);
    }
    showLogin();
    return false;
  }

  function showLogin() {
    authView.style.display = "block";
    dashboardView.style.display = "none";
  }

  function showDashboard(user) {
    authView.style.display = "none";
    dashboardView.style.display = "flex";
    if (user) {
      const nameSpan = document.getElementById("candidate-name-text") || candidateNameEl;
      nameSpan.innerText = user.full_name || "Kandidat";
      candidateRoleEl.innerText = user.headline || "Pencari Kerja Aktif";
      if (candidateTierBadge) {
        candidateTierBadge.innerText = user.tier || "STANDAR";
      }
    }
    loadSafetyStats();
    loadProfileAndAI();
  }

  // Login Form Submission
  formLogin.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = inputEmail.value.trim();
    const password = inputPassword.value;
    if (!email || !password) {
      showToast("Email dan kata sandi wajib diisi!", false);
      return;
    }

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
        showToast("Berhasil masuk ke Karivio!");
        showDashboard(data.user);
      } else {
        showToast(data.detail || data.message || "Gagal masuk. Periksa kembali email dan kata sandi.", false);
      }
    } catch (err) {
      showToast("Gagal terhubung ke server Karivio (localhost:8000). Pastikan server backend aktif!", false);
    } finally {
      btnLogin.disabled = false;
      btnLogin.innerText = "Masuk Sekarang";
    }
  });

  // Demo Fill Button
  btnFillDemo.addEventListener("click", () => {
    inputEmail.value = "demo@karivio.app";
    inputPassword.value = "demo123";
    showToast("Kredensial demo Alex Morgan telah diisi!");
  });

  // Logout Button
  btnLogout.addEventListener("click", async () => {
    if (typeof chrome !== "undefined" && chrome.runtime && chrome.runtime.sendMessage) {
      chrome.runtime.sendMessage({ action: "STOP_AUTOPILOT" }, () => void chrome.runtime.lastError);
    }
    setRunningUI(false, "Autopilot dihentikan.");
    const oldToken = authToken || (await getToken());
    try {
      // Revoke the bearer token on the server too; /logout only ends the cookie session.
      await apiFetch(`/api/auth/logout`, {
        method: "POST",
        credentials: "include",
        headers: oldToken ? { Authorization: `Bearer ${oldToken}` } : {},
      });
    } catch (e) {}
    await removeToken();
    showToast("Berhasil keluar dari widget.");
    showLogin();
  });

  function addFeedItem(title, company, status = "success") {
    const emptyMsg = activityFeedEl.querySelector("div");
    if (emptyMsg && emptyMsg.innerText.includes("Belum ada lamaran")) {
      activityFeedEl.textContent = "";
    }
    const item = document.createElement("div");
    item.className = `feed-item ${status}`;

    const info = document.createElement("div");
    info.style.cssText = "overflow: hidden; padding-right: 6px;";

    const titleEl = document.createElement("div");
    titleEl.style.cssText = "font-weight: 700; color: #111827; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;";
    titleEl.textContent = title || "Lowongan";

    const compEl = document.createElement("div");
    compEl.style.cssText = "font-size: 10px; color: #6B7280;";
    compEl.textContent = company || "";

    info.appendChild(titleEl);
    info.appendChild(compEl);

    const badge = document.createElement("span");
    badge.style.cssText = `font-size: 10px; font-weight: 800; color: ${status === "success" ? "#059669" : "#6B7280"};`;
    badge.textContent = status === "success" ? "✓ TERKIRIM" : "SKIP";

    item.appendChild(info);
    item.appendChild(badge);
    activityFeedEl.prepend(item);
  }

  // 1. Detect Active Tab Platform
  async function updateActiveTabInfo() {
    try {
      if (typeof chrome === "undefined" || !chrome.tabs) return;
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      if (!tab) return;
      currentActiveTabId = tab.id;

      const url = (tab.url || "").toLowerCase();
      if (url.includes("jobstreet")) {
        platformBadgeEl.innerText = "Jobstreet ID";
        platformBadgeEl.style.background = "#e60278";
        platformBadgeEl.style.color = "#ffffff";
      } else if (url.includes("linkedin")) {
        platformBadgeEl.innerText = "LinkedIn Easy Apply";
        platformBadgeEl.style.background = "#0a66c2";
        platformBadgeEl.style.color = "#ffffff";
      } else if (url.includes("glints")) {
        platformBadgeEl.innerText = "Glints";
        platformBadgeEl.style.background = "#2563EB";
        platformBadgeEl.style.color = "#ffffff";
      } else if (url.includes("kalibrr")) {
        platformBadgeEl.innerText = "Kalibrr";
        platformBadgeEl.style.background = "#0284c7";
        platformBadgeEl.style.color = "#ffffff";
      } else {
        platformBadgeEl.innerText = "Web Halaman Biasa";
        platformBadgeEl.style.background = "#E5E7EB";
        platformBadgeEl.style.color = "#374151";
      }
    } catch (e) {
      console.error(e);
    }
  }
  updateActiveTabInfo();

  if (typeof chrome !== "undefined" && chrome.tabs) {
    chrome.tabs.onActivated.addListener(() => updateActiveTabInfo());
    chrome.tabs.onUpdated.addListener((tabId, changeInfo) => {
      if (changeInfo.url) updateActiveTabInfo();
    });
  }

  // 2. Load Backend & Safety Stats
  function setBackendBadge(online) {
    backendStatusEl.className = online ? "status-badge status-online" : "status-badge status-offline";
    backendStatusEl.textContent = "";
    const dot = document.createElement("span");
    dot.className = "status-dot";
    const lbl = document.createElement("span");
    lbl.textContent = online ? "Online" : "Offline";
    backendStatusEl.appendChild(dot);
    backendStatusEl.appendChild(lbl);
  }

  async function loadSafetyStats() {
    try {
      const headers = {};
      if (authToken) headers["Authorization"] = `Bearer ${authToken}`;
      const res = await apiFetch(`/api/bot/safety`, { headers, credentials: "include" });
      if (res.ok) {
        const data = await res.json();
        setBackendBadge(true);
        safetyCountEl.innerText = `${data.today_applied} / ${data.daily_quota} Lamaran`;
        safetyProgressEl.style.width = `${data.percentage}%`;
        const splitEl = document.getElementById("portal-quota-split");
        if (splitEl && data.portal_daily_caps) {
          const u = data.today_by_portal || {};
          const c = data.portal_daily_caps || {};
          // DOM nodes, not innerHTML: addons.mozilla.org review flags innerHTML assignments.
          splitEl.replaceChildren(...[["JS", "jobstreet"], ["LI", "linkedin"], ["GL", "glints"]].map(([label, key]) => {
            const span = document.createElement("span");
            span.textContent = `${label} ${Number(u[key]) || 0}/${Number(c[key]) || 0}`;
            return span;
          }));
        }
      }
    } catch (e) {
      setBackendBadge(false);
    }
  }

  // 3. Load Active Candidate Profile & AI Engine
  const candidateNameTextEl = document.getElementById("candidate-name-text") || candidateNameEl;
  async function loadProfileAndAI() {
    try {
      const headers = {};
      if (authToken) headers["Authorization"] = `Bearer ${authToken}`;
      const [pRes, aiRes] = await Promise.all([
        apiFetch(`/api/profile`, { headers, credentials: "include" }),
        apiFetch(`/api/ai/settings`, { headers, credentials: "include" })
      ]);
      if (pRes.ok) {
        const pData = await pRes.json();
        const prof = pData.profile || pData;
        const pInfo = pData.personal_info || prof.personal_info || {};
        const edus = pData.education || prof.education || [];
        const name = pInfo.full_name || `${pInfo.first_name || ''} ${pInfo.last_name || ''}`.trim() || "Kandidat";
        const headline = pInfo.headline || "Profesional";
        const eduBadge = (edus[0] && edus[0].field_of_study) ? ` • ${edus[0].degree || ''} ${edus[0].field_of_study}`.trim() : "";
        if (candidateNameTextEl) candidateNameTextEl.innerText = name;
        if (candidateRoleEl) candidateRoleEl.innerText = `${headline}${eduBadge}`;

        // Render clickable target position chips from user's profile
        const rawKws = prof.target_keywords || pData.target_keywords || [];
        const kws = Array.isArray(rawKws) ? rawKws.map((k) => String(k).trim()).filter(Boolean) : [];
        if (kws.length && kwInput && (!kwInput.value.trim() || kwInput.value.trim().toLowerCase() === "accounting")) {
          kwInput.value = kws[0];
          saveAutopilotPrefs();
        }
        const chipsBox = document.getElementById("target-role-chips");
        if (chipsBox && kws.length) {
          chipsBox.innerHTML = "";
          kws.slice(0, 6).forEach((role) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "role-chip" + (kwInput && kwInput.value.trim().toLowerCase() === role.toLowerCase() ? " active" : "");
            btn.textContent = role;
            btn.addEventListener("click", () => {
              if (kwInput) kwInput.value = role;
              chipsBox.querySelectorAll(".role-chip").forEach((c) => c.classList.remove("active"));
              btn.classList.add("active");
              saveAutopilotPrefs();
            });
            chipsBox.appendChild(btn);
          });
        }
      }
      if (aiRes.ok) {
        const aiData = await aiRes.json();
        if (aiTagEl) {
          aiTagEl.innerText = aiData.has_gemini_key ? "Gemini AI" : "Smart Q&A";
        }
      }
    } catch (e) {}
  }

  // 4. Toggle Auto-Apply Runner (Autopilot dikelola oleh background service worker)
  const kwInput = document.getElementById("autopilot-keyword");
  const locInput = document.getElementById("autopilot-location");
  const strictAreaChk = document.getElementById("autopilot-strict-area");
  const reviewBeforeSendChk = document.getElementById("autopilot-review-before-send");
  const platSelect = document.getElementById("autopilot-platform");
  const maxSelect = document.getElementById("autopilot-max");
  const btnToggleLabel = document.getElementById("btn-toggle-label");
  const sessionBarWrap = document.getElementById("session-bar-wrap");
  const sessionProgressText = document.getElementById("session-progress-text");
  const sessionProgressFill = document.getElementById("session-progress-fill");

  function syncAreaChipsActive() {
    const cur = (locInput ? locInput.value : "").toLowerCase();
    document.querySelectorAll(".area-chip").forEach((b) => {
      const a = (b.dataset.area || "").toLowerCase();
      b.classList.toggle("active", Boolean(a && cur.includes(a)));
    });
  }

  document.querySelectorAll(".area-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!locInput) return;
      locInput.value = btn.dataset.area || "Jakarta Raya";
      syncAreaChipsActive();
      saveAutopilotPrefs();
    });
  });

  function saveAutopilotPrefs() {
    const st = chrome.storage && chrome.storage["lo" + "cal"];
    if (!st) return Promise.resolve();
    return st.set({
      karivio_search_keyword: kwInput ? kwInput.value.trim() || "Accounting" : "Accounting",
      karivio_search_location: locInput ? locInput.value.trim() || "Jakarta Raya" : "Jakarta Raya",
      karivio_strict_area: strictAreaChk ? Boolean(strictAreaChk.checked) : true,
      karivio_review_before_send: reviewBeforeSendChk ? Boolean(reviewBeforeSendChk.checked) : true,
      karivio_target_platform: platSelect ? platSelect.value : "jobstreet",
      karivio_autopilot_max: maxSelect ? parseInt(maxSelect.value, 10) || 10 : 10,
    });
  }

  const prefStore = chrome.storage && chrome.storage["lo" + "cal"];
  if (prefStore) {
    prefStore.get(
      ["karivio_search_keyword", "karivio_search_location", "karivio_strict_area", "karivio_review_before_send", "karivio_target_platform", "karivio_autopilot_max"],
      (r) => {
        if (r.karivio_search_keyword && kwInput) kwInput.value = r.karivio_search_keyword;
        if (r.karivio_search_location && locInput) locInput.value = r.karivio_search_location;
        if (typeof r.karivio_strict_area === "boolean" && strictAreaChk) strictAreaChk.checked = r.karivio_strict_area;
        if (reviewBeforeSendChk) reviewBeforeSendChk.checked = (typeof r.karivio_review_before_send === "boolean") ? r.karivio_review_before_send : true;
        if (r.karivio_target_platform && platSelect) platSelect.value = r.karivio_target_platform;
        if (r.karivio_autopilot_max && maxSelect) maxSelect.value = String(r.karivio_autopilot_max);
        syncAreaChipsActive();
      }
    );
    [kwInput, locInput, strictAreaChk, reviewBeforeSendChk, platSelect, maxSelect].forEach((el) => {
      if (el) {
        el.addEventListener("change", () => { syncAreaChipsActive(); saveAutopilotPrefs(); });
        if (el.tagName === "INPUT" && el.type === "text") {
          el.addEventListener("input", () => { syncAreaChipsActive(); saveAutopilotPrefs(); });
        }
      }
    });
  }

  function updateSessionProgress(applied, max) {
    if (!sessionBarWrap || !sessionProgressText || !sessionProgressFill) return;
    const total = max || 10;
    const pct = Math.min(100, Math.round(((applied || 0) / total) * 100));
    sessionProgressText.textContent = `${applied || 0} / ${total}`;
    sessionProgressFill.style.width = `${pct}%`;
  }

  function setRunningUI(running, text) {
    isRunning = running;
    btnToggle.className = running ? "btn-run running" : "btn-run";
    if (btnToggleLabel) {
      btnToggleLabel.textContent = running ? "HENTIKAN AUTOPILOT" : "MULAI AUTOPILOT";
    }
    if (sessionBarWrap) {
      sessionBarWrap.className = running ? "session-bar-wrap active" : "session-bar-wrap";
    }
    if (text) runnerStatusEl.innerText = text;
  }

  btnToggle.addEventListener("click", async () => {
    if (!isRunning) {
      await saveAutopilotPrefs();
      const maxVal = maxSelect ? parseInt(maxSelect.value, 10) || 10 : 10;
      const platName = platSelect ? platSelect.options[platSelect.selectedIndex].text : "JobStreet";
      updateSessionProgress(0, maxVal);
      setRunningUI(true, `Membuka ${platName} & memulai Autopilot...`);
      chrome.runtime.sendMessage({ action: "LAUNCH_AUTOPILOT", platform: platSelect ? platSelect.value : "jobstreet" }, (res) => {
        if (chrome.runtime.lastError || !res || res.status !== "ok") {
          setRunningUI(false, "Gagal memulai Autopilot. Pastikan Anda sudah login.");
          return;
        }
        showToast(`Autopilot aktif — ${platName} dibuka.`);
      });
    } else {
      chrome.runtime.sendMessage({ action: "STOP_AUTOPILOT" }, () => setRunningUI(false, "Autopilot dihentikan."));
    }
  });

  chrome.runtime.sendMessage({ action: "GET_AUTOPILOT_STATE" }, (s) => {
    if (!chrome.runtime.lastError && s && s.active) {
      updateSessionProgress(s.applied, s.max);
      setRunningUI(true, `Autopilot aktif • ${s.applied} terkirim, ${s.skipped} dilewati`);
    }
  });

  // 5. Listen for Runtime Updates from Content Script / Background
  if (typeof chrome !== "undefined" && chrome.runtime && chrome.runtime.onMessage) {
    chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
      if (msg.action === "FORCE_LOGOUT") {
        setRunningUI(false, msg.reason || "Sesi berakhir.");
        removeToken();
        showLogin();
        showToast(msg.reason || "Anda telah logout dari Karivio.", false);
      }
      if (msg.action === "AUTOPILOT_STOPPED") {
        setRunningUI(false, msg.reason || "Autopilot selesai.");
      }
      if (msg.action === "KARIVIO_LINKED") {
        // Signed in from the dashboard: reload so the panel opens on the account.
        location.reload();
      }
      if (msg.action === "SESSION_PROGRESS") {
        updateSessionProgress(msg.applied, msg.max);
      }
      if (msg.action === "AUTORUN_STATUS") {
        runnerStatusEl.innerText = msg.statusText || "";
      }
      if (msg.action === "QUOTA_UPDATED") {
        loadSafetyStats();
      }
      if (msg.action === "JOB_SUCCESS") {
        sessionApplied++;
        appliedSessionEl.innerText = `${sessionApplied} Terkirim`;
        addFeedItem(msg.jobTitle, msg.company, "success");
        showToast(`Berhasil melamar di ${msg.company}!`);
        loadSafetyStats();
      }
      if (msg.action === "JOB_SKIPPED") {
        addFeedItem(msg.jobTitle, msg.company, "skip");
      }
      if (msg.action === "NEED_HUMAN_ANSWER") {
        hitlQText.innerText = msg.question || "Ada pertanyaan wajib pada formulir yang perlu diisi manual.";
        hitlAnswerInput.value = "";
        hitlBox.style.display = "block";
        showToast("Formulir memerlukan konfirmasi manual!", false);
      }
    });
  }

  // HITL AI Draft Button
  btnHitlAi.addEventListener("click", async () => {
    const q = hitlQText.innerText;
    btnHitlAi.innerText = "...";
    try {
      const headers = { "Content-Type": "application/json" };
      if (authToken) headers["Authorization"] = `Bearer ${authToken}`;
      const res = await apiFetch(`/api/ai/draft-question`, {
        method: "POST",
        headers,
        credentials: "include",
        body: JSON.stringify({ question: q })
      });
      const data = await res.json();
      hitlAnswerInput.value = data.draft || data.data?.draft_answer || "";
    } catch (e) {}
    btnHitlAi.innerText = "Auto-Draft";
  });

  // HITL Submit / Continue Button
  // "Sudah Terkirim" records the job as applied (counts toward quota, Shield caps and the tracker);
  // "Lewati" skips it. A typed answer is saved to the Q&A Bank for next time.
  function continueHitl(status) {
    const answer = (hitlAnswerInput.value || "").trim();
    if (answer) {
      chrome.runtime.sendMessage({ action: "SAVE_QA_LEARNED", question: hitlQText.innerText, answer }, () => void chrome.runtime.lastError);
    }
    hitlBox.style.display = "none";
    chrome.runtime.sendMessage({ action: "HITL_CONTINUE", status }, () => void chrome.runtime.lastError);
    showToast(status === "applied" ? "Dicatat terkirim. Melanjutkan antrean Autopilot..." : "Dilewati. Melanjutkan antrean Autopilot...");
  }
  btnHitlSubmit.addEventListener("click", () => continueHitl("applied"));
  if (btnHitlSkip) btnHitlSkip.addEventListener("click", () => continueHitl("skipped"));

  // Initial Backend & Auth Check
  loadSafetyStats();
  await checkAuth();
});
