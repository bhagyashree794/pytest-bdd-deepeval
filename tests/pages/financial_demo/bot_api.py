import secrets

from playwright.sync_api import APIRequestContext

WEBHOOK_PATH = "/webhooks/rest/webhook"
SENDER_PREFIX = "qa-probe-"
# The bot answers after its NLU, action server and Duckling calls; a form step can take several seconds.
REPLY_TIMEOUT_MS = 60_000


class FinancialAssistantBotApi:
    """The Rasa REST webhook of the Financial Assistant bot, used directly (API-level test cases).

    Senders are synthetic (qa-probe-<hex>) so their sandbox rows can be told apart from any other data.
    """

    def __init__(self, request: APIRequestContext, bot_url: str) -> None:
        self.request = request
        self.webhook_url = f"{bot_url}{WEBHOOK_PATH}"

    @staticmethod
    def new_sender() -> str:
        return f"{SENDER_PREFIX}{secrets.token_hex(4)}"

    def send(self, sender: str, message: str) -> list[dict]:
        """Posts one message as the sender and returns the bot's reply list."""
        response = self.request.post(
            self.webhook_url, data={"sender": sender, "message": message}, timeout=REPLY_TIMEOUT_MS
        )
        if not response.ok:
            raise RuntimeError(f"The bot webhook answered HTTP {response.status}")
        return response.json()

    def send_for_texts(self, sender: str, message: str) -> list[str]:
        return [reply["text"] for reply in self.send(sender, message) if reply.get("text")]
