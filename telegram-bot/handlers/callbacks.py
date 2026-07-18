"""Central callback_query router."""
from telegram import Update
from telegram.ext import ContextTypes
from menus import main_menu, skills_menu, providers_menu, agents_menu, workspace_menu, logs_menu, settings_menu
from utils.helpers import answer_cb


async def route(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data  = query.data or ""

    # ── Main Menu ───────────────────────────────────────────────
    if data == "mm":
        await main_menu.show(update, context); return

    # ── Skills ──────────────────────────────────────────────────
    if data == "sk":
        await skills_menu.show(update, context); return
    if data == "sk_ls":
        await skills_menu.show_list(update, context); return
    if data == "sk_add":
        await skills_menu.prompt_add(update, context); return
    if data == "sk_rl":
        await skills_menu.reload_skills(update, context); return
    if data.startswith("sk_vw:"):
        await skills_menu.show_skill(update, context, int(data.split(":")[1])); return
    if data.startswith("sk_dl:"):
        await skills_menu.delete_skill(update, context, int(data.split(":")[1])); return

    # ── Providers ────────────────────────────────────────────────
    if data == "pr":
        await providers_menu.show(update, context); return
    if data == "pr_add":
        await providers_menu.prompt_add(update, context); return
    if data.startswith("pr_vw:"):
        await providers_menu.show_provider(update, context, data.split(":", 1)[1]); return
    if data.startswith("pr_sd:"):
        await providers_menu.set_default(update, context, data.split(":", 1)[1]); return
    if data.startswith("pr_rm:"):
        await providers_menu.refresh_models(update, context, data.split(":", 1)[1]); return
    if data.startswith("pr_cm:"):
        _, pid, model = data.split(":", 2)
        await providers_menu.choose_model(update, context, pid, model); return
    if data.startswith("pr_sm:"):
        await providers_menu.prompt_manual_model(update, context, data.split(":", 1)[1]); return
    if data.startswith("pr_vl:"):
        await providers_menu.validate_provider(update, context, data.split(":", 1)[1]); return
    if data.startswith("pr_dl:"):
        await providers_menu.delete_provider(update, context, data.split(":", 1)[1]); return
    if data.startswith("pr_ed:"):
        await answer_cb(update, "Edit via form — coming soon", alert=True); return

    # ── Agents ───────────────────────────────────────────────────
    if data == "ag":
        await agents_menu.show(update, context); return
    if data.startswith("ag_vw:"):
        await agents_menu.show_agent(update, context, data.split(":", 1)[1]); return
    if data.startswith("ag_sp:"):
        await agents_menu.stop_agent(update, context, data.split(":", 1)[1]); return
    if data.startswith("ag_rs:"):
        await agents_menu.restart_agent(update, context, data.split(":", 1)[1]); return
    if data.startswith("ag_at:"):
        await agents_menu.prompt_assign(update, context, data.split(":", 1)[1]); return
    if data.startswith("ag_lg:"):
        await agents_menu.show_logs(update, context, data.split(":", 1)[1]); return

    # ── Workspace ────────────────────────────────────────────────
    if data == "ws":
        await workspace_menu.show(update, context); return
    if data == "ws_up":
        await workspace_menu.go_up(update, context); return
    if data.startswith("ws_cd:"):
        await workspace_menu.open_folder(update, context, int(data.split(":")[1])); return
    if data.startswith("ws_rd:"):
        await workspace_menu.read_file(update, context, int(data.split(":")[1])); return
    if data.startswith("ws_dl:"):
        await workspace_menu.download_file(update, context, int(data.split(":")[1])); return
    if data.startswith("ws_rm:"):
        _, kind, idx = data.split(":")
        await workspace_menu.delete_entry(update, context, kind, int(idx)); return
    if data == "ws_cr":
        await workspace_menu.prompt_create(update, context); return

    # ── Logs ─────────────────────────────────────────────────────
    if data == "lg":
        await logs_menu.show(update, context); return
    if data == "lg_rf":
        level = context.user_data.get("lg_level", "")
        await logs_menu.show(update, context, level); return
    if data.startswith("lg_fl:"):
        await logs_menu.show(update, context, data.split(":", 1)[1]); return
    if data == "lg_cl":
        await logs_menu.clear_logs(update, context); return
    if data == "lg_ex":
        await logs_menu.export_logs(update, context); return

    # ── Settings ─────────────────────────────────────────────────
    if data == "st":
        await settings_menu.show(update, context); return
    if data.startswith("st_tg:"):
        await settings_menu.toggle(update, context, data.split(":", 1)[1]); return
    if data.startswith("st_ed:"):
        await settings_menu.prompt_edit(update, context, data.split(":", 1)[1]); return
    if data == "st_dp":
        await settings_menu.pick_default_provider(update, context); return
    if data.startswith("st_sdp:"):
        await settings_menu.set_default_provider(update, context, data.split(":", 1)[1]); return
    if data == "st_da":
        await settings_menu.pick_default_agent(update, context); return
    if data.startswith("st_sda:"):
        await settings_menu.set_default_agent(update, context, data.split(":", 1)[1]); return

    # ── Fallback ─────────────────────────────────────────────────
    await answer_cb(update, f"Unknown action: {data}", alert=True)
