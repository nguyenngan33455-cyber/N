"""Workspace file browser & operations."""
import os, shutil
from services import settings_service


def workspace_root() -> str:
    return settings_service.get("workspace_path") or os.path.expanduser("~")


def safe_path(rel: str) -> str:
    root = workspace_root()
    full = os.path.normpath(os.path.join(root, rel))
    if not full.startswith(root):
        return root
    return full


def list_dir(path: str) -> tuple[list[str], list[str]]:
    """Return (folders, files) sorted."""
    try:
        entries = os.listdir(path)
    except PermissionError:
        return [], []
    folders = sorted(e for e in entries if os.path.isdir(os.path.join(path, e)) and not e.startswith("."))
    files   = sorted(e for e in entries if os.path.isfile(os.path.join(path, e)) and not e.startswith("."))
    return folders, files


def read_file(path: str, max_bytes: int = 8000) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            content = f.read(max_bytes)
        if os.path.getsize(path) > max_bytes:
            content += f"\n\n… (truncated, file is {os.path.getsize(path):,} bytes)"
        return content
    except Exception as e:
        return f"Error reading file: {e}"


def write_file(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def delete_path(path: str) -> bool:
    try:
        if os.path.isdir(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
        return True
    except Exception:
        return False


def rename_path(src: str, new_name: str) -> bool:
    dest = os.path.join(os.path.dirname(src), new_name)
    try:
        os.rename(src, dest)
        return True
    except Exception:
        return False


def file_size(path: str) -> str:
    try:
        sz = os.path.getsize(path)
        if sz < 1024:
            return f"{sz} B"
        elif sz < 1024**2:
            return f"{sz/1024:.1f} KB"
        return f"{sz/1024**2:.1f} MB"
    except Exception:
        return "?"


def rel_path(full: str) -> str:
    root = workspace_root()
    try:
        return os.path.relpath(full, root)
    except Exception:
        return full
