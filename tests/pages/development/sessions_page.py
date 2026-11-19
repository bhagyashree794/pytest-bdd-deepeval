import re
from contextlib import suppress

from playwright.sync_api import Locator, Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

# The only session tests may archive (business-approval.md, 2026-11-19). Any other title is refused.
APPROVED_ARCHIVE_TITLE = "Define Task Scope and Objectives"
ARCHIVED_LIST_TIMEOUT_MS = 10_000


class DevelopmentSessionsPage:
    """Development page: Sessions list panel (left) and the opened session (right). View-only helpers plus archive."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.loading_spinner = page.get_by_text("Loading development tools")
        self.development_url = re.compile(r"/development$")
        self.heading = page.get_by_role("heading", name="Development", level=1, exact=True)
        self.search_box = page.get_by_role("textbox", name="Search...")
        self.new_session_button = page.get_by_role("button", name="New Session")
        self.show_archived_button = page.get_by_role("button", name="Show archived")
        self.hide_archived_button = page.get_by_role("button", name=re.compile(r"^Hide archived"))
        self.repositories_button = page.get_by_role("button", name="Repositories")
        self.refresh_button = page.get_by_role("button", name="Refresh session list")
        self.rows = page.get_by_test_id("session-row")
        self.alerts = page.get_by_role("alert")

    def current_page(self) -> Page:
        """The Playwright page, for URL assertions in Then steps."""
        return self.page

    def wait_until_loaded(self) -> None:
        self.loading_spinner.wait_for(state="hidden")
        self.heading.wait_for()
        self.search_box.wait_for()

    def reload(self) -> None:
        """Reload the Development page of the current project (drops the archived view)."""
        self.page.reload()
        self.wait_until_loaded()

    def row(self, title: str) -> Locator:
        return self.rows.filter(has=self.page.get_by_text(title, exact=True))

    def row_state(self, title: str) -> Locator:
        return self.row(title).get_by_test_id("session-row-state")

    def group(self, heading: str) -> Locator:
        return self.page.get_by_role("group", name=heading, exact=True)

    def group_heading(self, heading: str) -> Locator:
        return self.page.get_by_role("heading", name=heading, level=3, exact=True)

    def row_in_group(self, heading: str, title: str) -> Locator:
        return self.group(heading).get_by_test_id("session-row").filter(has=self.page.get_by_text(title, exact=True))

    def listed_titles(self) -> list[str]:
        # The row title is the only <span> carrying a title attribute; no role or test id exists for it.
        return [text.strip() for text in self.rows.locator("span[title]").all_inner_texts()]

    def tab(self, name: str) -> Locator:
        return self.page.get_by_role("tab", name=name, exact=True)

    def select_tab(self, name: str) -> None:
        self.tab(name).click()
        self.loading_spinner.wait_for(state="hidden")  # the page can briefly show its loader again

    def search_for(self, text: str) -> None:
        self.search_box.fill(text)

    def clear_search(self) -> None:
        self.search_box.clear()

    def refresh_list(self) -> None:
        self.refresh_button.click()

    def open_session(self, title: str) -> None:
        self.row(title).click()

    def session_heading(self, title: str) -> Locator:
        return self.page.get_by_role("heading", name=title, level=2, exact=True)

    def sharing_indicator(self, state: str) -> Locator:
        return self.page.get_by_role("button", name=f"Sharing: {state}.")

    def archive_session(self, title: str) -> None:
        if title != APPROVED_ARCHIVE_TITLE:
            raise ValueError("Only the approved archive test session may be archived")
        self.row_action(title, "Archive session").click()
        self.row(title).wait_for(state="hidden")

    def unarchive_session(self, title: str) -> None:
        self.row_action(title, "Unarchive session").click()
        self.row(title).wait_for(state="hidden")

    def row_action(self, title: str, action: str) -> Locator:
        # The row action button is a sibling of the row button inside a wrapper without role or test id.
        return self.row(title).locator("xpath=..").get_by_role("button", name=action)

    def open_archived_view(self) -> None:
        if not self.hide_archived_button.is_visible():
            self.show_archived_button.click()
        self.hide_archived_button.wait_for()

    def return_to_default_view(self) -> None:
        self.hide_archived_button.click()
        self.show_archived_button.wait_for()

    def in_archived_view(self) -> bool:
        return self.hide_archived_button.is_visible()

    def _wait_for_archived_list(self) -> None:
        """Wait until the archived list is rendered: its first row carries the 'Archived' state label.

        Rows of the default list never show that label, so this cannot be satisfied by stale rows.
        An archived view with no rows at all is left after the bounded wait (nothing can be archived then).
        """
        first_state = self.rows.first.get_by_test_id("session-row-state")
        with suppress(PlaywrightTimeoutError):
            first_state.filter(has_text="Archived").wait_for(timeout=ARCHIVED_LIST_TIMEOUT_MS)

    def is_listed_in_default_view(self, title: str) -> bool:
        """Wait (bounded) for the row to appear in the default list and report whether it did."""
        with suppress(PlaywrightTimeoutError):
            self.row(title).wait_for(timeout=ARCHIVED_LIST_TIMEOUT_MS)
        return self.row(title).is_visible()

    def restore_if_archived(self, title: str) -> bool:
        """Unarchive the approved session when it sits in the archived view. Returns True when a restore was needed."""
        if title != APPROVED_ARCHIVE_TITLE:
            raise ValueError("Only the approved archive test session may be restored")
        self.open_archived_view()
        self._wait_for_archived_list()
        restored = self.row(title).count() > 0
        if restored:
            self.unarchive_session(title)
        self.return_to_default_view()
        return restored
