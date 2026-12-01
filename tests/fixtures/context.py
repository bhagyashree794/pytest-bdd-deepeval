"""Browser context selection per application.

Every feature file carries one application tag, @app_<name> (for example @app_financial_demo).
The context fixture asks for the fixture "app_<name>_context_args" defined in that application's fixture module
and creates a new private context with those arguments (for example base URL and in-memory login state).
Applications without login return no extra arguments.
"""
import pytest
from playwright.sync_api import BrowserContext

from pytest_playwright.pytest_playwright import CreateContextCallback

VIEWPORT = {"width": 1366, "height": 768}
APP_TAG_PREFIX = "app_"


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    """Arguments shared by every application. Application-specific ones (base URL, login state) come from the app tag."""
    return {**browser_context_args, "viewport": VIEWPORT}


@pytest.fixture
def context(new_context: CreateContextCallback, request: pytest.FixtureRequest) -> BrowserContext:
    """A new private context per test, built with the arguments of the scenario's @app_ tag."""
    app_tags = sorted({m.name for m in request.node.iter_markers() if m.name.startswith(APP_TAG_PREFIX)})
    if len(app_tags) > 1:
        raise LookupError(f"The scenario has more than one application tag: {', '.join(app_tags)}")
    app_args = request.getfixturevalue(f"{app_tags[0]}_context_args") if app_tags else {}
    return new_context(**app_args)
