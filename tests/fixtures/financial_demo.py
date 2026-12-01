"""Financial Demo (@app_financial_demo): local chat page backed by a Rasa bot server. No login."""
from collections.abc import Iterator
from dataclasses import dataclass, field
from decimal import Decimal

import pytest
from playwright.sync_api import Page, Playwright, Request

from tests.pages.financial_demo.bot_api import FinancialAssistantBotApi
from tests.pages.financial_demo.chat_page import FinancialAssistantChatPage, HeldRequests
from tests.utils.financial_demo_text import FinancialDemoTexts
from tests.utils.settings import FinancialDemoSettings, load_financial_demo_settings
from tests.utils.testdata import load_testdata

BOT_STATUS_TIMEOUT_MS = 5_000
TESTDATA_SHEET = "FinancialDemo"
TC_MARKER_PREFIX = "TC_"


@pytest.fixture(scope="session")
def financial_demo_settings() -> FinancialDemoSettings:
    return load_financial_demo_settings()


@pytest.fixture(scope="session")
def financial_demo_bot_ready(playwright: Playwright, financial_demo_settings: FinancialDemoSettings) -> None:
    """Fail fast with a clear message when the Rasa server is not running (start it with start.ps1).

    pytest caches a session-fixture failure, so the check runs once and is never retried in a loop.
    """
    request = playwright.request.new_context()
    try:
        status_url = f"{financial_demo_settings.bot_url}/status"
        try:
            response = request.get(status_url, timeout=BOT_STATUS_TIMEOUT_MS)
        except Exception as error:
            raise RuntimeError(f"The Rasa bot server is not reachable at {status_url}. Start it with start.ps1.") from error
        if not response.ok:
            raise RuntimeError(f"The Rasa bot server at {status_url} answered HTTP {response.status}.")
    finally:
        request.dispose()


@pytest.fixture(scope="session")
def app_financial_demo_context_args(financial_demo_bot_ready: None) -> dict:
    """No login and no base URL: the chat page is opened by its full URL."""
    return {}


@pytest.fixture
def chat_page(page: Page, financial_demo_settings: FinancialDemoSettings) -> FinancialAssistantChatPage:
    return FinancialAssistantChatPage(page, financial_demo_settings.chat_url, financial_demo_settings.bot_url)


@pytest.fixture
def bot_api(
    playwright: Playwright, financial_demo_settings: FinancialDemoSettings, financial_demo_bot_ready: None
) -> Iterator[FinancialAssistantBotApi]:
    """Direct access to the bot webhook for API-level cases. A new request context per test, disposed afterwards."""
    request = playwright.request.new_context()
    yield FinancialAssistantBotApi(request, financial_demo_settings.bot_url)
    request.dispose()


@pytest.fixture(scope="session")
def fd_texts() -> FinancialDemoTexts:
    """Customer phrasings, approved reply templates and chat labels (FinancialDemoText sheet)."""
    return FinancialDemoTexts()


@pytest.fixture
def fd_testdata(request: pytest.FixtureRequest) -> dict[str, str]:
    """The FinancialDemo row of the scenario, found through its @TC_FD_nnn tag (TC_FD_001 -> TC-FD-001)."""
    tc_tags = sorted({m.name for m in request.node.iter_markers() if m.name.startswith(TC_MARKER_PREFIX)})
    if len(tc_tags) != 1:
        raise LookupError(f"Expected exactly one @TC_ tag on the scenario, found {tc_tags or 'none'}")
    return load_testdata(TESTDATA_SHEET, tc_tags[0].replace("_", "-"))


@dataclass
class ApiSender:
    """A synthetic sender talking to the bot webhook directly, with the values read from its replies."""

    sender_id: str
    replies: list[dict] = field(default_factory=list)
    balance: Decimal | None = None
    recipients: list[str] = field(default_factory=list)


@dataclass
class ChatState:
    """What a scenario has seen and chosen so far. One instance per test, shared by its steps."""

    replies: list[str] = field(default_factory=list)
    history: list[str] = field(default_factory=list)
    balance: Decimal | None = None
    recipients: list[str] = field(default_factory=list)
    cards: dict[str, Decimal] = field(default_factory=dict)
    recipient: str | None = None
    amount: Decimal | None = None
    card: str | None = None
    keyword: str | None = None
    vendor: str | None = None
    current_task: str | None = None
    other_task: str | None = None
    prompts: list[str] = field(default_factory=list)
    recorded_requests: list[Request] = field(default_factory=list)
    held: HeldRequests | None = None
    earlier_values: dict[str, object] = field(default_factory=dict)
    api_senders: dict[str, ApiSender] = field(default_factory=dict)


@pytest.fixture
def chat_state() -> ChatState:
    return ChatState()
