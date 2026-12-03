"""
repositories/users.py
Users, trials, tiers and account deletion.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from domain.auth import TRIAL_CLAIM_TOMBSTONE, phone_claim_key
from infrastructure.repositories import require_owner

log = logging.getLogger(__name__)

# Generated Excel/PDF files live here; nothing outside this folder is ever deleted on behalf of a user.
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "generated_forms")


def _erase_files(paths: List[str]) -> int:
    root = os.path.realpath(OUTPUT_DIR) + os.sep
    removed = 0
    for path in paths:
        try:
            real = os.path.realpath(path)
            if real.startswith(root) and os.path.isfile(real):
                os.remove(real)
                removed += 1
        except OSError:
            log.warning("could not remove a generated file during account erasure")
    return removed


class UserRepository:
    def __init__(self, db):
        self.db = db

    def create_user(self, user_id: str, email: str, full_name: str, password_hash: str, whatsapp: str = "", tier: str = "UNPAID") -> Dict[str, Any]:
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO users (id, email, full_name, password_hash, whatsapp, tier, status, created_at, last_login)
                VALUES (%s, %s, %s, %s, %s, %s, 'ACTIVE', %s, %s)
            """, (user_id, email.lower().strip(), full_name.strip(), password_hash, whatsapp.strip(), tier, now, now))
        return self.get_user_by_id(user_id)

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE email = %s", (email.lower().strip(),))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def update_last_login(self, user_id: str):
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE users SET last_login = %s WHERE id = %s", (now, user_id))

    def update_user_tier(self, user_id: str, tier: str, status: str = "ACTIVE") -> bool:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE users SET tier = %s, status = %s WHERE id = %s", (tier, status, user_id))
            return True

    @staticmethod
    def _normalize_wa(raw: str) -> str:
        digits = "".join(ch for ch in str(raw or "") if ch.isdigit())
        if digits.startswith("0"):
            digits = "62" + digits[1:]
        elif digits.startswith("8"):
            digits = "62" + digits
        return digits if len(digits) >= 9 else ""

    def activate_user_trial(self, user_id: str, days: int = 1, whatsapp: str = "") -> Dict[str, Any]:
        """Atomically activate a one-time free trial locked to 1 account + 1 normalized WhatsApp number."""
        from datetime import timedelta as _td
        norm_wa = self._normalize_wa(whatsapp)
        exp_dt = datetime.now() + _td(days=max(1, int(days)))
        if not norm_wa:
            # The WhatsApp claim is the main anti-multi-account lock: no number, no trial.
            return {
                "ok": False,
                "reason": "wa_required",
                "detail": "Nomor WhatsApp yang valid wajib diisi di profil untuk mengaktifkan Trial Gratis.",
            }
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if norm_wa:
                wa_key = phone_claim_key(norm_wa, self.db.claim_salt)
                # Serialise concurrent activations for the same number until this transaction ends.
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (wa_key,))
                cur.execute("SELECT user_id FROM trial_claims WHERE claim_key = %s", (wa_key,))
                existing = cur.fetchone()
                if existing and existing[0] != user_id:
                    return {
                        "ok": False,
                        "reason": "wa_used",
                        "detail": "Nomor WhatsApp ini sudah pernah digunakan untuk Trial Gratis sebelumnya. Silakan upgrade ke paket Gold (Rp 49.000) untuk melanjutkan.",
                    }
            cur.execute(
                """
                UPDATE users
                SET tier = 'TRIAL', status = 'ACTIVE', subscription_expires_at = %s
                WHERE id = %s
                  AND UPPER(COALESCE(tier, 'UNPAID')) IN ('UNPAID', 'FREE', '')
                  AND subscription_expires_at IS NULL
                """,
                (exp_dt, user_id),
            )
            if cur.rowcount == 0:
                return {
                    "ok": False,
                    "reason": "already_claimed",
                    "detail": "Akun Anda tidak memenuhi syarat Trial Gratis (sudah pernah mengaktifkan trial atau sudah memiliki paket aktif).",
                }
            if norm_wa:
                cur.execute(
                    """
                    INSERT INTO trial_claims (claim_key, claim_type, user_id, created_at)
                    VALUES (%s, 'whatsapp', %s, %s)
                    ON CONFLICT (claim_key) DO NOTHING
                    """,
                    (phone_claim_key(norm_wa, self.db.claim_salt), user_id, datetime.now()),
                )
            return {"ok": True, "expires_at": exp_dt.isoformat()}

    def bind_or_verify_portal_trial(self, user_id: str, platform: str, portal_hash: str) -> Dict[str, Any]:
        """Enforce 1 portal account (JobStreet / LinkedIn / Glints SHA-256 hash) = 1 Trial lifetime."""
        plat = (platform or "jobstreet").strip().lower()
        phash = (portal_hash or "").strip().lower()
        if not phash or len(phash) < 16:
            return {"allowed": True, "bound": False}
        claim_key = f"portal:{plat}:{phash[:64]}"
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_id FROM trial_claims WHERE claim_key = %s", (claim_key,))
            row = cur.fetchone()
            if row:
                if row[0] == user_id:
                    return {"allowed": True, "bound": True}
                plat_label = {"jobstreet": "JobStreet", "linkedin": "LinkedIn", "glints": "Glints"}.get(plat, plat.title())
                return {
                    "allowed": False,
                    "bound": True,
                    "detail": f"Akun {plat_label} ini sudah pernah menggunakan Trial Gratis sebelumnya di akun Karivio lain. Silakan upgrade ke paket Gold (Rp 49.000) untuk lanjut melamar.",
                }
            cur.execute(
                """
                INSERT INTO trial_claims (claim_key, claim_type, user_id, created_at)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (claim_key) DO NOTHING
                """,
                (claim_key, f"portal_{plat}", user_id, datetime.now()),
            )
            return {"allowed": True, "bound": True}

    def list_users_for_admin(self, limit: int = 200) -> List[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT id, email, full_name, whatsapp, tier, status, subscription_expires_at, created_at
                FROM users
                ORDER BY created_at DESC
                LIMIT %s
            """, (limit,))
            return [dict(r) for r in cur.fetchall()]

    def set_user_tier(self, user_id: str, tier: str, expires_at: Optional[str]) -> bool:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE users SET tier = %s, subscription_expires_at = %s WHERE id = %s", (tier, expires_at, user_id))
            return cur.rowcount > 0

    def delete_user_account_and_data(self, user_id: str) -> bool:
        """UU PDP No. 27/2022: erase the person and everything that identifies them.

        Rows go in one transaction, then the files they pointed at and the stored CV variants. Two things are
        kept on purpose and stripped of identity: the trial lock (anti-abuse, see below) and the invoices
        (the amount, plan and dates are a financial record the business has to keep; name, e-mail, the
        WhatsApp link and the notes are cleared and the owner becomes the same tombstone)."""
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT file_path FROM generated_forms WHERE user_id = %s", (user_id,))
            file_paths = [r["file_path"] for r in cur.fetchall() if r["file_path"]]
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM applied_jobs WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM qa_bank WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM pending_questions WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM activity_logs WHERE user_id = %s", (user_id,))
            cur.execute("DELETE FROM candidate_profile WHERE id = %s", (user_id,))
            cur.execute("DELETE FROM generated_forms WHERE user_id = %s", (user_id,))
            cur.execute(
                "UPDATE payments SET user_id = %s, user_name = '', user_email = '', wa_link = '', notes = '' WHERE user_id = %s",
                (TRIAL_CLAIM_TOMBSTONE, user_id),
            )
            cur.execute("DELETE FROM referral_rewards WHERE referrer_user_id = %s OR referred_user_id = %s", (user_id, user_id))
            cur.execute("UPDATE users SET referred_by = NULL WHERE referred_by = %s", (user_id,))
            cur.execute("DELETE FROM password_resets WHERE user_id = %s", (user_id,))
            # Trial locks must outlive the account (anti-abuse) but no longer point at a person.
            cur.execute("UPDATE trial_claims SET user_id = %s WHERE user_id = %s", (TRIAL_CLAIM_TOMBSTONE, user_id))
            cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
        # After the commit: the rows are gone for good, now the files and the JSON store.
        _erase_files(file_paths)
        try:
            from core.multi_cv import delete_all_for_user
            delete_all_for_user(user_id)
        except Exception:
            log.exception("could not erase stored CV variants during account erasure")
        return True
