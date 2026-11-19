from playwright.sync_api import expect
from pytest_bdd import given

from tests.pages.development.sessions_page import DevelopmentSessionsPage
from tests.pages.workspace.workspace_page import WorkspacePage
from tests.utils.settings import Settings


@given("the user is signed in to Kyxo with the test account")
def signed_in(workspace_page: WorkspacePage) -> None:
    # Sign-in happens once per test session (fixture signed_in_state); each scenario starts in a new private context.
    workspace_page.open_workspaces()


@given("the user opens the Development page of the test project")
def open_development(workspace_page: WorkspacePage, sessions_page: DevelopmentSessionsPage, settings: Settings) -> None:
    workspace_page.select_project_if_prompted(settings.project, settings.workspace)
    workspace_page.open_development()
    sessions_page.wait_until_loaded()
    expect(sessions_page.heading).to_be_visible()
