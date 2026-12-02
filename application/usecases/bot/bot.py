"""
application/usecases/bot/bot.py
Web Autopilot: start/stop the background scan, status and logs, Karivio Shield limits, trial portal lock.
"""
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional

from application.interfaces.bot import ActivityReader, BackgroundRunner, BotApplications, BotSession, JobFeed, PortalTrials
from application.interfaces.tracker import CandidateProfiles
from domain.bot import (
    cap_daily_quota,
    clean_blacklist,
    is_blacklisted,
    normalize_platform,
    parse_salary_int,
    remaining_quota,
    safety_status,
    SALARY_FILTER_FLOOR,
    status_log_lines,
    usage_by_portal,
)
from domain.entitlements import ensure_daily_quota, ensure_feature, get_tier_policy, normalize_tier
from domain.exceptions import ForbiddenPortalError, NoActivePlanError


class RunBotWorker:
    """The background scan. Finds live jobs that pass the salary, area, blacklist and duplicate filters."""

    def __init__(self, session: BotSession, profiles: CandidateProfiles, apps: BotApplications, feed: JobFeed):
        self._session, self._profiles, self._apps, self._feed = session, profiles, apps, feed

    def execute(self, platform: str, keyword: str, location: str, max_applies: int, dry_run: bool, user_id: str) -> None:
        log = lambda msg, event: self._session.log(msg, event, user_id)  # noqa: E731
        role = (keyword or "Finance & Accounting Staff").strip()
        area = (location or "Jakarta Raya").strip()
        _, label = normalize_platform(platform)
        profile = self._profiles.load({"id": user_id})
        blacklist = clean_blacklist(profile.get("blacklist_keywords"))
        if is_blacklisted(role, blacklist):
            log(f"[FILTER BLACKLIST] Posisi '{role}' mengandung kata kunci pengecualian (blacklist). Otomasi dihentikan demi keamanan.", "BOT_STOP")
            self._session.finish()
            return

        min_salary = parse_salary_int(profile.get("expected_salary") or (profile.get("personal_info") or {}).get("expected_salary"))
        salary_note = f" | Min Gaji: Rp {min_salary:,}" if min_salary >= SALARY_FILTER_FLOOR else ""
        log(f"Memindai lowongan aktif ({label})... Target: '{role}' di {area}{salary_note} (Batas: {max_applies} lowongan)", "BOT_START")

        existing = [a for a in self._apps.recent(user_id, 500) if isinstance(a, dict)]
        applied_ids = {str(a.get("job_id") or "").replace("js_", "") for a in existing}
        applied_pairs = {((a.get("title") or "").lower(), (a.get("company") or "").lower()) for a in existing}
        jobs = self._feed.fetch(role, area, blacklist, applied_pairs, applied_ids, max_applies, min_salary)

        if not jobs:
            log("Tidak ditemukan lowongan baru yang belum dilamar pada filter gaji & lokasi ini. Coba perluas kata kunci atau jalankan Ekstensi Chrome lokal.", "BOT_WARN")
        else:
            log(f"Ditemukan {len(jobs)} lowongan cocok (sudah difilter anti-duplikat & gaji).", "BOT_RUN")
            for index, job in enumerate(jobs, 1):
                if not self._session.is_running():
                    break
                log(f"[SIAP LAMAR] ({index}/{len(jobs)}) {job['title']} — {job['company']} ({job['salary_range']}) | {job['url']}", "BOT_RUN")
        self._session.finish()
        log(f"Sesi Web Autopilot ({label}) selesai. Untuk submit 1-klik langsung dengan sesi login Anda, gunakan Ekstensi Chrome Karivio.", "BOT_FINISH")


@dataclass(frozen=True)
class StartBotResult:
    started: bool
    platform: str = ""


class StartBot:
    def __init__(self, session: BotSession, runner: BackgroundRunner, worker: RunBotWorker, apps: BotApplications, profiles: CandidateProfiles):
        self._session, self._runner, self._worker, self._apps, self._profiles = session, runner, worker, apps, profiles

    def execute(self, user: Mapping[str, Any], platform: str, keyword: str, location: str,
                requested_applies: Optional[int], dry_run: bool) -> StartBotResult:
        uid = user["id"]
        policy = ensure_feature(get_tier_policy(user), "can_autopilot", "Web Autopilot")
        today = self._apps.today_count(uid)
        policy = ensure_daily_quota(policy, today)
        remaining = remaining_quota(policy["daily_quota"], today)

        profile = self._profiles.load(user)
        personal = profile.get("personal_info", {})
        default_keyword = (profile.get("target_keywords") or [personal.get("headline") or "Profesional"])[0]
        default_location = personal.get("city") or "Jakarta"

        platform = platform or "jobstreet"
        keyword = keyword or default_keyword
        location = location or default_location
        if not self._session.try_start(uid, platform, keyword, location):
            return StartBotResult(started=False)
        max_applies = min(int(requested_applies if requested_applies is not None else 5), remaining)
        self._runner.spawn(self._worker.execute, platform, keyword, location, max_applies, bool(dry_run), uid)
        return StartBotResult(started=True, platform=platform)


