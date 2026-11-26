#!/usr/bin/env python3
"""
routers/bot.py
Autopilot worker lifecycle, safety throttle settings, and live activity logs.
"""

import json
import re
import threading
from datetime import datetime
from typing import Dict, List

from fastapi import APIRouter, HTTPException, Request

from core.authz import check_daily_apply_quota, get_tier_policy, normalize_tier, require_feature, require_user
from core.database import db
from core.deps import (
    add_log,
    bot_lock,
    bot_state,
    get_current_user,
    get_profile_data,
)

router = APIRouter(tags=["bot"])


def _parse_salary_int(raw) -> int:
    digits = re.sub(r"[^0-9]", "", str(raw or ""))
    return int(digits) if digits else 0


_AREA_ALIASES = {
    "jakarta raya": ("jakarta", "jakpus", "jaksel", "jakbar", "jakut", "jaktim", "tangerang", "bekasi", "depok", "bogor", "bsd", "karawaci", "cikarang", "jabodetabek", "remote", "wfh"),
    "jabodetabek": ("jakarta", "jakpus", "jaksel", "jakbar", "jakut", "jaktim", "tangerang", "bekasi", "depok", "bogor", "bsd", "karawaci", "cikarang", "remote", "wfh"),
    "jakarta selatan": ("jakarta selatan", "south jakarta", "jaksel", "scbd", "kuningan", "kemang", "tb simatupang", "senayan", "tebet", "pancoran", "cilandak", "setiabudi", "kebayoran"),
    "jakarta pusat": ("jakarta pusat", "central jakarta", "jakpus", "thamrin", "sudirman", "menteng", "tanah abang", "gambir", "kemayoran", "senen"),
    "jakarta barat": ("jakarta barat", "west jakarta", "jakbar", "grogol", "kebon jeruk", "puri indah", "kembangan", "slipi", "cengkareng"),
    "jakarta utara": ("jakarta utara", "north jakarta", "jakut", "kelapa gading", "sunter", "pik", "pantai indah kapuk", "pluit", "penjaringan"),
    "jakarta timur": ("jakarta timur", "east jakarta", "jaktim", "pulogadung", "cakung", "rawamangun", "kramat jati", "cawang"),
    "tangerang": ("tangerang", "tangsel", "bsd", "serpong", "karawaci", "alam sutera", "gading serpong", "bintaro", "cikupa"),
    "bekasi": ("bekasi", "cikarang", "tambun", "cibitung", "karawang"),
    "depok": ("depok", "margonda", "cinere", "sawangan", "cibubur"),
    "bandung": ("bandung", "cimahi", "sumedang", "jatinangor"),
    "surabaya": ("surabaya", "sidoarjo", "gresik"),
    "yogyakarta": ("yogyakarta", "jogja", "sleman", "bantul"),
    "jogja": ("yogyakarta", "jogja", "sleman", "bantul"),
    "semarang": ("semarang", "ungaran", "kendal"),
    "remote": ("remote", "wfh", "work from home", "kerja dari rumah", "jarak jauh"),
}


def _matches_area_filter(job_location: str, target_area: str, strict_area: bool = True) -> bool:
    if not strict_area:
        return True
    loc = (job_location or "").strip().lower()
    target = (target_area or "").strip().lower()
    if not loc or not target or target in ("indonesia", "semua", "all"):
        return True
    for area in [a.strip() for a in target.split(",") if a.strip()]:
        if area in loc:
            return True
        aliases = _AREA_ALIASES.get(area)
        if aliases and any(a in loc for a in aliases):
            return True
        if area == "jakarta" and any(k in loc for k in ("jakarta", "dki", "jaksel", "jakpus", "jakbar", "jakut", "jaktim", "scbd", "sudirman", "kuningan", "thamrin")):
            return True
    return False


