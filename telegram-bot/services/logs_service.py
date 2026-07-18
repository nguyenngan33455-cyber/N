"""In-memory + persisted structured logs."""
import json, os, time
from config import LOGS_FILE

LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]
_logs: list[dict] = []


def _load():
    global _logs
    if not _logs and os.path.exists(LOGS_FILE):
        try:
            with open(LOGS_FILE, encoding="utf-8") as f:
                _logs = json.load(f)
        except Exception:
            _logs = []


def _persist():
    with open(LOGS_FILE, "w", encoding="utf-8") as f:
        json.dump(_logs[-500:], f, indent=2, ensure_ascii=False)


def add(level: str, category: str, message: str):
    _load()
    entry = {
        "ts": time.strftime("%H:%M:%S"),
        "level": level.upper(),
        "category": category,
        "msg": message,
    }
    _logs.append(entry)
    if len(_logs) > 500:
        _logs.pop(0)
    _persist()


def get_logs(level: str = "", category: str = "", search: str = "", limit: int = 50) -> list[dict]:
    _load()
    out = _logs[-limit * 3:]
    if level:
        out = [e for e in out if e["level"] == level.upper()]
    if category:
        out = [e for e in out if e.get("category", "").lower() == category.lower()]
    if search:
        out = [e for e in out if search.lower() in e["msg"].lower()]
    return out[-limit:]


def clear():
    global _logs
    _logs = []
    _persist()


def export_text(limit: int = 200) -> str:
    entries = get_logs(limit=limit)
    if not entries:
        return "No logs."
    return "\n".join(f"[{e['ts']}] {e['level']:7} {e['category']}: {e['msg']}" for e in entries)


def categories() -> list[str]:
    _load()
    return sorted({e.get("category", "general") for e in _logs})
