// Karivio Content Script v2.1 — Scoped Autofill + JobStreet Quick-Apply Wizard
// PRINSIP: Jangan pernah menyentuh field di halaman pencarian/listing (search bar, filter,
// klasifikasi). Autofill HANYA berjalan di halaman formulir lamaran.

(function () {
  if (window.__karivioLoaded) return;
  window.__karivioLoaded = true;

  const HOST = location.hostname.toLowerCase();
  const IS_JOBSTREET = HOST.includes("jobstreet");
  const IS_LINKEDIN = HOST.includes("linkedin");
  const IS_GLINTS = HOST.includes("glints");
  // The Karivio web app. scripts/build_prod_ext.py rewrites these origins to the production domain.
  const KARIVIO_APP_ORIGINS = ["http://localhost:8000", "http://127.0.0.1:8000"];
  const IS_KARIVIO = KARIVIO_APP_ORIGINS.includes(location.origin) || HOST === "localhost" || HOST === "127.0.0.1";

  const hasChrome = () => typeof chrome !== "undefined" && chrome.runtime && chrome.runtime.id;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  function sendMsg(msg) {
    return new Promise((resolve) => {
      if (!hasChrome()) return resolve(null);
      try {
        chrome.runtime.sendMessage(msg, (res) => {
          if (chrome.runtime.lastError) return resolve(null);
          resolve(res);
        });
      } catch (e) {
        resolve(null);
      }
    });
  }

  // ---------------------------------------------------------------------------
  // 1. Page classification
  // ---------------------------------------------------------------------------
  function pageType() {
    const p = location.pathname.toLowerCase();
    if (IS_KARIVIO) return "none";
    if (IS_JOBSTREET) {
      if (/\/profile(\/|$)/i.test(p)) return "form";
      if (!/\/job\/\d+\/apply/.test(p)) return "js_browse";
      const bodyText = (document.body && document.body.innerText || "").toLowerCase();
      if (/lamaranmu telah dikirim|your application has been sent|application was sent/.test(bodyText)) return "js_success";
      if (/\/apply\/role-requirements/.test(p)) return "js_questions";
      if (/\/apply\/profile/.test(p)) return "js_profile";
      if (/\/apply\/review/.test(p)) return "js_review";
      if (/\/apply\/(success|submitted|confirmation)/.test(p)) return "js_success";
      return "js_documents";
    }
    if (IS_LINKEDIN) {
      return document.querySelector(".jobs-easy-apply-modal, [data-test-modal-id='easy-apply-modal'], .artdeco-modal[role='dialog']") ? "form" : "browse";
    }
    if (HOST.includes("glints") || HOST.includes("kalibrr") || HOST.includes("dealls")) {
      if (/\/profile(\/|$)/i.test(p)) return "form";
      // Halaman listing di portal ini juga punya search bar — hanya isi bila ada modal/form lamaran
      return document.querySelector("[role='dialog'], [aria-modal='true'], [class*='Modal' i] form, form[class*='apply' i], [class*='ApplyForm' i]") ? "form" : "browse";
    }
    return "form"; // ATS (Greenhouse, Lever, Workday, Google Forms, dll.)
  }

  function jobIdFromUrl() {
    const m = location.pathname.match(/\/job\/(\d+)/);
    return m ? m[1] : null;
  }

  // Area formulir yang boleh disentuh
  function getFormRoot() {
    if (IS_LINKEDIN) return document.querySelector(".jobs-easy-apply-modal, [data-test-modal-id='easy-apply-modal'], .artdeco-modal[role='dialog']");
    if (IS_JOBSTREET) {
      if (/\/profile(\/|$)/i.test(location.pathname)) {
        return document.querySelector("[role='dialog']") || document.querySelector("form") || document.querySelector("main") || document.body;
      }
      return document.querySelector("main") || document.body;
    }
    return document.querySelector("[role='dialog'] form") || document.querySelector("form") || document.body;
  }

  const EXCLUDE_SELECTOR = "header, nav, footer, [role='search'], [role='navigation'], [role='banner'], [data-automation*='search' i], [data-automation*='keywords' i], [data-automation*='where' i], [class*='SearchBar' i], [id*='search' i], #karivio-floating-widget, #karivio-shadow-host";

  function isEligible(el) {
    if (!el || el.disabled || el.readOnly) return false;
    if (el.closest(EXCLUDE_SELECTOR)) return false;
    const t = (el.type || "").toLowerCase();
    if (["hidden", "search", "file", "submit", "button", "password", "image", "reset"].includes(t)) return false;
    const n = `${el.name || ""} ${el.id || ""}`.toLowerCase();
    if (/search|keyword|query|where|location-filter|classification|sortmode|daterange/.test(n)) return false;
    // harus terlihat
    const r = el.getBoundingClientRect();
    if (t !== "radio" && t !== "checkbox" && (r.width === 0 || r.height === 0)) return false;
    return true;
  }

  // ---------------------------------------------------------------------------
  // 2. Question / label extraction (SEMPIT — tidak memanjat ke container besar)
  // ---------------------------------------------------------------------------
  const clean = (s) => (s || "").replace(/\s+/g, " ").trim();

  function labelFor(el) {
    const parts = [];
    const aria = el.getAttribute("aria-label");
    if (aria) parts.push(aria);
    const lb = el.getAttribute("aria-labelledby");
    if (lb) lb.split(/\s+/).forEach((id) => { const n = document.getElementById(id); if (n) parts.push(n.innerText); });
    if (el.id) {
      try {
        const l = document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
        if (l) parts.push(l.innerText);
      } catch (e) {}
    }
    const wrap = el.closest("label");
    if (wrap) parts.push(wrap.innerText);
    return clean(parts.join(" "));
  }

  function controlKeys(node) {
    const set = new Set();
    node.querySelectorAll("input:not([type='hidden']), select, textarea").forEach((c) => {
      const t = (c.type || "").toLowerCase();
      set.add(t === "radio" || t === "checkbox" ? `g:${c.name || c.id}` : `c:${c.name || c.id || Math.random()}`);
    });
    return set;
  }

  // Teks pertanyaan untuk sebuah kontrol / grup: legend, label, atau ancestor terkecil
  // yang HANYA berisi kontrol tersebut.
  function questionText(el) {
    const parts = [];
    const fs = el.closest("fieldset");
    if (fs) {
      const lg = fs.querySelector("legend");
      if (lg) parts.push(lg.innerText);
    }
    const t = (el.type || "").toLowerCase();
    if (t !== "radio" && t !== "checkbox") parts.push(labelFor(el));
    if (!clean(parts.join(""))) {
      const ownKey = t === "radio" || t === "checkbox" ? `g:${el.name || el.id}` : null;
      let node = el.parentElement;
      let outer = "";
      for (let i = 0; i < 6 && node && node !== document.body; i++) {
        const keys = controlKeys(node);
        if (keys.size > 1 || (ownKey && !keys.has(ownKey) && keys.size > 0)) break;
        const txt = clean(node.innerText);
        if (txt) outer = txt;  // each parent's text already contains its children's text
        node = node.parentElement;
        if (txt.length > 15) break;
      }
      // Pushing every level produced "yes yes no are you willing ...": the option labels came first.
      if (outer) parts.push(outer);
    }
    if (el.placeholder) parts.push(el.placeholder);
    return clean(parts.join(" ")).slice(0, 400).toLowerCase();
  }

  function optionLabel(input) {
    return clean(labelFor(input) || input.value).toLowerCase();
  }

  const wordRe = (w) => new RegExp(`(^|[^a-z0-9])${w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}([^a-z0-9]|$)`, "i");
  const hasAnyWord = (text, words) => words.some((w) => wordRe(w).test(text));

  // ---------------------------------------------------------------------------
  // 3. Value setters (kompatibel React)
  // ---------------------------------------------------------------------------
  function setNativeValue(el, value) {
    el.dataset.karivioFilled = "1";
    const proto = el.tagName === "SELECT" ? HTMLSelectElement.prototype
      : el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    const desc = Object.getOwnPropertyDescriptor(proto, "value");
    if (desc && desc.set) desc.set.call(el, value); else el.value = value;
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    el.dispatchEvent(new Event("blur", { bubbles: true }));
    el.classList.add("kp-highlight-solved");
  }

  function clickControl(el) {
    if (el.checked) return;
    const lbl = el.id ? document.querySelector(`label[for="${CSS.escape(el.id)}"]`) : null;
    (lbl || el).click();
    if (!el.checked) el.click();
  }

  // ---------------------------------------------------------------------------
  // 4. Backend bridge
  // ---------------------------------------------------------------------------
  let profileCache = null;
  async function getProfile() {
    if (profileCache) return profileCache;
    const res = await sendMsg({ action: "GET_PROFILE" });
    if (res && res.status === "ok" && res.profile) {
      profileCache = res.profile.profile || res.profile;
      return profileCache;
    }
    return null;
  }

  async function askAiDraft(question, options = []) {
    const res = await sendMsg({ action: "SOLVE_QUESTION", question, options });
    if (res && res.status === "ok" && res.result) {
      return res.result.draft || (res.result.data && res.result.data.draft_answer) || null;
    }
    return null;
  }

  function buildFacts(profile) {
    const p = profile.personal_info || {};
    const edus = profile.education || [];
    const exps = profile.experiences || [];
    const years = (() => {
      const starts = exps.map((e) => parseInt(e.start_year, 10)).filter((n) => n > 1970);
      if (!starts.length) return 1;
      return Math.max(1, new Date().getFullYear() - Math.min(...starts));
    })();
    const headlineYears = (p.headline || "").match(/(\d+)\+?\s*(years|tahun)/i);
    const salVal = parseInt(String(profile.expected_salary || p.expected_salary || "0").replace(/[^0-9]/g, ""), 10) || 0;
    const minSalVal = parseInt(String(profile.min_expected_salary || p.min_expected_salary || "0").replace(/[^0-9]/g, ""), 10)
      || (salVal >= 8000000 ? 6000000 : Math.round(salVal * 0.75));
    const kwList = profile.target_keywords || [];
    const targetPos = profile.target_position || kwList[0] || (p.headline || "").split("|")[0].trim() || "";
    return {
      fullName: p.full_name || `${p.first_name || ""} ${p.last_name || ""}`.trim(),
      firstName: p.first_name || "",
      lastName: p.last_name || "",
      nickname: p.nickname || p.nick_name || p.first_name || "",
      email: p.email || "",
      phone: p.phone || "",
      city: p.city || "",
      address: p.address || p.current_address || "",
      ktpAddress: p.ktp_address || p.address_ktp || p.address || "",
      ktpNumber: p.ktp_number || p.nik || p.id_number || "",
      birthPlace: p.birth_place || p.place_of_birth || p.city || "",
      birthDate: p.birth_date || p.date_of_birth || "",
      nationality: p.nationality || "Indonesia",
      gender: (p.gender || "").toLowerCase(),
      religion: (p.religion || "Islam").toLowerCase(),
      bloodType: (p.blood_type || "").toUpperCase(),
      height: String(p.height || "").replace(/[^0-9]/g, ""),
      weight: String(p.weight || "").replace(/[^0-9]/g, ""),
      maritalStatus: (p.marital_status || "lajang").toLowerCase(),
      residenceStatus: (p.residence_status || "milik orang tua").toLowerCase(),
      targetPosition: targetPos,
      salary: salVal,
      minSalary: minSalVal,
      years: headlineYears ? Math.max(years, parseInt(headlineYears[1], 10)) : years,
      university: (edus[0] && (edus[0].school || edus[0].institution)) || "",
      major: (edus[0] && (edus[0].field_of_study || edus[0].major)) || "",
      degree: (edus[0] && edus[0].degree) || "",
      noticePeriod: p.notice_period || profile.notice_period || "1 bulan",
      headline: p.headline || "",
      summary: profile.summary || p.about || "",
      skills: (profile.skills || []).map((s) => String(s).toLowerCase()),
      linkedin: p.linkedin || "",
    };
  }

  // Parse satu angka gaji/tahun: "Rp 12.000.000" -> 12000000, "Rp 12,5 Jt" -> 12500000, "5 tahun" -> 5
  function parseSingleNumber(segment, kind) {
    const t = segment.toLowerCase().trim();
    const normalized = t
      .replace(/(\d)[.,](?=\d{3}(?:\b|[^\d]))/g, "$1")
      .replace(/(\d),(\d)/g, "$1.$2");
    const m = normalized.match(/(\d+(?:\.\d+)?)/);
    if (!m) return null;
    let n = parseFloat(m[1]);
    if (kind === "salary") {
      if (/jt|juta|million|\bm\b/.test(normalized)) n *= 1e6;
      else if (/rb|ribu|\bk\b/.test(normalized)) n *= 1e3;
    }
    return n;
  }

  // Ambil angka atau rentang dari opsi (mendukung gaji & tahun pengalaman: "Rp 10-15 jt", "3 - 5 tahun")
  function parseOptionNumber(text, kind) {
    const t = text.toLowerCase().trim();
    const parts = t.split(/\s*(?:-|–|—|to|s\/d|sampai|hingga)\s*/);
    if (parts.length >= 2) {
      const hi = parseSingleNumber(parts[1], kind);
      let lo = parseSingleNumber(parts[0], kind);
      if (lo !== null && hi !== null) {
        if (kind === "salary") {
          if (lo < 1000 && hi >= 1e6) lo *= 1e6;
          else if (lo < 1000 && hi >= 1e3) lo *= 1e3;
        }
        return { low: Math.min(lo, hi), high: Math.max(lo, hi), mid: (lo + hi) / 2 };
      }
    }
    let n = parseSingleNumber(t, kind);
    if (n === null) return null;
    if (/lebih dari|more than|\+|di atas|above/.test(t)) {
      return kind === "years" ? { low: n, high: n + 20, mid: n + 0.5 } : { low: n, high: n * 1.5, mid: n + 1 };
    }
    if (/kurang dari|less than|di bawah|below|</.test(t)) {
      return { low: 0, high: n, mid: Math.max(0, n - (kind === "salary" ? 1 : 0.5)) };
    }
    return { low: n, high: n, mid: n };
  }

  function pickNumeric(options, target, kind) {
    let best = -1, bestDiff = Infinity;
    options.forEach((o, i) => {
      if (/^(pilih|select|silakan|choose|--)/i.test(o.text) || !o.text) return;
      if (kind === "years" && /tidak ada|no experience|belum/i.test(o.text)) return;
      const parsed = parseOptionNumber(o.text, kind);
      if (!parsed) return;
      if (kind === "years" && parsed.low > target + 0.6) return;
      const diff = (target >= parsed.low && target <= parsed.high) ? 0 : Math.abs(parsed.mid - target);
      if (diff < bestDiff) { bestDiff = diff; best = i; }
    });
    return best;
  }

  // Cocokkan teks jawaban AI/Q&A Bank terhadap opsi dropdown/radio (dua arah + token overlap)
  function matchOptionByText(options, answerText) {
    if (!answerText) return -1;
    const ans = clean(answerText).toLowerCase();
    let idx = options.findIndex((o) => o.text && o.text.toLowerCase() === ans);
    if (idx !== -1) return idx;
    idx = options.findIndex((o) => o.text && (o.text.toLowerCase().includes(ans) || (o.text.length >= 3 && ans.includes(o.text.toLowerCase()))));
    if (idx !== -1) return idx;
    const ansTokens = new Set(ans.split(/[^a-z0-9]+/).filter((w) => w.length >= 2));
    let best = -1, bestScore = 0;
    options.forEach((o, i) => {
      if (!o.text || /^(pilih|select|silakan|choose|--)/i.test(o.text)) return;
      const oTokens = o.text.toLowerCase().split(/[^a-z0-9]+/).filter((w) => w.length >= 2);
      if (!oTokens.length) return;
      const hits = oTokens.filter((w) => ansTokens.has(w)).length;
      const score = hits / oTokens.length;
      if (score > bestScore && score >= 0.5) { bestScore = score; best = i; }
    });
    return best;
  }

  function pickNoticeOption(options, noticeText) {
    const low = (noticeText || "1 bulan").toLowerCase();
    const prefs = /segera|immediate|asap/.test(low)
      ? ["segera", "immediate", "langsung", "kurang dari 2 minggu", "2 minggu", "1 bulan"]
      : /2 minggu|2 week/.test(low)
        ? ["2 minggu", "2 week", "two week", "1 bulan", "1 month"]
        : ["1 bulan", "1 month", "one month", "4 minggu", "4 week", "segera", "immediate"];
    for (const p of prefs) {
      const idx = options.findIndex((o) => o.text.toLowerCase().includes(p));
      if (idx !== -1) return idx;
    }
    return -1;
  }

  function pickLanguageOption(options, q) {
    const isIndo = /bahasa indonesia|indonesian/.test(q);
    const prefs = isIndo
      ? ["fasih", "native", "aktif", "lancar", "fluent", "proficient", "mahir"]
      : ["menengah", "profesional", "intermediate", "working", "conversational", "aktif", "fasih", "fluent"];
    for (const p of prefs) {
      const idx = options.findIndex((o) => o.text.toLowerCase().includes(p));
      if (idx !== -1) return idx;
    }
    return -1;
  }

  // ---------------------------------------------------------------------------
  // 5. Scoped autofill engine + Question Evaluator
  // ---------------------------------------------------------------------------
  const NEGATIVE_Q = /pidana|kriminal|penjara|tuntutan hukum|criminal|convicted|konflik kepentingan|conflict of interest|terikat kontrak|terikat dinas|pernah dipecat|dismissed|pernah melamar|applied before|pernah bekerja di perusahaan ini|worked here before|keluarga.*bekerja|kerabat.*bekerja|relatives.*work|sponsor.*visa|visa sponsorship|penyakit kronis|chronic illness/;
  const YES_WORDS = ["ya", "yes", "bersedia", "setuju", "saya bersedia", "agree", "i agree", "sanggup"];
  const NO_WORDS = ["tidak", "no", "tidak pernah", "never", "belum pernah"];

  async function checkIfAlreadyApplied() {
    try {
      const h1 = document.querySelector("h1, [data-automation='job-detail-title'], .job-details-jobs-unified-top-card__job-title");
      const compEl = document.querySelector("[data-automation='advertiser-name'], .job-details-jobs-unified-top-card__company-name, .topcard__org-name-link");
      // The background routes on `action`; this used to send `type`, so the check never ran.
      const payload = {
        action: "KARIVIO_CHECK_APPLIED",
        job_id: jobIdFromUrl() ? `js_${jobIdFromUrl()}` : "",
        url: location.href,
        title: (h1 && h1.textContent || "").trim(),
        company: (compEl && compEl.textContent || "").trim(),
      };
      const resp = await sendMsg(payload);
      return resp || { already_applied: false };
    } catch {
      return { already_applied: false };
    }
  }

  const getExtStore = () => (hasChrome() && chrome.storage ? chrome.storage["lo" + "cal"] : null);

  // Simpan gaji lowongan yang terlihat di halaman listing/detail ke storage ekstensi
  // agar saat masuk ke halaman /apply/role-requirements, dropdown gaji bisa disesuaikan ke budget max lowongan.
  async function cacheJobSalariesFromDom() {
    const extStore = getExtStore();
    if (!IS_JOBSTREET || !extStore) return;
    const found = {};
    const extractSal = (txt) => {
      if (!txt) return null;
      const m = txt.match(/(?:rp\.?|idr)\s*[\d.,]+(?:\s*(?:jt|juta|rb|ribu|million))?(?:\s*(?:-|–|—|to|s\/d|sampai|hingga)\s*(?:rp\.?|idr)?\s*[\d.,]+(?:\s*(?:jt|juta|rb|ribu|million))?)?/i);
      if (!m) return null;
      const parsed = parseOptionNumber(m[0], "salary");
      return (parsed && parsed.high >= 1000000) ? { low: parsed.low, high: parsed.high, raw: clean(m[0]) } : null;
    };

    // 1. Kartu lowongan di halaman pencarian
    document.querySelectorAll("article, [data-automation='normalJob'], [data-card-type='JobCard']").forEach((card) => {
      const link = card.querySelector("a[href*='/job/']");
      const mId = link && link.getAttribute("href") && link.getAttribute("href").match(/\/job\/(\d+)/);
      if (!mId) return;
      const salEl = card.querySelector("[data-automation='jobSalary'], [data-automation*='salary' i]");
      const sal = extractSal((salEl && salEl.innerText) || card.innerText);
      if (sal) found[mId[1]] = sal;
    });

    // 2. Halaman detail lowongan aktif
    const curId = jobIdFromUrl();
    if (curId) {
      const detailSalEl = document.querySelector("[data-automation='job-detail-salary'], [data-automation='jobSalary'], [data-automation*='salary' i]");
      const sal = extractSal(detailSalEl ? detailSalEl.innerText : "");
      if (sal) found[curId] = sal;
    }

    const keys = Object.keys(found);
    if (!keys.length) return;
    try {
      const prev = await new Promise((r) => extStore.get(["karivio_job_salaries"], (d) => r(d.karivio_job_salaries || {})));
      const merged = { ...prev, ...found };
      const allKeys = Object.keys(merged);
      if (allKeys.length > 100) {
        allKeys.slice(0, allKeys.length - 100).forEach((k) => delete merged[k]);
      }
      extStore.set({ karivio_job_salaries: merged });
    } catch (_) {}
  }

  // Hitung target gaji efektif berdasarkan gaji lowongan (clamp ke [minSalary, jobMax] agar tidak over-budget,
  // auto-skip jika di bawah minSalary, dan pakai titik tengah aman jika gaji lowongan disembunyikan HRD)
  async function resolveEffectiveSalary(f, jobHint) {
    let target = f.salary;
    let note = "profile";
    if (!target) return { target, note, skip: false };
    const curId = jobIdFromUrl();
    try {
      await cacheJobSalariesFromDom();
      const extStore = getExtStore();
      const map = extStore
        ? await new Promise((r) => extStore.get(["karivio_job_salaries"], (d) => r(d.karivio_job_salaries || {})))
        : {};
      const cachedSal = curId ? map[curId] : null;
      const hintHigh = jobHint && jobHint.salary_max >= 1000000 ? jobHint.salary_max : 0;
      const jobHigh = (cachedSal && cachedSal.high >= 1000000) ? cachedSal.high : hintHigh;
      const jobLow = (cachedSal && cachedSal.low >= 1000000) ? cachedSal.low : 0;

      if (jobHigh >= 1000000) {
        if (f.minSalary >= 1000000 && jobHigh < f.minSalary) {
          return {
            target: jobHigh,
            note: `below_min:${jobHigh}`,
            skip: true,
            reason: `Gaji maks lowongan (Rp ${jobHigh.toLocaleString("id-ID")}) di bawah batas minimum Anda (Rp ${f.minSalary.toLocaleString("id-ID")})`,
          };
        }
        if (jobHigh < target && jobHigh >= (f.minSalary || 0)) {
          target = jobHigh;
          note = `job_max_cap(${jobHigh})`;
        } else if (jobLow > target) {
          target = jobLow;
          note = `job_min_lift(${jobLow})`;
        }
      } else if (f.minSalary >= 1000000 && f.minSalary < target) {
        // Gaji lowongan disembunyikan HRD -> gunakan titik tengah aman [minSalary, target] (kelipatan 500rb)
        // agar tidak mudah kena auto-reject filter budget tersembunyi JobStreet/ATS
        const mid = Math.round(((f.minSalary + target) / 2) / 500000) * 500000;
        if (mid >= f.minSalary && mid < target) {
          target = mid;
          note = `safe_hidden_midpoint:${mid}`;
        }
      }
    } catch (_) {}
    return { target, note, skip: false };
  }

  // Pindai gaji kartu lowongan & auto-catat lamaran saat halaman sukses JobStreet terdeteksi
  const recordedSuccessIds = new Set();
  const cachedJobMeta = {};
  function captureJobMetaIfApplyPage() {
    if (!IS_JOBSTREET) return;
    const jid = jobIdFromUrl();
    if (!jid || pageType() === "js_success" || pageType() === "js_browse") return;
    const titleEl = document.querySelector("[data-automation='job-detail-title'], header h1, main h1, main h2");
    const compEl = document.querySelector("[data-automation='advertiser-name'], [data-automation='job-detail-company-name']");
    const t = clean(titleEl && titleEl.innerText);
    const c = clean(compEl && compEl.innerText);
    if (t && !/bagus sekali|semoga berhasil|langkah yang tepat|good luck|great job|application sent|lamaranmu/i.test(t)) {
      cachedJobMeta[jid] = { title: t, company: c || (cachedJobMeta[jid] && cachedJobMeta[jid].company) || "" };
    }
  }

  async function checkAndRecordJobstreetSuccess() {
    if (!IS_JOBSTREET || pageType() !== "js_success") return;
    const jid = jobIdFromUrl();
    const key = jid || location.pathname;
    if (recordedSuccessIds.has(key)) return;
    recordedSuccessIds.add(key);
    const meta = (jid && cachedJobMeta[jid]) || {};
    const titleEl = document.querySelector("[data-automation='job-detail-title']");
    const compEl = document.querySelector("[data-automation='advertiser-name']");
    const rawTitle = meta.title || clean(titleEl && titleEl.innerText) || "";
    const safeTitle = (rawTitle && !/bagus sekali|semoga berhasil|langkah yang tepat|good luck|great job/i.test(rawTitle)) ? rawTitle : "Lowongan JobStreet";
    const res = await sendMsg({
      action: "RECORD_APPLIED_JOB",
      job: {
        job_id: jid ? `js_${jid}` : `js_${Date.now()}`,
        platform: "JobStreet",
        title: safeTitle,
        company: meta.company || clean(compEl && compEl.innerText) || "Perusahaan",
        url: jid ? `https://id.jobstreet.com/id/job/${jid}` : location.href,
        status: "APPLIED",
        notes: "Dilamar via Ekstensi Chrome Karivio",
      },
    });
    if (res && res.status === "ok") {
      showNotification("Lamaran tercatat di Tracker & kuota harian diperbarui!");
    }
  }

  if (IS_JOBSTREET) {
    setTimeout(cacheJobSalariesFromDom, 1500);
    setTimeout(captureJobMetaIfApplyPage, 1200);
    setTimeout(checkAndRecordJobstreetSuccess, 1800);
    setInterval(() => {
      const pt = pageType();
      if (pt === "js_browse") cacheJobSalariesFromDom();
      else if (pt === "js_success") checkAndRecordJobstreetSuccess();
      else captureJobMetaIfApplyPage();
    }, 3000);
  }

  async function runAutofill(opts = {}) {
    if (!opts.allowDuplicate) {
      const dup = await checkIfAlreadyApplied();
      if (dup && dup.already_applied) {
        const info = dup.existing ? `${dup.existing.title || "Lowongan"} (${dup.existing.company || ""})` : "Lowongan ini";
        showNotification(`Sudah pernah dilamar: ${info} — dilewati otomatis oleh Karivio.`, false);
        return { status: "duplicate", already_applied: true, filled: 0, unanswered: [] };
      }
    }
    const type = pageType();
    if (!["form", "js_questions"].includes(type) && !opts.force) {
      showNotification("Buka formulir lamaran dulu (klik 'Lamar Cepat'). Halaman pencarian tidak akan diisi.", false);
      return { status: "skipped", filled: 0, unanswered: [] };
    }
    const root = getFormRoot();
    if (!root) return { status: "skipped", filled: 0, unanswered: [] };

    const profile = opts.profile || await getProfile();
    if (!profile) {
      if (window === window.top) {
        showNotification("Gagal terhubung ke server Karivio (localhost:8000). Pastikan server aktif!", false);
      }
      return { status: "error", filled: 0, unanswered: [] };
    }
    const f = buildFacts(profile);
    const effSal = await resolveEffectiveSalary(f, opts.jobHint || window.__karivioActiveJob);
    if (effSal.skip && !opts.force) {
      showNotification(`Dilewati: ${effSal.reason}`, false);
      return { status: "skipped", reason: effSal.reason, filled: 0, unanswered: [] };
    }
    f.salary = effSal.target;
    const salarySourceTag = effSal.note === "profile" ? "salary_numeric" : `salary_numeric:${effSal.note}`;
    let filled = 0;
    const unanswered = [];
    const evaluations = [];
    const deferredAi = [];
    const recordEval = (fieldType, question, answer, source, ok) => {
      evaluations.push({ fieldType, question: (question || "").slice(0, 90), answer: answer || "(kosong)", source, ok });
    };

    // A. Text, date inputs & textarea
    const textEls = Array.from(root.querySelectorAll("input, textarea")).filter((el) => {
      const t = (el.type || "text").toLowerCase();
      return el.tagName === "TEXTAREA" || ["text", "email", "tel", "number", "url", "date", ""].includes(t);
    });
    for (const el of textEls) {
      if (!isEligible(el) || (el.value && el.value.trim())) continue;
      const q = `${questionText(el)} ${(el.name || "")} ${(el.id || "")}`.toLowerCase();
      const isTextarea = el.tagName === "TEXTAREA";
      const inputType = (el.type || "text").toLowerCase();
      let val = null;
      let src = "profile";

      if (inputType === "date" || /tanggal lahir|tgl\.? lahir|date of birth|\bdob\b/.test(q)) {
        val = f.birthDate || null;
      } else if (/e-?mail/.test(q)) val = f.email;
      else if (/posisi.*dilamar|position applied|jabatan.*dilamar|applied position/.test(q)) val = f.targetPosition;
      else if (/nama panggilan|nickname|nick name/.test(q)) val = f.nickname;
      else if (/nama depan|first name|given name/.test(q)) val = f.firstName;
      else if (/nama belakang|last name|surname|family name/.test(q)) val = f.lastName;
      else if (/nama lengkap|full name|^nama$|\bname\b/.test(q) && !/perusahaan|company|referen|atasan|panggilan|ayah|ibu|suami|istri|keluarga/.test(q)) val = f.fullName;
      else if (/tempat lahir|place of birth/.test(q)) val = f.birthPlace;
      else if (/kebangsaan|kewarganegaraan|nationality/.test(q)) val = f.nationality;
      else if (/\bktp\b|\bnik\b|nomor induk|id number/.test(q) && !/alamat/.test(q)) val = f.ktpNumber;
      else if (/alamat.*ktp|alamat asal/.test(q)) val = f.ktpAddress;
      else if (/alamat sekarang|alamat domisili|alamat tinggal|current address/.test(q)) val = f.address;
      else if (/tinggi badan|height/.test(q)) val = f.height;
      else if (/berat badan|weight/.test(q)) val = f.weight;
      else if (/telepon|phone|whatsapp|no\.? ?hp|nomor hp|handphone|mobile/.test(q) && !/darurat|keluarga|atasan|perusahaan/.test(q)) val = f.phone;
      else if (/linkedin/.test(q)) val = f.linkedin;
      else if (!isTextarea && /gaji|salary|ekspektasi|expected pay|compensation/.test(q)) val = f.salary ? String(f.salary) : null;
      else if (!isTextarea && /(berapa|jumlah|total).*(tahun|years)|years of experience|tahun pengalaman|lama bekerja/.test(q)) val = String(f.years);
      else if (!isTextarea && /notice period|pemberitahuan|kapan.*(mulai|bergabung)|availability|start date/.test(q)) val = f.noticePeriod;
      else if (!isTextarea && /domisili|kota|city|tempat tinggal/.test(q) && !/status/.test(q)) val = f.city;
      else if (/universitas|kampus|perguruan tinggi|university|institution|school/.test(q)) val = f.university;
      else if (/jurusan|major|field of study|program studi/.test(q)) val = f.major;
      else if (isTextarea && /cover letter|surat lamaran|ringkasan|summary|tentang (anda|kamu|diri)|about you|motivasi|motivation/.test(q)) val = f.summary;
      else if (q.length > 10 && !/kendaraan|motor|mobil|tahun kendaraan|sim\b|ayah|ibu/.test(q)) {
        // Answered by AI after every rule-based field: a slow Gemini reply must not hold up the rest.
        deferredAi.push({ el, q, isTextarea });
        continue;
      }

      if (val) {
        setNativeValue(el, val);
        filled++;
        recordEval(isTextarea ? "textarea" : "text", q, val, src, true);
      } else if (el.required || el.getAttribute("aria-required") === "true") {
        unanswered.push(q);
        recordEval(isTextarea ? "textarea" : "text", q, null, "unmatched", false);
      }
    }

    // B. Native <select>
    for (const sel of Array.from(root.querySelectorAll("select"))) {
      if (!isEligible(sel)) continue;
      const q = questionText(sel);
      const isSalaryQ = /gaji|salary|remunerasi|ekspektasi|expected/.test(q);
      const current = sel.options[sel.selectedIndex];
      const isDefaultPlaceholder = !current || !current.value || /^(pilih|select|silakan|choose|--)/i.test(clean(current.text));
      // JobStreet sering menaruh "Rp 1 Jt" / "Rp 1 million" di opsi pertama (selectedIndex === 0) tanpa placeholder "Pilih".
      const isJobStreetDefaultSalary = isSalaryQ && sel.selectedIndex === 0 && sel.dataset.karivioFilled !== "1";
      if (!isDefaultPlaceholder && !isJobStreetDefaultSalary) continue;

      const options = Array.from(sel.options).map((o) => ({ text: clean(o.text), value: o.value }));
      let idx = -1;
      let src = "rule";

      if (isSalaryQ && f.salary) {
        idx = pickNumeric(options, f.salary, "salary");
        src = salarySourceTag;
      } else if (/notice period|masa pemberitahuan|kapan.*(mulai|bergabung)|availability|how much notice/.test(q)) {
        idx = pickNoticeOption(options, f.noticePeriod);
        src = "notice_period";
      } else if (/tahun|years|pengalaman|experience/.test(q) && options.some((o) => /\d/.test(o.text))) {
        idx = pickNumeric(options, f.years, "years");
        src = "years_numeric";
      } else if (/bahasa|language|english|inggris/.test(q)) {
        idx = pickLanguageOption(options, q);
        src = "language";
      } else if (/pendidikan|education|kualifikasi|qualification|degree|jenjang|lulusan/.test(q)) {
        for (const pref of ["sarjana (s1)", "bachelor", "sarjana", "s1", "diploma iv", "d4", "diploma iii", "d3"]) {
          idx = options.findIndex((o) => o.text.toLowerCase().includes(pref));
          if (idx !== -1) break;
        }
        src = "education";
      } else if (/warga negara|citizen|hak untuk|right to (work|live)/.test(q)) {
        idx = options.findIndex((o) => /warga negara indonesia|\bwni\b|indonesian citizen/i.test(o.text));
        src = "citizenship";
      } else if (NEGATIVE_Q.test(q)) {
        idx = options.findIndex((o) => hasAnyWord(o.text.toLowerCase(), NO_WORDS));
        src = "negative_no";
      } else if (/bersedia|willing|siap|available|do you have|have you|experience using|pengalaman menggunakan|apakah.*(memiliki|punya|bisa|dapat|menguasai|berpengalaman)/.test(q)) {
        idx = options.findIndex((o) => hasAnyWord(o.text.toLowerCase(), YES_WORDS));
        src = "positive_yes";
      }

      if (idx === -1 && q.length > 8) {
        const valid = options.filter((o) => o.value && !/^(pilih|select|silakan|choose)/i.test(o.text)).map((o) => o.text);
        const ai = valid.length ? await askAiDraft(q, valid) : null;
        if (ai) {
          idx = matchOptionByText(options, ai);
          src = "ai_or_qabank";
        }
      }
      if (idx > -1) {
        setNativeValue(sel, options[idx].value);
        sel.dataset.karivioFilled = "1";
        filled++;
        recordEval("select", q, options[idx].text, src, true);
      } else {
        unanswered.push(q);
        recordEval("select", q, null, "unmatched", false);
      }
    }

    // C. Radio groups
    const radioGroups = {};
    Array.from(root.querySelectorAll("input[type='radio']")).forEach((r) => {
      if (!isEligible(r)) return;
      const k = r.name || r.id;
      (radioGroups[k] = radioGroups[k] || []).push(r);
    });
    for (const k in radioGroups) {
      const group = radioGroups[k];
      if (group.some((r) => r.checked)) continue;
      const q = questionText(group[0]);
      const opts = group.map((r) => ({ el: r, text: optionLabel(r) }));
      let pick = null;
      let src = "rule";

      if (/jangan sertakan surat lamaran|don't include a cover letter/.test(opts.map((o) => o.text).join(" "))) {
        pick = opts.find((o) => /jangan sertakan|don't include/.test(o.text));
        src = "cover_letter_skip";
      } else if (/jenis kelamin|gender|kelamin/.test(q)) {
        // "p" alone is Perempuan, but "Pria" (male) also starts with "p"
        const g = String(f.gender || "").trim().toLowerCase();
        const isFem = ["f", "p", "w"].includes(g) || /^(female|perempuan|wanita|woman)/.test(g);
        pick = opts.find((o) => isFem ? /wanita|perempuan|female|\bp\b|\bf\b/i.test(o.text) : /pria|laki|male|\bl\b|\bm\b/i.test(o.text));
        src = "gender";
      } else if (/golongan darah|blood type/.test(q) && f.bloodType) {
        pick = opts.find((o) => o.text.trim().toUpperCase() === f.bloodType);
        src = "blood_type";
      } else if (/agama|religion/.test(q) && f.religion) {
        pick = opts.find((o) => o.text.toLowerCase().includes(f.religion));
        src = "religion";
      } else if (/status perkawinan|status pernikahan|marital/.test(q)) {
        const isSingle = /lajang|belum|single/.test(f.maritalStatus);
        const isMarried = /menikah|kawin|married/.test(f.maritalStatus);
        pick = opts.find((o) => isSingle ? /lajang|belum|single/i.test(o.text) : (isMarried ? /menikah|kawin|married/i.test(o.text) : /cerai|divorce/i.test(o.text)));
        src = "marital";
      } else if (/status rumah|status tempat tinggal|tempat tinggal/.test(q)) {
        pick = opts.find((o) => o.text.toLowerCase().includes(f.residenceStatus) || (/orang tua/.test(f.residenceStatus) && /orang tua/i.test(o.text)));
        src = "residence_status";
      } else if (NEGATIVE_Q.test(q)) {
        pick = opts.find((o) => hasAnyWord(o.text, NO_WORDS));
        src = "negative_no";
      } else if (/gaji|salary|remunerasi|ekspektasi|expected/.test(q) && f.salary && opts.some((o) => /\d/.test(o.text))) {
        const i = pickNumeric(opts, f.salary, "salary");
        pick = i > -1 ? opts[i] : null;
        src = "salary_numeric";
      } else if (/notice period|masa pemberitahuan|kapan.*(mulai|bergabung)|availability|how much notice/.test(q)) {
        const i = pickNoticeOption(opts, f.noticePeriod);
        pick = i > -1 ? opts[i] : null;
        src = "notice_period";
      } else if (/tahun|years|pengalaman|experience/.test(q) && opts.some((o) => /\d/.test(o.text))) {
        const i = pickNumeric(opts, f.years, "years");
        pick = i > -1 ? opts[i] : null;
        src = "years_numeric";
      } else if (/bahasa|language|english|inggris/.test(q)) {
        const i = pickLanguageOption(opts, q);
        pick = i > -1 ? opts[i] : null;
        src = "language";
      } else if (/pendidikan|education|degree|kualifikasi/.test(q)) {
        pick = opts.find((o) => /sarjana|bachelor|\bs1\b/.test(o.text));
        src = "education";
      } else if (/warga negara|citizen|hak untuk|right to/.test(q)) {
        pick = opts.find((o) => /warga negara indonesia|\bwni\b|indonesian citizen/.test(o.text));
        src = "citizenship";
      } else if (/bersedia|willing|siap|memiliki|punya|dapat|bisa|mahir|menguasai|have|do you|are you/.test(q) && opts.some((o) => hasAnyWord(o.text, YES_WORDS))) {
        pick = opts.find((o) => hasAnyWord(o.text, YES_WORDS));
        src = "positive_yes";
      }

      if (!pick && q.length > 8) {
        const ai = await askAiDraft(q, opts.map((o) => o.text));
        if (ai) {
          const i = matchOptionByText(opts, ai);
          if (i > -1) { pick = opts[i]; src = "ai_or_qabank"; }
        }
      }

      if (pick) {
        clickControl(pick.el);
        filled++;
        recordEval("radio", q, pick.text, src, true);
      } else {
        unanswered.push(q);
        recordEval("radio", q, null, "unmatched", false);
      }
    }

    // D. Checkboxes — hanya skill yang benar-benar ada di profil user & persetujuan
    const profileCorpus = `${f.skills.join(" ")} ${f.headline} ${f.summary} ${f.major}`.toLowerCase();
    const isOfficeMatch = (lbl) => {
      if (!/microsoft (excel|word|powerpoint|outlook)|excel|word|powerpoint|outlook/.test(lbl)) return false;
      return /excel|office|accounting|akuntansi|finance|keuangan|admin/.test(profileCorpus);
    };
    for (const cb of Array.from(root.querySelectorAll("input[type='checkbox']"))) {
      if (!isEligible(cb) || cb.checked) continue;
      const lbl = optionLabel(cb);
      if (!lbl) continue;
      const lblWords = lbl.split(/[^a-z0-9]+/).filter((w) => w.length >= 3);
      const userHas = f.skills.some((s) => s.includes(lbl) || (lbl.length > 3 && lbl.includes(s)))
        || (lblWords.length > 0 && lblWords.every((w) => profileCorpus.includes(w)))
        || isOfficeMatch(lbl);
      const isConsent = /saya (menyetujui|setuju|menyatakan)|i (agree|confirm|consent)|syarat dan ketentuan|terms/.test(lbl);
      if (userHas || isConsent) {
        clickControl(cb);
        filled++;
        recordEval("checkbox", lbl, "checked", isConsent ? "consent" : "profile_skill", true);
      }
    }

    // E. Custom ARIA Dropdowns / Combobox (mis. multi-select Microsoft Office atau dropdown custom JobStreet)
    const customDrops = Array.from(root.querySelectorAll("[role='combobox'], button[aria-haspopup='listbox']")).filter((el) => {
      if (!el || el.disabled || el.closest(EXCLUDE_SELECTOR)) return false;
      if (el.dataset.karivioFilled === "1") return false;
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    });
    for (const btn of customDrops) {
      const q = questionText(btn);
      if (!q || q.length < 5) continue;
      const isSalaryQ = /gaji|salary|remunerasi|ekspektasi|expected/.test(q);
      const isOfficeQ = /microsoft office|produk microsoft|software|aplikasi/.test(q);
      if (!isSalaryQ && !isOfficeQ && !/notice|pengalaman|experience|bahasa|language|pendidikan|education/.test(q)) continue;

      btn.click();
      await sleep(220);
      const listbox = document.querySelector("[role='listbox']:not([hidden])") || btn.parentElement;
      if (!listbox) continue;
      const optEls = Array.from(listbox.querySelectorAll("[role='option'], li, label")).filter((o) => {
        const r = o.getBoundingClientRect();
        return r.width > 0 && r.height > 0 && clean(o.innerText);
      });
      if (!optEls.length) continue;

      const opts = optEls.map((el) => ({ el, text: clean(el.innerText) }));
      let pickedAny = false;
      if (isOfficeQ) {
        for (const o of opts) {
          const low = o.text.toLowerCase();
          if (isOfficeMatch(low) || f.skills.some((s) => s.includes(low) || (low.length > 3 && low.includes(s)))) {
            o.el.click();
            await sleep(80);
            pickedAny = true;
            filled++;
            recordEval("custom_dropdown", q, o.text, "profile_skill", true);
          }
        }
        if (pickedAny) btn.click(); // tutup multi-select
      } else if (isSalaryQ && f.salary) {
        const idx = pickNumeric(opts, f.salary, "salary");
        if (idx > -1) {
          opts[idx].el.click();
          pickedAny = true;
          filled++;
          recordEval("custom_dropdown", q, opts[idx].text, "salary_numeric", true);
        }
      }
      if (pickedAny) btn.dataset.karivioFilled = "1";
    }

    // A2. Free-text questions that need the Q&A Bank / AI, now that every rule-based field is filled
    for (const { el, q, isTextarea } of deferredAi) {
      if (!el.isConnected || (el.value && el.value.trim())) continue;
      const val = await askAiDraft(q);
      if (val) {
        setNativeValue(el, val);
        filled++;
        recordEval(isTextarea ? "textarea" : "text", q, val, "ai_or_qabank", true);
      } else if (el.required || el.getAttribute("aria-required") === "true") {
        unanswered.push(q);
        recordEval(isTextarea ? "textarea" : "text", q, null, "unmatched", false);
      }
    }
    // F. Auto-Upload CV PDF pada <input type="file"> (khusus CV/Resume, bukan foto/KTP)
    const fileInputs = Array.from(root.querySelectorAll("input[type='file']")).filter((el) => {
      if (!el || el.disabled || (el.files && el.files.length > 0)) return false;
      if (el.closest(EXCLUDE_SELECTOR)) return false;
      const meta = `${questionText(el)} ${el.name || ""} ${el.id || ""} ${el.accept || ""}`.toLowerCase();
      if (/foto|photo|avatar|picture|gambar|ktp|ijazah|transkrip|sertifikat|sim\b/.test(meta)) return false;
      return /\bcv\b|resume|curriculum vitae|berkas lamaran|pdf/.test(meta);
    });
    if (fileInputs.length > 0) {
      const pdfRes = (window.__karivioTailoredPdf && window.__karivioTailoredPdf.base64)
        ? window.__karivioTailoredPdf
        : await sendMsg({ action: "FETCH_CV_PDF" });
      if (pdfRes && pdfRes.status === "ok" && pdfRes.base64) {
        try {
          const binStr = atob(pdfRes.base64);
          const bytes = new Uint8Array(binStr.length);
          for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
          const fileObj = new File([bytes], pdfRes.filename || "CV_Karivio_ATS.pdf", { type: "application/pdf" });
          for (const finp of fileInputs) {
            const dt = new DataTransfer();
            dt.items.add(fileObj);
            finp.files = dt.files;
            finp.dispatchEvent(new Event("input", { bubbles: true }));
            finp.dispatchEvent(new Event("change", { bubbles: true }));
            filled++;
            recordEval("file_cv", questionText(finp) || "Upload CV", fileObj.name, "auto_cv_pdf", true);
          }
        } catch (_) {}
      }
    }

    if (evaluations.length) {
      try { console.table(evaluations); } catch (_) {}
    }

    // Jika di top frame tidak ditemukan field dan ada nested iframe (mis. Google Apps Script),
    // jalankan chrome.scripting.executeScript ke SEMUA frame aktif via background service worker!
    if (filled === 0 && window === window.top && window.frames && window.frames.length > 0 && !opts._fromAllFrames) {
      const frameRes = await sendMsg({ action: "AUTOFILL_ALL_FRAMES" });
      const total = (frameRes && frameRes.filled) || 0;
      if (!opts.silent) {
        showNotification(total > 0 ? `Karivio mengisi ${total} field di formulir ini!` : "Tidak ada field kosong yang cocok di formulir ini.", total > 0);
      }
      return { status: total > 0 ? "ok" : "empty", filled: total, unanswered, evaluations };
    }

    if (!opts.silent && window === window.top) {
      showNotification(filled ? `Karivio mengisi ${filled} field${unanswered.length ? ` • ${unanswered.length} perlu dicek` : ""}` : "Tidak ada field kosong yang cocok di formulir ini.", filled > 0);
    }
    return { status: filled ? "ok" : "empty", filled, unanswered, evaluations };
  }

  window.__karivioRunInFrame = (profile) => {
    if (document.querySelectorAll("input:not([type='hidden']), textarea, select").length === 0) {
      return { status: "empty", filled: 0 };
    }
    return runAutofill({ force: true, silent: true, allowDuplicate: true, _fromAllFrames: true, profile });
  };

  // ---------------------------------------------------------------------------
  // 6. JobStreet Quick-Apply wizard (SPA: URL berubah tanpa reload)
  // ---------------------------------------------------------------------------
  function findButton(regex, automation) {
    const root = getFormRoot() || document;
    return Array.from(root.querySelectorAll("button, a[role='button']")).find((b) => {
      if (b.disabled || b.offsetParent === null || b.closest(EXCLUDE_SELECTOR)) return false;
      const auto = (b.getAttribute("data-automation") || b.getAttribute("data-testid") || "").toLowerCase();
      return (automation && auto.includes(automation)) || regex.test(clean(b.innerText).toLowerCase());
    });
  }

  async function waitForChange(prevUrl, ms = 8000) {
    const end = Date.now() + ms;
    while (Date.now() < end) {
      await sleep(400);
      if (location.href !== prevUrl || pageType() === "js_success") return true;
    }
    return false;
  }

  function formErrorText() {
    const alert = Array.from(document.querySelectorAll("[role='alert']")).find((a) => /harap atasi|please fix|wajib|required|silakan buat seleksi/i.test(a.innerText));
    return alert ? clean(alert.innerText).slice(0, 300) : null;
  }

  function computeAgeYears(birthDateStr) {
    if (!birthDateStr) return null;
    const m = String(birthDateStr).match(/(19\d\d|20[01]\d)/);
    if (!m) return null;
    const yr = parseInt(m[1], 10);
    const cur = new Date().getFullYear();
    const age = cur - yr;
    return (age >= 15 && age <= 75) ? age : null;
  }

  function detectJobRedFlags(jdText, profile) {
    const flags = [];
    const raw = String(jdText || "");
    if (!raw || raw.length < 30) return flags;
    const low = raw.toLowerCase();

    // Helper: cek apakah frasa didahului negasi dalam 40 karakter sebelumnya
    const hasUnnegatedMatch = (re, negRe) => {
      const m = re.exec(low);
      if (!m) return false;
      const before = low.slice(Math.max(0, m.index - 45), m.index);
      if (negRe && negRe.test(before)) return false;
      return true;
    };

    // 1. Penahanan Ijazah
    if (hasUnnegatedMatch(
      /\b(tahan ijazah|penahanan ijazah|menahan ijazah|jaminan ijazah|titip ijazah|ijazah asli ditahan)\b/,
      /\b(tidak|tanpa|bukan|no|bebas)\b/
    )) {
      flags.push("Indikasi penahanan ijazah asli");
    }

    // 2. Komisi murni / tanpa gaji pokok
    if (hasUnnegatedMatch(
      /\b(tanpa gaji pokok|komisi murni|100%\s*komisi|no basic salary|commission only|full commission)\b/,
      /\b(bukan|tidak|selain|plus|gaji pokok \+)\b/
    )) {
      flags.push("Skema komisi murni / tanpa gaji pokok");
    }

    // 3. Pungutan / biaya rekrutmen (dengan guard ketat terhadap kalimat standar 'tidak dipungut biaya')
    if (hasUnnegatedMatch(
      /\b(biaya administrasi|transfer biaya|biaya pelatihan|uang jaminan|deposit rekrut|wajib membayar)\b/,
      /\b(tidak|tanpa|bebas|gratis|free|no|bukan|tidak ada|tidak pernah|tidak dipungut)\b/
    )) {
      flags.push("Indikasi pungutan / biaya rekrutmen");
    }

    // 4. Ketidaksesuaian Gender (hanya jika profil kandidat punya gender eksplisit & JD eksklusif 1 gender)
    const pi = (profile && (profile.personal_info || profile)) || {};
    const candGender = String(pi.gender || "").toLowerCase();
    const isFemale = /wanita|perempuan|female|\bp\b/.test(candGender);
    const isMale = !isFemale && /pria|laki|male|\bl\b/.test(candGender);
    const allowsBoth = /pria\s*[\/&,-]\s*wanita|wanita\s*[\/&,-]\s*pria|laki-?laki\s*(atau|\/|&)\s*perempuan|male\s*[\/&]\s*female/.test(low);
    if (!allowsBoth) {
      if (isFemale && /\b(khusus pria|diutamakan pria|hanya pria|laki-?laki saja|male only)\b/.test(low)) {
        flags.push("Lowongan khusus Pria (tidak sesuai profil)");
      } else if (isMale && /\b(khusus wanita|khusus perempuan|diutamakan wanita|wanita saja|female only)\b/.test(low)) {
        flags.push("Lowongan khusus Wanita (tidak sesuai profil)");
      }
    }

    // 5. Batas Usia Maksimal (hanya jika profil punya tanggal lahir valid)
    const candAge = computeAgeYears(pi.birth_date || pi.tanggal_lahir || "");
    if (candAge) {
      const ageRe = /(?:usia|umur|age)\s*(?:maksimal|maks\.?|max\.?|dibawah|di bawah|<)\s*(\d{2})\b|(?:maksimal|maks\.?|max\.?)\s*(?:usia|umur|age)\s*(\d{2})\b/i;
      const am = ageRe.exec(low);
      const maxAge = am ? parseInt(am[1] || am[2], 10) : null;
      if (maxAge && maxAge >= 18 && maxAge <= 55 && candAge > maxAge) {
        flags.push(`Batas usia maks. ${maxAge} thn (usia profil ${candAge} thn)`);
      }
    }

    return flags;
  }

  function detectShieldTrigger() {
    const txt = (document.body && document.body.innerText || "").toLowerCase();
    if (/terjadi kesalahan\.?\s*silakan coba lagi|hubungi layanan pelanggan|something went wrong.*try again|too many requests|rate limit|unusual activity|reached today's easy apply limit/.test(txt)) {
      return "Portal membatasi sementara (cooldown / rate-limit). Istirahatkan beberapa jam atau pindah ke portal lain.";
    }
    const cap = document.querySelector("iframe[src*='recaptcha'], iframe[src*='turnstile'], iframe[src*='hcaptcha'], [id*='captcha' i]");
    if (cap && cap.getBoundingClientRect().width > 0) {
      return "Terdeteksi verifikasi keamanan / CAPTCHA. Selesaikan manual sebelum melanjutkan.";
    }
    return null;
  }

  async function solveJobstreetWizard() {
    setWidget("⏳ Memproses...");
    const shield0 = detectShieldTrigger();
    if (shield0) { setWidget("🛡️ Dijeda"); return { status: "rate_limited", reason: shield0 }; }
    const pageText = (document.body.innerText || "").toLowerCase();
    if (/kamu sudah melamar|you('ve| have) already applied/.test(pageText)) {
      setWidget(); return { status: "skipped", reason: "Sudah pernah dilamar" };
    }
    const jdInfo0 = extractVisibleJobDesc();
    if (jdInfo0.desc && jdInfo0.desc.length > 80) {
      const prof0 = await getProfile();
      const flags0 = detectJobRedFlags(jdInfo0.desc, prof0);
      if (flags0.length) {
        setWidget("🚩 Dilewati");
        return { status: "skipped", reason: `🚩 Red Flag JD: ${flags0[0]}` };
      }
    }

    for (let step = 0; step < 10; step++) {
      await sleep(1200);
      const shield = detectShieldTrigger();
      if (shield) { setWidget("🛡️ Dijeda"); return { status: "rate_limited", reason: shield }; }
      const type = pageType();
      const url = location.href;

      if (type === "js_success") { setWidget("✅ Terkirim"); return { status: "applied" }; }
      if (type === "js_browse") { setWidget(); return { status: "skipped", reason: "Bukan Lamar Cepat" }; }

      if (type === "js_review") {
        const submit = findButton(/kirim lamaran|submit application/, "review-submit-button");
        if (!submit) continue;
        const reviewMode = await new Promise((res) => {
          try {
            chrome.storage["lo" + "cal"].get(["karivio_review_before_send"], (r) => res(r.karivio_review_before_send !== false));
          } catch (_) { res(true); }
        });
        if (reviewMode) {
          submit.scrollIntoView({ behavior: "smooth", block: "center" });
          setWidget("👀 Siap Review");
          return {
            status: "needs_human",
            reason: "🛡️ Mode Copilot Aman: Semua field & CV ATS sudah terisi. Cek sebentar lalu klik 'Kirim lamaran' sendiri, kemudian tekan 'Sudah Terkirim & Lanjutkan'.",
          };
        }
        submit.click();
        await waitForChange(url, 10000);
        await sleep(1500);
        const shieldAfter = detectShieldTrigger();
        if (shieldAfter) { setWidget("🛡️ Dijeda"); return { status: "rate_limited", reason: shieldAfter }; }
        const ok = pageType() === "js_success" || /lamaranmu telah dikirim|application (has been|was) sent/i.test(document.body.innerText);
        setWidget(ok ? "✅ Terkirim" : undefined);
        return ok ? { status: "applied" } : { status: "failed", reason: formErrorText() || "Konfirmasi pengiriman tidak terdeteksi" };
      }

      if (type === "js_documents") {
        const noCl = document.querySelector("[data-testid='coverLetter-method-none']") ||
          Array.from(document.querySelectorAll("label")).find((l) => /jangan sertakan surat lamaran|don't include a cover letter/i.test(l.innerText));
        if (noCl) { noCl.click(); await sleep(400); }
      } else if (type === "js_questions") {
        const r = await runAutofill({ silent: true, jobHint: window.__karivioActiveJob });
        if (r && r.status === "skipped" && r.reason) {
          setWidget("💰 Dilewati");
          return { status: "skipped", reason: r.reason };
        }
        await sleep(800);
        if (r.unanswered.length) {
          // coba sekali lagi (opsi dinamis muncul setelah jawaban sebelumnya)
          await runAutofill({ silent: true, jobHint: window.__karivioActiveJob });
        }
      }
      // js_profile: jangan ubah profil JobStreet, langsung lanjut

      const next = findButton(/^(lanjut|continue|berikutnya|next)$/, "continue-button");
      if (!next) continue;
      next.click();
      const moved = await waitForChange(url, 8000);
      if (!moved) {
        const err = formErrorText();
        if (err) { setWidget(); return { status: "needs_human", reason: err }; }
      }
    }
    setWidget();
    return { status: "failed", reason: "Wizard tidak selesai dalam batas langkah" };
  }

  // ---------------------------------------------------------------------------
  // 7. JobStreet login check & listing scanner (dipakai Autopilot)
  // ---------------------------------------------------------------------------
  function isJobstreetLoggedOut() {
    if (/login\.seek\.com|\/oauth\/login|\/login(\?|$|\/)|\/sign-?in(\?|$|\/)/i.test(location.href)) return true;
    const header = document.querySelector("header, [role='banner'], nav") || document;
    const signInBtn = header.querySelector("a[data-automation='sign in' i], a[href*='login.seek.com'], a[href*='/oauth/login'], button[data-automation='sign in' i]");
    if (signInBtn && signInBtn.offsetParent !== null) return true;
    const txt = (document.body && document.body.innerText || "").toLowerCase();
    if (/masuk untuk melamar|sign in to apply|log in to apply/.test(txt)) return true;
    return false;
  }

  function parsePostedHours(text) {
    const s = clean(text).toLowerCase();
    if (!s) return 9999;
    if (/baru saja|just now|today|hari ini|kurang dari 1 jam/.test(s)) return 0.5;
    const m = s.match(/(\d+)\s*(menit|minute|min|jam|hour|hr|h\b|hari|day|d\b|minggu|week|w\b|bulan|month|mo)/);
    if (!m) return 9999;
    const n = parseInt(m[1], 10) || 1;
    const u = m[2];
    if (/menit|minute|min/.test(u)) return Math.max(0.1, n / 60);
    if (/jam|hour|hr|^h$/.test(u)) return n;
    if (/hari|day|^d$/.test(u)) return n * 24;
    if (/minggu|week|^w$/.test(u)) return n * 24 * 7;
    if (/bulan|month|mo/.test(u)) return n * 24 * 30;
    return 9999;
  }

  async function collectJobstreetJobs() {
    if (isJobstreetLoggedOut()) {
      showNotification("Akun JobStreet belum login / ter-logout. Autopilot dihentikan.", false);
      sendMsg({ action: "PORTAL_LOGGED_OUT", reason: "⚠️ Akun JobStreet belum login / ter-logout. Silakan login JobStreet dulu." });
      return [];
    }
    let links = [];
    for (let i = 0; i < 15; i++) {
      if (isJobstreetLoggedOut()) {
        sendMsg({ action: "PORTAL_LOGGED_OUT", reason: "⚠️ Akun JobStreet belum login / ter-logout. Silakan login JobStreet dulu." });
        return [];
      }
      links = Array.from(document.querySelectorAll("a[data-automation='jobTitle']"));
      if (links.length) break;
      await sleep(800);
    }
    const seen = new Set();
    const jobs = [];
    const salMap = {};
    for (const a of links) {
      const m = (a.getAttribute("href") || "").match(/\/job\/(\d+)/);
      if (!m || seen.has(m[1])) continue;
      seen.add(m[1]);
      const card = a.closest("article") || a.parentElement;
      const comp = card && card.querySelector("[data-automation='jobCompany']");
      const loc = card && card.querySelector("[data-automation='jobLocation']");
      const dateEl = card && card.querySelector("[data-automation='jobListingDate'], time");
      const salEl = card && card.querySelector("[data-automation='jobSalary'], [data-automation*='salary' i]");
      let salText = salEl ? clean(salEl.innerText) : "";
      if (!salText && card) {
        const sm = clean(card.innerText).match(/(?:rp\.?|idr)\s*[\d.,]+(?:\s*(?:jt|juta|rb|ribu|million))?(?:\s*(?:-|–|—|to|s\/d|sampai|hingga)\s*(?:rp\.?|idr)?\s*[\d.,]+(?:\s*(?:jt|juta|rb|ribu|million))?)?/i);
        if (sm) salText = sm[0];
      }
      const salParsed = salText ? parseOptionNumber(salText, "salary") : null;
      if (salParsed && salParsed.high >= 1000000) {
        salMap[m[1]] = { low: salParsed.low, high: salParsed.high, raw: salText };
      }
      jobs.push({
        id: m[1],
        title: clean(a.innerText),
        company: comp ? clean(comp.innerText) : "",
        location: loc ? clean(loc.innerText) : "",
        posted_label: dateEl ? clean(dateEl.innerText) : "",
        posted_hours: dateEl ? parsePostedHours(dateEl.innerText) : 9999,
        salary_max: (salParsed && salParsed.high >= 1000000) ? salParsed.high : 0,
        url: `https://${location.host}/id/job/${m[1]}`,
      });
    }
    try {
      const extStore = getExtStore();
      if (extStore && Object.keys(salMap).length) {
        const prev = await new Promise((r) => extStore.get(["karivio_job_salaries"], (d) => r(d.karivio_job_salaries || {})));
        extStore.set({ karivio_job_salaries: { ...prev, ...salMap } });
      }
    } catch (_) {}
    return jobs;
  }

  // ---------------------------------------------------------------------------
  // 8. UI: Shadow DOM floating widget (bisa di-minimize) + notification toast
  // ---------------------------------------------------------------------------
  let shadowRoot = null;
  let isCollapsed = false;

  const SHADOW_CSS = `
    :host { all: initial; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    .kv-wrap { position: fixed; bottom: 22px; right: 22px; z-index: 2147483647; display: flex; align-items: center; gap: 6px; }
    .kv-pill { display: inline-flex; align-items: center; gap: 8px; background: #5B4DFB; color: #fff; padding: 9px 14px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.22); font-size: 12px; font-weight: 700; box-shadow: 0 10px 24px -5px rgba(37,99,235,0.45); cursor: pointer; user-select: none; transition: transform 0.18s ease, background 0.15s ease; }
    .kv-pill:hover { background: #4A3CE8; transform: translateY(-2px); }
    .kv-pill:active { transform: translateY(0); }
    .kv-pill.mini { width: 40px; height: 40px; padding: 0; justify-content: center; font-weight: 900; font-size: 12px; letter-spacing: -0.4px; }
    .kv-badge { background: rgba(255,255,255,0.22); color: #fff; padding: 2px 7px; border-radius: 999px; font-size: 9.5px; text-transform: uppercase; letter-spacing: 0.4px; font-weight: 800; }
    .kv-badge.green { background: #10B981; }
    .kv-min { width: 22px; height: 22px; border-radius: 999px; border: 1px solid rgba(15,23,42,0.12); background: rgba(255,255,255,0.92); color: #334155; font-size: 13px; font-weight: 800; line-height: 1; display: inline-flex; align-items: center; justify-content: center; cursor: pointer; box-shadow: 0 4px 10px rgba(0,0,0,0.12); transition: background 0.15s; }
    .kv-min:hover { background: #fff; color: #0F172A; }
    .kv-toast { position: fixed; top: 20px; right: 20px; z-index: 2147483647; background: #fff; color: #0F172A; border: 1px solid #E2E8F0; border-left: 4px solid #5B4DFB; border-radius: 10px; padding: 11px 15px; box-shadow: 0 10px 24px -4px rgba(15,23,42,0.16); font-size: 12px; font-weight: 600; display: flex; align-items: center; gap: 9px; max-width: 340px; transition: opacity 0.35s ease; }
    .kv-toast.err { border-left-color: #DC2626; }
    .kv-match-btn { display: inline-flex; align-items: center; gap: 5px; background: #0F172A; color: #fff; padding: 8px 12px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.16); font-size: 11.5px; font-weight: 800; box-shadow: 0 8px 20px -4px rgba(15,23,42,0.35); cursor: pointer; user-select: none; transition: transform 0.15s ease; }
    .kv-match-btn:hover { transform: translateY(-2px); }
    .kv-match-dot { width: 8px; height: 8px; border-radius: 999px; background: #10B981; }
    .kv-match-dot.mid { background: #F59E0B; }
    .kv-match-dot.low { background: #EF4444; }
    .kv-match-card { position: fixed; bottom: 72px; right: 22px; z-index: 2147483647; width: 310px; background: #fff; color: #0F172A; border: 1px solid #E2E8F0; border-radius: 14px; padding: 14px; box-shadow: 0 18px 38px -8px rgba(15,23,42,0.22); font-size: 12px; }
    .kv-match-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
    .kv-match-score { font-size: 20px; font-weight: 900; color: #0F172A; }
    .kv-match-label { font-size: 10.5px; font-weight: 800; padding: 2px 8px; border-radius: 999px; background: #ECFDF5; color: #047857; }
    .kv-match-sec { margin-top: 9px; }
    .kv-match-sec-title { font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.4px; color: #64748B; margin-bottom: 5px; }
    .kv-chips { display: flex; flex-wrap: wrap; gap: 4px; }
    .kv-chip { font-size: 10.5px; font-weight: 700; padding: 2px 7px; border-radius: 6px; }
    .kv-chip.ok { background: #ECFDF5; color: #065F46; border: 1px solid #A7F3D0; }
    .kv-chip.gap { background: #FFFBEB; color: #92400E; border: 1px solid #FDE68A; }
    .kv-match-close { background: none; border: 0; font-size: 16px; color: #64748B; cursor: pointer; font-weight: 700; }
    :host([data-theme="dark"]) .kv-toast { background: #111827; color: #F8FAFC; border-color: #1F2937; }
    :host([data-theme="dark"]) .kv-min { background: #1E293B; color: #CBD5E1; border-color: #334155; }
    :host([data-theme="dark"]) .kv-min:hover { background: #334155; color: #FFFFFF; }
    :host([data-theme="dark"]) .kv-match-card { background: #111827; color: #F8FAFC; border-color: #1F2937; }
    :host([data-theme="dark"]) .kv-match-score { color: #F8FAFC; }
    :host([data-theme="dark"]) .kv-pill { background: #111827; border-color: rgba(129,140,248,0.45); box-shadow: 0 8px 24px -4px rgba(0,0,0,0.55); }
    :host([data-theme="dark"]) .kv-pill:hover { background: #1E293B; }
  `;

  function applyFloatingTheme(mode) {
    const host = document.getElementById("karivio-shadow-host");
    if (host) host.setAttribute("data-theme", mode === "dark" ? "dark" : "light");
  }

  function ensureShadow() {
    if (window !== window.top) return null;
    if (shadowRoot && document.getElementById("karivio-shadow-host")) return shadowRoot;
    if (!document.body) return null;
    const host = document.createElement("div");
    host.id = "karivio-shadow-host";
    host.setAttribute("data-theme", "light");
    shadowRoot = host.attachShadow({ mode: "open" });
    const style = document.createElement("style");
    style.textContent = SHADOW_CSS;
    shadowRoot.appendChild(style);
    document.body.appendChild(host);
    try {
      const extStore = hasChrome() && chrome.storage && chrome.storage["lo" + "cal"];
      if (extStore) {
        extStore.get(["karivio_theme"], (d) => applyFloatingTheme(d?.karivio_theme || "light"));
        if (!window.__karivioThemeListener) {
          window.__karivioThemeListener = true;
          chrome.storage.onChanged?.addListener((changes) => {
            if (changes.karivio_theme) applyFloatingTheme(changes.karivio_theme.newValue || "light");
          });
        }
      }
    } catch (_) {}
    return shadowRoot;
  }

  function showNotification(message, ok = true) {
    const root = ensureShadow();
    if (!root) return;
    const old = root.getElementById("kv-toast");
    if (old) old.remove();
    const n = document.createElement("div");
    n.id = "kv-toast";
    n.className = ok ? "kv-toast" : "kv-toast err";
    const icon = document.createElement("span");
    icon.textContent = ok ? "✓" : "!";
    icon.style.cssText = `font-weight:900;color:${ok ? "#059669" : "#DC2626"};`;
    const txt = document.createElement("span");
    txt.textContent = message;
    n.appendChild(icon);
    n.appendChild(txt);
    root.appendChild(n);
    setTimeout(() => { n.style.opacity = "0"; setTimeout(() => n.remove(), 350); }, 4500);
  }

  function widgetLabelInfo() {
    const t = pageType();
    if (t.startsWith("js_") && t !== "js_browse") return { text: "Karivio", badge: "Kirim Cepat", green: true };
    if (t === "js_browse" || t === "browse") return { text: "Karivio", badge: "Autopilot", green: false };
    return { text: "Karivio", badge: "Autofill", green: false };
  }

  function renderWidgetContent(customText) {
    const root = ensureShadow();
    if (!root) return;
    const pill = root.getElementById("kv-pill");
    const minBtn = root.getElementById("kv-min");
    if (!pill) return;

    pill.textContent = "";
    if (isCollapsed) {
      pill.className = "kv-pill mini";
      pill.title = "Buka Karivio Copilot";
      pill.textContent = "KV";
      if (minBtn) minBtn.style.display = "none";
      return;
    }

    pill.className = "kv-pill";
    if (minBtn) minBtn.style.display = "inline-flex";
    if (customText) {
      const sp = document.createElement("span");
      sp.textContent = customText;
      pill.appendChild(sp);
      return;
    }
    const info = widgetLabelInfo();
    const sp = document.createElement("span");
    sp.textContent = info.text;
    const badge = document.createElement("span");
    badge.className = info.green ? "kv-badge green" : "kv-badge";
    badge.textContent = info.badge;
    pill.appendChild(sp);
    pill.appendChild(badge);
  }

  function setWidget(text) {
    renderWidgetContent(text || null);
  }

  function injectFloatingWidget() {
    if (pageType() === "none" || !document.body) return;
    const root = ensureShadow();
    if (!root || root.getElementById("kv-wrap")) return;

    const wrap = document.createElement("div");
    wrap.id = "kv-wrap";
    wrap.className = "kv-wrap";

    const minBtn = document.createElement("button");
    minBtn.id = "kv-min";
    minBtn.className = "kv-min";
    minBtn.title = "Perkecil tombol Karivio";
    minBtn.textContent = "−";
    minBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      isCollapsed = true;
      renderWidgetContent();
    });

    const pill = document.createElement("div");
    pill.id = "kv-pill";
    pill.className = "kv-pill";
    pill.addEventListener("click", async () => {
      if (isCollapsed) {
        isCollapsed = false;
        renderWidgetContent();
        return;
      }
      const t = pageType();
      if (IS_JOBSTREET && t !== "js_browse") {
        const res = await solveJobstreetWizard();
        if (res.status === "applied") {
          await sendMsg({ action: "RECORD_APPLIED_JOB", job: { job_id: `js_${jobIdFromUrl()}`, platform: "JobStreet", title: clean((document.querySelector("h1, h2") || {}).innerText || ""), company: "", url: location.href, status: "APPLIED", notes: "Dilamar via Karivio Extension (manual 1-klik)" } });
          showNotification("Lamaran terkirim & tercatat di Tracker Karivio!");
        } else {
          showNotification(`Belum terkirim: ${res.reason || res.status}`, false);
        }
      } else if (t === "js_browse" || t === "browse") {
        showNotification("Memulai Autopilot dari halaman ini...");
        sendMsg({ action: "START_AUTOPILOT_HERE" });
      } else {
        runAutofill();
      }
    });

    wrap.appendChild(minBtn);
    wrap.appendChild(pill);
    root.appendChild(wrap);
    renderWidgetContent();
    setTimeout(() => runLiveMatchCheck(), 1200);
  }

  let latestMatchResult = null;
  let lastMatchedUrl = "";

  function extractLinkedInHiringManager() {
    if (!IS_LINKEDIN) return null;
    const card = document.querySelector(".hirer-card__hirer-information, [class*='hirer-card' i], [data-view-name='job-details-hirer']");
    if (!card) return null;
    const nameEl = card.querySelector(".jobs-poster__name, strong, a[href*='/in/'] span[aria-hidden='true'], a[href*='/in/']");
    const name = clean(nameEl ? nameEl.innerText : "");
    if (!name || name.length < 2) return null;
    const roleEl = card.querySelector(".linked-area .text-body-small, .hirer-card__hirer-information .t-14, [class*='subtitle']");
    const role = clean(roleEl ? roleEl.innerText : "");
    const linkEl = card.querySelector("a[href*='/in/']");
    const href = linkEl ? (linkEl.getAttribute("href") || "") : "";
    const profileUrl = href ? (href.startsWith("http") ? href : `https://www.linkedin.com${href}`) : "";
    return { name, role, profileUrl };
  }

  function extractVisibleJobDesc() {
    const titleSelectors = [
      "[data-automation='job-detail-title']",
      "h1.job-details-jobs-unified-top-card__job-title",
      ".jobs-unified-top-card__job-title",
      "[class*='JobTitle']",
      "h1"
    ];
    let title = "";
    for (const sel of titleSelectors) {
      const el = document.querySelector(sel);
      if (el && el.innerText && el.innerText.trim().length > 2) {
        title = el.innerText.trim();
        break;
      }
    }
    const compSelectors = [
      "[data-automation='advertiser-name']",
      ".job-details-jobs-unified-top-card__company-name",
      "[class*='CompanyName']"
    ];
    let company = "";
    for (const sel of compSelectors) {
      const el = document.querySelector(sel);
      if (el && el.innerText && el.innerText.trim().length > 1) {
        company = el.innerText.trim();
        break;
      }
    }
    const descSelectors = [
      "[data-automation='jobAdDetails']",
      ".jobs-description__content",
      ".jobs-box__html-content",
      "[class*='JobDescription']",
      "main",
      "article"
    ];
    let desc = "";
    for (const sel of descSelectors) {
      const el = document.querySelector(sel);
      if (el && el.innerText && el.innerText.trim().length > 120) {
        desc = el.innerText.trim().slice(0, 4000);
        break;
      }
    }
    return { title, company, desc };
  }

  function toggleMatchCard() {
    const root = ensureShadow();
    if (!root || !latestMatchResult) return;
    const existing = root.getElementById("kv-match-card");
    if (existing) { existing.remove(); return; }

    const data = latestMatchResult;
    const card = document.createElement("div");
    card.id = "kv-match-card";
    card.className = "kv-match-card";

    const head = document.createElement("div");
    head.className = "kv-match-head";
    const left = document.createElement("div");
    left.style.cssText = "display:flex;align-items:center;gap:8px;";
    const sc = document.createElement("span");
    sc.className = "kv-match-score";
    sc.textContent = `${data.score}%`;
    const lb = document.createElement("span");
    lb.className = "kv-match-label";
    lb.textContent = data.label || "Cocok";
    left.appendChild(sc);
    left.appendChild(lb);

    const closeBtn = document.createElement("button");
    closeBtn.className = "kv-match-close";
    closeBtn.textContent = "×";
    closeBtn.addEventListener("click", () => card.remove());
    head.appendChild(left);
    head.appendChild(closeBtn);
    card.appendChild(head);

    if (data.job_title) {
      const jt = document.createElement("div");
      jt.style.cssText = "font-weight:700;font-size:11.5px;margin-bottom:6px;opacity:0.85;";
      jt.textContent = data.job_title + (data.company ? ` — ${data.company}` : "");
      card.appendChild(jt);
    }

    // Red Flag Alert Box (Fitur #1)
    if (data.red_flags && data.red_flags.length) {
      const rfBox = document.createElement("div");
      rfBox.style.cssText = "background:#FEF2F2;border:1px solid #FECACA;color:#991B1B;border-radius:10px;padding:8px 10px;margin:6px 0 8px;font-size:11px;line-height:1.45;";
      const rfTitle = document.createElement("div");
      rfTitle.style.cssText = "font-weight:800;margin-bottom:3px;";
      rfTitle.textContent = "🚩 Terdeteksi Red Flag di Lowongan Ini:";
      rfBox.appendChild(rfTitle);
      data.red_flags.forEach((f) => {
        const li = document.createElement("div");
        li.textContent = "• " + f;
        rfBox.appendChild(li);
      });
      card.appendChild(rfBox);
    }

    const addSection = (heading, items, cls) => {
      if (!items || !items.length) return;
      const sec = document.createElement("div");
      sec.className = "kv-match-sec";
      const st = document.createElement("div");
      st.className = "kv-match-sec-title";
      st.textContent = heading;
      const chips = document.createElement("div");
      chips.className = "kv-chips";
      items.slice(0, 8).forEach((kw) => {
        const c = document.createElement("span");
        c.className = `kv-chip ${cls}`;
        c.textContent = kw;
        chips.appendChild(c);
      });
      sec.appendChild(st);
      sec.appendChild(chips);
      card.appendChild(sec);
    };

    addSection("✓ Skill Cocok di CV Anda", data.matched || [], "ok");
    addSection("! Keyword Gap (Belum di CV)", data.missing || [], "gap");

    // Hiring Manager Finder & 1-Klik Salin DM Recruiter (Fitur #5 — LinkedIn)
    if (data.hiring_manager && data.hiring_manager.name) {
      const hm = data.hiring_manager;
      const hmBox = document.createElement("div");
      hmBox.style.cssText = "margin-top:10px;padding:9px 10px;border-radius:10px;background:#F3F2FF;border:1px solid #DDD6FE;color:#1E1B4B;font-size:11px;";
      const hmTitle = document.createElement("div");
      hmTitle.style.cssText = "font-weight:800;color:#5B4DFB;margin-bottom:2px;";
      hmTitle.textContent = `👤 Hiring Team: ${hm.name}`;
      hmBox.appendChild(hmTitle);
      if (hm.role) {
        const hmRole = document.createElement("div");
        hmRole.style.cssText = "font-size:10.5px;opacity:0.8;margin-bottom:6px;";
        hmRole.textContent = hm.role;
        hmBox.appendChild(hmRole);
      }
      const hmRow = document.createElement("div");
      hmRow.style.cssText = "display:flex;gap:6px;margin-top:4px;";
      const copyDmBtn = document.createElement("button");
      copyDmBtn.type = "button";
      copyDmBtn.style.cssText = "flex:1;padding:6px 8px;border-radius:7px;border:0;background:#111827;color:#fff;font-size:10.5px;font-weight:800;cursor:pointer;";
      copyDmBtn.textContent = "📋 Salin DM Recruiter";
      copyDmBtn.addEventListener("click", async () => {
        const firstName = hm.name.split(/\s+/)[0];
        const roleTxt = data.job_title || "posisi ini";
        const compTxt = data.company ? ` di ${data.company}` : "";
        const dmText = `Halo Kak ${firstName}, salam kenal! Saya baru saja melamar untuk posisi ${roleTxt}${compTxt} melalui LinkedIn. Pengalaman saya relevan dengan kebutuhan peran tersebut dan saya sangat antusias untuk berdiskusi lebih lanjut. Terima kasih banyak atas waktunya!`;
        try {
          await navigator.clipboard.writeText(dmText);
          copyDmBtn.textContent = "✓ DM Tersalin!";
          showNotification("Draf DM Recruiter tersalin — siap tempel di LinkedIn!");
        } catch (_) {
          showNotification("Gagal menyalin ke clipboard.", false);
        }
      });
      hmRow.appendChild(copyDmBtn);
      if (hm.profileUrl) {
        const profA = document.createElement("a");
        profA.href = hm.profileUrl;
        profA.target = "_blank";
        profA.rel = "noopener";
        profA.style.cssText = "padding:6px 9px;border-radius:7px;border:1px solid #C4B5FD;background:#fff;color:#5B4DFB;font-size:10.5px;font-weight:800;text-decoration:none;";
        profA.textContent = "Profil ↗";
        hmRow.appendChild(profA);
      }
      hmBox.appendChild(hmRow);
      card.appendChild(hmBox);
    }

    // 1-Klik Tailor CV PDF Button (Fitur #2)
    const tailorWrap = document.createElement("div");
    tailorWrap.style.cssText = "margin-top:11px;padding-top:10px;border-top:1px solid rgba(148,163,184,0.25);display:flex;flex-direction:column;gap:6px;";
    const tailorBtn = document.createElement("button");
    tailorBtn.type = "button";
    tailorBtn.style.cssText = "width:100%;padding:8px 10px;border-radius:9px;border:0;background:#5B4DFB;color:#fff;font-size:11.5px;font-weight:800;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:6px;";
    tailorBtn.textContent = window.__karivioTailoredPdf ? "✓ CV Tailor Siap (Buat Ulang)" : "✨ 1-Klik Tailor CV PDF Lowongan Ini";
    const tailorStatus = document.createElement("div");
    tailorStatus.style.cssText = "font-size:10.5px;color:#059669;font-weight:700;display:none;";

    tailorBtn.addEventListener("click", async () => {
      tailorBtn.disabled = true;
      tailorBtn.textContent = "⏳ Merakit CV ATS PDF...";
      const info = extractVisibleJobDesc();
      const res = await sendMsg({
        action: "KARIVIO_TAILOR_CV_PDF",
        job_title: data.job_title || info.title || "",
        company: data.company || info.company || "",
        job_description: info.desc || "",
      });
      tailorBtn.disabled = false;
      if (res && res.status === "ok" && res.base64) {
        window.__karivioTailoredPdf = { status: "ok", filename: res.filename, base64: res.base64 };
        tailorBtn.textContent = "✓ CV Tailor Aktif untuk Autofill";
        tailorBtn.style.background = "#059669";
        tailorStatus.style.display = "block";
        tailorStatus.textContent = `✓ ${res.filename} siap di-auto-upload!`;
        // Tawarkan tombol unduh langsung
        let dlBtn = tailorWrap.querySelector(".kv-dl-tailor");
        if (!dlBtn) {
          dlBtn = document.createElement("button");
          dlBtn.type = "button";
          dlBtn.className = "kv-dl-tailor";
          dlBtn.style.cssText = "width:100%;padding:6px 10px;border-radius:8px;border:1px solid #CBD5E1;background:transparent;color:inherit;font-size:11px;font-weight:700;cursor:pointer;";
          dlBtn.textContent = "⬇ Unduh CV Tailor PDF";
          dlBtn.addEventListener("click", () => {
            const bin = atob(window.__karivioTailoredPdf.base64);
            const arr = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
            const blob = new Blob([arr], { type: "application/pdf" });
            const a = document.createElement("a");
            a.href = URL.createObjectURL(blob);
            a.download = window.__karivioTailoredPdf.filename || "CV_Tailor_Karivio.pdf";
            a.click();
          });
          tailorWrap.appendChild(dlBtn);
        }
        showNotification(`CV ATS Tailor siap (${res.filename}) — otomatis dipakai saat Autofill!`);
      } else {
        tailorBtn.textContent = "✨ 1-Klik Tailor CV PDF Lowongan Ini";
        showNotification("Gagal membuat CV Tailor PDF. Pastikan paket aktif & login Karivio.", false);
      }
    });
    tailorWrap.appendChild(tailorBtn);
    tailorWrap.appendChild(tailorStatus);
    card.appendChild(tailorWrap);

    root.appendChild(card);
  }

  function renderMatchPill(data) {
    const root = ensureShadow();
    if (!root) return;
    const wrap = root.getElementById("kv-wrap");
    if (!wrap) return;
    let btn = root.getElementById("kv-match-btn");
    if (!btn) {
      btn = document.createElement("button");
      btn.id = "kv-match-btn";
      btn.className = "kv-match-btn";
      btn.title = "Lihat Live Match Score, Red Flag & 1-Klik Tailor CV PDF";
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleMatchCard();
      });
      wrap.insertBefore(btn, wrap.firstChild);
    }
    btn.textContent = "";
    const hasFlag = Boolean(data.red_flags && data.red_flags.length);
    const dot = document.createElement("span");
    dot.className = "kv-match-dot" + (hasFlag ? " low" : (data.score >= 75 ? "" : (data.score >= 55 ? " mid" : " low")));
    const txt = document.createElement("span");
    txt.textContent = hasFlag ? `🚩 Red Flag • ${data.score}%` : `${data.score}% Cocok`;
    btn.appendChild(dot);
    btn.appendChild(txt);
  }

  async function runLiveMatchCheck() {
    if (location.href === lastMatchedUrl && latestMatchResult) return;
    const isJobDetailUrl = /\/job\/\d+|\/jobs\/view\/\d+|currentJobId=|\/opportunities\/jobs\/[^/]+\/[a-z0-9-]+/i.test(location.href);
    const t = pageType();
    if (t === "none" || (!isJobDetailUrl && (t === "js_browse" || t === "browse"))) return;
    const info = extractVisibleJobDesc();
    if (!info.desc || info.desc.length < 100) return;
    lastMatchedUrl = location.href;
    const profile = await getProfile();
    const redFlags = detectJobRedFlags(info.desc, profile);
    const res = await sendMsg({
      action: "KARIVIO_CHECK_MATCH",
      job_title: info.title,
      company: info.company,
      job_description: info.desc,
    });
    if (res && res.status === "ok" && typeof res.score === "number") {
      latestMatchResult = {
        ...res,
        job_title: info.title,
        company: info.company,
        red_flags: redFlags,
        hiring_manager: extractLinkedInHiringManager(),
      };
      renderMatchPill(latestMatchResult);
    }
  }

  // ---------------------------------------------------------------------------
  // 8b. LinkedIn Easy Apply & Glints Collectors + Wizards
  // ---------------------------------------------------------------------------
  function isLinkedInLoggedOut() {
    if (/\/uas\/login|\/login|\/checkpoint|\/signup/i.test(location.pathname)) return true;
    const signIn = document.querySelector("a.nav__button-secondary[href*='login'], a[data-tracking-control-name*='sign-in' i]");
    return Boolean(signIn && signIn.offsetParent !== null);
  }

  async function collectLinkedInJobs() {
    if (isLinkedInLoggedOut()) {
      sendMsg({ action: "PORTAL_LOGGED_OUT", reason: "Akun LinkedIn belum login / ter-logout. Silakan login LinkedIn dulu." });
      return [];
    }
    let nodes = [];
    for (let i = 0; i < 14; i++) {
      nodes = Array.from(document.querySelectorAll(
        "[data-occludable-job-id], [data-job-id], [data-entity-urn*='jobPosting'], .jobs-search-results__list-item, .scaffold-layout__list-item, a[href*='/jobs/view/'], a[href*='currentJobId=']"
      ));
      if (nodes.length) break;
      await sleep(800);
    }
    const seen = new Set();
    const jobs = [];
    for (const node of nodes) {
      const card = node.tagName === "A"
        ? (node.closest("li, [data-job-id], [data-occludable-job-id], [data-entity-urn*='jobPosting'], div[class*='job-card' i]") || node.parentElement)
        : node;
      const link = node.tagName === "A"
        ? node
        : (card.querySelector("a[href*='/jobs/view/'], a[href*='currentJobId='], a.job-card-container__link, a.job-card-list__title"));
      const href = link ? (link.getAttribute("href") || "") : "";
      const urn = card.getAttribute("data-entity-urn") || "";
      const idAttr = card.getAttribute("data-occludable-job-id")
        || card.getAttribute("data-job-id")
        || (urn.match(/jobPosting:(\d+)/) || [])[1]
        || (href.match(/\/jobs\/view\/(\d+)/) || [])[1]
        || (href.match(/currentJobId=(\d+)/) || [])[1];
      if (!idAttr || seen.has(String(idAttr))) continue;
      seen.add(String(idAttr));
      const title = clean((link && link.innerText) || (card.querySelector("strong, h3, [class*='title']") || {}).innerText || "");
      const compEl = card.querySelector(".artdeco-entity-lockup__subtitle, .job-card-container__primary-description, [class*='company']");
      const locEl = card.querySelector(".artdeco-entity-lockup__caption, .job-card-container__metadata-item");
      const timeEl = card.querySelector("time, [class*='listed-time' i]");
      jobs.push({
        id: String(idAttr),
        title: title || `LinkedIn Job #${idAttr}`,
        company: compEl ? clean(compEl.innerText) : "",
        location: locEl ? clean(locEl.innerText) : "",
        posted_label: timeEl ? clean(timeEl.innerText) : "",
        posted_hours: timeEl ? parsePostedHours(timeEl.innerText) : 9999,
        url: `https://www.linkedin.com/jobs/view/${idAttr}/`,
      });
    }
    // Fallback jika user sudah berada di halaman detail/pencarian dengan ?currentJobId=...
    if (!jobs.length) {
      const curMatch = location.href.match(/(?:currentJobId=|\/jobs\/view\/)(\d+)/);
      if (curMatch) {
        const h1 = document.querySelector("h1, .job-details-jobs-unified-top-card__job-title");
        jobs.push({
          id: curMatch[1],
          title: clean(h1 ? h1.innerText : "") || `LinkedIn Job #${curMatch[1]}`,
          company: "",
          location: "",
          url: `https://www.linkedin.com/jobs/view/${curMatch[1]}/`,
        });
      }
    }
    return jobs;
  }

  async function solveLinkedInEasyApply() {
    setWidget("⏳ Memproses...");
    if (isLinkedInLoggedOut()) {
      setWidget();
      sendMsg({ action: "PORTAL_LOGGED_OUT", reason: "Sesi LinkedIn terputus / belum login." });
      return { status: "skipped", reason: "Belum login LinkedIn" };
    }

    const findEasyBtn = () => Array.from(document.querySelectorAll(
      "button#jobs-apply-button-id, a#jobs-apply-button-id, button[data-live-test-job-apply-button], button.jobs-apply-button, button[aria-label*='Easy Apply' i], button[aria-label*='Lamar Mudah' i], a[aria-label*='Easy Apply' i], a[aria-label*='Lamar Mudah' i], main button"
    )).find((b) => {
      if (b.disabled || b.offsetParent === null || b.closest(EXCLUDE_SELECTOR)) return false;
      const lbl = `${clean(b.innerText)} ${b.getAttribute("aria-label") || ""}`;
      return /\b(easy apply|lamar mudah)\b/i.test(lbl);
    });

    // Tunggu tombol Easy Apply selesai render React (maks ~7 detik)
    let easyBtn = null;
    for (let w = 0; w < 10; w++) {
      easyBtn = findEasyBtn();
      if (easyBtn) break;
      const alreadyEl = document.querySelector(".jobs-s-apply--fadein, .artdeco-inline-feedback--success");
      if (alreadyEl && /\b(applied|sudah melamar|lamaran terkirim)\b/i.test(clean(alreadyEl.innerText))) {
        setWidget();
        return { status: "skipped", reason: "Sudah pernah dilamar di LinkedIn" };
      }
      await sleep(700);
    }

    if (!easyBtn) {
      setWidget();
      return { status: "skipped", reason: "Bukan Easy Apply / tombol tidak ditemukan" };
    }

    const liJd = extractVisibleJobDesc();
    if (liJd.desc && liJd.desc.length > 80) {
      const profLi = await getProfile();
      const flagsLi = detectJobRedFlags(liJd.desc, profLi);
      if (flagsLi.length) {
        setWidget("🚩 Dilewati");
        return { status: "skipped", reason: `🚩 Red Flag JD: ${flagsLi[0]}` };
      }
    }

    easyBtn.click();
    await sleep(2200);

    const findModal = () => document.querySelector(
      ".jobs-easy-apply-modal, [data-test-modal-id='easy-apply-modal'], .artdeco-modal[role='dialog']"
    );

    for (let step = 0; step < 12; step++) {
      const modal = findModal();
      if (!modal) {
        const done = /application sent|lamaran.*terkirim|application was sent/i.test(document.body.innerText);
        setWidget(done ? "✅ Terkirim" : undefined);
        return done ? { status: "applied" } : { status: "failed", reason: "Modal Easy Apply tertutup" };
      }

      const modalTxt = clean(modal.innerText);
      if (/application sent|lamaran.*terkirim|your application was sent/i.test(modalTxt) && !modal.querySelector("input, select, textarea")) {
        setWidget("✅ Terkirim");
        return { status: "applied" };
      }

      await runAutofill({ silent: true, force: true, allowDuplicate: true });
      await sleep(1000);

      const modalBtns = Array.from(modal.querySelectorAll("button")).filter((b) => !b.disabled && b.offsetParent !== null);
      const submitBtn = modalBtns.find((b) =>
        /submit application|kirim lamaran/i.test(`${clean(b.innerText)} ${b.getAttribute("aria-label") || ""}`)
      );
      if (submitBtn) {
        const reviewMode = await new Promise((res) => {
          try {
            chrome.storage["lo" + "cal"].get(["karivio_review_before_send"], (r) => res(r.karivio_review_before_send !== false));
          } catch (_) { res(true); }
        });
        if (reviewMode) {
          submitBtn.scrollIntoView({ behavior: "smooth", block: "center" });
          setWidget("👀 Siap Review");
          return {
            status: "needs_human",
            reason: "🛡️ Mode Copilot Aman: Semua field LinkedIn & CV ATS sudah terisi. Cek sebentar lalu klik 'Submit / Kirim lamaran' sendiri, kemudian tekan 'Sudah Terkirim & Lanjutkan'.",
          };
        }
        submitBtn.click();
        await sleep(3000);
        const stillErr = modal.querySelector(".artdeco-inline-feedback--error");
        if (stillErr && stillErr.offsetParent !== null) {
          setWidget();
          return { status: "needs_human", reason: clean(stillErr.innerText) || "Ada field wajib LinkedIn yang perlu dicek" };
        }
        setWidget("✅ Terkirim");
        return { status: "applied" };
      }

      const nextBtn = modalBtns.find((b) => {
        const txt = clean(b.innerText);
        const aria = b.getAttribute("aria-label") || "";
        return /^(next|review|continue|berikutnya|tinjau|lanjut|lanjutkan|tinjau lamaran)$/i.test(txt)
          || /continue to next step|review your application|lanjut ke langkah berikutnya|tinjau lamaran/i.test(aria);
      });
      if (!nextBtn) {
        const err = modal.querySelector(".artdeco-inline-feedback--error, [role='alert']");
        setWidget();
        return { status: "needs_human", reason: err ? clean(err.innerText) : "Pertanyaan wajib Easy Apply perlu dicek" };
      }
      nextBtn.click();
      await sleep(1700);

      const postErr = modal.querySelector(".artdeco-inline-feedback--error");
      if (postErr && postErr.offsetParent !== null && clean(postErr.innerText)) {
        setWidget();
        return { status: "needs_human", reason: clean(postErr.innerText) };
      }
    }
    setWidget();
    return { status: "failed", reason: "Batas langkah Easy Apply tercapai" };
  }

  function isGlintsLoggedOut() {
    if (/\/login(\?|$|\/)/i.test(location.pathname)) return true;
    const header = document.querySelector("header, nav") || document;
    const loginBtn = Array.from(header.querySelectorAll("a, button")).find((el) => /^(masuk|log in|sign in)$/i.test(clean(el.innerText)) && el.offsetParent !== null);
    return Boolean(loginBtn);
  }

  async function collectGlintsJobs() {
    if (isGlintsLoggedOut()) {
      sendMsg({ action: "PORTAL_LOGGED_OUT", reason: "Akun Glints belum login / ter-logout. Silakan login Glints dulu." });
      return [];
    }
    let links = [];
    for (let i = 0; i < 12; i++) {
      links = Array.from(document.querySelectorAll("a[href*='/opportunities/jobs/']"));
      if (links.length) break;
      await sleep(900);
    }
    const seen = new Set();
    const jobs = [];
    for (const a of links) {
      const href = a.getAttribute("href") || "";
      if (href.includes("/explore")) continue;
      const mUuid = href.match(/\/opportunities\/jobs\/[^/?#]+\/([a-z0-9-]{8,})/i);
      const mSlug = href.match(/\/opportunities\/jobs\/([^/?#]+)/i);
      const jobId = (mUuid && mUuid[1]) || (mSlug && mSlug[1]);
      if (!jobId || seen.has(jobId)) continue;
      seen.add(jobId);
      const card = a.closest("[class*='JobCard' i], article, li") || a.parentElement;
      const comp = card && card.querySelector("a[href*='/companies/'], [class*='Company' i]");
      const locEl = card && card.querySelector("[class*='Location' i], [data-testid*='location' i], span[class*='City' i]");
      const dateEl = card && card.querySelector("[class*='UpdatedAt' i], [class*='Posted' i], time");
      const glSalMatch = card ? clean(card.innerText).match(/(?:rp\.?|idr)\s*[\d.,]+(?:\s*(?:jt|juta|rb|ribu|million))?(?:\s*(?:-|–|—|to|s\/d|sampai|hingga)\s*(?:rp\.?|idr)?\s*[\d.,]+(?:\s*(?:jt|juta|rb|ribu|million))?)?/i) : null;
      const glSalParsed = glSalMatch ? parseOptionNumber(glSalMatch[0], "salary") : null;
      jobs.push({
        id: jobId,
        title: clean(a.innerText) || (mSlug ? mSlug[1] : jobId),
        company: comp ? clean(comp.innerText) : "",
        location: locEl ? clean(locEl.innerText) : "",
        posted_label: dateEl ? clean(dateEl.innerText) : "",
        posted_hours: dateEl ? parsePostedHours(dateEl.innerText) : 9999,
        salary_max: (glSalParsed && glSalParsed.high >= 1000000) ? glSalParsed.high : 0,
        url: href.startsWith("http") ? href : `https://${location.host}${href}`,
      });
    }
    return jobs;
  }

  async function solveGlintsApply() {
    setWidget("⏳ Memproses...");
    if (isGlintsLoggedOut()) {
      setWidget();
      sendMsg({ action: "PORTAL_LOGGED_OUT", reason: "Sesi Glints terputus / belum login." });
      return { status: "skipped", reason: "Belum login Glints" };
    }

    const isVis = (el) => {
      if (!el || el.closest(EXCLUDE_SELECTOR)) return false;
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    };

    const getVisibleBtns = () => Array.from(document.querySelectorAll("button, a, [role='button']")).filter(isVis);

    const findApplyBtn = (btns) => btns.find((b) => {
      if (b.disabled || b.getAttribute("aria-disabled") === "true") return false;
      const t = clean(`${b.innerText || ""} ${b.getAttribute("aria-label") || ""}`).toLowerCase();
      if (!t || t.length > 45) return false;
      if (/\b(sudah|telah|applied|simpan|save|share|bagikan|whatsapp|chat|aplikasi|app|masuk|login|daftar)\b/.test(t)) return false;
      return /\b(lamar cepat|lamar sekarang|apply now|quick apply|easy apply)\b/.test(t)
        || /^(lamar|apply)$/i.test(clean(b.innerText))
        || (b.getAttribute("data-gtm-job-apply") !== null);
    });

    // Tunggu tombol Lamar Glints selesai render (maks ~7 detik)
    let applyBtn = null;
    let visibleBtns = [];
    for (let w = 0; w < 10; w++) {
      visibleBtns = getVisibleBtns();
      const alreadyBtn = visibleBtns.find((b) =>
        /^(sudah dilamar|telah dilamar|lamaran terkirim|already applied|applied)$/i.test(clean(b.innerText))
      );
      if (alreadyBtn) {
        setWidget();
        return { status: "skipped", reason: "Sudah pernah dilamar di Glints" };
      }
      applyBtn = findApplyBtn(visibleBtns);
      if (applyBtn) break;
      await sleep(700);
    }

    if (!applyBtn) {
      const appOnlyBtn = visibleBtns.find((b) => /lamar di aplikasi|apply on app/i.test(clean(b.innerText)));
      setWidget();
      if (appOnlyBtn) return { status: "skipped", reason: "Khusus lamaran via aplikasi HP Glints" };
      return { status: "skipped", reason: "Tombol Lamar Glints tidak ditemukan / sudah dilamar" };
    }

    const glJd = extractVisibleJobDesc();
    if (glJd.desc && glJd.desc.length > 80) {
      const profGl = await getProfile();
      const flagsGl = detectJobRedFlags(glJd.desc, profGl);
      if (flagsGl.length) {
        setWidget("🚩 Dilewati");
        return { status: "skipped", reason: `🚩 Red Flag JD: ${flagsGl[0]}` };
      }
    }

    try { applyBtn.scrollIntoView({ behavior: "instant", block: "center" }); } catch (_) {}
    await sleep(300);
    applyBtn.click();
    await sleep(2400);

    // Cek modal lamaran Glints (termasuk modal custom React tanpa role="dialog")
    const dialog = document.querySelector("[role='dialog'], [aria-modal='true'], [data-testid*='modal' i], [class*='Modal' i], [class*='Dialog' i]");
    if (dialog && isVis(dialog)) {
      const dlgTxt = clean(dialog.innerText).toLowerCase();
      if (/aplikasi glints|scan qr|unduh aplikasi|download.*glints app|melalui aplikasi/.test(dlgTxt) && !dialog.querySelector("input, textarea, select")) {
        setWidget();
        return { status: "skipped", reason: "Lowongan Glints ini mewajibkan aplikasi HP (QR)" };
      }
      if (/lamaran terkirim|lamaranmu terkirim|berhasil melamar|application sent|successfully applied/.test(dlgTxt)) {
        setWidget("✅ Terkirim");
        return { status: "applied" };
      }
      await runAutofill({ silent: true, force: true, allowDuplicate: true });
      await sleep(1000);
      // Final-submit wording only: "Lanjut" is a step button, and clicking it is not a sent application.
      const submit = Array.from(dialog.querySelectorAll("button, [role='button']")).find(
        (b) => !b.disabled && isVis(b) && /\b(kirim|lamar|submit|apply|send)\b/i.test(clean(b.innerText)) && !/\b(batal|cancel|tutup|close|aplikasi|unduh|app|lanjut|next)\b/i.test(clean(b.innerText))
      );
      if (submit) {
        const reviewMode = await new Promise((res) => {
          try {
            chrome.storage["lo" + "cal"].get(["karivio_review_before_send"], (r) => res(r.karivio_review_before_send !== false));
          } catch (_) { res(true); }
        });
        if (reviewMode) {
          try { submit.scrollIntoView({ behavior: "smooth", block: "center" }); } catch (_) {}
          setWidget("👀 Siap Review");
          return {
            status: "needs_human",
            reason: "🛡 Mode Copilot Aman: Formulir Glints sudah terisi. Cek sebentar lalu klik 'Kirim' sendiri, kemudian tekan 'Sudah Terkirim & Lanjutkan'.",
          };
        }
        submit.click();
        await sleep(2600);
        const sentText = /lamaran terkirim|lamaranmu terkirim|berhasil melamar|application sent|successfully applied|sudah dilamar/i;
        const confirmed = Array.from(document.querySelectorAll("[role='dialog'], [aria-modal='true'], [role='alert'], [class*='Toast' i], button"))
          .some((el) => sentText.test(clean(el.innerText)));
        if (confirmed) {
          setWidget("✅ Terkirim");
          return { status: "applied" };
        }
        setWidget();
        return { status: "needs_human", reason: "Tombol kirim Glints sudah diklik, tetapi konfirmasi terkirim belum terlihat. Cek tab lamaran." };
      }
      setWidget();
      return { status: "needs_human", reason: "Formulir Glints memerlukan konfirmasi manual" };
    }

    // Cek apakah Glints langsung mengirim lamaran 1-klik tanpa modal
    const postAlready = Array.from(document.querySelectorAll("button, a, [role='alert'], [class*='Toast' i]")).some((el) =>
      /lamaran terkirim|lamaranmu terkirim|berhasil melamar|application sent|successfully applied|sudah dilamar/i.test(clean(el.innerText))
    );
    if (postAlready) {
      setWidget("✅ Terkirim");
      return { status: "applied" };
    }

    setWidget();
    return { status: "skipped", reason: "Modal lamaran Glints tidak terbuka" };
  }

  // ---------------------------------------------------------------------------
  // 9. Messaging + Autopilot worker bootstrap
  // ---------------------------------------------------------------------------
  if (hasChrome()) {
    chrome.runtime.onMessage.addListener((req, sender, sendResponse) => {
      if (req.action === "TRIGGER_AUTOFILL") {
        // Di halaman ber-iframe (seperti Google Apps Script), frame kosong (0 input) jangan mendahului
        // sendResponse sebelum iframe form selesai mengisi!
        const hasInputsHere = document.querySelectorAll("input:not([type='hidden']), textarea, select").length > 0;
        if (!hasInputsHere && window === window.top && window.frames && window.frames.length > 0) {
          runAutofill()
            .then(() => {
              setTimeout(() => sendResponse({ status: "ok", message: "Autofill dikirim ke formulir halaman ini!" }), 600);
            })
            .catch((e) => sendResponse({ status: "error", message: String(e) }));
          return true;
        }
        if (!hasInputsHere && window !== window.top) {
          return false; // biarkan frame yang berisi form yang merespons
        }
        runAutofill({ force: true, allowDuplicate: true })
          .then((r) =>
            sendResponse({
              status: r.filled > 0 ? "ok" : "empty",
              message: r.filled ? `Berhasil mengisi ${r.filled} field!` : "Tidak ada field formulir yang cocok di halaman ini.",
            })
          )
          .catch((e) => sendResponse({ status: "error", message: String(e) }));
        return true;
      }
      if (req.action === "GET_PORTAL_IDENTITY") {
        let identity = "";
        try {
          if (IS_JOBSTREET) {
            const profLink = document.querySelector("a[href*='/profile/me'], a[data-automation='profile-link']");
            const menuBtn = document.querySelector("[data-automation='account-menu'], [data-automation='nav-user-name'], header button[aria-label*='@']");
            const rawText = (menuBtn?.getAttribute("aria-label") || menuBtn?.textContent || profLink?.textContent || "").trim();
            if (rawText && rawText.length >= 3 && !/masuk|sign in|login|daftar/i.test(rawText)) {
              identity = `js:${rawText.toLowerCase().replace(/\s+/g, " ")}`;
            }
            if (!identity) {
              for (let i = 0; i < localStorage.length; i++) {
                const k = localStorage.key(i) || "";
                if (/seek|auth|user|profile|candidate|email/i.test(k)) {
                  const v = localStorage.getItem(k) || "";
                  const m = v.match(/[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/i);
                  if (m) { identity = `js:${m[0].toLowerCase()}`; break; }
                }
              }
            }
          } else if (IS_LINKEDIN) {
            const navProf = document.querySelector(".global-nav a[href*='/in/'], .feed-identity-module a[href*='/in/'], a[href*='/in/'][data-control-name*='identity']");
            const href = navProf?.getAttribute("href") || "";
            const m = href.match(/\/in\/([^/?#]+)/i);
            if (m) identity = `li:${m[1].toLowerCase()}`;
          } else if (IS_GLINTS) {
            const profLink = document.querySelector("header a[href*='/profile'], nav a[href*='/profile']");
            const rawText = (profLink?.textContent || "").trim();
            if (rawText && rawText.length >= 3 && !/masuk|login|daftar/i.test(rawText)) {
              identity = `gl:${rawText.toLowerCase().replace(/\s+/g, " ")}`;
            }
          }
        } catch (_) {}
        sendResponse({ identity });
        return false;
      }
      if (req.action === "COLLECT_JOBS") {
        if (IS_JOBSTREET && pageType() === "js_browse") {
          collectJobstreetJobs().then((jobs) => sendResponse({ jobs })).catch(() => sendResponse({ jobs: [] }));
          return true;
        }
        if (IS_LINKEDIN) {
          collectLinkedInJobs().then((jobs) => sendResponse({ jobs })).catch(() => sendResponse({ jobs: [] }));
          return true;
        }
        if (IS_GLINTS) {
          collectGlintsJobs().then((jobs) => sendResponse({ jobs })).catch(() => sendResponse({ jobs: [] }));
          return true;
        }
        sendResponse({ jobs: [] });
        return true;
      }
      if (req.action === "RUN_WIZARD") {
        const runner = IS_LINKEDIN ? solveLinkedInEasyApply : IS_GLINTS ? solveGlintsApply : solveJobstreetWizard;
        runner().then((r) => sendResponse(r)).catch((e) => sendResponse({ status: "failed", reason: String(e) }));
        return true;
      }
    });
  }

  async function bootstrapWorker() {
    if (IS_KARIVIO) {
      // Beritahu web dashboard Karivio bahwa ekstensi terpasang & aktif
      const extVersion = (hasChrome() && chrome.runtime.getManifest) ? chrome.runtime.getManifest().version : "2.3.0";
      document.documentElement.dataset.karivioExtVersion = extVersion;
      // The PONG also says which account the extension is signed in to, so the dashboard can link it.
      const pong = async () => {
        const st = await sendMsg({ action: "KARIVIO_LINK_STATUS" });
        window.postMessage({ type: "KARIVIO_EXT_PONG", version: extVersion, linkedEmail: (st && st.email) || null }, window.location.origin);
      };
      pong();
      window.addEventListener("message", async (ev) => {
        if (ev.source !== window || ev.origin !== window.location.origin || !ev.data) return;
        if (ev.data.type === "KARIVIO_EXT_PING") {
          pong();
        } else if (ev.data.type === "KARIVIO_EXT_TOKEN" && typeof ev.data.token === "string" && ev.data.token.length >= 20) {
          // Background checks the token against this site before storing it.
          const res = await sendMsg({ action: "KARIVIO_LINK_TOKEN", token: ev.data.token });
          window.postMessage({ type: "KARIVIO_EXT_LINKED", ok: !!(res && res.status === "ok"), email: (res && res.email) || null }, window.location.origin);
        }
      });

      // Sinkronkan logout dari situs web Karivio ke ekstensi & Autopilot
      if (/^\/(logout|login)(\/|$)/i.test(location.pathname)) {
        try {
          const r = await fetch("/api/auth/me", { credentials: "include" });
          const d = r.ok ? await r.json() : null;
          if (!d || !d.authenticated) {
            sendMsg({ action: "KARIVIO_SITE_LOGOUT" });
          }
        } catch (e) {}
      }
      document.addEventListener("click", (ev) => {
        const el = ev.target && ev.target.closest ? ev.target.closest("a[href*='/logout'], button[data-action='logout']") : null;
        if (el) sendMsg({ action: "KARIVIO_SITE_LOGOUT" });
      }, true);
      return;
    }
    if (!IS_JOBSTREET && !IS_LINKEDIN && !IS_GLINTS) return;
    const role = await sendMsg({ action: "AUTOPILOT_WHOAMI" });
    if (!role || !role.worker) return;
    window.__karivioActiveJob = role.job || null;
    await sleep(1500);

    if (IS_JOBSTREET) {
      if (isJobstreetLoggedOut()) {
        showNotification("Sesi JobStreet terputus / belum login. Autopilot dihentikan.", false);
        sendMsg({ action: "PORTAL_LOGGED_OUT", reason: "Sesi JobStreet terputus / belum login. Silakan login dulu." });
        return;
      }
      const result = pageType() === "js_browse"
        ? { status: "skipped", reason: "Bukan Lamar Cepat (lamar di situs perusahaan)" }
        : (showNotification(`Autopilot: melamar ${role.job?.title || "lowongan"}...`), await solveJobstreetWizard());
      sendMsg({ action: "AUTOPILOT_RESULT", result });
      return;
    }

    if (IS_LINKEDIN) {
      showNotification(`Autopilot LinkedIn: melamar ${role.job?.title || "lowongan"}...`);
      const result = await solveLinkedInEasyApply();
      sendMsg({ action: "AUTOPILOT_RESULT", result });
      return;
    }

    if (IS_GLINTS) {
      showNotification(`Autopilot Glints: melamar ${role.job?.title || "lowongan"}...`);
      const result = await solveGlintsApply();
      sendMsg({ action: "AUTOPILOT_RESULT", result });
    }
  }

  console.log("%c[Karivio]%c v2.1 aktif — halaman: " + pageType(), "background:#0f172a;color:#fff;font-weight:bold;padding:3px 8px;border-radius:4px;", "color:#0f172a;font-weight:bold;margin-left:6px;");

  // ---------------------------------------------------------------------------
  // 8c. Auto-Learn Q&A Learning Loop (Fitur #3)
  // ---------------------------------------------------------------------------
  const LEARN_SKIP_Q_RE = /\b(nama|name|e-?mail|telepon|phone|whatsapp|no\.?\s*hp|mobile|alamat|address|ktp|nik|tanggal lahir|date of birth|dob|linkedin|password|kata sandi|search|cari|keyword|gaji|salary|kota|city|domisili)\b/i;
  const learnedPromptedKeys = new Set();

  function showLearnQaPrompt(question, answer) {
    const root = ensureShadow();
    if (!root) return;
    const old = root.getElementById("kv-learn-toast");
    if (old) old.remove();

    const box = document.createElement("div");
    box.id = "kv-learn-toast";
    box.className = "kv-toast";
    box.style.cssText = "top:auto;bottom:76px;right:22px;flex-direction:column;align-items:stretch;gap:7px;max-width:330px;padding:12px 14px;";

    const head = document.createElement("div");
    head.style.cssText = "display:flex;align-items:center;justify-content:space-between;gap:8px;";
    const title = document.createElement("span");
    title.style.cssText = "font-size:11.5px;font-weight:800;color:#5B4DFB;";
    title.textContent = "💡 Simpan ke Q&A Bank Karivio?";
    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.textContent = "×";
    closeBtn.style.cssText = "background:none;border:0;font-size:16px;color:#64748B;cursor:pointer;font-weight:800;line-height:1;";
    closeBtn.addEventListener("click", () => box.remove());
    head.appendChild(title);
    head.appendChild(closeBtn);

    const preview = document.createElement("div");
    preview.style.cssText = "font-size:11px;line-height:1.4;opacity:0.9;";
    const qShort = question.length > 72 ? question.slice(0, 72) + "..." : question;
    const aShort = answer.length > 56 ? answer.slice(0, 56) + "..." : answer;
    const qDiv = document.createElement("div");
    qDiv.style.fontWeight = "700";
    qDiv.textContent = `Q: ${qShort}`;
    const aDiv = document.createElement("div");
    aDiv.style.opacity = "0.8";
    aDiv.textContent = `A: ${aShort}`;
    preview.appendChild(qDiv);
    preview.appendChild(aDiv);

    const saveBtn = document.createElement("button");
    saveBtn.type = "button";
    saveBtn.textContent = "✓ Simpan untuk Autofill Berikutnya";
    saveBtn.style.cssText = "width:100%;padding:7px 10px;border-radius:8px;border:0;background:#5B4DFB;color:#fff;font-size:11px;font-weight:800;cursor:pointer;";
    saveBtn.addEventListener("click", async () => {
      saveBtn.disabled = true;
      saveBtn.textContent = "Menyimpan...";
      const res = await sendMsg({ action: "SAVE_QA_LEARNED", question, answer, category: "Screening (Auto-Learn)" });
      if (res && res.status === "ok") {
        box.remove();
        showNotification("Tersimpan ke Q&A Bank! Pertanyaan ini akan otomatis terjawab berikutnya.");
      } else {
        saveBtn.disabled = false;
        saveBtn.textContent = "Coba Simpan Lagi";
        showNotification("Gagal menyimpan ke Q&A Bank. Pastikan Anda login Karivio.", false);
      }
    });

    box.appendChild(head);
    box.appendChild(preview);
    box.appendChild(saveBtn);
    root.appendChild(box);
    setTimeout(() => { if (box.isConnected) { box.style.opacity = "0"; setTimeout(() => box.remove(), 350); } }, 12000);
  }

  function attachAutoLearnQaListener() {
    if (IS_KARIVIO || window.__karivioAutoLearnBound) return;
    window.__karivioAutoLearnBound = true;
    document.addEventListener("change", (ev) => {
      const el = ev.target;
      if (!el || !el.tagName) return;
      const tag = el.tagName.toUpperCase();
      if (!["INPUT", "TEXTAREA", "SELECT"].includes(tag)) return;
      if (el.dataset.karivioFilled === "1") return; // diisi oleh Karivio sendiri
      const t = (el.type || "text").toLowerCase();
      if (["hidden", "password", "file", "submit", "button", "search", "email", "tel"].includes(t)) return;
      if (el.closest(EXCLUDE_SELECTOR)) return;

      const pt = pageType();
      if (!["form", "js_questions"].includes(pt)) return;

      let answer = "";
      if (tag === "SELECT") {
        const opt = el.options && el.options[el.selectedIndex];
        answer = opt ? clean(opt.text) : "";
        if (/^(pilih|select|silakan|choose|--)/i.test(answer)) return;
      } else if (t === "radio") {
        if (!el.checked) return;
        answer = labelFor(el) || clean(el.value);
      } else if (t === "checkbox") {
        return; // checkbox tunggal biasanya persetujuan syarat, bukan Q&A
      } else {
        answer = clean(el.value);
      }
      if (!answer || answer.length < 2) return;

      const question = clean(questionText(el));
      if (!question || question.length < 8 || LEARN_SKIP_Q_RE.test(question)) return;

      const key = `${question.toLowerCase().slice(0, 80)}::${answer.toLowerCase().slice(0, 40)}`;
      if (learnedPromptedKeys.has(key)) return;
      learnedPromptedKeys.add(key);

      showLearnQaPrompt(question, answer);
    }, true);
  }

  const start = () => { injectFloatingWidget(); attachAutoLearnQaListener(); bootstrapWorker(); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();

  // SPA: perbarui label widget saat URL berubah
  let lastUrl = location.href;
  setInterval(() => {
    if (!document.getElementById("karivio-shadow-host")) injectFloatingWidget();
    if (location.href !== lastUrl) { lastUrl = location.href; setWidget(); }
  }, 1500);
})();
