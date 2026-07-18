"""Providers Manager menu."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
from utils.helpers import edit_or_send, answer_cb
from services import providers_service

BACK_MAIN = InlineKeyboardButton("⬅️ Back", callback_data="mm")
BACK_PROV = InlineKeyboardButton("⬅️ Back", callback_data="pr")


def _main_kb() -> InlineKeyboardMarkup:
    providers = providers_service.all_providers()
    default_id = providers_service.get_default_id()
    rows = []
    for p in providers:
        star = "⭐ " if p["id"] == default_id else ""
        rows.append([InlineKeyboardButton(f"{star}{p['name']}", callback_data=f"pr_vw:{p['id']}")])
    rows.append([InlineKeyboardButton("➕ Add Provider", callback_data="pr_add")])
    rows.append([BACK_MAIN])
    return InlineKeyboardMarkup(rows)


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    providers = providers_service.all_providers()
    default = providers_service.get_default()
    text = (
        "⚙️ *Providers Manager*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"Total: `{len(providers)}` · Default: `{default['name']}`\n\n"
        "_⭐ = default provider_"
    )
    await edit_or_send(update, text, _main_kb())


async def show_provider(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    await answer_cb(update)
    p = providers_service.get_provider(pid)
    if not p:
        await answer_cb(update, "Provider not found", alert=True)
        return
    default_id = providers_service.get_default_id()
    is_default = pid == default_id
    is_builtin = pid == "builtin-anthropic"

    text = (
        f"⚙️ *{p['name']}*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"🔗 URL: `{p['base_url']}`\n"
        f"🤖 Model: `{p['default_model']}`\n"
        f"🌡 Temp: `{p.get('temperature', 0.7)}`\n"
        f"📏 Max tokens: `{p.get('max_tokens', 4096)}`\n"
        f"{'⭐ Default provider' if is_default else ''}"
    )

    rows = []
    if not is_default:
        rows.append([InlineKeyboardButton("⭐ Set as Default", callback_data=f"pr_sd:{pid}")])
    rows.append([InlineKeyboardButton("🔄 Refresh Models", callback_data=f"pr_rm:{pid}")])
    rows.append([InlineKeyboardButton("✅ Validate", callback_data=f"pr_vl:{pid}")])
    if not is_builtin:
        rows.append([InlineKeyboardButton("✏️ Edit", callback_data=f"pr_ed:{pid}"),
                     InlineKeyboardButton("🗑 Delete", callback_data=f"pr_dl:{pid}")])
    rows.append([BACK_PROV])
    await edit_or_send(update, text, InlineKeyboardMarkup(rows))


async def set_default(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    await answer_cb(update)
    providers_service.set_default(pid)
    p = providers_service.get_provider(pid)
    await answer_cb(update, f"⭐ Default set to {p['name']}")
    await show(update, context)


async def refresh_models(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    await answer_cb(update, "🔄 Fetching models…")
    p = providers_service.get_provider(pid)
    if not p:
        return
    models = await providers_service.fetch_models(p)
    context.user_data[f"models_{pid}"] = models

    if not models:
        text = f"⚙️ *{p['name']}* — Models\n\n_Could not auto-fetch. Enter model name manually._"
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ Set model manually", callback_data=f"pr_sm:{pid}")],
            [InlineKeyboardButton("⬅️ Back", callback_data=f"pr_vw:{pid}")],
        ])
    else:
        rows = []
        for m in models[:20]:
            rows.append([InlineKeyboardButton(m, callback_data=f"pr_cm:{pid}:{m[:40]}")])
        rows.append([InlineKeyboardButton("✏️ Manual input", callback_data=f"pr_sm:{pid}")])
        rows.append([InlineKeyboardButton("⬅️ Back", callback_data=f"pr_vw:{pid}")])
        text = f"⚙️ *{p['name']}* — Select Model"
        kb = InlineKeyboardMarkup(rows)

    await edit_or_send(update, text, kb)


async def choose_model(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str, model: str):
    await answer_cb(update)
    providers_service.update_provider(pid, default_model=model)
    await answer_cb(update, f"✅ Model set to {model}")
    await show_provider(update, context, pid)


async def prompt_manual_model(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    await answer_cb(update)
    context.user_data["awaiting"] = f"model_name:{pid}"
    text = "✏️ *Set Model*\n\nType the model name and send it:"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data=f"pr_vw:{pid}")]])
    await edit_or_send(update, text, kb)


async def validate_provider(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    await answer_cb(update, "🔄 Validating…")
    p = providers_service.get_provider(pid)
    if not p:
        return
    ok, msg = await providers_service.validate_provider(p)
    await answer_cb(update, msg, alert=True)


async def delete_provider(update: Update, context: ContextTypes.DEFAULT_TYPE, pid: str):
    await answer_cb(update)
    p = providers_service.get_provider(pid)
    name = p["name"] if p else pid
    providers_service.delete_provider(pid)
    await answer_cb(update, f"🗑 Deleted: {name}")
    await show(update, context)


# ── Add Provider flow (multi-step via user_data) ──────────────────────────

FORM_FIELDS = ["name", "base_url", "api_key", "model", "temperature", "max_tokens"]
FORM_PROMPTS = {
    "name":        "Provider name (e.g. OpenRouter, Groq):",
    "base_url":    "Base URL:\n(e.g. `https://openrouter.ai/api` or `https://api.groq.com/openai`)",
    "api_key":     "API Key:",
    "model":       "Default model name:",
    "temperature": "Temperature (0.0 – 1.0, default 0.7):",
    "max_tokens":  "Max tokens (default 4096):",
}


async def prompt_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    context.user_data["awaiting"] = "pr_form"
    context.user_data["pr_form"] = {}
    context.user_data["pr_field"] = "name"
    text = f"➕ *New Provider* — Step 1/{len(FORM_FIELDS)}\n\n{FORM_PROMPTS['name']}"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="pr")]])
    await edit_or_send(update, text, kb)


async def handle_form_step(update: Update, context: ContextTypes.DEFAULT_TYPE, value: str):
    field = context.user_data.get("pr_field")
    form  = context.user_data.setdefault("pr_form", {})
    form[field] = value

    idx = FORM_FIELDS.index(field)
    if idx + 1 < len(FORM_FIELDS):
        next_field = FORM_FIELDS[idx + 1]
        context.user_data["pr_field"] = next_field
        step = idx + 2
        text = f"➕ *New Provider* — Step {step}/{len(FORM_FIELDS)}\n\n{FORM_PROMPTS[next_field]}"
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="pr")]])
        await update.message.reply_text(
            text, reply_markup=kb, parse_mode="Markdown",
            disable_web_page_preview=True,
        )
    else:
        # All fields collected — save
        context.user_data.pop("awaiting", None)
        context.user_data.pop("pr_field", None)
        context.user_data.pop("pr_form", None)
        try:
            p = providers_service.add_provider(
                name=form.get("name", "Custom"),
                base_url=form.get("base_url", ""),
                api_key=form.get("api_key", ""),
                model=form.get("model", ""),
                headers={},
                temperature=float(form.get("temperature", 0.7)),
                max_tokens=int(form.get("max_tokens", 4096)),
            )
            await update.message.reply_text(
                f"✅ Provider *{p['name']}* saved!",
                parse_mode="Markdown",
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {e}")
