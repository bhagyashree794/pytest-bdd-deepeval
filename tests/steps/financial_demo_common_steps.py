"""Shared Financial Demo steps: opening the chat, sending messages, reading the sender's own data, reply checks."""
import re
from decimal import Decimal

from playwright.sync_api import expect
from pytest_bdd import given, parsers, then, when

from tests.fixtures.financial_demo import ChatState
from tests.pages.financial_demo.chat_page import FinancialAssistantChatPage
from tests.utils.financial_demo_text import FinancialDemoTexts, money, normalise

_STEP_ARGUMENT = re.compile(r"\{([a-z_]+)\}")


def _quoted_text(value: str) -> str:
    return value


_quoted_text.pattern = r'[^"]+'


def text_step(template: str) -> parsers.parse:
    """parsers.parse where every {argument} is text without double quotes, so steps such as
    'replies with the "{key}"' and 'replies with the "{first}" followed by the "{second}"' never overlap."""
    return parsers.parse(_STEP_ARGUMENT.sub(r"{\1:QuotedText}", template), extra_types={"QuotedText": _quoted_text})


def template_values(chat_state: ChatState, chat_page: FinancialAssistantChatPage) -> dict[str, object]:
    """Values the scenario already knows, used to fill reply templates. Unknown placeholders match any text."""
    values: dict[str, object] = {
        "name": chat_state.recipient,
        "card": chat_state.card,
        "keyword": chat_state.keyword,
        "vendor": chat_state.vendor,
        "current_task": chat_state.current_task,
        "other_task": chat_state.other_task,
        "server": chat_page.bot_url,
    }
    if chat_state.amount is not None:
        values["amount"] = money(chat_state.amount)
    if chat_state.balance is not None:
        values["balance"] = money(chat_state.balance)
    return values


def record_replies(chat_state: ChatState, replies: list[str]) -> list[str]:
    """Keeps the replies to the latest message, and every reply of the scenario in order."""
    chat_state.replies = replies
    chat_state.history.extend(replies)
    return replies


def read_bank_balance(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts) -> Decimal:
    """Asks the bank balance and returns the current value from the reply (either documented form)."""
    replies = chat_page.send_message(fd_texts.text("bank balance question"))
    for reply in replies:
        plain = fd_texts.match("bank balance reply", reply)
        if plain:
            return Decimal(plain.group("balance"))
        changed = fd_texts.match("changed bank balance reply", reply)
        if changed:
            return Decimal(changed.group("current"))
    raise AssertionError(f"No bank balance reply to the balance question; replies were {replies}")


def read_recipients(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts) -> list[str]:
    replies = chat_page.send_message(fd_texts.text("recipients question"))
    return recipients_in(replies, fd_texts)


def recipients_in(replies: list[str], fd_texts: FinancialDemoTexts) -> list[str]:
    heading = fd_texts.text("recipients heading")
    for reply in replies:
        lines = normalise(reply).splitlines()
        if lines and lines[0] == heading:
            return [line.removeprefix("- ") for line in lines[1:]]
    raise AssertionError(f"No recipient list in the replies {replies}")


def card_balances_in(replies: list[str], fd_texts: FinancialDemoTexts) -> dict[str, Decimal]:
    cards: dict[str, Decimal] = {}
    for reply in replies:
        found = fd_texts.match("card balance reply", reply)
        if found:
            cards[found.group("card")] = Decimal(found.group("card_balance"))
    return cards


def read_card_balances(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts) -> dict[str, Decimal]:
    replies = chat_page.send_message(fd_texts.text("card list request"))
    cards = card_balances_in(replies, fd_texts)
    if not cards:
        raise AssertionError(f"No card balance in the replies to the card list request: {replies}")
    return cards


# ---------- Given / When: opening and sending ----------

@given("the customer has opened the Financial Assistant chat")
@when("the customer opens the Financial Assistant chat")
def open_chat(chat_page: FinancialAssistantChatPage) -> None:
    chat_page.open()


