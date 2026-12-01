"""API-level cases (BR-050, BR-051, BR-054, BR-055): synthetic qa-probe senders talk to the bot webhook directly."""
from decimal import Decimal

from pytest_bdd import given, then, when

from tests.fixtures.financial_demo import ApiSender, ChatState
from tests.pages.financial_demo.bot_api import FinancialAssistantBotApi
from tests.steps.financial_demo_common_steps import recipients_in, text_step
from tests.steps.financial_demo_transfer_steps import amount_below
from tests.utils.financial_demo_text import FinancialDemoTexts, money

SINGLE = "customer"
HANDOFF_FIELDS = {"handoff_host", "title"}


def texts_of(replies: list[dict]) -> list[str]:
    return [reply["text"] for reply in replies if reply.get("text")]


def api_send(bot_api: FinancialAssistantBotApi, customer: ApiSender, message: str) -> list[str]:
    customer.replies = bot_api.send(customer.sender_id, message)
    return texts_of(customer.replies)


def api_bank_balance(bot_api: FinancialAssistantBotApi, customer: ApiSender, fd_texts: FinancialDemoTexts) -> Decimal:
    for reply in api_send(bot_api, customer, fd_texts.text("bank balance question")):
        found = fd_texts.match("bank balance reply", reply) or fd_texts.match("changed bank balance reply", reply)
        if found:
            return Decimal(found.groupdict().get("balance") or found.group("current"))
    raise AssertionError(f"No bank balance reply for {customer.sender_id}: {customer.replies}")


def button_payload(customer: ApiSender, title: str) -> str:
    """The payload the bot attached to its button with this title (what the chat page sends on a click)."""
    for reply in customer.replies:
        for button in reply.get("buttons", []):
            if button["title"] == title:
                return button["payload"]
    raise AssertionError(f'Precondition not met: no "{title}" button in {customer.replies}')


def require_api_reply(customer: ApiSender, fd_texts: FinancialDemoTexts, key: str, **values: object) -> None:
    texts = texts_of(customer.replies)
    if not (texts and fd_texts.match(key, texts[-1], **values)):
        raise AssertionError(f'Precondition not met: expected the "{key}", got {customer.replies}')


# ---------- Given ----------

@given("a new API customer")
def new_api_customer(bot_api: FinancialAssistantBotApi, chat_state: ChatState) -> None:
    chat_state.api_senders[SINGLE] = ApiSender(bot_api.new_sender())


