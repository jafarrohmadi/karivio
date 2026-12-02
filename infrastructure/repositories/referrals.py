"""
repositories/referrals.py
Referral codes, signups and rewards.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
from datetime import datetime
from typing import Any, Dict


class ReferralRepository:
    def __init__(self, db):
        self.db = db

    def ensure_referral_code(self, user_id: str, full_name: str = "") -> str:
        import re as _re
        import secrets as _sec
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT referral_code, full_name FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            if not row:
                return ""
            if row.get("referral_code"):
                return row["referral_code"]
            base_name = _re.sub(r"[^A-Za-z]", "", (full_name or row.get("full_name") or "USR")).upper()[:3] or "USR"
            for _ in range(10):
                code = f"KV-{base_name}{_sec.token_hex(2).upper()}"
                cur.execute("SELECT id FROM users WHERE referral_code = %s", (code,))
                if not cur.fetchone():
                    cur.execute("UPDATE users SET referral_code = %s WHERE id = %s", (code, user_id))
                    return code
            return f"KV-{user_id[-6:].upper()}"

    def apply_referral_signup(self, new_user_id: str, new_user_name: str, ref_code: str) -> bool:
        code = (ref_code or "").strip().upper()
        if not code:
            return False
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE UPPER(referral_code) = %s", (code,))
            referrer = cur.fetchone()
            if not referrer or referrer["id"] == new_user_id:
                return False
            ref_uid = referrer["id"]
            cur.execute("UPDATE users SET referred_by = %s WHERE id = %s", (ref_uid, new_user_id))
            cur.execute("""
                INSERT INTO referral_rewards (
                    referrer_user_id, referred_user_id, referred_name,
                    commission_amount, bonus_quota, status, created_at
                ) VALUES (%s, %s, %s, 0, 0, 'REGISTERED', %s)
                ON CONFLICT (referred_user_id) DO NOTHING
            """, (ref_uid, new_user_id, new_user_name or "Pengguna Baru", now))
            return True

    def get_referral_summary(self, user_id: str, full_name: str = "") -> Dict[str, Any]:
        code = self.ensure_referral_code(user_id, full_name)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COALESCE(referral_bonus_quota, 0) AS bq FROM users WHERE id = %s", (user_id,))
            u_row = cur.fetchone()
            bonus_quota = int(u_row["bq"]) if u_row else 0
            cur.execute("""
                SELECT referred_name, invoice_no, commission_amount, bonus_quota, status, created_at, rewarded_at
                FROM referral_rewards
                WHERE referrer_user_id = %s
                ORDER BY created_at DESC
                LIMIT 50
            """, (user_id,))
            items = [dict(r) for r in cur.fetchall()]
        paid_items = [x for x in items if str(x.get("status", "")).upper() == "PAID_REWARDED"]
        return {
            "referral_code": code,
            "total_invited": len(items),
            "paid_referrals": len(paid_items),
            "total_commission": sum(int(x.get("commission_amount") or 0) for x in paid_items),
            "bonus_quota": bonus_quota,
            "commission_rate_pct": 20,
            "items": items,
        }