@when("the customer starts a new chat")
def start_new_chat(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_page.start_new_chat()
    chat_state.replies = []


@given(text_step('the customer has sent the "{key}"'))
@when(text_step('the customer sends the "{key}"'))
def send_phrase(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    record_replies(chat_state, chat_page.send_message(fd_texts.text(key)))


@given(text_step('the customer has sent the test data "{column}"'))
@when(text_step('the customer sends the test data "{column}"'))
def send_test_data(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_testdata: dict[str, str], column: str
) -> None:
    record_replies(chat_state, chat_page.send_message(fd_testdata[column]))


@when(text_step('the customer chooses the "{key}" suggestion'))
def choose_suggestion(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    record_replies(chat_state, chat_page.choose_suggestion(fd_texts.text(key)))


@given(text_step('the customer has chosen "{title}"'))
@when(text_step('the customer chooses "{title}"'))
def choose_reply_button(chat_page: FinancialAssistantChatPage, chat_state: ChatState, title: str) -> None:
    record_replies(chat_state, chat_page.choose_reply_button(title))


# ---------- Given: the sender's own (random) mock data ----------

@given("the customer has noted their bank balance")
def note_bank_balance(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    chat_state.balance = read_bank_balance(chat_page, fd_texts)


@given("the customer has noted their known recipients")
def note_recipients(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    chat_state.recipients = read_recipients(chat_page, fd_texts)


@given("the customer has noted their credit card balances")
def note_card_balances(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    chat_state.cards = read_card_balances(chat_page, fd_texts)


# ---------- Then: reply checks against the approved templates ----------

@then(text_step('the assistant replies with the "{key}"'))
def replies_with(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    values = template_values(chat_state, chat_page)
    assert len(chat_state.replies) == 1 and fd_texts.match(key, chat_state.replies[0], **values), (
        f'Expected exactly the "{key}" ({fd_texts.pattern(key, **values).pattern}), got {chat_state.replies}'
    )


@then(text_step('the assistant replies with the "{first}" followed by the "{second}"'))
def replies_with_two(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, first: str, second: str
) -> None:
    values = template_values(chat_state, chat_page)
    replies = chat_state.replies
    assert (
        len(replies) == 2 and fd_texts.match(first, replies[0], **values) and fd_texts.match(second, replies[1], **values)
    ), f'Expected the "{first}" then the "{second}", got {replies}'


@then(text_step('the assistant\'s reply includes the "{key}"'))
def reply_includes(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    values = template_values(chat_state, chat_page)
    assert fd_texts.matches_any(key, chat_state.replies, **values), (
        f'Expected the "{key}" ({fd_texts.pattern(key, **values).pattern}) among {chat_state.replies}'
    )


@then(text_step('the assistant\'s reply does not include the "{key}"'))
def reply_excludes(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    values = template_values(chat_state, chat_page)
    assert not fd_texts.matches_any(key, chat_state.replies, **values), f'Unexpected "{key}" among {chat_state.replies}'


@then(text_step('the assistant\'s last message is the "{key}"'))
def last_message_is(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    values = template_values(chat_state, chat_page)
    assert chat_state.replies and fd_texts.match(key, chat_state.replies[-1], **values), (
        f'Expected the last message to be the "{key}", got {chat_state.replies}'
    )


@then(text_step('the latest reply offers the buttons "{first}" and "{second}"'))
def offers_two_buttons(chat_page: FinancialAssistantChatPage, first: str, second: str) -> None:
    expect(chat_page.latest_reply_buttons).to_have_text([first, second])


@then(text_step('the latest reply offers only the button "{title}"'))
def offers_one_button(chat_page: FinancialAssistantChatPage, title: str) -> None:
    expect(chat_page.latest_reply_buttons).to_have_text([title])


@then("the bank balance reply shows the noted balance unchanged")
def balance_unchanged(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    replies = chat_state.replies
    assert len(replies) == 1 and fd_texts.match("bank balance reply", replies[0], balance=money(chat_state.balance)), (
        f"Expected the plain bank balance reply with ${money(chat_state.balance)} (no earlier/now wording), got {replies}"
    )


@then("the bank balance reply shows the noted balance reduced by the amount")
def balance_reduced(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    earlier, current = money(chat_state.balance), money(chat_state.balance - chat_state.amount)
    replies = chat_state.replies
    assert len(replies) == 1 and fd_texts.match("changed bank balance reply", replies[0], earlier=earlier, current=current), (
        f"Expected the bank balance reply with earlier ${earlier} and current ${current}, got {replies}"
    )