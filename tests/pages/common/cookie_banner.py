from contextlib import suppress

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

HANDLER_CLICK_TIMEOUT_MS = 3_000


def accept_cookies_whenever_shown(page: Page) -> None:
    """The Cookie Preferences banner can appear at any time; accept it (business decision) so it never blocks a step.

    The banner can vanish (for example on navigation) between detection and click, so a missed click is not an error.
    """
    accept_all = page.get_by_role("button", name="Accept All")

    def accept() -> None:
        with suppress(PlaywrightTimeoutError):
            accept_all.click(timeout=HANDLER_CLICK_TIMEOUT_MS)

    page.add_locator_handler(accept_all, accept)
