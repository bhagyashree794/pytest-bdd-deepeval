import pytest
from playwright.sync_api import BrowserContext, Page

from tests.pages.common.cookie_banner import accept_cookies_whenever_shown
from tests.pages.development.sessions_page import DevelopmentSessionsPage
from tests.pages.workspace.workspace_page import WorkspacePage


@pytest.fixture
def page(context: BrowserContext) -> Page:
    """Replaces the pytest-playwright page so the Cookie Preferences banner is accepted whenever it appears."""
    new_page = context.new_page()
    accept_cookies_whenever_shown(new_page)
    return new_page


@pytest.fixture
def workspace_page(page: Page) -> WorkspacePage:
    return WorkspacePage(page)


@pytest.fixture
def sessions_page(page: Page) -> DevelopmentSessionsPage:
    return DevelopmentSessionsPage(page)
