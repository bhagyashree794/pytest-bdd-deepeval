from playwright.sync_api import Locator, Page


class WorkspacePage:
    """Kyxo workspaces landing, the 'Select Workspace & Project' dialog and the main navigation."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.project_dialog = page.get_by_role("dialog", name="Select Workspace & Project")
        self.navigation = page.get_by_role("complementary", name="Main navigation")

    @property
    def development_link(self) -> Locator:
        return self.navigation.get_by_role("link", name="Development", exact=True)

    def open_workspaces(self) -> None:
        self.page.goto("/workspaces")

    def select_project_if_prompted(self, project: str, workspace: str) -> None:
        """Choose the project in the dialog when it is shown; otherwise the project is already selected."""
        self.project_dialog.or_(self.development_link).first.wait_for()
        if not self.project_dialog.is_visible():
            return
        project_button = self.project_dialog.get_by_role("button", name=f"Open project {project}")
        if workspace and not project_button.is_visible():
            self.project_dialog.get_by_role("button", name=f"Expand {workspace}").click()
        project_button.click()
        self.project_dialog.wait_for(state="hidden")

    def open_development(self) -> None:
        self.development_link.click()
