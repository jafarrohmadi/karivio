"""
repositories/payments.py
Payments and manual QRIS orders.
SQL lives here; routers and services call these methods instead of writing queries.
"""
from datetime import datetime
from typing import Any, Dict, List, Optional


class PaymentRepository:
    def __init__(self, db):
        self.db = db

    def create_payment(self, invoice_no: str, user_id: str, user_name: str, user_email: str,
                       plan_name: str, amount: int, unique_code: int, total_amount: int,
                       wa_link: str = "", notes: str = "") -> Dict[str, Any]:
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
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("SELECT * FROM payments WHERE user_id = %s ORDER BY created_at DESC LIMIT %s", (user_id, limit))
            else:
                cur.execute("SELECT * FROM payments ORDER BY created_at DESC LIMIT %s", (limit,))
            return cur.fetchall()

    def confirm_payment(self, invoice_no: str, notes: str = "Dikonfirmasi manual via WhatsApp Admin") -> bool:
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_id, plan_name, amount FROM payments WHERE invoice_no = %s", (invoice_no,))
            row = cur.fetchone()
            if not row:
                return False
            user_id = row["user_id"]
            plan_name = row["plan_name"]
            paid_amount = int(row.get("amount") or 0)

            # Update payment status
            cur.execute("""
                UPDATE payments SET status = 'CONFIRMED', confirmed_at = %s, notes = %s
                WHERE invoice_no = %s
            """, (now, notes, invoice_no))

            # Upgrade user tier: VIP / PRO / STANDAR (+30 hari masa aktif langganan)
            from datetime import timedelta as _td
            expires_at = (datetime.now() + _td(days=30)).isoformat()
            plan_low = (plan_name or "").lower()
            if any(k in plan_low for k in ("terima beres", "vip", "full service")):
                tier = "VIP"
            elif any(k in plan_low for k in ("lengkap", "platinum", "pro", "autopilot")):
                tier = "PRO"
            else:
                tier = "STANDAR"
            cur.execute(
                "UPDATE users SET tier = %s, status = 'ACTIVE', subscription_expires_at = %s WHERE id = %s",
                (tier, expires_at, user_id),
            )

            # Award Referral Commission (20% + 10 bonus quota) on first confirmed payment
            cur.execute("SELECT referred_by FROM users WHERE id = %s", (user_id,))
            u_row = cur.fetchone()
            ref_by = u_row["referred_by"] if u_row else None
            if ref_by and ref_by != user_id:
                cur.execute("SELECT id, status FROM referral_rewards WHERE referred_user_id = %s", (user_id,))
                rr = cur.fetchone()
                if rr and str(rr.get("status", "")).upper() != "PAID_REWARDED":
                    commission = int(round(paid_amount * 0.20))
                    bonus_q = 10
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
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE payments SET status = 'REJECTED', confirmed_at = %s, notes = %s WHERE invoice_no = %s",
                (rejected_at, notes, invoice_no),
            )
            return cur.rowcount > 0
