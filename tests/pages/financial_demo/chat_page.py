from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import quote

from playwright.sync_api import Locator, Page, Request, Route

WEBHOOK_PATH = "/webhooks/rest/webhook"
# Upper bound of browser round trips spent waiting for a held request to reach its route handler.
# Each round trip is a real browser call (no fixed delay); the bound only turns a missing request into an error.
MAX_ROUND_TRIPS = 200



@dataclass
class HeldRequests:
    """Requests stopped by a route until the test releases them."""

    routes: list[Route] = field(default_factory=list)


class FinancialAssistantChatPage:
    """The Financial Assistant chat (chat.html). It posts each message to the Rasa REST webhook of the bot server."""

    def __init__(self, page: Page, chat_url: str, bot_url: str) -> None:
        self.page = page
        self.chat_url = chat_url
        self.bot_url = bot_url
        self.webhook_url = f"{bot_url}{WEBHOOK_PATH}"
        self.status_check_url = f"{bot_url}/"
        self.heading = page.get_by_role("heading", name="Financial Assistant")
        self.message_input = page.get_by_role("textbox", name="Message")
        self.send_button = page.get_by_role("button", name="Send", exact=True)
        self.send_button_ready = page.get_by_role("button", name="Send", exact=True, disabled=False)
        self.new_chat_button = page.get_by_role("button", name="New chat")
        # CSS: chat bubbles, status, typing indicator, day label and notices have no role, label or test id in chat.html.
        self.bot_messages = page.locator("#log .row.bot .bubble:not(.typing)")
        self.user_messages = page.locator("#log .row.user .bubble")
        self.system_notices = page.locator("#log .sys")
        self.typing_indicator = page.locator("#log .bubble.typing")
        self.day_label = page.locator("#log .day")
        self.connection_status = page.locator("#statusText")
        self.status_indicator = page.locator("#dot")
        self.suggestions = page.locator("#suggest").get_by_role("button")
        self.latest_reply_buttons = page.locator("#log .choices").last.get_by_role("button")

    def open(self) -> None:
        """Opens the chat pointed at the configured bot server and waits for the greeting."""
        self.page.goto(f"{self.chat_url}?server={quote(self.bot_url, safe='')}")
        self.bot_messages.first.wait_for()

    def send_message(self, text: str) -> list[str]:
        """Types and sends a message. Returns the bot replies to it once the response is complete."""
        return self._reply_to(lambda: self.submit(text))

    def choose_suggestion(self, text: str) -> list[str]:
        return self._reply_to(lambda: self.suggestions.filter(has_text=text).click())

    def choose_reply_button(self, title: str) -> list[str]:
        """Clicks a button offered under the latest bot message (the bot receives its payload)."""
        return self._reply_to(lambda: self.reply_button(title).click())

    def reply_button(self, title: str) -> Locator:
        """A button offered under the latest bot message."""
        return self.page.locator("#log .choices").last.get_by_role("button", name=title, exact=True)

    def start_new_chat(self) -> None:
        """New conversation: new sender ID and a fresh greeting."""
        self.new_chat_button.click()
        self.user_messages.first.wait_for(state="detached")

    def reply_buttons(self) -> list[str]:
        return self.latest_reply_buttons.all_inner_texts()

    def bot_message_texts(self) -> list[str]:
        return self.bot_messages.all_inner_texts()

    def submit(self, text: str) -> None:
        """Types the text and clicks Send without waiting for any answer."""
        self.message_input.fill(text)
        self.send_button.click()

    def submit_with_enter(self, text: str) -> None:
        """Types the text and presses Enter without waiting for any answer."""
        self.message_input.fill(text)
        self.message_input.press("Enter")

    def wait_until_ready(self) -> None:
        """Waits until the page accepts the next message (Send enabled again after the last reply is shown)."""
        self.send_button_ready.wait_for()

    def record_webhook_requests(self) -> list[Request]:
        """Starts recording every message the page posts to the bot. Read them with the webhook_* methods."""
        recorded: list[Request] = []
        self.page.on("request", lambda request: recorded.append(request) if self._is_webhook(request) else None)
        return recorded

    @staticmethod
    def webhook_request_body(request: Request) -> dict:
        return request.post_data_json

    @staticmethod
    def webhook_response_body(request: Request) -> list:
        """The bot's JSON answer to a recorded request (waits for it if it has not arrived yet)."""
        response = request.response()
        if response is None:
            raise LookupError(f"The request to {request.url} got no response")
        return response.json()

    def hold_bot_replies(self) -> HeldRequests:
        return self._hold(self.webhook_url)

    def hold_status_check(self) -> HeldRequests:
        return self._hold(self.status_check_url)

    def release(self, held: HeldRequests) -> None:
        """Lets the held requests go on to the real bot server."""
        for _ in range(MAX_ROUND_TRIPS):
            if held.routes:
                break
            self.page.evaluate("() => new Promise(resolve => requestAnimationFrame(() => resolve()))")
        if not held.routes:
            raise LookupError("No request was held, so there is nothing to release")
        for route in held.routes:
            route.continue_()
        held.routes.clear()

    def fail_bot_replies(self) -> None:
        self.page.route(self.webhook_url, lambda route: route.abort())

    def fail_status_check(self) -> None:
        self.page.route(self.status_check_url, lambda route: route.abort())

    def answer_bot_replies_with(self, status: int, body: str) -> None:
        self.page.route(
            self.webhook_url,
            lambda route: route.fulfill(status=status, body=body, content_type="application/json"),
        )

    def restore_bot_replies(self) -> None:
        self.page.unroute(self.webhook_url)

    def restore_status_check(self) -> None:
        self.page.unroute(self.status_check_url)

    def _hold(self, url: str) -> HeldRequests:
        held = HeldRequests()
        self.page.route(url, lambda route: held.routes.append(route))
        return held

    def _is_webhook(self, request: Request) -> bool:
        return request.url.endswith(WEBHOOK_PATH) and request.method == "POST"

    def _reply_to(self, action: Callable[[], None]) -> list[str]:
        """Runs the action, waits for the webhook response and for the page to finish rendering every reply.

        Completion signal: the Send button is enabled again (the page disables it until all replies are shown).
        """
        replies_before = self.bot_messages.count()
        with self.page.expect_response(lambda r: self._is_webhook(r.request)):
            action()
        self.wait_until_ready()
        return self.bot_messages.all_inner_texts()[replies_before:]
