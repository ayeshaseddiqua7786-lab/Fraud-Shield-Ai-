"""SQLite persistence layer with strict per-user isolation, auth accounts, hashed OTPs, and revoked sessions."""

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Generator, Optional


def utc_now_iso() -> str:
    """Return current UTC ISO-8601 timestamp."""
    return datetime.now(timezone.utc).isoformat()


DEFAULT_NOTIFICATION_SETTINGS = {
    "incoming_call_alerts": True,
    "unknown_caller_caution": True,
    "high_risk_alerts": True,
}

DEFAULT_PROTECTION_SETTINGS = {
    "auto_reject_reported_scams": False,
    "local_contact_lookup": True,
}


class Database:
    """SQLite store for users, OTP verification records, user-owned scans, and scam reports."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _ensure_column(self, conn: sqlite3.Connection, table: str, column: str, ddl: str) -> None:
        cols = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
        if column not in cols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    email_verified INTEGER NOT NULL DEFAULT 0,
                    mobile_number TEXT NOT NULL,
                    phone_verified INTEGER NOT NULL DEFAULT 0,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_login TEXT,
                    consent_json TEXT NOT NULL,
                    notification_json TEXT NOT NULL,
                    protection_json TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS auth_otps (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    purpose TEXT NOT NULL,
                    otp_hash TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    resend_available_at TEXT NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    consumed INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS revoked_tokens (
                    jti TEXT PRIMARY KEY,
                    revoked_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS scans (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL DEFAULT '',
                    scan_type TEXT NOT NULL,
                    input_preview TEXT NOT NULL,
                    risk_level TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    category TEXT NOT NULL,
                    identity_status TEXT NOT NULL,
                    analysis_mode TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS scam_reports (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL DEFAULT '',
                    phone_number TEXT,
                    normalized_phone TEXT,
                    suspicious_url TEXT,
                    claimed_organization TEXT,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            # Migrate older pre-auth tables if present
            self._ensure_column(conn, "scans", "user_id", "TEXT NOT NULL DEFAULT ''")
            self._ensure_column(conn, "scam_reports", "user_id", "TEXT NOT NULL DEFAULT ''")

            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_reports_norm_phone ON scam_reports(normalized_phone)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_scans_user_created ON scans(user_id, created_at DESC)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_otps_user_purpose ON auth_otps(user_id, purpose, created_at DESC)"
            )

    # ---------- User Accounts & Auth ----------

    def _row_to_user(self, row: sqlite3.Row) -> dict[str, Any]:
        return {
            "user_id": row["id"],
            "full_name": row["full_name"],
            "email": row["email"],
            "email_verified": bool(row["email_verified"]),
            "mobile_number": row["mobile_number"],
            "phone_verified": bool(row["phone_verified"]),
            "password_hash": row["password_hash"],
            "created_at": row["created_at"],
            "last_login": row["last_login"],
            "consent_preferences": json.loads(row["consent_json"]),
            "notification_settings": json.loads(row["notification_json"]),
            "protection_settings": json.loads(row["protection_json"]),
        }

    def create_user(
        self,
        full_name: str,
        email: str,
        mobile_number: str,
        password_hash: str,
        consent_preferences: dict[str, Any],
    ) -> dict[str, Any]:
        user_id = str(uuid.uuid4())
        created_at = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO users (
                    id, full_name, email, email_verified, mobile_number, phone_verified,
                    password_hash, created_at, last_login, consent_json, notification_json, protection_json
                ) VALUES (?, ?, ?, 0, ?, 0, ?, ?, NULL, ?, ?, ?)
                """,
                (
                    user_id,
                    full_name,
                    email.lower(),
                    mobile_number,
                    password_hash,
                    created_at,
                    json.dumps(consent_preferences),
                    json.dumps(DEFAULT_NOTIFICATION_SETTINGS),
                    json.dumps(DEFAULT_PROTECTION_SETTINGS),
                ),
            )
        user = self.get_user_by_id(user_id)
        assert user is not None
        return user

    def get_user_by_email(self, email: str) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email.strip().lower(),)
            ).fetchone()
        return self._row_to_user(row) if row else None

    def get_user_by_id(self, user_id: str) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return self._row_to_user(row) if row else None

    def mark_email_verified(self, user_id: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE users SET email_verified = 1 WHERE id = ?", (user_id,))

    def update_last_login(self, user_id: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (utc_now_iso(), user_id))

    def update_password_hash(self, user_id: str, password_hash: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id)
            )

    def update_user_profile(
        self,
        user_id: str,
        full_name: Optional[str] = None,
        mobile_number: Optional[str] = None,
        notification_settings: Optional[dict[str, Any]] = None,
        protection_settings: Optional[dict[str, Any]] = None,
        consent_preferences: Optional[dict[str, Any]] = None,
    ) -> Optional[dict[str, Any]]:
        user = self.get_user_by_id(user_id)
        if not user:
            return None

        new_name = full_name.strip() if full_name else user["full_name"]
        new_phone = mobile_number.strip() if mobile_number else user["mobile_number"]
        # Do not mark a newly changed phone number as verified without OTP verification
        phone_verified = user["phone_verified"] if new_phone == user["mobile_number"] else False

        notif = {**user["notification_settings"], **(notification_settings or {})}
        prot = {**user["protection_settings"], **(protection_settings or {})}
        consent = {**user["consent_preferences"], **(consent_preferences or {})}

        with self._connect() as conn:
            conn.execute(
                """
                UPDATE users
                SET full_name = ?, mobile_number = ?, phone_verified = ?,
                    notification_json = ?, protection_json = ?, consent_json = ?
                WHERE id = ?
                """,
                (
                    new_name,
                    new_phone,
                    1 if phone_verified else 0,
                    json.dumps(notif),
                    json.dumps(prot),
                    json.dumps(consent),
                    user_id,
                ),
            )
        return self.get_user_by_id(user_id)

    def delete_user_account(self, user_id: str) -> bool:
        """Delete user profile and all user-owned scans, reports, and OTPs."""
        with self._connect() as conn:
            conn.execute("DELETE FROM scans WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM scam_reports WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM auth_otps WHERE user_id = ?", (user_id,))
            cursor = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            return cursor.rowcount > 0

    # ---------- Hashed OTP Management ----------

    def save_otp(
        self,
        user_id: str,
        purpose: str,
        otp_hash: str,
        expires_at: str,
        resend_available_at: str,
    ) -> str:
        otp_id = str(uuid.uuid4())
        with self._connect() as conn:
            # Invalidate prior unconsumed OTPs for same user & purpose
            conn.execute(
                "UPDATE auth_otps SET consumed = 1 WHERE user_id = ? AND purpose = ? AND consumed = 0",
                (user_id, purpose),
            )
            conn.execute(
                """
                INSERT INTO auth_otps (
                    id, user_id, purpose, otp_hash, expires_at,
                    resend_available_at, attempts, consumed, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 0, 0, ?)
                """,
                (
                    otp_id,
                    user_id,
                    purpose,
                    otp_hash,
                    expires_at,
                    resend_available_at,
                    utc_now_iso(),
                ),
            )
        return otp_id

    def get_latest_otp(self, user_id: str, purpose: str) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT * FROM auth_otps
                WHERE user_id = ? AND purpose = ?
                ORDER BY created_at DESC LIMIT 1
                """,
                (user_id, purpose),
            ).fetchone()
        return dict(row) if row else None

    def increment_otp_attempts(self, otp_id: str) -> int:
        with self._connect() as conn:
            conn.execute("UPDATE auth_otps SET attempts = attempts + 1 WHERE id = ?", (otp_id,))
            row = conn.execute("SELECT attempts FROM auth_otps WHERE id = ?", (otp_id,)).fetchone()
        return int(row["attempts"]) if row else 0

    def consume_otp(self, otp_id: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE auth_otps SET consumed = 1 WHERE id = ?", (otp_id,))

    def revoke_token(self, jti: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO revoked_tokens (jti, revoked_at) VALUES (?, ?)",
                (jti, utc_now_iso()),
            )

    def is_token_revoked(self, jti: str) -> bool:
        with self._connect() as conn:
            row = conn.execute("SELECT 1 FROM revoked_tokens WHERE jti = ?", (jti,)).fetchone()
        return row is not None

    # ---------- User-Scoped Scan History ----------

    def save_scan(
        self,
        user_id: str,
        scan_type: str,
        input_preview: str,
        result_dict: dict[str, Any],
    ) -> dict[str, Any]:
        """Persist a completed scan strictly scoped to user_id."""
        scan_id = str(uuid.uuid4())
        created_at = utc_now_iso()
        result_dict["scan_id"] = scan_id
        result_dict["created_at"] = created_at
        preview = input_preview.strip().replace("\n", " ")[:180]

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO scans (
                    id, user_id, scan_type, input_preview, risk_level, risk_score,
                    category, identity_status, analysis_mode, result_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    scan_id,
                    user_id,
                    scan_type,
                    preview,
                    result_dict["risk_level"],
                    int(result_dict["risk_score"]),
                    result_dict["category"],
                    result_dict["identity_status"],
                    result_dict["analysis_mode"],
                    json.dumps(result_dict),
                    created_at,
                ),
            )
        return result_dict

    def list_scans(
        self, user_id: str, limit: int = 50, risk_level: Optional[str] = None
    ) -> list[dict[str, Any]]:
        """Retrieve stored scan history belonging strictly to user_id."""
        query = "SELECT * FROM scans WHERE user_id = ?"
        params: list[Any] = [user_id]
        if risk_level in {"LOW", "MEDIUM", "HIGH"}:
            query += " AND risk_level = ?"
            params.append(risk_level)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        return [
            {
                "id": row["id"],
                "scan_type": row["scan_type"],
                "input_preview": row["input_preview"],
                "risk_level": row["risk_level"],
                "risk_score": row["risk_score"],
                "category": row["category"],
                "identity_status": row["identity_status"],
                "analysis_mode": row["analysis_mode"],
                "created_at": row["created_at"],
                "result": json.loads(row["result_json"]),
            }
            for row in rows
        ]

    def delete_scan(self, user_id: str, scan_id: str) -> bool:
        """Delete a single scan ONLY if it belongs to user_id."""
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM scans WHERE id = ? AND user_id = ?", (scan_id, user_id)
            )
            return cursor.rowcount > 0

    def clear_scans(self, user_id: str) -> int:
        """Clear all stored scans belonging to user_id."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM scans WHERE user_id = ?", (user_id,))
            return cursor.rowcount

    # ---------- User-Submitted Scam Reports ----------

    def create_report(
        self,
        user_id: str,
        phone_number: Optional[str],
        normalized_phone: Optional[str],
        suspicious_url: Optional[str],
        claimed_organization: Optional[str],
        category: str,
        description: str,
    ) -> dict[str, Any]:
        report_id = str(uuid.uuid4())
        created_at = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO scam_reports (
                    id, user_id, phone_number, normalized_phone, suspicious_url,
                    claimed_organization, category, description, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    report_id,
                    user_id,
                    phone_number,
                    normalized_phone,
                    suspicious_url,
                    claimed_organization,
                    category,
                    description,
                    created_at,
                ),
            )
        return {
            "id": report_id,
            "phone_number": phone_number,
            "normalized_phone": normalized_phone,
            "suspicious_url": suspicious_url,
            "claimed_organization": claimed_organization,
            "category": category,
            "description": description,
            "created_at": created_at,
        }

    def list_reports(self, user_id: str, limit: int = 50) -> list[dict[str, Any]]:
        """Return scam reports submitted by user_id."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM scam_reports WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def find_reports_by_phone(self, normalized_phone: str) -> list[dict[str, Any]]:
        """Lookup aggregated community reports for a normalized phone number."""
        if not normalized_phone:
            return []
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM scam_reports WHERE normalized_phone = ? ORDER BY created_at DESC",
                (normalized_phone,),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_dashboard_stats(self, user_id: str) -> dict[str, Any]:
        """Compute accurate dashboard metrics strictly from user_id's stored records."""
        with self._connect() as conn:
            total_scans = conn.execute(
                "SELECT COUNT(*) FROM scans WHERE user_id = ?", (user_id,)
            ).fetchone()[0]
            high_count = conn.execute(
                "SELECT COUNT(*) FROM scans WHERE user_id = ? AND risk_level = 'HIGH'", (user_id,)
            ).fetchone()[0]
            medium_count = conn.execute(
                "SELECT COUNT(*) FROM scans WHERE user_id = ? AND risk_level = 'MEDIUM'", (user_id,)
            ).fetchone()[0]
            low_count = conn.execute(
                "SELECT COUNT(*) FROM scans WHERE user_id = ? AND risk_level = 'LOW'", (user_id,)
            ).fetchone()[0]
            total_reports = conn.execute(
                "SELECT COUNT(*) FROM scam_reports WHERE user_id = ?", (user_id,)
            ).fetchone()[0]
            cat_rows = conn.execute(
                "SELECT category, COUNT(*) as cnt FROM scans WHERE user_id = ? GROUP BY category ORDER BY cnt DESC LIMIT 8",
                (user_id,),
            ).fetchall()

        recent = self.list_scans(user_id=user_id, limit=6)
        return {
            "total_scans": total_scans,
            "high_risk_count": high_count,
            "medium_risk_count": medium_count,
            "low_risk_count": low_count,
            "total_community_reports": total_reports,
            "risk_distribution": {
                "HIGH": high_count,
                "MEDIUM": medium_count,
                "LOW": low_count,
            },
            "category_counts": [
                {"category": row["category"], "count": row["cnt"]} for row in cat_rows
            ],
            "recent_scans": recent,
        }