def fetch_live_jobstreet_jobs(
    keyword: str,
    location: str,
    blacklist_kws: List[str],
    applied_pairs: set,
    applied_ids: set,
    limit: int = 10,
    min_salary: int = 0,
    strict_area: bool = True,
) -> List[Dict[str, str]]:
    """
    Mengambil daftar lowongan asli secara live dari API publik JobStreet Indonesia via HTTP
    dengan filter gaji bulanan (salaryrange), filter ketat area/domisili, & anti-duplikat.
    """
    import urllib.parse
    import urllib.request

    results: List[Dict[str, str]] = []
    default_blocks = ["mandarin", "intern", "internship", "magang", "pkl", "freelance"] + list(blacklist_kws or [])
    try:
        kw_q = urllib.parse.quote(keyword or "Finance Accounting")
        raw_loc = (location or "Jakarta Raya").strip()
        primary_loc = raw_loc.split(",")[0].strip() or "Jakarta Raya"
        is_remote = primary_loc.lower() == "remote"
        where_q = "" if is_remote else f"&where={urllib.parse.quote(primary_loc)}"
        wa_q = "&workarrangement=3" if is_remote else ""
        sal_q = f"&salaryrange={min_salary}-&salarytype=monthly" if min_salary >= 1_000_000 else ""
        api_url = (
            f"https://id.jobstreet.com/api/jobsearch/v5/search"
            f"?siteKey=ID-Main&sourcesystem=houston&keywords={kw_q}{where_q}{wa_q}{sal_q}&sortmode=ListedDate&page=1&pageSize=40&locale=id-ID"
        )
        req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="ignore"))
            items = payload.get("data") or []
            for item in items:
                jid = str(item.get("id") or "").strip()
                title = str(item.get("title") or "").strip()
                comp = str((item.get("advertiser") or {}).get("description") or "Perusahaan").replace("\xa0", " ").strip()
                locs = item.get("locations") or []
                loc_lbl = str(locs[0].get("label") if locs else "").replace("\xa0", " ").strip()
                sal_lbl = str(item.get("salaryLabel") or "").replace("\xa0", " ").strip() or "Sesuai Kesepakatan"
                if not jid or not title:
                    continue
                if jid in applied_ids or (title.lower(), comp.lower()) in applied_pairs:
                    continue
                combined_low = f"{title} {comp}".lower()
                if any(b in combined_low for b in default_blocks if b):
                    continue
                if loc_lbl and not _matches_area_filter(loc_lbl, raw_loc, strict_area=strict_area):
                    continue
                results.append({
                    "job_id": jid,
                    "title": title,
                    "company": comp,
                    "location": loc_lbl or primary_loc,
                    "salary_range": sal_lbl,
                    "listed_at": str(item.get("listingDate") or ""),
                    "posted_label": str(item.get("listingDateDisplay") or "").replace("\xa0", " ").strip(),
                    "url": f"https://id.jobstreet.com/id/job/{jid}"
                })
                if len(results) >= limit:
                    break
    except Exception as e:
        print(f"[JobStreet Live HTTP Discovery Warning] {e}")
    return results


