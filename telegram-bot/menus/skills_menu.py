"""Skills Manager menu."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
from utils.helpers import edit_or_send, answer_cb, truncate
from services import skills_service

BACK = InlineKeyboardButton("⬅️ Back", callback_data="mm")


def _main_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📂 Installed Skills", callback_data="sk_ls")],
        [InlineKeyboardButton("➕ Add Skill (upload file)", callback_data="sk_add")],
        [InlineKeyboardButton("🔄 Reload Skills", callback_data="sk_rl")],
        [BACK],
    ])


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    skills = skills_service.list_skills()
    text = (
        "🧠 *Skills Manager*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"Installed: `{len(skills)}` skill(s)\n\n"
        "_Skills extend the AI with custom domain knowledge._"
    )
    await edit_or_send(update, text, _main_kb())


async def show_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    skills = skills_service.list_skills()
    if not skills:
        text = "🧠 *Skills Manager* — No skills installed yet.\n\nUse ➕ Add Skill to upload a `.md` or `.txt` file."
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("➕ Add Skill", callback_data="sk_add")], [BACK]])
        await edit_or_send(update, text, kb)
        return

    rows = []
    for i, name in enumerate(skills):
        rows.append([
            InlineKeyboardButton(f"📄 {name}", callback_data=f"sk_vw:{i}"),
            InlineKeyboardButton("🗑", callback_data=f"sk_dl:{i}"),
        ])
    rows.append([InlineKeyboardButton("➕ Add Skill", callback_data="sk_add"), BACK])
    text = f"🧠 *Installed Skills* ({len(skills)})\n\nTap a skill to view · 🗑 to delete"
    await edit_or_send(update, text, InlineKeyboardMarkup(rows))


async def show_skill(update: Update, context: ContextTypes.DEFAULT_TYPE, idx: int):
    await answer_cb(update)
    skills = skills_service.list_skills()
    if idx >= len(skills):
        await answer_cb(update, "Skill not found", alert=True)
        return
    name = skills[idx]
    content = skills_service.read_skill(name)
    preview = truncate(content, 600)
    text = f"📄 *{name}*\n\n```\n{preview}\n```"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🗑 Delete", callback_data=f"sk_dl:{idx}")],
        [InlineKeyboardButton("⬅️ Back", callback_data="sk_ls")],
    ])
    await edit_or_send(update, text, kb)


async def delete_skill(update: Update, context: ContextTypes.DEFAULT_TYPE, idx: int):
    await answer_cb(update)
    skills = skills_service.list_skills()
    if idx >= len(skills):
        await answer_cb(update, "Skill not found", alert=True)
        return
    name = skills[idx]
    skills_service.delete_skill(name)
    await answer_cb(update, f"🗑 Deleted: {name}")
    await show_list(update, context)


async def prompt_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    context.user_data["awaiting"] = "skill_file"
    text = (
        "🧠 *Add Skill*\n\n"
        "Upload a `.md` or `.txt` file directly in this chat.\n\n"
        "_The filename will be used as the skill name._"
    )
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="sk")]])
    await edit_or_send(update, text, kb)


async def reload_skills(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    skills = skills_service.list_skills()
    await answer_cb(update, f"🔄 {len(skills)} skill(s) reloaded")
    await show(update, context)
