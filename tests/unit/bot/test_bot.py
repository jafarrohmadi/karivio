from datetime import datetime

import pytest

from application.usecases.bot.bot import (
    ClearBotLogs,
    GetBotStatus,
    GetSafety,
    RunBotWorker,
    StartBot,
    StopBot,
    UpdateSafety,
    VerifyPortalTrial,
)
from domain.bot import (
    cap_daily_quota,
    clean_blacklist,
    is_blacklisted,
    normalize_platform,
    parse_salary_int,
    remaining_quota,
    safety_status,
    status_log_lines,
    usage_by_portal,
)
from domain.entitlements import ensure_daily_quota, ensure_feature, get_tier_policy, normalize_tier
from domain.exceptions import (
    DailyQuotaReachedError,
    FeatureNotInPlanError,
    ForbiddenPortalError,
    NoActivePlanError,
    PermissionDeniedError,
)

PRO = {"id": "u1", "tier": "PRO"}          # autopilot allowed
FREE = {"id": "u2", "tier": "UNPAID"}


# ---- domain ------------------------------------------------------------------------------------

@pytest.mark.parametrize("raw,expected", [("Rp 8.000.000", 8_000_000), ("8jt", 8_000_000), ("Rp 8.000.000 - 10.000.000", 8_000_000), ("8,5 juta", 8_500_000), (None, 0), ("", 0), ("abc", 0), (9000000, 9_000_000)])
def test_parse_salary_int(raw, expected):
    assert parse_salary_int(raw) == expected


def test_unknown_platform_falls_back_to_jobstreet():
    assert normalize_platform("LinkedIn") == ("linkedin", "LinkedIn")
    assert normalize_platform("myspace") == ("jobstreet", "JobStreet")
    assert normalize_platform("") == ("jobstreet", "JobStreet") and normalize_platform("ALL")[1] == "Semua Portal"


def test_blacklist_is_case_insensitive_and_ignores_blank_terms():
    terms = clean_blacklist(["  Magang ", "", "  ", "SALES"])
    assert terms == ["magang", "sales"]
    assert is_blacklisted("Sales Executive", terms) and not is_blacklisted("Finance Staff", terms)
    assert clean_blacklist(None) == []


@pytest.mark.parametrize("quota,today,status,pct", [(0, 0, "LOCKED", 0), (10, 0, "SAFE", 0), (10, 7, "SAFE", 70), (10, 8, "WARNING", 80),
                                                     (10, 10, "LIMIT_REACHED", 100), (10, 25, "LIMIT_REACHED", 100)])
def test_safety_status_thresholds(quota, today, status, pct):
    s = safety_status(quota, today)
    assert (s.status, s.percentage) == (status, pct) and s.badge_text and s.badge_class


def test_usage_is_grouped_per_portal_and_unknown_portals_are_ignored():
    assert usage_by_portal({"jobstreet": 2, "linkedin easy apply": 1, "glints": 3, "kalibrr": 9}) == {"jobstreet": 2, "linkedin": 1, "glints": 3}


def test_quota_helpers():
    assert remaining_quota(20, 5) == 15 and remaining_quota(20, 20) == 1 and remaining_quota(20, 99) == 1
    assert cap_daily_quota(1, 20) == 5 and cap_daily_quota(50, 20) == 20 and cap_daily_quota(12, 20) == 12
    assert cap_daily_quota(1, 3) == 3 and cap_daily_quota(10, 3) == 3


def test_status_log_lines_drop_stack_trace_noise_and_keep_oldest_first():
    rows = [{"message": "baru", "created_at": datetime(2030, 1, 1, 10, 0, 5)},
            {"message": "Traceback (most recent call last)", "created_at": datetime(2030, 1, 1, 10, 0, 4)},
            {"message": "lama", "created_at": "2030-01-01T09:59:00"}]
    assert status_log_lines(rows) == ["[09:59:00] lama", "[10:00:05] baru"]


# ---- entitlements (moved from core/authz.py) --------------------------------------------------

def test_normalize_tier_maps_legacy_names():
    assert [normalize_tier(t) for t in ("platinum", "LENGKAP", "free", "", None, "weird", "vip")] == ["PRO", "PRO", "UNPAID", "UNPAID", "UNPAID", "UNPAID", "VIP"]


