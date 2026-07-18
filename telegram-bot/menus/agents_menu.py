"""Agents Manager menu."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
from utils.helpers import edit_or_send, answer_cb, truncate
from services import agents_service

BACK = InlineKeyboardButton("⬅️ Back", callback_data="mm")
BACK_AG = InlineKeyboardButton("⬅️ Back", callback_data="ag")


def _main_kb() -> InlineKeyboardMarkup:
    agents = agents_service.get_all()
    rows = []
    for name, info in agents.items():
        icon = agents_service.status_icon(info.get("status", "idle"))
        rows.append([InlineKeyboardButton(f"{icon} {name}", callback_data=f"ag_vw:{name}")])
    rows.append([BACK])
    return InlineKeyboardMarkup(rows)


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    agents = agents_service.get_all()
    running = sum(1 for a in agents.values() if a.get("status") == "running")
    text = (
        "🤖 *Agents Manager*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"Total: `{len(agents)}` · Running: `{running}`\n\n"
        "🟢 Running · ⚪ Idle · 🔴 Stopped"
    )
    await edit_or_send(update, text, _main_kb())


async def show_agent(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
    await answer_cb(update)
    info = agents_service.get_agent(name)
    if not info:
        await answer_cb(update, "Agent not found", alert=True)
        return

    status  = info.get("status", "idle")
    task    = info.get("task") or "—"
    prog    = info.get("progress", 0)
    runtime = agents_service.get_runtime(name)

    bar_filled = int(prog / 10)
    bar = "█" * bar_filled + "░" * (10 - bar_filled)

    text = (
        f"🤖 *Agent: {name}*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"Status:   {agents_service.status_icon(status)} `{status}`\n"
        f"Task:     `{truncate(task, 60)}`\n"
        f"Progress: `[{bar}] {prog}%`\n"
        f"Runtime:  `{runtime}`"
    )

    rows = []
    if status != "running":
        rows.append([InlineKeyboardButton("▶️ Start", callback_data=f"ag_at:{name}")])
    else:
        rows.append([
            InlineKeyboardButton("⏹ Stop", callback_data=f"ag_sp:{name}"),
            InlineKeyboardButton("🔄 Restart", callback_data=f"ag_rs:{name}"),
        ])
    rows.append([InlineKeyboardButton("📋 Assign Task", callback_data=f"ag_at:{name}")])
    rows.append([InlineKeyboardButton("📜 View Logs", callback_data=f"ag_lg:{name}")])
    rows.append([BACK_AG])
    await edit_or_send(update, text, InlineKeyboardMarkup(rows))


async def stop_agent(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
    await answer_cb(update)
    agents_service.stop_agent(name)
    await answer_cb(update, f"⏹ {name} stopped")
    await show_agent(update, context, name)


async def restart_agent(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
    await answer_cb(update)
    agents_service.restart_agent(name)
    await answer_cb(update, f"🔄 {name} restarted")
    await show_agent(update, context, name)


async def prompt_assign(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
    await answer_cb(update)
    context.user_data["awaiting"] = f"agent_task:{name}"
    text = (
        f"🤖 *Assign Task to {name}*\n\n"
        "Describe what this agent should do:"
    )
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data=f"ag_vw:{name}")]])
    await edit_or_send(update, text, kb)


async def show_logs(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str):
    await answer_cb(update)
    info = agents_service.get_agent(name)
    logs = (info or {}).get("logs", [])
    if not logs:
        log_text = "_No logs yet._"
    else:
        log_text = "\n".join(f"`{l}`" for l in logs[-20:])
    text = f"📜 *{name} Logs*\n\n{log_text}"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data=f"ag_vw:{name}")]])
    await edit_or_send(update, text, kb)
