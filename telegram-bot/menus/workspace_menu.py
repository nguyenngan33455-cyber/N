"""Workspace file browser."""
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
from utils.helpers import edit_or_send, answer_cb, truncate
from services import workspace_service

BACK_WS   = InlineKeyboardButton("⬅️ Back", callback_data="ws")
BACK_MAIN = InlineKeyboardButton("⬅️ Back", callback_data="mm")


def _get_current(context: ContextTypes.DEFAULT_TYPE) -> str:
    return context.user_data.get("ws_path", workspace_service.workspace_root())


def _set_current(context: ContextTypes.DEFAULT_TYPE, path: str):
    context.user_data["ws_path"] = path


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    path = _get_current(context)
    _set_current(context, path)
    await _render_dir(update, context, path)


async def _render_dir(update: Update, context: ContextTypes.DEFAULT_TYPE, path: str):
    folders, files = workspace_service.list_dir(path)
    root = workspace_service.workspace_root()
    rel  = workspace_service.rel_path(path)
    at_root = os.path.normpath(path) == os.path.normpath(root)

    total = len(folders) + len(files)
    text = (
        f"📂 *Workspace*\n"
        f"`{rel or '/'}`\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"📁 {len(folders)} folders · 📄 {len(files)} files"
    )

    # Store listing in user_data for index-based callbacks
    context.user_data["ws_folders"] = folders
    context.user_data["ws_files"]   = files

    rows = []
    if not at_root:
        rows.append([InlineKeyboardButton("⬆️ Go Up", callback_data="ws_up")])

    for i, name in enumerate(folders[:10]):
        rows.append([InlineKeyboardButton(f"📁 {name}/", callback_data=f"ws_cd:{i}")])
    for i, name in enumerate(files[:10]):
        sz = workspace_service.file_size(os.path.join(path, name))
        rows.append([
            InlineKeyboardButton(f"📄 {name} ({sz})", callback_data=f"ws_rd:{i}"),
            InlineKeyboardButton("⬇️", callback_data=f"ws_dl:{i}"),
            InlineKeyboardButton("🗑", callback_data=f"ws_rm:f:{i}"),
        ])
    if total > 20:
        rows.append([InlineKeyboardButton(f"… {total - 20} more items", callback_data="ws_more")])

    rows.append([
        InlineKeyboardButton("📝 Create File", callback_data="ws_cr"),
        BACK_MAIN,
    ])
    await edit_or_send(update, text, InlineKeyboardMarkup(rows))


async def go_up(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    path = _get_current(context)
    parent = os.path.dirname(path)
    root = workspace_service.workspace_root()
    if os.path.normpath(parent) >= os.path.normpath(root):
        _set_current(context, parent)
    await _render_dir(update, context, _get_current(context))


async def open_folder(update: Update, context: ContextTypes.DEFAULT_TYPE, idx: int):
    await answer_cb(update)
    folders = context.user_data.get("ws_folders", [])
    if idx >= len(folders):
        return
    path = _get_current(context)
    new_path = os.path.join(path, folders[idx])
    _set_current(context, new_path)
    await _render_dir(update, context, new_path)


async def read_file(update: Update, context: ContextTypes.DEFAULT_TYPE, idx: int):
    await answer_cb(update)
    files = context.user_data.get("ws_files", [])
    if idx >= len(files):
        return
    path = os.path.join(_get_current(context), files[idx])
    content = workspace_service.read_file(path)
    preview = truncate(content, 2000)
    text = f"📄 *{files[idx]}*\n\n```\n{preview}\n```"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("⬇️ Download", callback_data=f"ws_dl:{idx}")],
        [InlineKeyboardButton("🗑 Delete", callback_data=f"ws_rm:f:{idx}")],
        [InlineKeyboardButton("⬅️ Back", callback_data="ws")],
    ])
    await edit_or_send(update, text, kb)


async def download_file(update: Update, context: ContextTypes.DEFAULT_TYPE, idx: int):
    await answer_cb(update)
    files = context.user_data.get("ws_files", [])
    if idx >= len(files):
        return
    path = os.path.join(_get_current(context), files[idx])
    try:
        with open(path, "rb") as f:
            data = f.read()
        if update.callback_query:
            await update.callback_query.message.reply_document(
                document=data, filename=files[idx]
            )
    except Exception as e:
        await answer_cb(update, f"Error: {e}", alert=True)


async def delete_entry(update: Update, context: ContextTypes.DEFAULT_TYPE, kind: str, idx: int):
    await answer_cb(update)
    if kind == "f":
        items = context.user_data.get("ws_files", [])
    else:
        items = context.user_data.get("ws_folders", [])
    if idx >= len(items):
        return
    path = os.path.join(_get_current(context), items[idx])
    workspace_service.delete_path(path)
    await answer_cb(update, f"🗑 Deleted: {items[idx]}")
    await show(update, context)


async def prompt_create(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await answer_cb(update)
    context.user_data["awaiting"] = "ws_filename"
    text = "📝 *Create File*\n\nEnter filename (e.g. `script.py`):"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="ws")]])
    await edit_or_send(update, text, kb)
