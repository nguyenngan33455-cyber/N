"""Settings persistence."""
import json, os
from config import SETTINGS_FILE, SKILLS_DIR, BASE_DIR

DEFAULTS = {
    "default_provider": "",
    "default_agent": "Coder",
    "debug_mode": False,
    "max_concurrent_agents": 3,
    "workspace_path": os.path.join(os.path.dirname(BASE_DIR), ""),
    "skill_folder": SKILLS_DIR,
    "shell_access": True,
    "browser_access": False,
    "python_access": True,
}


def load() -> dict:
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        for k, v in DEFAULTS.items():
            data.setdefault(k, v)
        return data
    return dict(DEFAULTS)


def save(settings: dict):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)


def get(key: str):
    return load().get(key, DEFAULTS.get(key))


def set_value(key: str, value):
    s = load()
    s[key] = value
    save(s)
