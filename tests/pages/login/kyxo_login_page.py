import re

from playwright.sync_api import Page

SIGN_IN_TIMEOUT_MS = 90_000


class SignInError(RuntimeError):
    """Sign-in did not complete. The message never contains URLs (they carry a token) or credentials."""


class KyxoLoginPage:
    """Kyxo landing page and Microsoft SSO sign-in."""

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url

    def sign_in_with_microsoft(self, email: str, password: str) -> None:
        """Run the whole SSO sequence; any failure becomes SignInError without URLs or typed values."""
        try:
            self._sign_in(email, password)
        except Exception:
            raise SignInError("Sign-in with Microsoft SSO did not complete") from None

    def _sign_in(self, email: str, password: str) -> None:
        page = self.page
        page.goto(self.base_url)
        page.get_by_role("banner").get_by_role("button", name="Sign in").click()
        page.get_by_role("button", name="Continue with Microsoft").click()
        page.get_by_role("textbox", name=re.compile(r"^Enter your email, phone, or")).fill(email)
        page.get_by_role("button", name="Next").click()
        page.get_by_role("textbox", name=re.compile(r"^Enter the password for")).fill(password)
        page.get_by_role("button", name="Sign in").click()
        page.get_by_role("button", name="Yes").click()
        self._wait_for_workspaces()

    def _wait_for_workspaces(self) -> None:
        pattern = re.compile(rf"^{re.escape(self.base_url)}/workspaces")
        self.page.wait_for_url(pattern, timeout=SIGN_IN_TIMEOUT_MS)
