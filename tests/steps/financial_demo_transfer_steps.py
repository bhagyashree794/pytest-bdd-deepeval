"""Money transfer (BR-026 to BR-029, BR-041) and recovery from repeated invalid answers (BR-042, BR-043).

Recipients and amounts come from the sender's own random data, read first with the "noted" Given steps.
"""
from decimal import Decimal

from pytest_bdd import given, then, when

from tests.fixtures.financial_demo import ChatState
from tests.pages.financial_demo.chat_page import FinancialAssistantChatPage
from tests.steps.financial_demo_common_steps import (
    card_balances_in,
    recipients_in,
    record_replies,
    template_values,
    text_step,
)
from tests.utils.financial_demo_text import FinancialDemoTexts, money

# A small whole-dollar amount keeps the sandbox balance usable for later cases; it is never above half the balance.
SMALL_AMOUNT_CAP = Decimal(25)
ONE_CENT = Decimal("0.01")
EXPLANATION_KEYS = ("recipients heading", "card list explanation")


def amount_below(balance: Decimal | None) -> Decimal:
    if balance is None:
        raise LookupError("The bank balance has not been noted, so no amount below it can be chosen")
    amount = min(SMALL_AMOUNT_CAP, Decimal(int(balance // 2)))
    if amount < 1:
        raise LookupError(f"The noted bank balance ${money(balance)} is too low to choose a whole-dollar amount below it")
    return amount


def first_known_recipient(chat_state: ChatState) -> str:
    if not chat_state.recipients:
        raise LookupError("The known recipients have not been noted, so no recipient can be chosen")
    return chat_state.recipients[0]


def name_known_recipient(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_state.recipient = first_known_recipient(chat_state)
    record_replies(chat_state, chat_page.send_message(chat_state.recipient))


def require_last_message(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str, values: dict[str, object]) -> None:
    """Precondition check of a composite Given: the flow reached the expected question."""
    if not (chat_state.replies and fd_texts.match(key, chat_state.replies[-1], **values)):
        raise AssertionError(f'Precondition not met: expected the "{key}", got {chat_state.replies}')


def start_transfer(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    record_replies(chat_state, chat_page.send_message(fd_texts.text("transfer request")))
    name_known_recipient(chat_page, chat_state)
    require_last_message(chat_state, fd_texts, "transfer amount question", {})


def enter_amount(chat_page: FinancialAssistantChatPage, chat_state: ChatState, amount: Decimal, written: str) -> None:
    chat_state.amount = amount
    record_replies(chat_state, chat_page.send_message(written))


# ---------- Given ----------

@given("the customer has started a transfer to a known recipient")
def started_transfer(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    start_transfer(chat_page, chat_state, fd_texts)


@given("the customer has reached the transfer confirmation for an amount below their bank balance")
def reached_transfer_confirmation(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts
) -> None:
    start_transfer(chat_page, chat_state, fd_texts)
    amount = amount_below(chat_state.balance)
    enter_amount(chat_page, chat_state, amount, str(amount))
    require_last_message(chat_state, fd_texts, "transfer confirmation question", template_values(chat_state, chat_page))


@given("the customer has completed a transfer of an amount below their bank balance to a known recipient")
def completed_transfer(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    reached_transfer_confirmation(chat_page, chat_state, fd_texts)
    record_replies(chat_state, chat_page.choose_reply_button("Yes"))
    require_last_message(chat_state, fd_texts, "transfer success", template_values(chat_state, chat_page))


# ---------- When ----------

@given("the customer has named a known recipient by full name")
@when("the customer names a known recipient by full name")
def name_recipient_full(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    name_known_recipient(chat_page, chat_state)


@when("the customer names a known recipient by lowercase first name")
def name_recipient_first_lowercase(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_state.recipient = first_known_recipient(chat_state)
    record_replies(chat_state, chat_page.send_message(chat_state.recipient.split()[0].lower()))


@when("the customer enters an amount below their bank balance")
def enter_amount_below(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    amount = amount_below(chat_state.balance)
    enter_amount(chat_page, chat_state, amount, str(amount))


@when(text_step('the customer enters an amount below their bank balance written as the test data "{column}"'))
def enter_amount_below_written(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_testdata: dict[str, str], column: str
) -> None:
    amount = amount_below(chat_state.balance)
    enter_amount(chat_page, chat_state, amount, fd_testdata[column].format(amount=amount))


@when("the customer enters an amount equal to their bank balance")
def enter_amount_equal(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    enter_amount(chat_page, chat_state, chat_state.balance, f"${money(chat_state.balance)}")


@when("the customer enters an amount one cent above their bank balance")
def enter_amount_above(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    amount = chat_state.balance + ONE_CENT
    enter_amount(chat_page, chat_state, amount, f"${money(amount)}")


# ---------- Then ----------

@then(text_step('the assistant says the test data "{column}" is not a known recipient'))
def unknown_recipient(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts,
    fd_testdata: dict[str, str], column: str,
) -> None:
    name = fd_testdata[column]
    assert chat_state.replies and fd_texts.match("unknown recipient reply", chat_state.replies[0], name=name), (
        f'Expected "Sorry, {name} is not in your list of known recipients.", got {chat_state.replies}'
    )


@then(text_step('the assistant does not take the test data "{column}" as a recipient name'))
def not_taken_as_recipient(
    chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str], column: str
) -> None:
    word = fd_testdata[column]
    assert not fd_texts.matches_any("unknown recipient reply", chat_state.replies, name=word), (
        f'"{word}" was treated as a recipient name: {chat_state.replies}'
    )


@then("the assistant cancels the transfer or asks whether to continue it")
def cancelled_or_continue(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    replies = chat_state.replies
    assert fd_texts.matches_any("transfer cancelled", replies) or fd_texts.matches_any("transfer continue question", replies), (
        f"Expected the transfer to be cancelled or the continue question, got {replies}"
    )


@then(text_step('the assistant lists the noted known recipients followed by the "{key}"'))
def recipients_then_question(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    replies = chat_state.replies
    assert len(replies) >= 2 and fd_texts.match(key, replies[-1]), f'Expected the "{key}" last, got {replies}'
    assert sorted(recipients_in(replies[:-1], fd_texts)) == sorted(chat_state.recipients), (
        f"Expected the recipient list {chat_state.recipients} before the question, got {replies}"
    )


@then(text_step('the assistant explains the noted card balances followed by the "{key}"'))
def cards_then_question(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    replies = chat_state.replies
    assert fd_texts.matches_any("card list explanation", replies), f"No card list explanation in {replies}"
    assert replies and fd_texts.match(key, replies[-1]), f'Expected the "{key}" last, got {replies}'
    assert card_balances_in(replies, fd_texts) == chat_state.cards, (
        f"Expected the card balances {chat_state.cards} in the explanation, got {replies}"
    )


@then("the assistant gives no explanation of the question")
def no_explanation(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    explained = [r for r in chat_state.replies for key in EXPLANATION_KEYS if normalise_first_line(r) == fd_texts.text(key)]
    assert not explained, f"Unexpected explanation messages: {explained}"


@then("the card balances equal the noted card balances")
def card_balances_unchanged(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    cards = card_balances_in(chat_state.replies, fd_texts)
    assert cards == chat_state.cards, f"Expected the card balances {chat_state.cards}, got {chat_state.replies}"


def normalise_first_line(reply: str) -> str:
    return reply.strip().splitlines()[0].strip() if reply.strip() else ""
