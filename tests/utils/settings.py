"""Environment settings read from the git-ignored .env file. Values are never printed or logged."""
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    base_url: str
    email: str = field(repr=False)
    password: str = field(repr=False)
    workspace: str
    project: str


def load_settings() -> Settings:
    load_dotenv(ROOT / ".env")
    required = ("KYXO_BASE_URL", "KYXO_USER_EMAIL", "KYXO_USER_PASSWORD", "KYXO_WORKSPACE", "KYXO_PROJECT")
    missing = [n for n in required if not os.getenv(n)]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")
    return Settings(
        base_url=os.environ["KYXO_BASE_URL"].rstrip("/"),
        email=os.environ["KYXO_USER_EMAIL"],
        password=os.environ["KYXO_USER_PASSWORD"],
        workspace=os.environ["KYXO_WORKSPACE"],
        project=os.environ["KYXO_PROJECT"],
    )
