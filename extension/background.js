// Karivio Background Service Worker v2.3
// - Jembatan API ke backend Karivio (mendukung konfigurasi URL produksi & fallback lokal)
// - Multi-portal Autopilot manager: JobStreet, LinkedIn Easy Apply, Glints

const DEFAULT_BACKENDS = ["http://127.0.0.1:8000", "http://localhost:8000"];
let activeBackendUrl = DEFAULT_BACKENDS[0];
const store = chrome.storage["local"];

async function getBackendOrder() {
  const { karivio_api_url } = await store.get(["karivio_api_url"]);
  const list = karivio_api_url ? [karivio_api_url.replace(/\/+$/, ""), ...DEFAULT_BACKENDS] : [...DEFAULT_BACKENDS];
  return [activeBackendUrl, ...list.filter((u) => u !== activeBackendUrl)];
}

async function authHeaders(extra = {}) {
  const { karivio_token } = await store.get(["karivio_token"]);
  const h = { ...extra };
  if (karivio_token) h["Authorization"] = `Bearer ${karivio_token}`;
  return h;
}

async function apiFetch(path, options = {}) {
  const opts = { ...options, headers: await authHeaders(options.headers || {}) };
  const order = await getBackendOrder();
  let lastErr;
  for (const base of order) {
    let res;
    try {
      res = await fetch(`${base}${path}`, opts);
    } catch (e) { lastErr = e; continue; } // only an unreachable server moves on to the next backend
    activeBackendUrl = base;
    if (res.ok) return await res.json();
    // An HTTP error is the server's answer: retrying another backend would repeat POSTs (in dev the two
    // defaults are the same server) and hide the reason. Keep status and detail for the caller.
    let detail = "";
    try { const body = await res.json(); detail = (body && (body.detail || body.message)) || ""; } catch (_) {}
    if (typeof detail !== "string") detail = JSON.stringify(detail);
    const err = new Error(`API ${res.status}: ${detail || res.statusText || "error"}`);
    err.status = res.status;
    err.detail = detail;
    throw err;
  }
  throw lastErr;
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.sidePanel?.setPanelBehavior({ openPanelOnActionClick: true }).catch(() => {});
});
chrome.sidePanel?.setPanelBehavior({ openPanelOnActionClick: true }).catch(() => {});

// ---------------------------------------------------------------------------
// Autopilot state (disimpan di storage agar tahan service-worker restart)
// ---------------------------------------------------------------------------
const DEFAULT_STATE = { active: false, platform: "jobstreet", searchTabId: null, workerTabId: null, current: null, queue: [], applied: 0, skipped: 0, max: 10, startedAt: null };

async function getState() {
  const { karivio_autopilot } = await store.get(["karivio_autopilot"]);
  return { ...DEFAULT_STATE, ...(karivio_autopilot || {}) };
}
async function setState(patch) {
  const s = { ...(await getState()), ...patch };
  await store.set({ karivio_autopilot: s, karivio_autopilot_active: s.active });
  return s;
}

function broadcast(msg) {
  chrome.runtime.sendMessage(msg).catch(() => {});
}
function status(text) {
  broadcast({ action: "AUTORUN_STATUS", statusText: text });
}

