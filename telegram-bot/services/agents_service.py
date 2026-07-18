"""Agent state management."""
import json, os, time, asyncio
from config import AGENTS_FILE, AGENT_TYPES

_running: dict[str, asyncio.Task] = {}


def _load() -> dict:
    if os.path.exists(AGENTS_FILE):
        with open(AGENTS_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {
        name: {
            "status": "idle",
            "task": None,
            "progress": 0,
            "runtime": 0,
            "logs": [],
            "started_at": None,
        }
        for name in AGENT_TYPES
    }


def _save(data: dict):
    with open(AGENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_all() -> dict:
    return _load()


def get_agent(name: str) -> dict | None:
    return _load().get(name)


def _update(name: str, **kwargs):
    data = _load()
    if name in data:
        data[name].update(kwargs)
        _save(data)


def start_agent(name: str, task_desc: str):
    data = _load()
    if name not in data:
        data[name] = {"status": "idle", "task": None, "progress": 0, "runtime": 0, "logs": [], "started_at": None}
    data[name].update({
        "status": "running",
        "task": task_desc,
        "progress": 0,
        "started_at": time.time(),
        "logs": [f"[START] Agent {name} started: {task_desc}"],
    })
    _save(data)


def stop_agent(name: str):
    if name in _running:
        _running[name].cancel()
        del _running[name]
    _update(name, status="stopped", progress=0)


def restart_agent(name: str):
    data = _load()
    if name in data:
        task = data[name].get("task")
        stop_agent(name)
        if task:
            start_agent(name, task)


def log_agent(name: str, msg: str):
    data = _load()
    if name in data:
        data[name].setdefault("logs", []).append(msg)
        data[name]["logs"] = data[name]["logs"][-100:]
        _save(data)


def get_runtime(name: str) -> str:
    agent = get_agent(name)
    if not agent or not agent.get("started_at"):
        return "—"
    secs = int(time.time() - agent["started_at"])
    if secs < 60:
        return f"{secs}s"
    return f"{secs//60}m {secs%60}s"


def status_icon(status: str) -> str:
    return {"running": "🟢", "idle": "⚪", "stopped": "🔴", "error": "❌"}.get(status, "⚪")
