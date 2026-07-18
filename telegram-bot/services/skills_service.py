"""Skills CRUD — .md / .txt files in SKILLS_DIR."""
import os
from config import SKILLS_DIR

os.makedirs(SKILLS_DIR, exist_ok=True)

ALLOWED_EXT = {".md", ".txt"}


def list_skills() -> list[str]:
    """Return sorted list of skill filenames."""
    try:
        return sorted(
            f for f in os.listdir(SKILLS_DIR)
            if os.path.splitext(f)[1].lower() in ALLOWED_EXT
        )
    except Exception:
        return []


def read_skill(name: str) -> str:
    path = os.path.join(SKILLS_DIR, name)
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_skill(name: str, content: str):
    path = os.path.join(SKILLS_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def delete_skill(name: str) -> bool:
    path = os.path.join(SKILLS_DIR, name)
    if os.path.exists(path):
        os.remove(path)
        return True
    return False


def load_all_as_context() -> str:
    """Return all skills concatenated as system context."""
    parts = []
    for name in list_skills():
        content = read_skill(name)
        if content.strip():
            parts.append(f"### Skill: {name}\n{content}")
    return "\n\n---\n\n".join(parts)
