"""
repositories/payments.py
Payments and manual QRIS orders.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from domain.billing import REFERRAL_BONUS_QUOTA, SUBSCRIPTION_DAYS, TIER_RANK_AND_PRICE, referral_commission, tier_for_plan
from domain.exceptions import ValidationFailedError
from infrastructure.repositories import require_owner


class PaymentRepository:
    def __init__(self, db):
        self.db = db

    def create_payment(self, invoice_no: str, user_id: str, user_name: str, user_email: str,
                       plan_name: str, amount: int, unique_code: int, total_amount: int,
                       wa_link: str = "", notes: str = "") -> Dict[str, Any]:
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO payments (
                    invoice_no, user_id, user_name, user_email, plan_name,
                    amount, unique_code, total_amount, status, payment_method,
                    wa_link, notes, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'PENDING', 'QRIS_MANUAL', %s, %s, %s)
            """, (invoice_no, user_id, user_name, user_email, plan_name, amount, unique_code, total_amount, wa_link, notes, now))
        return self.get_payment(invoice_no)

    def get_payment(self, invoice_no: str) -> Optional[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM payments WHERE invoice_no = %s", (invoice_no,))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_payments(self, user_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        """One user's invoices. The admin console has its own listing (`list_payments_for_admin`)."""
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM payments WHERE user_id = %s ORDER BY created_at DESC LIMIT %s", (user_id, limit))
            return cur.fetchall()

    def confirm_payment(self, invoice_no: str, notes: str = "Dikonfirmasi manual via WhatsApp Admin") -> bool:
        """Mark a PENDING invoice paid and grant its plan.

        Only a PENDING invoice can be confirmed (a second click, or an invoice that was rejected, must not hand
        out another 30 days). The rows are locked so two admins confirming together cannot both win, and a plan
        that is lower than the one the user has now never replaces it: an old Gold invoice confirmed after a
        Platinum one would otherwise downgrade a paying customer."""
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_id, plan_name, amount, status FROM payments WHERE invoice_no = %s FOR UPDATE", (invoice_no,))
            row = cur.fetchone()
            if not row:
                return False
            status = str(row["status"] or "").upper()
            if status != "PENDING":
                raise ValidationFailedError(f"Invoice {invoice_no} sudah berstatus {status or 'tidak diketahui'}; hanya invoice PENDING yang bisa dikonfirmasi.")
            user_id = row["user_id"]
            plan_name = row["plan_name"]
            paid_amount = int(row.get("amount") or 0)

            cur.execute("SELECT tier, subscription_expires_at, referred_by FROM users WHERE id = %s FOR UPDATE", (user_id,))
            u_row = cur.fetchone()
            target_tier = tier_for_plan(plan_name)
            keep_current = False
            if u_row:
                current_tier = str(u_row["tier"] or "UNPAID").upper()
                expires = u_row["subscription_expires_at"]
                still_active = current_tier == "ADMIN" or (expires is not None and expires > datetime.now())
                cur_rank = TIER_RANK_AND_PRICE.get(current_tier, (0, 0, ""))[0]
                tgt_rank = TIER_RANK_AND_PRICE.get(target_tier, (0, 0, ""))[0]
                keep_current = still_active and cur_rank > tgt_rank
            if keep_current:
                notes = f"{notes} | Paket aktif yang lebih tinggi dipertahankan; tidak diturunkan ke {target_tier}."

            cur.execute("""
                UPDATE payments SET status = 'CONFIRMED', confirmed_at = %s, notes = %s
                WHERE invoice_no = %s
            """, (now, notes, invoice_no))

            if not keep_current:
                # Grant the tier for this plan for SUBSCRIPTION_DAYS (rules live in domain/billing.py)
                expires_at = (datetime.now() + timedelta(days=SUBSCRIPTION_DAYS)).isoformat()
                cur.execute(
                    "UPDATE users SET tier = %s, status = 'ACTIVE', subscription_expires_at = %s WHERE id = %s",
                    (target_tier, expires_at, user_id),
                )

            # Award Referral Commission (20% + 10 bonus quota) on first confirmed payment
            ref_by = u_row["referred_by"] if u_row else None
            if ref_by and ref_by != user_id:
                cur.execute("SELECT id, status FROM referral_rewards WHERE referred_user_id = %s FOR UPDATE", (user_id,))
                rr = cur.fetchone()
                if rr and str(rr.get("status", "")).upper() != "PAID_REWARDED":
                    commission = referral_commission(paid_amount)
                    bonus_q = REFERRAL_BONUS_QUOTA
                    cur.execute("""
                        UPDATE referral_rewards
                        SET invoice_no = %s, commission_amount = %s, bonus_quota = %s,
                            status = 'PAID_REWARDED', rewarded_at = %s
                        WHERE id = %s
                    """, (invoice_no, commission, bonus_q, now, rr["id"]))
                    cur.execute(
                        "UPDATE users SET referral_bonus_quota = COALESCE(referral_bonus_quota, 0) + %s WHERE id = %s",
                        (bonus_q, ref_by),
                    )
            return True

    def list_payments_for_admin(self, limit: int = 100) -> List[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT invoice_no, user_id, user_name, user_email, plan_name, amount, unique_code,
                       total_amount, status, notes, created_at, confirmed_at
                FROM payments
                ORDER BY CASE WHEN UPPER(COALESCE(status, '')) = 'PENDING' THEN 0 ELSE 1 END, created_at DESC
                LIMIT %s
            """, (limit,))
            return [dict(r) for r in cur.fetchall()]

    def reject_payment(self, invoice_no: str, notes: str, rejected_at: str) -> bool:
        """Only a PENDING invoice can be rejected; a confirmed one has already granted a plan."""
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE payments SET status = 'REJECTED', confirmed_at = %s, notes = %s WHERE invoice_no = %s AND status = 'PENDING'",
                (rejected_at, notes, invoice_no),
            )
            if cur.rowcount:
                return True
            cur.execute("SELECT status FROM payments WHERE invoice_no = %s", (invoice_no,))
            row = cur.fetchone()
            if row:
                raise ValidationFailedError(f"Invoice {invoice_no} sudah berstatus {row['status']}; hanya invoice PENDING yang bisa ditolak.")
            return False
