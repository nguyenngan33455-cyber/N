"""Logs viewer menu."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
from utils.helpers import edit_or_send, answer_cb, truncate
from services import logs_service

BACK = InlineKeyboardButton("⬅️ Back", callback_data="mm")
LEVELS = ["", "DEBUG", "INFO", "WARNING", "ERROR"]


def _main_kb(active_level: str = "") -> InlineKeyboardMarkup:
    level_btns = [
        InlineKeyboardButton(
            ("✅ " if active_level == lv else "") + (lv or "ALL"),
            callback_data=f"lg_fl:{lv}"
        )
        for lv in LEVELS
    ]
    return InlineKeyboardMarkup([
        level_btns[:3],
        level_btns[3:],
        [
            InlineKeyboardButton("🔄 Refresh",    callback_data="lg_rf"),
            InlineKeyboardButton("📤 Export",     callback_data="lg_ex"),
            InlineKeyboardButton("🗑 Clear",      callback_data="lg_cl"),
        ],
        [BACK],
    ])


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE, level: str = ""):
    await answer_cb(update)
    context.user_data["lg_level"] = level
    entries = logs_service.get_logs(level=level, limit=30)

    if not entries:
        log_text = "_No logs found._"
    else:
        lines = []
        for e in reversed(entries[-20:]):
            icon = {"ERROR": "🔴", "WARNING": "🟡", "INFO": "🟢", "DEBUG": "⚪"}.get(e["level"], "⚪")
            lines.append(f"{icon} `[{e['ts']}]` *{e['category']}*: {truncate(e['msg'], 80)}")
        log_text = "\n".join(lines)

    filter_label = f"Filter: `{level or 'ALL'}`"
    text = (
        f"📜 *Logs* — {filter_label}\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{log_text}"
    )
    await edit_or_send(update, text, _main_kb(level))


async def clear_logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    logs_service.clear()
    await answer_cb(update, "🗑 Logs cleared")
    await show(update, context)


async def export_logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    content = logs_service.export_text(limit=200)
    data = content.encode("utf-8")
    if update.callback_query:
        await update.callback_query.message.reply_document(
            document=data, filename="openhands_logs.txt"
        )