def test_expired_subscription_falls_back_to_unpaid():
    assert get_tier_policy({"tier": "PRO", "subscription_expires_at": "2000-01-01T00:00:00"})["tier"] == "UNPAID"
    assert get_tier_policy({"tier": "PRO", "subscription_expires_at": "2999-01-01T00:00:00"})["tier"] == "PRO"
    assert get_tier_policy({"tier": "ADMIN", "subscription_expires_at": "2000-01-01T00:00:00"})["tier"] == "ADMIN"


def test_feature_and_quota_checks_raise_domain_errors():
    with pytest.raises(FeatureNotInPlanError):
        ensure_feature(get_tier_policy(FREE), "can_autopilot", "Web Autopilot")
    policy = get_tier_policy(PRO)
    assert ensure_feature(policy, "can_autopilot", "Web Autopilot") is policy
    with pytest.raises(NoActivePlanError):
        ensure_daily_quota(get_tier_policy(FREE), 0)
    with pytest.raises(DailyQuotaReachedError):
        ensure_daily_quota(policy, int(policy["daily_quota"]))


# ---- fakes -------------------------------------------------------------------------------------

class FakeSession:
    def __init__(self, running=False, owner="u1"):
        self.running, self.owner, self.logs, self.started, self.finished, self.cleared = running, owner, [], [], 0, []
        self.mem_logs = []

    def try_start(self, user_id, platform, keyword, location):
        if self.running:
            return False
        self.running, self.owner = True, user_id
        self.started.append((user_id, platform, keyword, location))
        return True

    def is_running(self):
        return self.running

    def finish(self):
        self.running, self.finished = False, self.finished + 1

    def stop(self, user_id, is_admin):
        if self.running and self.owner != user_id and not is_admin:
            raise PermissionDeniedError("Anda tidak memiliki izin untuk menghentikan sesi otomasi user lain.")
        self.running = False

    def clear_logs(self, user_id):
        self.cleared.append(user_id)

    def view(self, user_id):
        return {"is_owner": user_id == self.owner, "is_running": self.running, "platform": "jobstreet", "keyword": "k",
                "location": "l", "applied_session": 0, "started_at": "t", "logs": list(self.mem_logs)}

    def log(self, message, event_type, user_id):
        self.logs.append((event_type, message))


class FakeApps:
    def __init__(self, today=0, by_platform=None, recent=()):
        self.today, self.by, self._recent = today, by_platform or {}, list(recent)

    def today_count(self, user_id):
        return self.today

    def today_by_platform(self, user_id):
        if self.by is None:
            raise RuntimeError("db down")
        return self.by

    def recent(self, user_id, limit):
        return self._recent


class FakeProfiles:
    def __init__(self, profile=None):
        self.profile = profile or {}

    def load(self, user, vault_key=None):
        return dict(self.profile)


class FakeFeed:
    def __init__(self, jobs=()):
        self.jobs, self.calls = list(jobs), []

    def fetch(self, keyword, location, blacklist, applied_pairs, applied_ids, limit, min_salary):
        self.calls.append(dict(keyword=keyword, location=location, blacklist=blacklist, pairs=applied_pairs, ids=applied_ids, limit=limit, min_salary=min_salary))
        return self.jobs


class FakeRunner:
    def __init__(self):
        self.spawned = []

    def spawn(self, fn, *args):
        self.spawned.append((fn, args))


JOB = {"title": "Staff", "company": "PT A", "salary_range": "Rp 5 jt", "url": "https://x.id/1"}


def make_worker(session=None, profile=None, apps=None, jobs=()):
    s, f = session or FakeSession(running=True), FakeFeed(jobs)
    return RunBotWorker(s, FakeProfiles(profile), apps or FakeApps(), f), s, f


# ---- worker ------------------------------------------------------------------------------------

def test_worker_scans_with_the_profile_salary_blacklist_and_existing_applications():
    apps = FakeApps(recent=[{"job_id": "js_123", "title": "Old Role", "company": "PT Old"}])
    worker, session, feed = make_worker(profile={"expected_salary": "Rp 8.000.000", "blacklist_keywords": [" Magang "]}, apps=apps, jobs=[JOB])
    worker.execute("jobstreet", "Finance Staff", "Bandung", 5, False, "u1")
    call = feed.calls[0]
    assert (call["keyword"], call["location"], call["limit"], call["min_salary"]) == ("Finance Staff", "Bandung", 5, 8_000_000)
    assert call["blacklist"] == ["magang"] and call["ids"] == {"123"} and call["pairs"] == {("old role", "pt old")}
    kinds = [k for k, _ in session.logs]
    assert kinds == ["BOT_START", "BOT_RUN", "BOT_RUN", "BOT_FINISH"] and session.finished == 1
    assert "Min Gaji: Rp 8,000,000" in session.logs[0][1] and "[SIAP LAMAR] (1/1) Staff" in session.logs[2][1]


