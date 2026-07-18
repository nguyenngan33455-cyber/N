"""AI call dispatcher — supports Anthropic + OpenAI-compatible providers."""
import asyncio
from anthropic import Anthropic
from openai import OpenAI
from services import providers_service, skills_service, logs_service

_histories: dict[int, list[dict]] = {}

BASE_SYSTEM = """You are OpenHands AI — a powerful AI coding agent by All Hands AI.
You can write code in any language, debug, design systems, automate tasks, and review code.
Always provide complete, runnable code with comments. Use markdown formatting.
Answer in the language the user writes in."""


def get_history(uid: int) -> list[dict]:
    return _histories.setdefault(uid, [])


def clear_history(uid: int):
    _histories[uid] = []


def add_message(uid: int, role: str, content: str):
    get_history(uid).append({"role": role, "content": content})
    if len(_histories[uid]) > 40:
        _histories[uid] = _histories[uid][-40:]


async def chat(uid: int, user_text: str) -> str:
    provider = providers_service.get_default()
    skills_ctx = skills_service.load_all_as_context()
    system = BASE_SYSTEM
    if skills_ctx.strip():
        system += f"\n\n## Loaded Skills\n{skills_ctx}"

    add_message(uid, "user", user_text)
    history = get_history(uid)[-20:]

    try:
        if provider.get("type") == "anthropic":
            result = await _call_anthropic(provider, system, history)
        else:
            result = await _call_openai(provider, system, history)
        add_message(uid, "assistant", result)
        logs_service.add("INFO", "ai", f"Response ({len(result)} chars) via {provider['name']}")
        return result
    except Exception as e:
        err_str = str(e)
        logs_service.add("ERROR", "ai", err_str[:300])
        # Detect HTML error page (wrong URL or auth failure)
        if err_str.strip().startswith("<!") or "<html" in err_str[:200].lower():
            raise RuntimeError(
                f"Provider '{provider['name']}' returned an HTML page instead of JSON.\n"
                f"Check: base URL ({provider.get('base_url','?')}) and API key.\n"
                f"Tip: switch to 'Anthropic (built-in)' via ⚙️ Providers → Set Default."
            )
        raise


def _call_anthropic_sync(provider: dict, system: str, history: list[dict]) -> str:
    client = Anthropic(api_key=provider["api_key"])
    resp = client.messages.create(
        model=provider["default_model"],
        max_tokens=provider.get("max_tokens", 4096),
        system=system,
        messages=history,
    )
    return resp.content[0].text


def _call_openai_sync(provider: dict, system: str, history: list[dict]) -> str:
    base = provider["base_url"].rstrip("/")
    # Avoid double /v1 if user already included it
    if not base.endswith("/v1"):
        base = base + "/v1"
    client = OpenAI(
        api_key=provider["api_key"],
        base_url=base,
        default_headers=provider.get("headers", {}),
    )
    messages = [{"role": "system", "content": system}] + history
    resp = client.chat.completions.create(
        model=provider["default_model"],
        messages=messages,
        max_tokens=provider.get("max_tokens", 4096),
        temperature=provider.get("temperature", 0.7),
    )
    return resp.choices[0].message.content


async def _call_anthropic(provider, system, history) -> str:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, lambda: _call_anthropic_sync(provider, system, history))


async def _call_openai(provider, system, history) -> str:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, lambda: _call_openai_sync(provider, system, history))
