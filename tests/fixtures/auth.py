import pytest
from playwright.sync_api import Browser

from tests.pages.common.cookie_banner import accept_cookies_whenever_shown
from tests.pages.login.kyxo_login_page import KyxoLoginPage
from tests.utils.settings import Settings, load_settings

VIEWPORT = {"width": 1366, "height": 768}


@pytest.fixture(scope="session")
def settings() -> Settings:
    return load_settings()


@pytest.fixture(scope="session")
def signed_in_state(browser: Browser, settings: Settings) -> dict:
    """Sign in once in a private context and keep the storage state in memory only (never written to disk).

    A failure here is cached by pytest for the whole session, so sign-in is never retried in a loop.
    """
    context = browser.new_context(viewport=VIEWPORT, base_url=settings.base_url)
    try:
        page = context.new_page()
        accept_cookies_whenever_shown(page)
        KyxoLoginPage(page, settings.base_url).sign_in_with_microsoft(settings.email, settings.password)
        return context.storage_state()
    finally:
        context.close()


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict, settings: Settings, signed_in_state: dict) -> dict:
    """Every test gets a NEW private context created from the in-memory signed-in state."""
    return {
        **browser_context_args,
        "viewport": VIEWPORT,
        "base_url": settings.base_url,
        "storage_state": signed_in_state,
    }
