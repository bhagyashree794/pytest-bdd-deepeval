import re

from playwright.sync_api import expect
from pytest_bdd import given, parsers, then, when

from tests.pages.development.sessions_page import DevelopmentSessionsPage
from tests.utils.testdata import SessionsData


def _require(value: object, name: str, data: SessionsData) -> None:
    """Fail when a data-driven step has no test data, so no assertion can pass vacuously."""
    assert value, f"Test data {name} is empty for {data.tc_id}"


@then("the sessions panel offers search, new session, show archived and repositories controls")
def panel_controls(sessions_page: DevelopmentSessionsPage) -> None:
    expect(sessions_page.search_box).to_be_visible()
    expect(sessions_page.new_session_button).to_be_visible()
    expect(sessions_page.show_archived_button).to_be_visible()
    expect(sessions_page.repositories_button).to_be_visible()


@then("more than one session is listed")
def several_sessions(sessions_page: DevelopmentSessionsPage) -> None:
    expect(sessions_page.rows.nth(1)).to_be_visible()


@then("each test data session is listed as its own entry")
def each_listed_once(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.expected_titles, "Expected Titles", sessions_data)
    for title in sessions_data.expected_titles:
        expect(sessions_page.row(title)).to_have_count(1)


@then("no session title is listed more than once")
def no_duplicate_titles(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.expected_titles, "Expected Titles", sessions_data)
    for title in sessions_data.expected_titles:
        expect(sessions_page.row(title)).to_be_visible()
    titles = sessions_page.listed_titles()
    duplicates = sorted({title for title in titles if titles.count(title) > 1})
    assert not duplicates, f"Titles listed more than once: {duplicates}"


@then("the sessions list shows the test data sessions")
def list_shows_test_data_sessions(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.expected_titles, "Expected Titles", sessions_data)
    for title in sessions_data.expected_titles:
        expect(sessions_page.row(title)).to_be_visible()


@then("the test data excluded sessions are not listed")
def excluded_not_listed(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.absent_titles, "Absent Titles", sessions_data)
    for title in sessions_data.absent_titles:
        expect(sessions_page.row(title)).to_have_count(0)


@then("every listed session title contains the test data search text")
def every_title_matches_search(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.search_text, "Search Text", sessions_data)
    _require(sessions_data.expected_titles, "Expected Titles", sessions_data)
    for title in sessions_data.expected_titles:
        expect(sessions_page.row(title)).to_be_visible()
    needle = sessions_data.search_text.casefold()
    titles = sessions_page.listed_titles()
    mismatched = [title for title in titles if needle not in title.casefold()]
    assert titles and not mismatched, f"Listed titles not containing the search text: {mismatched}"


@then("no session is listed")
def nothing_listed(sessions_page: DevelopmentSessionsPage) -> None:
    expect(sessions_page.rows).to_have_count(0)


@then("each test data session shows its expected state")
def each_shows_expected_state(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.expected_titles, "Expected Titles", sessions_data)
    _require(sessions_data.expected_state, "Expected State", sessions_data)
    for title in sessions_data.expected_titles:
        expect(sessions_page.row(title)).to_be_visible()
        expect(sessions_page.row_state(title)).to_have_text(sessions_data.expected_state)


# --- archive (only the approved archive test session) ---


@given("the archive test session is in the default sessions list", target_fixture="archive_title")
def archive_session_in_default_list(
    archive_test_session: str, sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData
) -> str:
    _require(sessions_data.session_title, "Session Title", sessions_data)
    assert sessions_data.session_title == archive_test_session
    expect(sessions_page.row(archive_test_session)).to_be_visible()
    return archive_test_session


