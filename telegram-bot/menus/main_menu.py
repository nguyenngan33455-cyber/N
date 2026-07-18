"""Main dashboard menu."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
from utils.helpers import edit_or_send
from services import providers_service, agents_service, settings_service


def build_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🧠 Skills",    callback_data="sk"),
            InlineKeyboardButton("⚙️ Providers", callback_data="pr"),
        ],
        [
            InlineKeyboardButton("🤖 Agents",    callback_data="ag"),
            InlineKeyboardButton("📂 Workspace", callback_data="ws"),
        ],
        [
            InlineKeyboardButton("📜 Logs",      callback_data="lg"),
            InlineKeyboardButton("🛠 Settings",  callback_data="st"),
        ],
    ])


def build_text() -> str:
    provider = providers_service.get_default()
    agents   = agents_service.get_all()
    running  = sum(1 for a in agents.values() if a.get("status") == "running")
    sett     = settings_service.load()
    ws       = sett.get("workspace_path", "—")

    return (
        "🤖 *OpenHands AI Agent*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"📡 *Provider:*  `{provider['name']}`\n"
        f"🧬 *Model:*     `{provider['default_model']}`\n"
        f"📁 *Workspace:* `{ws}`\n"
        f"🔄 *Running:*   `{running}` agent(s)\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "_Select a module below_"
    )


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
    await edit_or_send(update, build_text(), build_keyboard())
