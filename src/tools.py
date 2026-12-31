import os
import sqlite3
from datetime import datetime, date
from typing import Dict, Any
import requests

DB_PATH = os.path.join("logs", "nabeeh_reminders.db")


def init_db() -> None:
    os.makedirs("logs", exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT,
                category TEXT,
                priority TEXT,
                deadline_date TEXT,
                summary TEXT,
                created_at TEXT
            )
            """
        )


def calculate_days_remaining(deadline_str: str) -> Dict[str, Any]:
    """يحسب عدد الأيام المتبقية لموعد نهائي بصيغة YYYY-MM-DD"""
    try:
        target = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        delta = (target - date.today()).days
        return {
            "tool": "calculate_days_remaining",
            "deadline": deadline_str,
            "days_remaining": delta,
            "is_overdue": delta < 0,
        }
    except ValueError:
        return {
            "tool": "calculate_days_remaining",
            "deadline": deadline_str,
            "error": "صيغة التاريخ غير صالحة، المطلوب YYYY-MM-DD",
        }


def save_reminder_to_db(
    subject: str, category: str, priority: str, deadline_date: str, summary: str
) -> Dict[str, Any]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """
            INSERT INTO reminders (subject, category, priority, deadline_date, summary, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (subject, category, priority, deadline_date, summary, datetime.utcnow().isoformat()),
        )
        reminder_id = cur.lastrowid
    return {"tool": "save_reminder_to_db", "status": "saved", "reminder_id": reminder_id}


def send_n8n_webhook(payload: Dict[str, Any]) -> Dict[str, Any]:
    webhook_url = os.getenv("N8N_WEBHOOK_URL", "").strip()
    if not webhook_url:
        return {
            "tool": "send_n8n_webhook",
            "status": "skipped",
            "reason": "N8N_WEBHOOK_URL غير مضبوط في ملف .env",
        }
    try:
        resp = requests.post(webhook_url, json=payload, timeout=5)
        return {
            "tool": "send_n8n_webhook",
            "status": "sent" if resp.ok else "failed",
            "http_status": resp.status_code,
        }
    except Exception as exc:
        return {"tool": "send_n8n_webhook", "status": "error", "error": str(exc)}