@given("the states of the test data sessions are noted", target_fixture="noted_states")
def note_states(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> dict[str, str]:
    _require(sessions_data.expected_titles, "Expected Titles", sessions_data)
    for title in sessions_data.expected_titles:
        expect(sessions_page.row(title)).to_be_visible()
        expect(sessions_page.row_state(title)).to_have_text(re.compile(r"\S"))
    return {title: sessions_page.row_state(title).inner_text() for title in sessions_data.expected_titles}


@when("the user archives the archive test session")
def archive_session(sessions_page: DevelopmentSessionsPage, archive_title: str) -> None:
    sessions_page.archive_session(archive_title)


@when("the user opens the archived sessions view")
def open_archived_view(sessions_page: DevelopmentSessionsPage) -> None:
    sessions_page.open_archived_view()


@when("the user unarchives the archive test session")
def unarchive_session(sessions_page: DevelopmentSessionsPage, archive_title: str) -> None:
    sessions_page.unarchive_session(archive_title)


@when("the user returns to the default sessions list")
def return_to_default_list(sessions_page: DevelopmentSessionsPage) -> None:
    sessions_page.return_to_default_view()


@then("the test data sessions are listed with their noted states")
def noted_states_unchanged(sessions_page: DevelopmentSessionsPage, noted_states: dict[str, str]) -> None:
    assert noted_states, "No session states were noted"
    for title, state in noted_states.items():
        expect(sessions_page.row(title)).to_be_visible()
        expect(sessions_page.row_state(title)).to_have_text(state)


@then("the archive test session is in the default sessions list")
def archive_session_listed(sessions_page: DevelopmentSessionsPage, archive_title: str) -> None:
    expect(sessions_page.row(archive_title)).to_be_visible()


@then("the archive test session is not in the default sessions list")
def archive_session_not_listed(sessions_page: DevelopmentSessionsPage, archive_title: str) -> None:
    expect(sessions_page.row(archive_title)).to_have_count(0)


@then("the archive test session is listed in the archived sessions view")
def archive_session_in_archived_view(sessions_page: DevelopmentSessionsPage, archive_title: str) -> None:
    expect(sessions_page.row(archive_title)).to_be_visible()


@given("the archive test session shows its expected state")
@then("the archive test session shows its expected state")
def archive_session_state(
    sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData, archive_title: str
) -> None:
    _require(sessions_data.expected_state, "Expected State", sessions_data)
    expect(sessions_page.row_state(archive_title)).to_have_text(sessions_data.expected_state)


# --- filter tabs ---


@then("the filter tabs All, Mine and Shared are present")
def filter_tabs_present(sessions_page: DevelopmentSessionsPage) -> None:
    for name in ("All", "Mine", "Shared"):
        expect(sessions_page.tab(name)).to_be_visible()


@when(parsers.parse('the user selects the "{name}" tab'))
def select_tab(sessions_page: DevelopmentSessionsPage, name: str) -> None:
    sessions_page.select_tab(name)


@then(parsers.parse('the "{name}" tab is selected'))
def tab_selected(sessions_page: DevelopmentSessionsPage, name: str) -> None:
    expect(sessions_page.tab(name)).to_have_attribute("aria-selected", "true")


@then("the sessions list shows sessions or an empty state without an error")
def list_or_empty_state(sessions_page: DevelopmentSessionsPage) -> None:
    expect(sessions_page.heading).to_be_visible()
    expect(sessions_page.search_box).to_be_visible()
    expect(sessions_page.alerts).to_have_count(0)


# --- open a session / sharing ---


@when("the user opens the test data session", target_fixture="opened_title")
def open_test_data_session(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> str:
    _require(sessions_data.session_title, "Session Title", sessions_data)
    sessions_page.open_session(sessions_data.session_title)
    return sessions_data.session_title


@then("the session heading shows the test data session title")
def session_heading(sessions_page: DevelopmentSessionsPage, opened_title: str) -> None:
    expect(sessions_page.session_heading(opened_title)).to_be_visible()


@then("the session sharing state is the test data sharing state")
def sharing_state(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.sharing_state, "Sharing State", sessions_data)
    expect(sessions_page.sharing_indicator(sessions_data.sharing_state)).to_be_visible()


@then("the sessions list is still displayed")
def list_still_displayed(sessions_page: DevelopmentSessionsPage) -> None:
    expect(sessions_page.search_box).to_be_visible()
    expect(sessions_page.rows.first).to_be_visible()


# --- search ---


@when("the user searches the sessions list for the test data search text")
def search(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.search_text, "Search Text", sessions_data)
    sessions_page.search_for(sessions_data.search_text)


@when("the user clears the search box")
def clear_search(sessions_page: DevelopmentSessionsPage) -> None:
    sessions_page.clear_search()


@then("the search box is empty")
def search_box_empty(sessions_page: DevelopmentSessionsPage) -> None:
    expect(sessions_page.search_box).to_have_value("")


# --- refresh and grouping ---


@when("the user refreshes the session list")
def refresh(sessions_page: DevelopmentSessionsPage) -> None:
    sessions_page.refresh_list()


@then("the user is still on the Development page")
def still_on_development(sessions_page: DevelopmentSessionsPage) -> None:
    expect(sessions_page.heading).to_be_visible()
    expect(sessions_page.current_page()).to_have_url(sessions_page.development_url)


@then("the test data group heading is displayed")
def group_heading_displayed(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.group_heading, "Group Heading", sessions_data)
    expect(sessions_page.group_heading(sessions_data.group_heading)).to_be_visible()


@then("the test data sessions are listed under the test data group heading")
def sessions_under_group(sessions_page: DevelopmentSessionsPage, sessions_data: SessionsData) -> None:
    _require(sessions_data.expected_titles, "Expected Titles", sessions_data)
    _require(sessions_data.group_heading, "Group Heading", sessions_data)
    for title in sessions_data.expected_titles:
        expect(sessions_page.row_in_group(sessions_data.group_heading, title)).to_be_visible()