def run_bot_worker(platform: str, keyword: str, location: str, max_applies: int, dry_run: bool, user_id: str = "usr_demo"):
    global bot_state
    target_role = (keyword or "Finance & Accounting Staff").strip()
    target_loc = (location or "Jakarta Raya").strip()
    plat_arg = (platform or "jobstreet").strip().lower()
    if plat_arg not in ("jobstreet", "linkedin", "glints", "all"):
        plat_arg = "jobstreet"
    plat_label = {"jobstreet": "JobStreet", "linkedin": "LinkedIn", "glints": "Glints", "all": "Semua Portal"}.get(plat_arg, plat_arg.capitalize())

    cand_prof = get_profile_data(user={"id": user_id})
    blacklist_kws = [b.strip().lower() for b in (cand_prof.get("blacklist_keywords") or []) if b.strip()]
    if any(b in target_role.lower() for b in blacklist_kws):
        add_log(f"[FILTER BLACKLIST] Posisi '{target_role}' mengandung kata kunci pengecualian (blacklist). Otomasi dihentikan demi keamanan.", source="bot", event_type="BOT_STOP", user_id=user_id)
        with bot_lock:
            bot_state["is_running"] = False
            bot_state["process"] = None
        return

    min_sal = _parse_salary_int(cand_prof.get("expected_salary") or (cand_prof.get("personal_info") or {}).get("expected_salary"))
    sal_note = f" | Min Gaji: Rp {min_sal:,}" if min_sal >= 1_000_000 else ""
    add_log(f"Memindai lowongan aktif ({plat_label})... Target: '{target_role}' di {target_loc}{sal_note} (Batas: {max_applies} lowongan)", source="bot", event_type="BOT_START", user_id=user_id)

    raw_apps = db.get_applications(limit=500, user_id=user_id)
    existing_apps = raw_apps.get("jobs", []) if isinstance(raw_apps, dict) else []
    applied_ids = {str(a.get("job_id") or "").replace("js_", "") for a in existing_apps if isinstance(a, dict)}
    applied_pairs = {((a.get("title") or "").lower(), (a.get("company") or "").lower()) for a in existing_apps if isinstance(a, dict)}

    live_jobs = fetch_live_jobstreet_jobs(
        target_role,
        target_loc,
        blacklist_kws,
        applied_pairs,
        applied_ids,
        limit=max_applies,
        min_salary=min_sal,
    )
    if not live_jobs:
        add_log("Tidak ditemukan lowongan baru yang belum dilamar pada filter gaji & lokasi ini. Coba perluas kata kunci atau jalankan Ekstensi Chrome lokal.", source="bot", event_type="BOT_WARN", user_id=user_id)
    else:
        add_log(f"Ditemukan {len(live_jobs)} lowongan cocok (sudah difilter anti-duplikat & gaji).", source="bot", event_type="BOT_RUN", user_id=user_id)
        for idx, job in enumerate(live_jobs, 1):
            with bot_lock:
                if not bot_state["is_running"]:
                    break
            add_log(f"[SIAP LAMAR] ({idx}/{len(live_jobs)}) {job['title']} — {job['company']} ({job['salary_range']}) | {job['url']}", source="bot", event_type="BOT_RUN", user_id=user_id)

    with bot_lock:
        bot_state["is_running"] = False
        bot_state["process"] = None
    add_log(f"Sesi Web Autopilot ({plat_label}) selesai. Untuk submit 1-klik langsung dengan sesi login Anda, gunakan Ekstensi Chrome Karivio.", source="bot", event_type="BOT_FINISH", user_id=user_id)

