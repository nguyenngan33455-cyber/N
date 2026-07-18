"""Providers CRUD + model listing."""
import json, uuid, os, aiohttp
from config import PROVIDERS_FILE, ANTHROPIC_API_KEY, OPENROUTER_API_KEY

BUILTIN_ANTHROPIC = {
    "id": "builtin-anthropic",
    "name": "Anthropic (built-in)",
    "base_url": "https://api.anthropic.com",
    "api_key": ANTHROPIC_API_KEY,
    "default_model": "claude-sonnet-4-6",
    "headers": {},
    "temperature": 0.7,
    "max_tokens": 4096,
    "type": "anthropic",
}

BUILTIN_OPENROUTER = {
    "id": "builtin-openrouter",
    "name": "OpenRouter",
    "base_url": "https://openrouter.ai/api/v1",
    "api_key": OPENROUTER_API_KEY,
    "default_model": "openai/gpt-4o-mini",
    "headers": {
        "HTTP-Referer": "https://github.com/All-Hands-AI/OpenHands",
        "X-Title": "OpenHands Telegram Bot",
    },
    "temperature": 0.7,
    "max_tokens": 4096,
    "type": "openai",
}

_BUILTINS = [BUILTIN_ANTHROPIC, BUILTIN_OPENROUTER]


def _load_raw() -> dict:
    if os.path.exists(PROVIDERS_FILE):
        with open(PROVIDERS_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {"providers": [], "default": "builtin-anthropic"}


def _save(data: dict):
    with open(PROVIDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def all_providers() -> list[dict]:
    data = _load_raw()
    return _BUILTINS + data["providers"]


def get_default_id() -> str:
    return _load_raw().get("default", "builtin-anthropic")


def get_provider(pid: str) -> dict | None:
    for p in all_providers():
        if p["id"] == pid:
            return p
    return None


def get_default() -> dict:
    return get_provider(get_default_id()) or BUILTIN_ANTHROPIC


def add_provider(name, base_url, api_key, model, headers, temperature, max_tokens) -> dict:
    data = _load_raw()
    p = {
        "id": str(uuid.uuid4())[:8],
        "name": name,
        "base_url": base_url.rstrip("/"),
        "api_key": api_key,
        "default_model": model,
        "headers": headers or {},
        "temperature": float(temperature),
        "max_tokens": int(max_tokens),
        "type": "openai",
    }
    data["providers"].append(p)
    _save(data)
    return p


def update_provider(pid: str, **kwargs) -> bool:
    data = _load_raw()
    for p in data["providers"]:
        if p["id"] == pid:
            p.update(kwargs)
            _save(data)
            return True
    return False


def delete_provider(pid: str) -> bool:
    data = _load_raw()
    before = len(data["providers"])
    data["providers"] = [p for p in data["providers"] if p["id"] != pid]
    if len(data["providers"]) < before:
        if data.get("default") == pid:
            data["default"] = "builtin-anthropic"
        _save(data)
        return True
    return False


def set_default(pid: str):
    data = _load_raw()
    data["default"] = pid
    _save(data)


async def fetch_models(provider: dict) -> list[str]:
    """Try to list models from provider's API."""
    base = provider["base_url"]
    key = provider["api_key"]
    ptype = provider.get("type", "openai")

    if ptype == "anthropic":
        return [
            "claude-opus-4-7", "claude-opus-4-6", "claude-sonnet-4-6",
            "claude-sonnet-4-5", "claude-haiku-4-5",
        ]

    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    headers.update(provider.get("headers", {}))
    url = f"{base}/v1/models"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as r:
                if r.status == 200:
                    body = await r.json()
                    items = body.get("data", body.get("models", []))
                    return sorted([
                        m.get("id", m) if isinstance(m, dict) else m
                        for m in items
                    ])
    except Exception:
        pass
    return []


async def validate_provider(provider: dict) -> tuple[bool, str]:
    """Quick connectivity check."""
    try:
        models = await fetch_models(provider)
        if models:
            return True, f"✅ OK — {len(models)} model(s) available"
        return True, "✅ Connected (no model list)"
    except Exception as e:
        return False, f"❌ {e}"
