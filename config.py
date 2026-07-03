import logging
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)

logger = logging.getLogger(__name__)


def get_required_env_variable(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise EnvironmentError(
            f"Missing required environment variable: {name}. "
            "Add it to .env or export it in your environment."
        )
    return value


def get_optional_env_variable(name: str) -> str | None:
    value = os.getenv(name)
    if not value:
        logger.warning(
            "%s is not set. Features that depend on it will be unavailable.", name
        )
        return None
    return value


TELEGRAM_TOKEN = get_required_env_variable("TELEGRAM_TOKEN")

SUPABASE_URL = get_optional_env_variable("SUPABASE_URL")
SUPABASE_KEY = get_optional_env_variable("SUPABASE_KEY")
OPENAI_API_KEY = get_optional_env_variable("OPENAI_API_KEY")
CLAUDE_API_KEY = get_optional_env_variable("CLAUDE_API_KEY")
GROK_API_KEY = get_optional_env_variable("GROK_API_KEY")

SUPABASE_ENABLED = bool(SUPABASE_URL and SUPABASE_KEY)

DEFAULT_BUSINESS_CATEGORIES = [
    "barbershops",
    "beauty salons",
    "massage studios",
    "restaurants",
    "car rental",
]
