#!/usr/bin/env python3
"""
routers/bot.py
Autopilot worker lifecycle, safety throttle settings, and live activity logs.
"""

import re
import threading
from datetime import datetime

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

from services.job_discovery import fetch_live_jobstreet_jobs

from schemas.bot import PortalTrialRequest, SafetyUpdateRequest, StartBotRequest
router = APIRouter(tags=["bot"])


def _parse_salary_int(raw) -> int:
    digits = re.sub(r"[^0-9]", "", str(raw or ""))
    return int(digits) if digits else 0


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

    raw_apps = db.applications.get_applications(limit=500, user_id=user_id)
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
def api_start_bot(payload: StartBotRequest, request: Request):
    global bot_state
    user = require_user(get_current_user(request))
    uid = user["id"]
    require_feature(user, "can_autopilot", "Web Autopilot")
    today_applied = db.applications.get_today_applied_count(user_id=uid)
    policy = check_daily_apply_quota(user, today_applied)
    remaining_quota = max(1, int(policy["daily_quota"]) - today_applied)

    prof = get_profile_data(user=user)
    default_kw = (prof.get("target_keywords") or [prof.get("personal_info", {}).get("headline") or "Profesional"])[0]
    default_loc = prof.get("personal_info", {}).get("city") or "Jakarta"
    with bot_lock:
        if bot_state["is_running"]:
            return {"status": "error", "message": "Otomasi sudah sedang berjalan!"}
        
        platform = payload.platform or "jobstreet"
        keyword = payload.keyword or default_kw
        location = payload.location or default_loc
        max_applies = min(int(payload.max_applies if payload.max_applies is not None else 5), remaining_quota)
        dry_run = bool(payload.dry_run)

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
        db.activity.clear_bot_logs(uid)
    except Exception:
        pass
    return {"status": "success", "message": "Riwayat aktivitas Web Autopilot berhasil dibersihkan."}

@router.get("/api/bot/status")
def api_bot_status(request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    recent_db_logs = db.activity.get_recent_logs(limit=40, user_id=uid)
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
            "today_applied": db.applications.get_today_applied_count(user_id=uid),
            "logs": combined_logs[-50:]
        }

@router.get("/api/logs")
def api_get_logs(request: Request, limit: int = 50):
    user = require_user(get_current_user(request))
    return {"status": "success", "logs": db.activity.get_recent_logs(limit=limit, user_id=user["id"])}


@router.get("/api/bot/safety")
def api_get_safety(request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    policy = get_tier_policy(user)
    tier = policy["tier"]
    daily_quota = int(policy["daily_quota"])
    portal_caps = dict(policy.get("portal_daily_caps") or {"jobstreet": 20, "linkedin": 10, "glints": 10})
    today_applied = db.applications.get_today_applied_count(user_id=uid)

    # Hitung pemakaian hari ini per portal (JobStreet, LinkedIn, Glints) untuk Karivio Shield
    today_by_portal = {"jobstreet": 0, "linkedin": 0, "glints": 0}
    try:
        for pl, cnt in db.applications.get_today_applied_by_platform(uid).items():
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
def api_update_safety(payload: SafetyUpdateRequest, request: Request):
    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    max_tier_quota = int(policy["daily_quota"])
    if max_tier_quota <= 0:
        raise HTTPException(status_code=402, detail="Aktifkan paket berlangganan terlebih dahulu untuk mengatur batas pengiriman harian.")
    requested = int(max_tier_quota if payload.daily_quota is None else payload.daily_quota)
    capped = max(5, min(max_tier_quota, requested))
    return {
        "status": "success",
        "daily_quota": capped,
        "max_tier_quota": max_tier_quota,
        "message": f"Batas pengiriman harian disesuaikan ke {capped} lowongan/hari (maksimal paket {policy['label']}: {max_tier_quota}/hari)."
    }


@router.post("/api/bot/verify-portal-trial")
def api_verify_portal_trial(payload: PortalTrialRequest, request: Request):
    """Enforce 1 JobStreet / LinkedIn / Glints account (SHA-256 hashed in browser) = 1 Trial lifetime."""
    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    tier = policy.get("tier", "UNPAID")
    # Paid tiers (STANDAR, PRO, VIP, ADMIN) are never restricted by trial portal locks
    if tier != "TRIAL":
        return {"status": "ok", "allowed": True, "tier": tier}

    platform = str(payload.platform or "jobstreet").strip().lower()
    portal_hash = str(payload.portal_hash or "").strip().lower()
    if not portal_hash or len(portal_hash) < 16:
        return {"status": "ok", "allowed": True, "bound": False, "tier": tier}

    res = db.users.bind_or_verify_portal_trial(user["id"], platform, portal_hash)
    if not res.get("allowed"):
        raise HTTPException(
            status_code=403,
            detail=res.get("detail") or "Akun portal ini sudah pernah menggunakan Trial Gratis sebelumnya.",
        )
    return {"status": "ok", "allowed": True, "bound": res.get("bound", True), "tier": tier}
