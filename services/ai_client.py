import logging
from pathlib import Path
from typing import Optional

from openai import AsyncOpenAI, OpenAIError

from config import GROK_API_KEY

logger = logging.getLogger(__name__)

GROK_BASE_URL = "https://api.x.ai/v1"
GROK_MODEL = "grok-3-mini"
REQUEST_TIMEOUT_SECONDS = 30.0

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"

_client: Optional[AsyncOpenAI] = (
    AsyncOpenAI(api_key=GROK_API_KEY, base_url=GROK_BASE_URL, timeout=REQUEST_TIMEOUT_SECONDS)
    if GROK_API_KEY
    else None
)


class GrokUnavailableError(RuntimeError):
    """Raised when ask_grok() is called without a configured GROK_API_KEY."""


def load_prompt(filename: str) -> str:
    return (PROMPTS_DIR / filename).read_text(encoding="utf-8").strip()


async def ask_grok(prompt: str, system: Optional[str] = None, model: str = GROK_MODEL) -> str:
    """Send a prompt to Grok (xAI, OpenAI-compatible API) and return the reply text.

    Raises GrokUnavailableError if GROK_API_KEY isn't configured, so callers
    can degrade gracefully instead of crashing a Telegram handler.
    """
    if _client is None:
        raise GrokUnavailableError(
            "GROK_API_KEY is not set. Add it to .env to enable AI-powered agents."
        )

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    try:
        response = await _client.chat.completions.create(model=model, messages=messages)
    except OpenAIError as exc:
        logger.error("Grok request failed: %s", exc)
        raise

    return response.choices[0].message.content.strip()