@router.post("/api/bot/start")
def api_start_bot(payload: dict, request: Request):
    global bot_state
    user = require_user(get_current_user(request))
    uid = user["id"]
    require_feature(user, "can_autopilot", "Web Autopilot")
    today_applied = db.get_today_applied_count(user_id=uid)
    policy = check_daily_apply_quota(user, today_applied)
    remaining_quota = max(1, int(policy["daily_quota"]) - today_applied)

    prof = get_profile_data(user=user)
    default_kw = (prof.get("target_keywords") or [prof.get("personal_info", {}).get("headline") or "Profesional"])[0]
    default_loc = prof.get("personal_info", {}).get("city") or "Jakarta"
    with bot_lock:
        if bot_state["is_running"]:
            return {"status": "error", "message": "Otomasi sudah sedang berjalan!"}
        
        platform = payload.get("platform", "jobstreet")
        keyword = payload.get("keyword") or default_kw
        location = payload.get("location") or default_loc
        max_applies = min(int(payload.get("max_applies", 5)), remaining_quota)
        dry_run = bool(payload.get("dry_run", False))

        bot_state["is_running"] = True
        bot_state["user_id"] = uid
        bot_state["platform"] = platform
        bot_state["keyword"] = keyword
        bot_state["location"] = location
        bot_state["started_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        bot_state["logs"] = []

    t = threading.Thread(target=run_bot_worker, args=(platform, keyword, location, max_applies, dry_run, uid), daemon=True)
    t.start()
    return {"status": "success", "message": f"Otomasi {platform.upper()} berhasil dijalankan di latar belakang!"}

@router.post("/api/bot/stop")
def api_stop_bot(request: Request):
    global bot_state
    user = require_user(get_current_user(request))
    proc_to_kill = None
    with bot_lock:
        owner_id = bot_state.get("user_id")
        if bot_state["is_running"] and owner_id and owner_id != user["id"] and normalize_tier(user.get("tier")) != "ADMIN":
            raise HTTPException(status_code=403, detail="Anda tidak memiliki izin untuk menghentikan sesi otomasi user lain.")
        bot_state["is_running"] = False
        if bot_state.get("process"):
            proc_to_kill = bot_state["process"]
            bot_state["process"] = None
    
    if proc_to_kill:
        try:
            proc_to_kill.terminate()
        except Exception:
            try:
                proc_to_kill.kill()
            except Exception:
                pass
    add_log("Perintah stop diterima. Menghentikan sesi...", source="bot", event_type="BOT_STOP", user_id=user["id"])
    return {"status": "success", "message": "Otomasi berhasil dihentikan."}

@router.post("/api/bot/logs/clear")
def api_clear_bot_logs(request: Request):
    global bot_state
    user = require_user(get_current_user(request))
    uid = user["id"]
    with bot_lock:
        if bot_state.get("user_id") == uid:
            bot_state["logs"] = []
    try:
        with db.get_conn() as conn:
            conn.execute("DELETE FROM activity_logs WHERE user_id = %s AND source = 'bot'", (uid,))
    except Exception:
        pass
    return {"status": "success", "message": "Riwayat aktivitas Web Autopilot berhasil dibersihkan."}

@router.get("/api/bot/status")
def api_bot_status(request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    recent_db_logs = db.get_recent_logs(limit=40, user_id=uid)
    bad_markers = ("Traceback", "File \"/", "playwright._impl", "ERR_NAME_NOT_RESOLVED", "kode keluar: 1", "raise rewrite_error")
    formatted_logs = [
        f"[{r['created_at'].strftime('%H:%M:%S') if hasattr(r['created_at'], 'strftime') else str(r['created_at'])[11:19]}] {r['message']}"
        for r in reversed(recent_db_logs)
        if not any(m in (r.get("message") or "") for m in bad_markers)
    ]

    with bot_lock:
        is_owner = (uid == bot_state.get("user_id"))
        current_mem_logs = bot_state["logs"][-30:] if is_owner else []
        combined_logs = formatted_logs + current_mem_logs if not current_mem_logs else current_mem_logs
        return {
            "is_running": bot_state["is_running"] if is_owner else False,
            "platform": bot_state["platform"] if is_owner else "",
            "keyword": bot_state["keyword"] if is_owner else "",
            "location": bot_state["location"] if is_owner else "",
            "applied_session": bot_state["applied_session"] if is_owner else 0,
            "started_at": bot_state["started_at"] if is_owner else None,
            "today_applied": db.get_today_applied_count(user_id=uid),
            "logs": combined_logs[-50:]
        }

@router.get("/api/logs")
def api_get_logs(request: Request, limit: int = 50):
    user = require_user(get_current_user(request))
    return {"status": "success", "logs": db.get_recent_logs(limit=limit, user_id=user["id"])}


@router.get("/api/bot/safety")
def api_get_safety(request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    policy = get_tier_policy(user)
    tier = policy["tier"]
    daily_quota = int(policy["daily_quota"])
    portal_caps = dict(policy.get("portal_daily_caps") or {"jobstreet": 20, "linkedin": 10, "glints": 10})
    today_applied = db.get_today_applied_count(user_id=uid)

    # Hitung pemakaian hari ini per portal (JobStreet, LinkedIn, Glints) untuk Karivio Shield
    today_by_portal = {"jobstreet": 0, "linkedin": 0, "glints": 0}
    try:
        today_prefix = datetime.now().strftime("%Y-%m-%d")
        with db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT LOWER(COALESCE(platform, '')) AS plat, COUNT(*) AS cnt FROM applied_jobs WHERE user_id = ? AND applied_at LIKE ? GROUP BY LOWER(COALESCE(platform, ''))",
                (uid, f"{today_prefix}%"),
            )
            for row in cur.fetchall():
                pl = str(row["plat"] if isinstance(row, dict) else row[0])
                cnt = int(row["cnt"] if isinstance(row, dict) else row[1])
                if "jobstreet" in pl:
                    today_by_portal["jobstreet"] += cnt
                elif "linkedin" in pl:
                    today_by_portal["linkedin"] += cnt
                elif "glints" in pl:
                    today_by_portal["glints"] += cnt
    except Exception as e:
        print(f"[safety today_by_portal warning] {e}")

    if daily_quota <= 0:
        status = "LOCKED"
        badge_text = "PAKET BELUM AKTIF (🔒)"
        badge_class = "bg-slate-100 text-slate-700 border-slate-200"
    elif today_applied >= daily_quota:
        status = "LIMIT_REACHED"
        badge_text = "LIMIT TERCAPAI (🔴)"
        badge_class = "bg-red-100 text-red-700 border-red-200"
    elif today_applied >= int(daily_quota * 0.8):
        status = "WARNING"
        badge_text = "MENDEKATI LIMIT (🟡)"
        badge_class = "bg-amber-100 text-amber-700 border-amber-200"
    else:
        status = "SAFE"
        badge_text = "AMAN (🟢)"
        badge_class = "bg-emerald-100 text-emerald-700 border-emerald-200"

    pct = min(100, round((today_applied / max(1, daily_quota)) * 100)) if daily_quota > 0 else 0
    return {
        "tier": tier,
        "tier_label": policy["label"],
        "entitlements": policy,
        "today_applied": today_applied,
        "daily_quota": daily_quota,
        "today_by_portal": today_by_portal,
        "portal_daily_caps": portal_caps,
        "percentage": pct,
        "status": status,
        "badge_text": badge_text,
        "badge_class": badge_class,
        "anti_ban_active": True,
        "delay_range": "15 - 45 detik (Jeda Alami)"
    }

@router.post("/api/bot/safety")
def api_update_safety(payload: dict, request: Request):
    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    max_tier_quota = int(policy["daily_quota"])
    if max_tier_quota <= 0:
        raise HTTPException(status_code=402, detail="Aktifkan paket berlangganan terlebih dahulu untuk mengatur batas pengiriman harian.")
    requested = int(payload.get("daily_quota", max_tier_quota))
    capped = max(5, min(max_tier_quota, requested))
    return {
        "status": "success",
        "daily_quota": capped,
        "max_tier_quota": max_tier_quota,
        "message": f"Batas pengiriman harian disesuaikan ke {capped} lowongan/hari (maksimal paket {policy['label']}: {max_tier_quota}/hari)."
    }


@router.post("/api/bot/verify-portal-trial")
def api_verify_portal_trial(payload: dict, request: Request):
    """Enforce 1 JobStreet / LinkedIn / Glints account (SHA-256 hashed in browser) = 1 Trial lifetime."""
    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    tier = policy.get("tier", "UNPAID")
    # Paid tiers (STANDAR, PRO, VIP, ADMIN) are never restricted by trial portal locks
    if tier != "TRIAL":
        return {"status": "ok", "allowed": True, "tier": tier}

    platform = str(payload.get("platform") or "jobstreet").strip().lower()
    portal_hash = str(payload.get("portal_hash") or "").strip().lower()
    if not portal_hash or len(portal_hash) < 16:
        return {"status": "ok", "allowed": True, "bound": False, "tier": tier}

    res = db.bind_or_verify_portal_trial(user["id"], platform, portal_hash)
    if not res.get("allowed"):
        raise HTTPException(
            status_code=403,
            detail=res.get("detail") or "Akun portal ini sudah pernah menggunakan Trial Gratis sebelumnya.",
        )
    return {"status": "ok", "allowed": True, "bound": res.get("bound", True), "tier": tier}
