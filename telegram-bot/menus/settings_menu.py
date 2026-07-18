"""Settings menu."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
from utils.helpers import edit_or_send, answer_cb
from services import settings_service, providers_service, agents_service

BACK = InlineKeyboardButton("⬅️ Back", callback_data="mm")
BACK_ST = InlineKeyboardButton("⬅️ Back", callback_data="st")

BOOL_SETTINGS = {
    "debug_mode":      "🐛 Debug Mode",
    "shell_access":    "🖥 Shell Access",
    "browser_access":  "🌐 Browser Access",
    "python_access":   "🐍 Python Access",
}
TEXT_SETTINGS = {
    "workspace_path":  "📁 Workspace Path",
    "skill_folder":    "🧠 Skill Folder",
    "max_concurrent_agents": "🔢 Max Concurrent Agents",
}


def _bool_icon(val: bool) -> str:
    return "✅" if val else "❌"


def _main_kb(sett: dict) -> InlineKeyboardMarkup:
    rows = []
    # Bool toggles
    for key, label in BOOL_SETTINGS.items():
        val = sett.get(key, False)
        rows.append([InlineKeyboardButton(
            f"{_bool_icon(val)} {label}",
            callback_data=f"st_tg:{key}"
        )])
    # Text inputs
    for key, label in TEXT_SETTINGS.items():
        rows.append([InlineKeyboardButton(f"✏️ {label}", callback_data=f"st_ed:{key}")])
    # Provider/Agent selectors
    rows.append([InlineKeyboardButton("⚙️ Default Provider", callback_data="st_dp")])
    rows.append([InlineKeyboardButton("🤖 Default Agent",    callback_data="st_da")])
    rows.append([BACK])
    return InlineKeyboardMarkup(rows)


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    sett = settings_service.load()
    def_prov = providers_service.get_provider(sett.get("default_provider", "")) or providers_service.get_default()
    text = (
        "🛠 *Settings*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"⚙️ Provider:  `{def_prov['name']}`\n"
        f"🤖 Agent:    `{sett.get('default_agent', 'Coder')}`\n"
        f"📁 Workspace: `{sett.get('workspace_path', '—')}`\n"
        f"🐛 Debug:    `{sett.get('debug_mode', False)}`\n"
        f"🖥 Shell:    `{sett.get('shell_access', True)}`\n"
        f"🐍 Python:   `{sett.get('python_access', True)}`\n"
        f"🔢 Max agents: `{sett.get('max_concurrent_agents', 3)}`"
    )
    await edit_or_send(update, text, _main_kb(sett))


async def toggle(update: Update, context: ContextTypes.DEFAULT_TYPE, key: str):
    await answer_cb(update)
    sett = settings_service.load()
    sett[key] = not sett.get(key, False)
    settings_service.save(sett)
    await show(update, context)


async def prompt_edit(update: Update, context: ContextTypes.DEFAULT_TYPE, key: str):
    await answer_cb(update)
    label = TEXT_SETTINGS.get(key, key)
    current = settings_service.get(key)
    context.user_data["awaiting"] = f"sett_val:{key}"
    text = f"✏️ *{label}*\n\nCurrent: `{current}`\n\nSend new value:"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="st")]])
    await edit_or_send(update, text, kb)


async def pick_default_provider(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    providers = providers_service.all_providers()
    default_id = providers_service.get_default_id()
    rows = [
        [InlineKeyboardButton(
            ("⭐ " if p["id"] == default_id else "") + p["name"],
            callback_data=f"st_sdp:{p['id']}"
        )]
        for p in providers
    ]
    rows.append([BACK_ST])
    await edit_or_send(update, "⚙️ *Select Default Provider*", InlineKeyboardMarkup(rows))


async def set_default_provider(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    await answer_cb(update)
    providers_service.set_default(pid)
    settings_service.set_value("default_provider", pid)
    await show(update, context)


async def pick_default_agent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    from config import AGENT_TYPES
    current = settings_service.get("default_agent")
    rows = [
        [InlineKeyboardButton(
            ("✅ " if a == current else "") + a,
            callback_data=f"st_sda:{a}"
        )]
        for a in AGENT_TYPES
    ]
    rows.append([BACK_ST])
    await edit_or_send(update, "🤖 *Select Default Agent*", InlineKeyboardMarkup(rows))


async def set_default_agent(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
    await answer_cb(update)
    settings_service.set_value("default_agent", name)
    await show(update, context)
