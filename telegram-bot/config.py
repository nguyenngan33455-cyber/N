"""Global config and constants."""
import os

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
SKILLS_DIR = os.path.join(BASE_DIR, "skills")
AGENTS_DIR = os.path.join(BASE_DIR, "agents")

DEFAULT_WORKSPACE = os.path.join(os.path.dirname(BASE_DIR), "")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(SKILLS_DIR, exist_ok=True)

AGENT_TYPES = ["Planner", "Coder", "Analyzer", "Builder", "Research", "Translator"]

PROVIDERS_FILE = os.path.join(DATA_DIR, "providers.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
AGENTS_FILE = os.path.join(DATA_DIR, "agents.json")
LOGS_FILE = os.path.join(DATA_DIR, "logs.json")

MAX_MESSAGE_LEN = 4096
MAX_CAPTION_LEN = 1024

# Callback prefixes
CB_MAIN   = "mm"
CB_SKILLS = "sk"
CB_PROV   = "pr"
CB_AGENTS = "ag"
CB_WS     = "ws"
CB_LOGS   = "lg"
CB_SETT   = "st"
CB_BACK   = "back"
CB_CANCEL = "cancel"