function slug(s) {
  return String(s || "").trim().toLowerCase().replace(/&/g, "dan").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

async function buildSearchUrl(platformOverride) {
  const { karivio_search_keyword, karivio_search_location, karivio_target_platform } = await store.get([
    "karivio_search_keyword",
    "karivio_search_location",
    "karivio_target_platform",
  ]);
  let kw = karivio_search_keyword;
  let minSalary = 0;
  try {
    const p = await apiFetch("/api/profile");
    const prof = p.profile || p;
    if (!kw) kw = (prof.target_keywords && prof.target_keywords[0]) || "Accounting";
    const rawSal = String(prof.expected_salary || (prof.personal_info && prof.personal_info.expected_salary) || "0").replace(/[^0-9]/g, "");
    minSalary = parseInt(rawSal, 10) || 0;
  } catch (e) {
    if (!kw) kw = "Accounting";
  }
  const rawLoc = (karivio_search_location || "Jakarta Raya").trim();
  const primaryLoc = rawLoc.split(",")[0].trim() || "Jakarta Raya";
  const plat = (platformOverride || karivio_target_platform || "jobstreet").toLowerCase();
  if (plat === "linkedin") {
    if (/^remote$/i.test(primaryLoc)) {
      return `https://www.linkedin.com/jobs/search/?keywords=${encodeURIComponent(kw)}&location=Indonesia&f_AL=true&f_WT=2&sortBy=DD`;
    }
    const liLoc = /^jakarta\s*raya$/i.test(primaryLoc) ? "Jakarta, Indonesia" : primaryLoc;
    return `https://www.linkedin.com/jobs/search/?keywords=${encodeURIComponent(kw)}&location=${encodeURIComponent(liLoc)}&f_AL=true&sortBy=DD`;
  }
  if (plat === "glints") {
    if (/^remote$/i.test(primaryLoc)) {
      return `https://glints.com/id/opportunities/jobs/explore?keyword=${encodeURIComponent(kw)}&country=ID&workTypes=remote&sortBy=LATEST`;
    }
    return `https://glints.com/id/opportunities/jobs/explore?keyword=${encodeURIComponent(kw)}&country=ID&locationName=${encodeURIComponent(primaryLoc)}&sortBy=LATEST`;
  }
  if (/^remote$/i.test(primaryLoc)) {
    const baseR = `https://id.jobstreet.com/id/${slug(kw)}-jobs`;
    return minSalary >= 1000000
      ? `${baseR}?workarrangement=3&salaryrange=${minSalary}-&salarytype=monthly&sortmode=ListedDate`
      : `${baseR}?workarrangement=3&sortmode=ListedDate`;
  }
  const base = `https://id.jobstreet.com/id/${slug(kw)}-jobs/in-${slug(primaryLoc).replace(/(^|-)([a-z])/g, (m) => m.toUpperCase())}`;
  return minSalary >= 1000000
    ? `${base}?salaryrange=${minSalary}-&salarytype=monthly&sortmode=ListedDate`
    : `${base}?sortmode=ListedDate`;
}

async function getAppliedDedup() {
  const { karivio_applied_ids } = await store.get(["karivio_applied_ids"]);
  const ids = new Set(karivio_applied_ids || []);
  const titleCompany = new Set();
  // Sinkronkan riwayat lamaran dari server agar tidak melamar ulang walau ganti browser/laptop
  try {
    const data = await apiFetch("/api/applications");
    const jobs = data.jobs || data.applications || data.data || [];
    for (const j of jobs) {
      if (j.job_id) {
        ids.add(String(j.job_id));
        const num = String(j.job_id).replace(/^(js|li|gl)_/, "");
        if (num) ids.add(num);
      }
      if (j.title && j.company) {
        titleCompany.add(`${String(j.title).trim().toLowerCase()}|${String(j.company).trim().toLowerCase()}`);
      }
    }
  } catch (e) {}
  return { ids, titleCompany };
}

async function addAppliedId(id) {
  const { karivio_applied_ids } = await store.get(["karivio_applied_ids"]);
  const s = new Set(karivio_applied_ids || []);
  s.add(String(id));
  await store.set({ karivio_applied_ids: Array.from(s).slice(-2000) });
}

function platformDisplayName(p) {
  if (p === "linkedin") return "LinkedIn";
  if (p === "glints") return "Glints";
  return "JobStreet";
}

function detectPlatformFromUrl(url) {
  const u = String(url || "").toLowerCase();
  if (u.includes("linkedin.com")) return "linkedin";
  if (u.includes("glints.com")) return "glints";
  return "jobstreet";
}

async function blacklist() {
  try {
    const p = await apiFetch("/api/profile");
    const prof = p.profile || p;
    return (prof.blacklist_keywords || []).map((x) => String(x).toLowerCase());
  } catch (e) { return []; }
}

const DEFAULT_BLACKLIST = ["mandarin", "chinese", "intern", "internship", "magang", "part time", "part-time", "freelance"];

const AREA_ALIASES = {
  "jakarta raya": ["jakarta", "jakpus", "jaksel", "jakbar", "jakut", "jaktim", "tangerang", "bekasi", "depok", "bogor", "bsd", "karawaci", "cikarang", "jabodetabek", "remote", "wfh"],
  "jabodetabek": ["jakarta", "jakpus", "jaksel", "jakbar", "jakut", "jaktim", "tangerang", "bekasi", "depok", "bogor", "bsd", "karawaci", "cikarang", "remote", "wfh"],
  "jakarta selatan": ["jakarta selatan", "south jakarta", "jaksel", "scbd", "kuningan", "kemang", "tb simatupang", "senayan", "tebet", "pancoran", "cilandak", "setiabudi", "kebayoran"],
  "jakarta pusat": ["jakarta pusat", "central jakarta", "jakpus", "thamrin", "sudirman", "menteng", "tanah abang", "gambir", "kemayoran", "senen"],
  "jakarta barat": ["jakarta barat", "west jakarta", "jakbar", "grogol", "kebon jeruk", "puri indah", "kembangan", "slipi", "cengkareng"],
  "jakarta utara": ["jakarta utara", "north jakarta", "jakut", "kelapa gading", "sunter", "pik", "pantai indah kapuk", "pluit", "penjaringan"],
  "jakarta timur": ["jakarta timur", "east jakarta", "jaktim", "pulogadung", "cakung", "rawamangun", "kramat jati", "cawang"],
  "tangerang": ["tangerang", "tangsel", "bsd", "serpong", "karawaci", "alam sutera", "gading serpong", "bintaro", "cikupa"],
  "bekasi": ["bekasi", "cikarang", "tambun", "cibitung", "karawang"],
  "remote": ["remote", "wfh", "work from home", "kerja dari rumah", "jarak jauh"],
};

function matchesAreaFilter(jobLocation, targetAreaStr, strictEnabled) {
  if (!strictEnabled) return true;
  const loc = String(jobLocation || "").trim().toLowerCase();
  const target = String(targetAreaStr || "").trim().toLowerCase();
  if (!loc || !target || target === "indonesia" || target === "semua") return true;
  const areas = target.split(",").map((x) => x.trim()).filter(Boolean);
  for (const area of areas) {
    if (loc.includes(area)) return true;
    const aliases = AREA_ALIASES[area];
    if (aliases && aliases.some((a) => loc.includes(a))) return true;
    if (area === "jakarta" && /jakarta|dki|jaksel|jakpus|jakbar|jakut|jaktim|scbd|sudirman|kuningan|thamrin/.test(loc)) return true;
  }
  return false;
}

async function getAreaFilterConfig() {
  const { karivio_search_location, karivio_strict_area, karivio_search_keyword } = await store.get([
    "karivio_search_location",
    "karivio_strict_area",
    "karivio_search_keyword",
  ]);
  return {
    area: karivio_search_location || "Jakarta Raya",
    strict: karivio_strict_area !== false,
    searchKw: (karivio_search_keyword || "").trim().toLowerCase(),
  };
}

const MATCH_STOPWORDS = new Set(["staff", "staf", "junior", "senior", "officer", "admin", "dan", "and", "the", "for", "with", "pt", "cv", "tbk", "indonesia"]);

function tokenizeRole(s) {
  return String(s || "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .split(/\s+/)
    .filter((w) => w.length >= 2 && !MATCH_STOPWORDS.has(w));
}

async function getProfileMatchContext(searchKw) {
  try {
    const p = await apiFetch("/api/profile");
    const prof = p.profile || p;
    const pi = prof.personal_info || {};
    const targetKws = (prof.target_keywords || []).map((x) => String(x || "").trim().toLowerCase()).filter(Boolean);
    if (searchKw && !targetKws.includes(searchKw)) targetKws.unshift(searchKw);
    const corpusParts = [
      ...targetKws,
      pi.headline || prof.headline || "",
      ...(prof.skills || []),
      ...((prof.experiences || []).map((e) => `${e.title || ""} ${e.role || ""}`)),
    ];
    const corpusTokens = new Set(tokenizeRole(corpusParts.join(" ")));
    return { targetKws, corpusTokens, searchKw: (searchKw || "").toLowerCase() };
  } catch (_) {
    const kws = searchKw ? [searchKw.toLowerCase()] : [];
    return { targetKws: kws, corpusTokens: new Set(tokenizeRole(searchKw)), searchKw: (searchKw || "").toLowerCase() };
  }
}

function scoreJobMatch(job, ctx) {
  const titleLow = String(job.title || "").toLowerCase();
  const titleTokens = tokenizeRole(titleLow);
  if (!titleTokens.length) return 70;

  // 1. Phrase match against user's target keywords / search keyword
  let phraseBonus = 0;
  for (const kw of ctx.targetKws) {
    if (!kw) continue;
    if (titleLow.includes(kw)) {
      phraseBonus = Math.max(phraseBonus, 26);
    } else {
      const kwToks = tokenizeRole(kw);
      if (kwToks.length && kwToks.every((t) => titleLow.includes(t))) {
        phraseBonus = Math.max(phraseBonus, 24);
      }
    }
  }

  // 2. Token overlap ratio against profile corpus
  const hits = titleTokens.filter((t) => ctx.corpusTokens.has(t)).length;
  const ratio = hits / titleTokens.length;
  const raw = Math.round(52 + ratio * 30 + phraseBonus);
  return Math.max(45, Math.min(98, raw));
}

async function buildPrioritizedQueue(rawJobs) {
  const { ids, titleCompany } = await getAppliedDedup();
  const bl = [...DEFAULT_BLACKLIST, ...(await blacklist())];
  const minSal = await getMinSalaryFloor();
  const areaCfg = await getAreaFilterConfig();
  const matchCtx = await getProfileMatchContext(areaCfg.searchKw);

  const eligible = rawJobs.filter((j) => {
    const key = `${String(j.title || "").trim().toLowerCase()}|${String(j.company || "").trim().toLowerCase()}`;
    if (ids.has(String(j.id)) || titleCompany.has(key)) return false;
    if (bl.some((b) => String(j.title || "").toLowerCase().includes(b))) return false;
    if (minSal >= 1000000 && j.salary_max && j.salary_max >= 1000000 && j.salary_max < minSal) return false;
    if (!matchesAreaFilter(j.location, areaCfg.area, areaCfg.strict)) return false;
    return true;
  });

  const scored = eligible.map((j) => {
    const sc = scoreJobMatch(j, matchCtx);
    return { ...j, match_score: sc, match_tier: sc >= 80 ? "80+" : (sc >= 70 ? "70+" : "<70") };
  });

  // Urutkan dalam tiap tier berdasarkan tanggal posting TERBARU dulu (posted_hours paling kecil), lalu skor tertinggi
  const byNewestThenScore = (a, b) => {
    const ha = typeof a.posted_hours === "number" ? a.posted_hours : 9999;
    const hb = typeof b.posted_hours === "number" ? b.posted_hours : 9999;
    if (ha !== hb) return ha - hb;
    return b.match_score - a.match_score;
  };
  const tier80 = scored.filter((j) => j.match_score >= 80).sort(byNewestThenScore);
  const tier70 = scored.filter((j) => j.match_score >= 70 && j.match_score < 80).sort(byNewestThenScore);
  const droppedLow = scored.length - tier80.length - tier70.length;

  return {
    queue: [...tier80, ...tier70],
    count80: tier80.length,
    count70: tier70.length,
    droppedLow,
  };
}

async function startAutopilot(searchTabId, platformHint) {
  // A second start while a session runs used to leave the old alarms, worker tab and scan loop alive,
  // so two processNext chains fought over workerTabId. Close the old worker tab; the new runId makes the
  // old loops exit.
  const prev = await getState();
  if (prev.active && prev.workerTabId) chrome.tabs.remove(prev.workerTabId).catch(() => {});
  chrome.alarms?.clear("karivio_next_job");
  chrome.alarms?.clear("karivio_job_timeout");
  const runId = `${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
  const { karivio_autopilot_max, karivio_target_platform } = await store.get(["karivio_autopilot_max", "karivio_target_platform"]);
  let plat = platformHint || karivio_target_platform || "jobstreet";
  try {
    const t = await chrome.tabs.get(searchTabId);
    const tabUrl = (t && ((t.url && t.url.startsWith("http") ? t.url : "") || (t.pendingUrl && t.pendingUrl.startsWith("http") ? t.pendingUrl : ""))) || "";
    if (tabUrl) plat = detectPlatformFromUrl(tabUrl);
  } catch (e) {}

  await setState({ ...DEFAULT_STATE, active: true, runId, platform: plat, searchTabId, max: karivio_autopilot_max || 10, startedAt: Date.now() });
  status(`Memindai daftar lowongan ${platformDisplayName(plat)}...`);
  for (let i = 0; i < 20; i++) {
    await new Promise((r) => setTimeout(r, 1500));
    const s = await getState();
    if (!s.active || s.runId !== runId) return;
    let res = null;
    try { res = await chrome.tabs.sendMessage(searchTabId, { action: "COLLECT_JOBS" }); } catch (e) {}
    if (res && res.jobs && res.jobs.length) {
      const { queue, count80, count70, droppedLow } = await buildPrioritizedQueue(res.jobs);
      await setState({ queue, lastMatchTier: count80 > 0 ? "80+" : "70+" });
      status(`Ditemukan ${res.jobs.length} lowongan → Prioritas 80+: ${count80}, Cadangan 70+: ${count70}${droppedLow ? `, dilewati (<70): ${droppedLow}` : ""} (maks ${s.max}).`);
      return processNext();
    }
  }
  status(`Tidak menemukan daftar lowongan. Pastikan halaman pencarian ${platformDisplayName(plat)} terbuka.`);
  await setState({ active: false });
  broadcast({ action: "AUTOPILOT_STOPPED", reason: `Tidak menemukan daftar lowongan ${platformDisplayName(plat)}.` });
}

const LOGIN_URL_RE = /login\.seek\.com|auth\.seek\.com|\/oauth\/login|\/login(\?|$|\/)|\/sign-?in(\?|$|\/)|linkedin\.com\/(uas\/login|checkpoint)|glints\.com\/id\/login/i;
// The Karivio web app. scripts/build_prod_ext.py rewrites these origins to the production domain.
const KARIVIO_APP_ORIGINS = ["http://127.0.0.1:8000", "http://localhost:8000"];
const KARIVIO_ORIGIN_RE = { test: (url) => KARIVIO_APP_ORIGINS.some((o) => String(url || "").startsWith(o + "/")) };

function karivioOriginOf(sender) {
  try {
    const origin = sender && (sender.origin || (sender.url && new URL(sender.url).origin));
    return KARIVIO_APP_ORIGINS.includes(origin) ? origin : null;
  } catch (e) {
    return null;
  }
}

async function linkStatus() {
  const { karivio_token } = await store.get(["karivio_token"]);
  if (!karivio_token) return { status: "ok", email: null };
  try {
    const me = await apiFetch("/api/auth/me");
    return { status: "ok", email: me && me.authenticated && me.user ? me.user.email : null };
  } catch (e) {
    return { status: "ok", email: null };
  }
}

async function linkToken(token, origin) {
  // Accept the token only if the Karivio site that sent it says it is valid.
  const res = await fetch(`${origin}/api/auth/me`, { headers: { Authorization: `Bearer ${token}` }, credentials: "omit" });
  const me = res.ok ? await res.json() : null;
  if (!me || !me.authenticated || !me.user) return { status: "error", error: "invalid token" };
  await store.set({ karivio_token: token, karivio_api_url: origin });
  activeBackendUrl = origin;
  broadcast({ action: "KARIVIO_LINKED", email: me.user.email });
  return { status: "ok", email: me.user.email };
}

function isPortalLoginUrl(url) {
  return LOGIN_URL_RE.test(String(url || ""));
}

// true = signed in, false = the server says the session is gone, null = could not tell (network error,
// 5xx, 429 during a deploy). Only false may log the extension out; null must not wipe the token.
async function isKarivioAuthenticated() {
  try {
    const order = await getBackendOrder();
    for (const base of order) {
      try {
        const res = await fetch(`${base}/api/auth/me`, {
          headers: await authHeaders(),
          credentials: "include",
        });
        activeBackendUrl = base;
        if (res.status === 401) return false;
        if (res.ok) {
          const data = await res.json();
          return Boolean(data && data.authenticated);
        }
        return null;
      } catch (e) {}
    }
  } catch (e) {}
  return null;
}

async function revokeServerToken() {
  // Removing only the local copy left the bearer token valid on the server.
  const { karivio_token } = await store.get(["karivio_token"]);
  if (!karivio_token) return;
  try {
    await fetch(`${activeBackendUrl}/api/auth/logout`, { method: "POST", headers: { Authorization: `Bearer ${karivio_token}` }, credentials: "omit" });
  } catch (_) {}
}
async function forceLogout(reason = "Sesi Karivio berakhir / logout. Autopilot dihentikan.") {
  await stopAutopilot(reason, { keepWorkerTab: false });
  await revokeServerToken();
  await store.remove(["karivio_token"]);
  broadcast({ action: "FORCE_LOGOUT", reason });
}

async function stopAutopilot(reason = "Autopilot dihentikan.", opts = {}) {
  const s = await getState();
  if (s.workerTabId && !opts.keepWorkerTab) chrome.tabs.remove(s.workerTabId).catch(() => {});
  await setState({ active: false, workerTabId: null, current: null, queue: [] });
  chrome.alarms?.clear("karivio_job_timeout");
  chrome.alarms?.clear("karivio_next_job");
  status(reason);
  broadcast({ action: "AUTOPILOT_STOPPED", reason });
}

async function getMinSalaryFloor() {
  try {
    const p = await apiFetch("/api/profile");
    const prof = p.profile || p;
    const pi = prof.personal_info || {};
    const exp = parseInt(String(prof.expected_salary || pi.expected_salary || "0").replace(/[^0-9]/g, ""), 10) || 0;
    const explicitMin = parseInt(String(prof.min_expected_salary || pi.min_expected_salary || "0").replace(/[^0-9]/g, ""), 10) || 0;
    return explicitMin || (exp >= 8000000 ? 6000000 : Math.round(exp * 0.75));
  } catch (_) {
    return 0;
  }
}

async function collectFilteredJobs(searchTabId) {
  for (let attempt = 0; attempt < 6; attempt++) {
    await new Promise((r) => setTimeout(r, attempt === 0 ? 2200 : 1800));
    const s = await getState();
    if (!s.active) return null;
    let res = null;
    try { res = await chrome.tabs.sendMessage(searchTabId, { action: "COLLECT_JOBS" }); } catch (e) {}
    if (res && res.jobs && res.jobs.length) {
      const { queue, count80, count70 } = await buildPrioritizedQueue(res.jobs);
      return { total: res.jobs.length, queue, count80, count70 };
    }
  }
  return { total: 0, queue: [] };
}

async function advanceSearchPage(s) {
  if (!s.searchTabId || (s.platform !== "jobstreet" && s.platform !== "glints" && s.platform !== "linkedin")) return false;
  let tab = null;
  try { tab = await chrome.tabs.get(s.searchTabId); } catch (_) { return false; }
  if (!tab || !tab.url) return false;

  let curPage = 1;
  try {
    const u = new URL(tab.url);
    if (s.platform === "linkedin") {
      const startVal = parseInt(u.searchParams.get("start") || "0", 10) || 0;
      curPage = Math.floor(startVal / 25) + 1;
    } else {
      curPage = parseInt(u.searchParams.get("page") || "1", 10) || 1;
    }
  } catch (_) {}

  for (let hop = 1; hop <= 3; hop++) {
    const nextPage = curPage + hop;
    if (nextPage > 10) return false;
    const latest = await getState();
    if (!latest.active) return false;

    let nextUrl = "";
    try {
      const u = new URL(tab.url);
      if (s.platform === "linkedin") {
        u.searchParams.set("start", String((nextPage - 1) * 25));
      } else {
        u.searchParams.set("page", String(nextPage));
      }
      nextUrl = u.toString();
    } catch (_) { return false; }

    status(`Halaman ${nextPage - 1} habis — otomatis lanjut ke Halaman ${nextPage}...`);
    try {
      await chrome.tabs.update(s.searchTabId, { url: nextUrl });
    } catch (_) { return false; }

    const collected = await collectFilteredJobs(s.searchTabId);
    if (!collected) return false;
    if (collected.total === 0) return false; // sudah sampai halaman terakhir (tidak ada lowongan lagi)
    if (collected.queue.length > 0) {
      await setState({ queue: collected.queue });
      status(`Halaman ${nextPage}: ditemukan ${collected.queue.length} lowongan baru — melanjutkan Autopilot...`);
      return true;
    }
  }
  return false;
}

const SHIELD_HOURLY_CAP = { jobstreet: 15, linkedin: 20, glints: 15 };

async function getPortalHourlyCount(plat) {
  const key = (plat || "jobstreet").toLowerCase();
  const cutoff = Date.now() - 3600 * 1000;
  const data = await store.get(["karivio_portal_timestamps"]);
  const map = data.karivio_portal_timestamps || {};
  const fresh = (map[key] || []).filter((ts) => ts >= cutoff);
  return fresh.length;
}

async function recordPortalApplyTimestamp(plat) {
  const key = (plat || "jobstreet").toLowerCase();
  const cutoff = Date.now() - 3600 * 1000;
  const data = await store.get(["karivio_portal_timestamps"]);
  const map = data.karivio_portal_timestamps || {};
  map[key] = [...(map[key] || []).filter((ts) => ts >= cutoff), Date.now()];
  await store.set({ karivio_portal_timestamps: map });
}

async function processNext() {
  const s = await getState();
  if (!s.active) return;
  if (s.applied >= s.max) return stopAutopilot(`Selesai: ${s.applied} lamaran terkirim (batas sesi ${s.max}).`);

  // cek apakah sesi Karivio masih login
  const authed = await isKarivioAuthenticated();
  if (authed === false) {
    return forceLogout("Sesi Karivio terputus / logout. Autopilot dihentikan.");
  }
  if (authed === null) {
    return stopAutopilot("Server Karivio tidak dapat dihubungi. Autopilot dijeda; coba lagi beberapa saat lagi.", { keepWorkerTab: true });
  }

  // Karivio Shield: batas aman per jam per portal agar akun tidak kena cooldown/rate-limit
  const hourlyCap = SHIELD_HOURLY_CAP[s.platform] || 15;
  const hourlyCount = await getPortalHourlyCount(s.platform);
  if (hourlyCount >= hourlyCap) {
    return stopAutopilot(
      `[Karivio Shield] Batas aman ${hourlyCap} lamaran/jam di ${platformDisplayName(s.platform)} tercapai. Istirahat sejenak atau pindah ke portal lain agar akun tetap aman.`
    );
  }

  // cek kuota anti-ban harian total & batas aman per portal di server
  try {
    const prof = await apiFetch("/api/profile");
    if (prof && prof.vault_security && prof.vault_security.locked) {
      return stopAutopilot(
        "🔒 Brankas Data Pribadi (UU PDP) sedang terkunci. Buka Dashboard Karivio → masukkan PIN Pengaman terlebih dahulu agar Email & Nomor HP terisi akurat."
      );
    }
    const safety = await apiFetch("/api/bot/safety");
    if (safety && safety.tier === "UNPAID") {
      return stopAutopilot(
        "Akun Anda belum aktif (kuota 0). Buka Dashboard Karivio → klik 'Aktifkan Trial 7 Hari Gratis' atau pilih paket terlebih dahulu."
      );
    }
    if (safety && safety.daily_quota && safety.today_applied >= safety.daily_quota) {
      return stopAutopilot(`Kuota harian tercapai (${safety.today_applied}/${safety.daily_quota}).`);
    }
    const platKey = (s.platform || "jobstreet").toLowerCase();
    // Anti-Multi-Account Trial: 1 JobStreet / LinkedIn / Glints account (SHA-256 hash) = 1 Trial lifetime
    if (safety && safety.tier === "TRIAL" && s.searchTabId) {
      try {
        const idResp = await chrome.tabs.sendMessage(s.searchTabId, { action: "GET_PORTAL_IDENTITY" }).catch(() => null);
        const rawIdentity = (idResp && idResp.identity) ? String(idResp.identity).trim() : "";
        if (rawIdentity && globalThis.crypto && crypto.subtle) {
          const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(rawIdentity));
          const portalHash = Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("");
          const verifyRes = await apiFetch("/api/bot/verify-portal-trial", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ platform: platKey, portal_hash: portalHash }),
          });
          if (verifyRes && verifyRes.allowed === false) {
            return stopAutopilot(verifyRes.detail || "Akun portal ini sudah pernah menggunakan Trial Gratis.");
          }
        }
      } catch (trialErr) {
        const msg = String(trialErr && trialErr.message ? trialErr.message : trialErr || "");
        if ((trialErr && trialErr.status === 403) || msg.includes("Trial Gratis")) {
          return stopAutopilot(msg.replace(/^API\s+\d+:\s*/i, ""));
        }
      }
    }
    const pCaps = (safety && safety.portal_daily_caps) || {};
    const pUsed = (safety && safety.today_by_portal) || {};
    if (pCaps[platKey] > 0 && (pUsed[platKey] || 0) >= pCaps[platKey]) {
      const altPortals = ["jobstreet", "linkedin", "glints"].filter((k) => k !== platKey).map(platformDisplayName).join(" / ");
      return stopAutopilot(
        `[Karivio Shield] Batas aman harian ${platformDisplayName(platKey)} (${pUsed[platKey]}/${pCaps[platKey]}) tercapai agar akun tidak kena cooldown. Silakan lanjutkan di ${altPortals}!`
      );
    }
  } catch (e) {
    // Fail closed: without the server's quota and cap numbers the Shield limits cannot be checked.
    return stopAutopilot(`[Karivio Shield] Gagal memeriksa kuota & batas aman (${String((e && e.message) || e)}). Autopilot dijeda.`, { keepWorkerTab: true });
  }
  const queue = [...s.queue];
  const job = queue.shift();
  if (!job) {
    // Antrean halaman ini habis & target sesi belum tercapai -> otomatis pindah ke halaman berikutnya (2, 3, ...)
    const advanced = await advanceSearchPage(s);
    if (advanced) return processNext();
    return stopAutopilot(`Selesai: ${s.applied} terkirim, ${s.skipped} dilewati (semua lowongan baru sudah diproses).`);
  }

  if (s.lastMatchTier === "80+" && job.match_tier === "70+") {
    status("Lowongan skor 80+ habis — otomatis menurunkan standar ke skor 70+...");
  }
  const workerUrl = s.platform === "jobstreet" ? `${job.url}/apply` : job.url;
  // Stop may have been pressed during the network checks above.
  const latest = await getState();
  if (!latest.active || latest.runId !== s.runId) return;
  const tab = await chrome.tabs.create({ url: workerUrl, active: true });
  await setState({ queue, current: job, workerTabId: tab.id, lastMatchTier: job.match_tier || s.lastMatchTier || "80+" });
  const scoreTag = job.match_score ? `Skor ${job.match_score}% • ` : "";
  status(`[${s.applied + s.skipped + 1}] Melamar (${scoreTag}${platformDisplayName(s.platform)}): ${job.title} — ${job.company}`);
  chrome.alarms?.create("karivio_job_timeout", { delayInMinutes: 1.5 });
}

async function finishJob(result) {
  const s = await getState();
  const job = s.current;
  chrome.alarms?.clear("karivio_job_timeout");
  if (!job) return;

  if (result.status === "rate_limited") {
    return stopAutopilot(
      `[Karivio Shield] ${result.reason || "Terdeteksi cooldown / verifikasi keamanan portal. Autopilot dijeda otomatis demi keamanan akun Anda."}`,
      { keepWorkerTab: true }
    );
  }

  if (result.status === "needs_human") {
    status(`Perlu konfirmasi manual pada: ${job.title} — ${job.company}`);
    broadcast({
      action: "NEED_HUMAN_ANSWER",
      question: `${job.title} (${job.company}): ${result.reason || "Ada pertanyaan wajib yang perlu dicek manual di tab lamaran."}`,
    });
    // Biarkan tab pekerja terbuka agar user bisa menyelesaikan manual, lalu klik "Tandai Selesai & Lanjutkan"
    return;
  }

  if (result.status === "applied") {
    await addAppliedId(job.id);
    await recordPortalApplyTimestamp(s.platform);
    const prefix = s.platform === "linkedin" ? "li" : s.platform === "glints" ? "gl" : "js";
    try {
      await apiFetch("/api/applications", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ job_id: `${prefix}_${job.id}`, platform: platformDisplayName(s.platform), title: job.title, company: job.company, location: job.location || "", url: job.url, status: "APPLIED", notes: `Dilamar otomatis via Karivio Extension Autopilot (${platformDisplayName(s.platform)})` }),
      });
      broadcast({ action: "QUOTA_UPDATED" });
    } catch (e) {}
    broadcast({ action: "JOB_SUCCESS", jobTitle: job.title, company: job.company });
    const nextApplied = s.applied + 1;
    await setState({ applied: nextApplied });
    broadcast({ action: "SESSION_PROGRESS", applied: nextApplied, max: s.max });
  } else {
    if (result.status === "skipped") await addAppliedId(job.id); // jangan dicoba lagi
    broadcast({ action: "JOB_SKIPPED", jobTitle: job.title, company: `${job.company} • ${result.reason || result.status}` });
    await setState({ skipped: s.skipped + 1 });
  }

  if (s.workerTabId) chrome.tabs.remove(s.workerTabId).catch(() => {});
  await setState({ workerTabId: null, current: null });

  const st = await getState();
  if (!st.active) return;
  // Karivio Shield: jeda acak manusiawi 30-60 detik setelah kirim lamaran (5 detik jika hanya dilewati)
  const delay = result.status === "applied"
    ? (30 + Math.floor(Math.random() * 31))
    : (5 + Math.floor(Math.random() * 4));
  status(`🛡️ Karivio Shield: jeda alami ${delay} detik sebelum lowongan berikutnya...`);
  if (chrome.alarms?.create) {
    chrome.alarms.create("karivio_next_job", { when: Date.now() + delay * 1000 });
  } else {
    setTimeout(processNext, delay * 1000);
  }
}

chrome.alarms?.onAlarm?.addListener(async (a) => {
  if (a.name === "karivio_job_timeout") finishJob({ status: "failed", reason: "Timeout formulir" });
  if (a.name === "karivio_next_job") processNext();
});

// Deteksi logout situs Karivio, logout portal (JobStreet/LinkedIn), atau redirect ke situs perusahaan
chrome.tabs.onUpdated.addListener(async (tabId, info) => {
  if (!info.url) return;
  const url = info.url;

  // 1. User logout dari situs web Karivio -> ikut logout ekstensi & hentikan Autopilot
  if (KARIVIO_ORIGIN_RE.test(url) && /\/(logout|login)(\?|$|\/)/i.test(url)) {
    const authed = await isKarivioAuthenticated();
    if (!authed) {
      await forceLogout("Anda keluar dari situs Karivio. Autopilot dihentikan & ekstensi ikut logout.");
    }
    return;
  }

  const s = await getState();
  if (!s.active) return;

  // 2. Tab pencarian / pekerja dialihkan ke halaman login portal (JobStreet/LinkedIn/Glints ter-logout)
  if ((tabId === s.workerTabId || tabId === s.searchTabId) && isPortalLoginUrl(url)) {
    await stopAutopilot("⚠️ Sesi portal lowongan terputus / belum login. Autopilot dihentikan — silakan login dulu.", { keepWorkerTab: true });
    return;
  }

  // 3. Tab pekerja keluar dari portal aktif ke situs karir perusahaan eksternal
  const hostRe = s.platform === "linkedin" ? /(^|\.)linkedin\./i : s.platform === "glints" ? /(^|\.)glints\./i : /(^|\.)jobstreet\./i;
  let workerHost = "";
  try { workerHost = new URL(url).hostname; } catch (_) {}
  // Test the hostname, not the whole URL: "company.com/?ref=jobstreet.com" is not on the portal.
  if (tabId === s.workerTabId && workerHost && !hostRe.test(workerHost)) {
    finishJob({ status: "skipped", reason: "Lamar di situs perusahaan" });
  }
});
chrome.tabs.onRemoved.addListener(async (tabId) => {
  const s = await getState();
  if (s.active && tabId === s.searchTabId) stopAutopilot("Tab pencarian ditutup — Autopilot berhenti.");
});

// ---------------------------------------------------------------------------
// Message router
// ---------------------------------------------------------------------------
chrome.runtime.onMessage.addListener((req, sender, sendResponse) => {
  const reply = (p) => p.then((d) => sendResponse(d)).catch((e) => sendResponse({ status: "error", error: String(e) }));

  switch (req.action) {
    case "CHECK_HEALTH":
      reply(apiFetch("/api/bot/safety").then((data) => ({ status: "ok", data })));
      return true;
    case "GET_PROFILE":
      reply(apiFetch("/api/profile").then((profile) => ({ status: "ok", profile })));
      return true;
    case "FETCH_CV_PDF":
      reply(
        (async () => {
          const order = await getBackendOrder();
          for (const base of order) {
            try {
              const res = await fetch(`${base}/api/cv/latest-pdf`, {
                headers: await authHeaders(),
                credentials: "include",
              });
              if (!res.ok) continue;
              const cd = res.headers.get("content-disposition") || "";
              const m = cd.match(/filename="?([^";]+)"?/i);
              const filename = (m && m[1]) || "CV_Karivio_ATS.pdf";
              const buf = new Uint8Array(await res.arrayBuffer());
              let bin = "";
              for (let i = 0; i < buf.length; i++) bin += String.fromCharCode(buf[i]);
              return { status: "ok", filename, base64: btoa(bin) };
            } catch (_) {}
          }
          return { status: "error" };
        })()
      );
      return true;
    case "AUTOFILL_ALL_FRAMES":
      reply(
        (async () => {
          const tabId = (sender && sender.tab && sender.tab.id) || req.tabId;
          if (!tabId) return { status: "error", filled: 0 };
          const p = await apiFetch("/api/profile");
          const prof = p.profile || p;
          try {
            await chrome.scripting.executeScript({
              target: { tabId, allFrames: true },
              files: ["content.js"],
            });
          } catch (_) {}
          const results = await chrome.scripting.executeScript({
            target: { tabId, allFrames: true },
            func: (profile) => {
              if (typeof window.__karivioRunInFrame === "function") {
                return window.__karivioRunInFrame(profile);
              }
              return { filled: 0 };
            },
            args: [prof],
          });
          let totalFilled = 0;
          for (const r of results || []) {
            if (r && r.result && r.result.filled) totalFilled += Number(r.result.filled) || 0;
          }
          return { status: totalFilled > 0 ? "ok" : "empty", filled: totalFilled };
        })()
      );
      return true;
    case "SOLVE_QUESTION":
      reply(apiFetch("/api/ai/draft-question", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: req.question, options: req.options || [] }) }).then((result) => ({ status: "ok", result })));
      return true;
    case "SAVE_QA_LEARNED":
      reply(
        apiFetch("/api/questions/create", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            question: String(req.question || "").slice(0, 260),
            answer: String(req.answer || "").slice(0, 1200),
            category: req.category || "Screening (Auto-Learn)",
          }),
        }).then((data) => ({ status: "ok", data }))
      );
      return true;
    case "RECORD_APPLIED_JOB":
      reply(
        apiFetch("/api/applications", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(req.job || {}),
        })
          .then((data) => {
            broadcast({ action: "QUOTA_UPDATED" });
            return { status: "ok", data };
          })
          .catch(() => ({ status: "ok" }))
      );
      return true;

    case "LAUNCH_AUTOPILOT":
      (async () => {
        try {
          const authed = await isKarivioAuthenticated();
          if (authed === false) {
            await forceLogout("Sesi Karivio berakhir. Silakan masuk kembali terlebih dahulu.");
            sendResponse({ status: "error", error: "unauthenticated" });
            return;
          }
          if (authed === null) {
            sendResponse({ status: "error", error: "Server Karivio tidak dapat dihubungi. Coba lagi sebentar lagi." });
            return;
          }
          const url = await buildSearchUrl(req.platform);
          const tab = await chrome.tabs.create({ url, active: true });
          sendResponse({ status: "ok", url });
          startAutopilot(tab.id, req.platform || detectPlatformFromUrl(url));
        } catch (e) {
          console.error("[Karivio] LAUNCH_AUTOPILOT error:", e);
          sendResponse({ status: "error", error: String(e) });
        }
      })();
      return true;
    case "START_AUTOPILOT_HERE":
      if (sender.tab) startAutopilot(sender.tab.id);
      sendResponse({ status: "ok" });
      return false;
    case "STOP_AUTOPILOT":
      stopAutopilot()
        .then(() => sendResponse({ status: "ok" }))
        .catch((e) => sendResponse({ status: "error", error: String(e) }));
      return true;
    case "GET_AUTOPILOT_STATE":
      getState()
        .then((s) => sendResponse(s))
        .catch(() => sendResponse(DEFAULT_STATE));
      return true;

    case "AUTOPILOT_WHOAMI":
      getState()
        .then((s) => sendResponse({ worker: !!(s.active && sender.tab && sender.tab.id === s.workerTabId), job: s.current }))
        .catch(() => sendResponse({ worker: false, job: null }));
      return true;
    case "AUTOPILOT_RESULT":
      getState()
        .then((s) => {
          if (sender.tab && sender.tab.id === s.workerTabId) finishJob(req.result || { status: "failed" });
          sendResponse({ status: "ok" });
        })
        .catch((e) => sendResponse({ status: "error", error: String(e) }));
      return true;
    case "KARIVIO_LINK_STATUS":
      if (!karivioOriginOf(sender)) { sendResponse({ status: "error", email: null }); return true; }
      reply(linkStatus());
      return true;
    case "KARIVIO_LINK_TOKEN": {
      const origin = karivioOriginOf(sender);
      if (!origin || typeof req.token !== "string") { sendResponse({ status: "error" }); return true; }
      reply(linkToken(req.token, origin));
      return true;
    }
    case "KARIVIO_SITE_LOGOUT":
      forceLogout(req.reason || "Anda keluar dari situs Karivio. Autopilot dihentikan & ekstensi ikut logout.")
        .then(() => sendResponse({ status: "ok" }));
      return true;
    case "PORTAL_LOGGED_OUT":
      stopAutopilot(req.reason || "⚠️ Sesi portal lowongan belum login / ter-logout. Autopilot dihentikan.", { keepWorkerTab: true })
        .then(() => sendResponse({ status: "ok" }));
      return true;
    case "HITL_CONTINUE":
      // "applied" when the user confirms they sent it, so it counts toward the session, the Shield caps
      // and the tracker. Everything else (and old clients without a status) is a skip.
      finishJob(req.status === "applied"
        ? { status: "applied" }
        : { status: "skipped", reason: "Dilewati manual" })
        .then(() => sendResponse({ status: "ok" }))
        .catch((e) => sendResponse({ status: "error", error: String(e) }));
      return true;
    case "KARIVIO_CHECK_MATCH":
      apiFetch("/api/jobs/match-score", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          job_title: req.job_title || "",
          company: req.company || "",
          job_description: (req.job_description || "").slice(0, 4500),
        }),
      })
        .then((data) => sendResponse(data))
        .catch((e) => sendResponse({ status: "error", error: String(e) }));
      return true;
    case "KARIVIO_TAILOR_CV_PDF":
      apiFetch("/api/cv/quick-tailor-pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          job_title: req.job_title || "",
          company: req.company || "",
          job_description: (req.job_description || "").slice(0, 4500),
          template: req.template || "executive",
        }),
      })
        .then((data) => sendResponse(data))
        .catch((e) => sendResponse({ status: "error", error: String(e) }));
      return true;
    case "KARIVIO_CHECK_APPLIED":
      apiFetch("/api/jobs/check-applied", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          job_id: req.job_id || "",
          url: req.url || "",
          title: req.title || "",
          company: req.company || "",
        }),
      })
        .then((data) => sendResponse(data))
        .catch((e) => sendResponse({ status: "error", already_applied: false, error: String(e) }));
      return true;
  }
  return false;
});
