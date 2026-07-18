"""Common Telegram helpers."""
from telegram import Update, InlineKeyboardMarkup, Message
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from telegram.error import BadRequest
import logging

logger = logging.getLogger(__name__)


async def edit_or_send(
    update: Update,
    text: str,
    keyboard: InlineKeyboardMarkup | None = None,
    parse_mode: str = ParseMode.MARKDOWN,
) -> Message:
    """Edit the existing message if possible, else send new one."""
    query = update.callback_query
    if query:
        try:
            return await query.edit_message_text(
                text=text,
                reply_markup=keyboard,
                parse_mode=parse_mode,
            )
        except BadRequest as e:
            if "not modified" not in str(e).lower():
                logger.warning(f"edit_message_text failed: {e}")
            return query.message
    return await update.message.reply_text(
        text=text,
        reply_markup=keyboard,
        parse_mode=parse_mode,
    )


def truncate(text: str, max_len: int = 200) -> str:
    return text[:max_len] + "…" if len(text) > max_len else text


def split_message(text: str, max_length: int = 4096) -> list[str]:
    if len(text) <= max_length:
        return [text]
    parts = []
    while text:
        if len(text) <= max_length:
            parts.append(text)
            break
        cut = text[:max_length].rfind("\n")
        if cut == -1:
            cut = max_length
        parts.append(text[:cut])
        text = text[cut:].lstrip("\n")
    return parts


async def answer_cb(update: Update, text: str = "", alert: bool = False):
    if update.callback_query:
        await update.callback_query.answer(text, show_alert=alert)