def test_worker_stops_immediately_for_a_blacklisted_role_without_searching():
    worker, session, feed = make_worker(profile={"blacklist_keywords": ["sales"]})
    worker.execute("jobstreet", "Sales Manager", "Jakarta", 5, False, "u1")
    assert feed.calls == [] and [k for k, _ in session.logs] == ["BOT_STOP"] and session.finished == 1


def test_worker_reports_when_nothing_new_is_found():
    worker, session, _ = make_worker()
    worker.execute("jobstreet", "", "", 3, False, "u1")
    assert [k for k, _ in session.logs] == ["BOT_START", "BOT_WARN", "BOT_FINISH"]
    assert "Finance & Accounting Staff" in session.logs[0][1] and "Jakarta Raya" in session.logs[0][1]


def test_worker_stops_listing_jobs_when_the_session_is_stopped():
    class StopsAfterFirst(FakeSession):
        def is_running(self):
            self.checks = getattr(self, "checks", 0) + 1
            return self.checks <= 1
    worker, session, _ = make_worker(session=StopsAfterFirst(running=True), jobs=[JOB, dict(JOB, title="Second")])
    worker.execute("jobstreet", "Staff", "Jakarta", 5, False, "u1")
    assert sum(1 for k, m in session.logs if "[SIAP LAMAR]" in m) == 1


# ---- start / stop ------------------------------------------------------------------------------

def make_start(session=None, today=0, profile=None):
    session, apps, runner = session or FakeSession(), FakeApps(today=today), FakeRunner()
    profiles = FakeProfiles(profile if profile is not None else {"target_keywords": ["Accountant"], "personal_info": {"city": "Solo"}})
    worker = RunBotWorker(session, profiles, apps, FakeFeed())
    return StartBot(session, runner, worker, apps, profiles), session, runner


def test_start_uses_profile_defaults_and_caps_applications_to_the_remaining_quota():
    uc, session, runner = make_start(today=0)
    quota = get_tier_policy(PRO)["daily_quota"]
    assert uc.execute(PRO, "", "", "", 999, True).started is True
    assert session.started == [("u1", "jobstreet", "Accountant", "Solo")]
    fn, args = runner.spawned[0]
    assert args == ("jobstreet", "Accountant", "Solo", quota, True, "u1")


def test_start_defaults_to_five_applications_and_remaining_quota_never_below_one():
    uc, _, runner = make_start(today=0)
    uc.execute(PRO, "linkedin", "Finance", "Bandung", None, False)
    assert runner.spawned[0][1][3] == 5
    quota = int(get_tier_policy(PRO)["daily_quota"])
    uc2, _, runner2 = make_start(today=quota - 1)
    uc2.execute(PRO, "", "k", "l", 50, False)
    assert runner2.spawned[0][1][3] == 1


def test_start_while_running_does_not_spawn_a_second_worker():
    uc, session, runner = make_start(session=FakeSession(running=True))
    assert uc.execute(PRO, "", "", "", None, False).started is False and runner.spawned == []


def test_start_requires_the_autopilot_feature_and_remaining_daily_quota():
    uc, _, runner = make_start()
    with pytest.raises(FeatureNotInPlanError):
        uc.execute(FREE, "", "", "", None, False)
    quota = int(get_tier_policy(PRO)["daily_quota"])
    uc2, _, runner2 = make_start(today=quota)
    with pytest.raises(DailyQuotaReachedError):
        uc2.execute(PRO, "", "", "", None, False)
    assert runner.spawned == [] and runner2.spawned == []


def test_only_the_owner_or_an_admin_may_stop_a_running_session():
    session = FakeSession(running=True, owner="u1")
    with pytest.raises(PermissionDeniedError):
        StopBot(session).execute({"id": "other", "tier": "PRO"})
    assert session.running is True
    StopBot(session).execute({"id": "admin", "tier": "ADMIN"})
    assert session.running is False and session.logs[-1][0] == "BOT_STOP"


# ---- status / logs / safety --------------------------------------------------------------------

