"""
OpenHands AI Agent — Telegram Bot
Full AI Agent Control Center
"""
import logging
import sys
import os

# Ensure telegram-bot/ is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)

from config import TELEGRAM_TOKEN
from handlers.callbacks import route
from handlers.messages import handle_text, handle_document
from menus import main_menu
from services import logs_service

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def cmd_start(update: Update, context):
    logs_service.add("INFO", "bot", f"User {update.effective_user.id} started bot")
    await main_menu.show(update, context)


async def cmd_menu(update: Update, context):
    await main_menu.show(update, context)


def main():
    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN is not set!")
        sys.exit(1)

    logger.info("🚀 Starting OpenHands Telegram Bot (AI Agent Control Center)…")

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("menu",  cmd_menu))

    # Inline keyboard callbacks
    app.add_handler(CallbackQueryHandler(route))

    # Messages
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("✅ Bot ready — polling…")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