class StopBot:
    def __init__(self, session: BotSession):
        self._session = session

    def execute(self, user: Mapping[str, Any]) -> None:
        self._session.stop(user["id"], is_admin=normalize_tier(user.get("tier")) == "ADMIN")
        self._session.log("Perintah stop diterima. Menghentikan sesi...", "BOT_STOP", user["id"])


class ClearBotLogs:
    def __init__(self, session: BotSession, activity: ActivityReader):
        self._session, self._activity = session, activity

    def execute(self, user_id: str) -> None:
        self._session.clear_logs(user_id)
        try:
            self._activity.clear_bot_logs(user_id)
        except Exception:
            pass


class GetBotStatus:
    def __init__(self, session: BotSession, activity: ActivityReader, apps: BotApplications):
        self._session, self._activity, self._apps = session, activity, apps

    def execute(self, user_id: str) -> Dict[str, Any]:
        history = status_log_lines(self._activity.recent(user_id, 40))
        view = self._session.view(user_id)
        owner = view["is_owner"]
        live = view["logs"] if owner else []
        return {
            "is_running": view["is_running"] if owner else False,
            "platform": view["platform"] if owner else "",
            "keyword": view["keyword"] if owner else "",
            "location": view["location"] if owner else "",
            "applied_session": view["applied_session"] if owner else 0,
            "started_at": view["started_at"] if owner else None,
            "today_applied": self._apps.today_count(user_id),
            "logs": (live or history)[-50:],
        }


class GetRecentLogs:
    def __init__(self, activity: ActivityReader):
        self._activity = activity

    def execute(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        return self._activity.recent(user_id, limit)


class GetSafety:
    def __init__(self, apps: BotApplications):
        self._apps = apps

    def execute(self, user: Mapping[str, Any]) -> Dict[str, Any]:
        uid = user["id"]
        policy = get_tier_policy(user)
        quota = int(policy["daily_quota"])
        today = self._apps.today_count(uid)
        try:
            by_portal = usage_by_portal(self._apps.today_by_platform(uid))
        except Exception:
            by_portal = usage_by_portal({})
        shield = safety_status(quota, today)
        return {
            "tier": policy["tier"],
            "tier_label": policy["label"],
            "entitlements": policy,
            "today_applied": today,
            "daily_quota": quota,
            "today_by_portal": by_portal,
            "portal_daily_caps": dict(policy.get("portal_daily_caps") or {"jobstreet": 20, "linkedin": 10, "glints": 10}),
            "percentage": shield.percentage,
            "status": shield.status,
            "badge_text": shield.badge_text,
            "badge_class": shield.badge_class,
            "anti_ban_active": True,
            "delay_range": "15 - 45 detik (Jeda Alami)",
        }


class UpdateSafety:
    def execute(self, user: Mapping[str, Any], requested: Optional[int]) -> Dict[str, Any]:
        policy = get_tier_policy(user)
        plan_quota = int(policy["daily_quota"])
        if plan_quota <= 0:
            raise NoActivePlanError("Aktifkan paket berlangganan terlebih dahulu untuk mengatur batas pengiriman harian.")
        capped = cap_daily_quota(int(plan_quota if requested is None else requested), plan_quota)
        return {
            "daily_quota": capped,
            "max_tier_quota": plan_quota,
            "message": f"Batas pengiriman harian disesuaikan ke {capped} lowongan/hari (maksimal paket {policy['label']}: {plan_quota}/hari).",
        }


class VerifyPortalTrial:
    """One JobStreet / LinkedIn / Glints account (hashed in the browser) may claim one trial, ever."""

    def __init__(self, trials: PortalTrials):
        self._trials = trials

    def execute(self, user: Mapping[str, Any], platform: str, portal_hash: str) -> Dict[str, Any]:
        tier = get_tier_policy(user).get("tier", "UNPAID")
        if tier != "TRIAL":                       # paid plans are never limited by the trial lock
            return {"status": "ok", "allowed": True, "tier": tier}
        platform = str(platform or "jobstreet").strip().lower()
        portal_hash = str(portal_hash or "").strip().lower()
        if len(portal_hash) < 16:
            return {"status": "ok", "allowed": True, "bound": False, "tier": tier}
        result = self._trials.bind(user["id"], platform, portal_hash)
        if not result.get("allowed"):
            raise ForbiddenPortalError(result.get("detail") or "Akun portal ini sudah pernah menggunakan Trial Gratis sebelumnya.")
        return {"status": "ok", "allowed": True, "bound": result.get("bound", True), "tier": tier}