@given(text_step('a new API customer has sent the "{key}"'))
def new_api_customer_sent(bot_api: FinancialAssistantBotApi, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    new_api_customer(bot_api, chat_state)
    api_send(bot_api, chat_state.api_senders[SINGLE], fd_texts.text(key))


@given("a new API customer has started a transfer to a known recipient")
def new_api_customer_transfer(bot_api: FinancialAssistantBotApi, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    new_api_customer(bot_api, chat_state)
    customer = chat_state.api_senders[SINGLE]
    recipients = recipients_in(api_send(bot_api, customer, fd_texts.text("recipients question")), fd_texts)
    api_send(bot_api, customer, fd_texts.text("transfer request"))
    api_send(bot_api, customer, recipients[0])
    require_api_reply(customer, fd_texts, "transfer amount question")


@given(text_step('two new API customers "{first}" and "{second}" have noted their bank balances'))
def two_api_customers(
    bot_api: FinancialAssistantBotApi, chat_state: ChatState, fd_texts: FinancialDemoTexts, first: str, second: str
) -> None:
    for name in (first, second):
        customer = ApiSender(bot_api.new_sender())
        customer.balance = api_bank_balance(bot_api, customer, fd_texts)
        chat_state.api_senders[name] = customer


@given(text_step('API customer "{name}" has noted their known recipients'))
def api_customer_recipients(bot_api: FinancialAssistantBotApi, chat_state: ChatState, fd_texts: FinancialDemoTexts, name: str) -> None:
    customer = chat_state.api_senders[name]
    customer.recipients = recipients_in(api_send(bot_api, customer, fd_texts.text("recipients question")), fd_texts)


# ---------- When ----------

@when(text_step('the API customer sends the test data "{column}"'))
def api_send_test_data(bot_api: FinancialAssistantBotApi, chat_state: ChatState, fd_testdata: dict[str, str], column: str) -> None:
    api_send(bot_api, chat_state.api_senders[SINGLE], fd_testdata[column])


@when(text_step('the API customer sends the "{key}"'))
def api_send_phrase(bot_api: FinancialAssistantBotApi, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    api_send(bot_api, chat_state.api_senders[SINGLE], fd_texts.text(key))


@when(text_step('API customer "{name}" completes a transfer of an amount below their bank balance to a known recipient'))
def api_transfer(
    bot_api: FinancialAssistantBotApi, chat_state: ChatState, fd_texts: FinancialDemoTexts, name: str
) -> None:
    customer = chat_state.api_senders[name]
    chat_state.amount = amount_below(customer.balance)
    api_send(bot_api, customer, fd_texts.text("transfer request"))
    api_send(bot_api, customer, customer.recipients[0])
    api_send(bot_api, customer, str(chat_state.amount))
    require_api_reply(customer, fd_texts, "transfer confirmation question", amount=money(chat_state.amount), name=customer.recipients[0])
    api_send(bot_api, customer, button_payload(customer, "Yes"))
    require_api_reply(customer, fd_texts, "transfer success", amount=money(chat_state.amount), name=customer.recipients[0])


@when("both API customers ask for their bank balance again")
def api_balances_again(bot_api: FinancialAssistantBotApi, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    for customer in chat_state.api_senders.values():
        api_send(bot_api, customer, fd_texts.text("bank balance question"))


# ---------- Then ----------

@then(text_step('the API replies include the "{key}"'))
def api_replies_include(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    customer = chat_state.api_senders[SINGLE]
    assert fd_texts.matches_any(key, texts_of(customer.replies)), f'Expected the "{key}" in {customer.replies}'


@then("the API replies include a custom message with the handoff host and title")
def api_custom_handoff(chat_state: ChatState) -> None:
    customer = chat_state.api_senders[SINGLE]
    customs = [reply["custom"] for reply in customer.replies if isinstance(reply.get("custom"), dict)]
    assert any(HANDOFF_FIELDS <= set(custom) and all(custom[f] for f in HANDOFF_FIELDS) for custom in customs), (
        f"Expected a custom message with {sorted(HANDOFF_FIELDS)}, got {customer.replies}"
    )


@then(text_step('the API replies are only the "{key}"'))
def api_replies_only(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    customer = chat_state.api_senders[SINGLE]
    texts = texts_of(customer.replies)
    assert len(customer.replies) == 1 and len(texts) == 1 and fd_texts.match(key, texts[0]), (
        f'Expected only the "{key}", got {customer.replies}'
    )


@then(text_step('API customer "{name}" sees their noted bank balance unchanged'))
def api_balance_unchanged(chat_state: ChatState, fd_texts: FinancialDemoTexts, name: str) -> None:
    customer = chat_state.api_senders[name]
    texts = texts_of(customer.replies)
    assert len(texts) == 1 and fd_texts.match("bank balance reply", texts[0], balance=money(customer.balance)), (
        f"Expected {name}'s plain bank balance ${money(customer.balance)}, got {customer.replies}"
    )


@then(text_step('API customer "{name}" sees their noted bank balance reduced by the amount'))
def api_balance_reduced(chat_state: ChatState, fd_texts: FinancialDemoTexts, name: str) -> None:
    customer = chat_state.api_senders[name]
    earlier, current = money(customer.balance), money(customer.balance - chat_state.amount)
    texts = texts_of(customer.replies)
    assert len(texts) == 1 and fd_texts.match("changed bank balance reply", texts[0], earlier=earlier, current=current), (
        f"Expected {name}'s balance to go from ${earlier} to ${current}, got {customer.replies}"
    )


@then(text_step('the API customer\'s last reply is the "{key}"'))
def api_last_reply(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    customer = chat_state.api_senders[SINGLE]
    texts = texts_of(customer.replies)
    assert texts and fd_texts.match(key, texts[-1]), f'Expected the "{key}" last, got {customer.replies}'
