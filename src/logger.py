import json
import os
import time
from datetime import datetime, timezone
from typing import Any, Dict, Optional

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "execution.jsonl")


def ensure_log_dir() -> None:
    os.makedirs(LOG_DIR, exist_ok=True)


def log_event(
    event_type: str,
    agent: str,
    message: str,
    metadata: Optional[Dict[str, Any]] = None,
    duration_ms: Optional[float] = None,
    level: str = "INFO",
) -> str:
    """يسجل حدثاً بصيغة JSON Lines داخل logs/execution.jsonl"""
    ensure_log_dir()
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "event_type": event_type,
        "agent": agent,
        "message": message,
        "duration_ms": round(duration_ms, 2) if duration_ms is not None else None,
        "metadata": metadata or {},
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return f"[{entry['level']}] {agent}: {message}"


class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        self.elapsed_ms = 0.0
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.elapsed_ms = (time.perf_counter() - self.start) * 1000.0
        return False
