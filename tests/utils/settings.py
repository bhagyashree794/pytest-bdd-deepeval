"""Per-application environment settings read from the git-ignored .env file. Values are never printed or logged.

Each application has its own settings and loader, so a test run only needs the variables of the applications it runs.
"""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


def _require(*names: str) -> None:
    load_dotenv(ROOT / ".env")
    missing = [n for n in names if not os.getenv(n)]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")


@dataclass(frozen=True)
class FinancialDemoSettings:
    chat_url: str
    bot_url: str


def load_financial_demo_settings() -> FinancialDemoSettings:
    """No login: the chat page (a local file or URL) and the Rasa bot server it talks to."""
    _require("FIN_DEMO_CHAT_URL", "FIN_DEMO_BOT_URL")
    return FinancialDemoSettings(
        chat_url=os.environ["FIN_DEMO_CHAT_URL"],
        bot_url=os.environ["FIN_DEMO_BOT_URL"].rstrip("/"),
    )