class FakeActivityReader:
    def __init__(self, rows=(), fail_clear=False):
        self.rows, self.fail_clear, self.cleared = list(rows), fail_clear, []

    def recent(self, user_id, limit):
        return self.rows[:limit]

    def clear_bot_logs(self, user_id):
        if self.fail_clear:
            raise RuntimeError("db down")
        self.cleared.append(user_id)


def test_status_shows_live_logs_to_the_owner_and_history_to_everyone_else():
    rows = [{"message": "dari db", "created_at": datetime(2030, 1, 1, 8, 0, 0)}]
    session = FakeSession(running=True, owner="u1")
    session.mem_logs = ["[08:00:01] live"]
    uc = GetBotStatus(session, FakeActivityReader(rows), FakeApps(today=3))
    owner, other = uc.execute("u1"), uc.execute("u2")
    assert owner["logs"] == ["[08:00:01] live"] and owner["is_running"] is True and owner["today_applied"] == 3
    assert other["logs"] == ["[08:00:00] dari db"] and other["is_running"] is False and other["platform"] == ""


def test_status_falls_back_to_history_when_there_are_no_live_logs():
    rows = [{"message": "riwayat", "created_at": datetime(2030, 1, 1, 8, 0, 0)}]
    assert GetBotStatus(FakeSession(owner="u1"), FakeActivityReader(rows), FakeApps()).execute("u1")["logs"] == ["[08:00:00] riwayat"]


def test_clearing_logs_survives_a_database_error():
    session, reader = FakeSession(), FakeActivityReader(fail_clear=True)
    ClearBotLogs(session, reader).execute("u1")
    assert session.cleared == ["u1"]


def test_safety_reports_usage_per_portal_and_survives_a_database_error():
    out = GetSafety(FakeApps(today=4, by_platform={"jobstreet": 3, "linkedin": 1})).execute(PRO)
    assert out["today_by_portal"] == {"jobstreet": 3, "linkedin": 1, "glints": 0} and out["today_applied"] == 4
    assert out["tier"] == "PRO" and out["status"] in ("SAFE", "WARNING") and out["anti_ban_active"] is True
    broken = GetSafety(FakeApps(today=0, by_platform=None)).execute(PRO)
    assert broken["today_by_portal"] == {"jobstreet": 0, "linkedin": 0, "glints": 0}


def test_unpaid_users_see_a_locked_shield():
    out = GetSafety(FakeApps()).execute(FREE)
    assert (out["status"], out["daily_quota"], out["percentage"]) == ("LOCKED", 0, 0)


def test_update_safety_caps_to_the_plan_and_requires_an_active_plan():
    quota = int(get_tier_policy(PRO)["daily_quota"])
    assert UpdateSafety().execute(PRO, quota + 100)["daily_quota"] == quota
    assert UpdateSafety().execute(PRO, 1)["daily_quota"] == 5
    assert UpdateSafety().execute(PRO, None)["daily_quota"] == quota
    with pytest.raises(NoActivePlanError, match="Aktifkan paket"):
        UpdateSafety().execute(FREE, 10)


# ---- trial portal lock -------------------------------------------------------------------------

class FakeTrials:
    def __init__(self, result):
        self.result, self.calls = result, []

    def bind(self, user_id, platform, portal_hash):
        self.calls.append((user_id, platform, portal_hash))
        return self.result


TRIAL = {"id": "t1", "tier": "TRIAL"}


def test_paid_plans_skip_the_trial_lock():
    trials = FakeTrials({"allowed": False})
    assert VerifyPortalTrial(trials).execute(PRO, "jobstreet", "a" * 20) == {"status": "ok", "allowed": True, "tier": "PRO"}
    assert trials.calls == []


def test_short_hashes_are_not_bound():
    trials = FakeTrials({"allowed": True})
    assert VerifyPortalTrial(trials).execute(TRIAL, "jobstreet", "short")["bound"] is False and trials.calls == []


def test_trial_binds_a_new_portal_account_and_blocks_one_already_used_elsewhere():
    ok = VerifyPortalTrial(FakeTrials({"allowed": True, "bound": True})).execute(TRIAL, " LinkedIn ", "A" * 20)
    assert ok == {"status": "ok", "allowed": True, "bound": True, "tier": "TRIAL"}
    trials = FakeTrials({"allowed": False, "detail": "Sudah dipakai."})
    with pytest.raises(ForbiddenPortalError, match="Sudah dipakai"):
        VerifyPortalTrial(trials).execute(TRIAL, "glints", "b" * 20)
    assert trials.calls == [("t1", "glints", "b" * 20)]
