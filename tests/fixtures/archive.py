import pytest
from playwright.sync_api import expect

from tests.pages.development.sessions_page import APPROVED_ARCHIVE_TITLE, DevelopmentSessionsPage


RESTORE_ATTEMPTS = 3


@pytest.fixture
def archive_test_session(sessions_page: DevelopmentSessionsPage, request: pytest.FixtureRequest):
    """Guards the only session tests may archive.

    Setup restores it first if a previous run left it archived (reported as a warning).
    Teardown restores it whatever the test outcome and verifies it is back in the default list.
    """
    if sessions_page.restore_if_archived(APPROVED_ARCHIVE_TITLE):
        request.node.warn(pytest.PytestWarning("The archive test session was found archived and was restored first"))
    yield APPROVED_ARCHIVE_TITLE
    for _ in range(RESTORE_ATTEMPTS):
        sessions_page.reload()
        sessions_page.restore_if_archived(APPROVED_ARCHIVE_TITLE)
        if sessions_page.is_listed_in_default_view(APPROVED_ARCHIVE_TITLE):
            break
    expect(sessions_page.row(APPROVED_ARCHIVE_TITLE)).to_be_visible()
