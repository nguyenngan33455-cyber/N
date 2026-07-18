"""Text message + document handler."""
import os
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction
from utils.helpers import split_message, answer_cb
from services import ai_service, skills_service, agents_service, workspace_service
from menus import main_menu, providers_menu, skills_menu, settings_menu
from config import SKILLS_DIR


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text     = update.message.text.strip()
    awaiting = context.user_data.get("awaiting", "")

    # ── Multi-step form dispatch ─────────────────────────────────

    if awaiting == "pr_form":
        await providers_menu.handle_form_step(update, context, text)
        return

    if awaiting.startswith("agent_task:"):
        name = awaiting.split(":", 1)[1]
        context.user_data.pop("awaiting", None)
        agents_service.start_agent(name, text)
        agents_service.log_agent(name, f"Task: {text}")
        await update.message.reply_text(
            f"✅ Task assigned to *{name}*:\n`{text}`",
            parse_mode="Markdown",
        )
        return

    if awaiting.startswith("model_name:"):
        pid = awaiting.split(":", 1)[1]
        context.user_data.pop("awaiting", None)
        from services import providers_service
        providers_service.update_provider(pid, default_model=text)
        await update.message.reply_text(f"✅ Model set to `{text}`", parse_mode="Markdown")
        return

    if awaiting.startswith("sett_val:"):
        key = awaiting.split(":", 1)[1]
        context.user_data.pop("awaiting", None)
        from services import settings_service
        try:
            val = int(text) if text.isdigit() else text
            settings_service.set_value(key, val)
            await update.message.reply_text(f"✅ `{key}` set to `{val}`", parse_mode="Markdown")
        except Exception as e:
            await update.message.reply_text(f"❌ {e}")
        return

    if awaiting == "ws_filename":
        context.user_data.pop("awaiting", None)
        context.user_data["awaiting"] = f"ws_content:{text}"
        await update.message.reply_text(
            f"📝 Creating `{text}`\n\nNow send the file content:",
            parse_mode="Markdown"
        )
        return

    if awaiting.startswith("ws_content:"):
        filename = awaiting.split(":", 1)[1]
        context.user_data.pop("awaiting", None)
        path = os.path.join(
            context.user_data.get("ws_path", workspace_service.workspace_root()),
            filename
        )
        workspace_service.write_file(path, text)
        await update.message.reply_text(f"✅ Created `{filename}`", parse_mode="Markdown")
        return

    # ── Normal AI chat ───────────────────────────────────────────
    await context.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)
    try:
        response = await ai_service.chat(update.effective_user.id, text)
        for part in split_message(response):
            try:
                await update.message.reply_text(part, parse_mode="Markdown")
            except Exception:
                await update.message.reply_text(part)
    except Exception as e:
        err = str(e)
        # Truncate error to 500 chars to avoid Telegram 4096-char limit
        if len(err) > 500:
            err = err[:500] + "…"
        # Escape backticks to avoid Markdown parse errors
        err = err.replace("`", "'")
        try:
            await update.message.reply_text(f"❌ Error: `{err}`", parse_mode="Markdown")
        except Exception:
            await update.message.reply_text(f"❌ Error: {err}")


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle file uploads — skills upload or workspace upload."""
    doc      = update.message.document
    awaiting = context.user_data.get("awaiting", "")

    # Skill upload
    if awaiting == "skill_file":
        context.user_data.pop("awaiting", None)
        name = doc.file_name
        ext  = os.path.splitext(name)[1].lower()
        if ext not in {".md", ".txt"}:
            await update.message.reply_text(
                f"❌ Unsupported format `{ext}`. Only `.md` and `.txt` are allowed."
            )
            return
        file = await doc.get_file()
        content_bytes = await file.download_as_bytearray()
        skills_service.write_skill(name, content_bytes.decode("utf-8", errors="replace"))
        await update.message.reply_text(
            f"✅ Skill *{name}* installed!\n\n_Reload skills to activate._",
            parse_mode="Markdown"
        )
        return

    # Workspace upload
    path = context.user_data.get("ws_path", workspace_service.workspace_root())
    dest = os.path.join(path, doc.file_name)
    file = await doc.get_file()
    content_bytes = await file.download_as_bytearray()
    workspace_service.write_file(dest, content_bytes.decode("utf-8", errors="replace"))
    await update.message.reply_text(
        f"📂 Uploaded `{doc.file_name}` to workspace.",
        parse_mode="Markdown"
    )
