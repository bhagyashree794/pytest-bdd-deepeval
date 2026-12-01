"""Credit card payment (BR-030 to BR-034). Cards and amounts come from the sender's own noted data."""
from decimal import Decimal

from playwright.sync_api import expect
from pytest_bdd import given, then, when

from tests.fixtures.financial_demo import ChatState
from tests.pages.financial_demo.chat_page import FinancialAssistantChatPage
from tests.steps.financial_demo_common_steps import record_replies, template_values, text_step
from tests.steps.financial_demo_transfer_steps import (
    SMALL_AMOUNT_CAP,
    amount_below,
    enter_amount,
    first_known_recipient,
    require_last_message,
)
from tests.utils.financial_demo_text import FinancialDemoTexts, money

HALF = Decimal(2)
CENTS = Decimal("0.01")


def lowest_balance_card(chat_state: ChatState) -> str:
    """The noted card with the lowest current balance (the one most likely to be below the bank balance)."""
    if not chat_state.cards:
        raise LookupError("The credit card balances have not been noted, so no card can be chosen")
    return min(chat_state.cards, key=chat_state.cards.__getitem__)


def name_card(chat_page: FinancialAssistantChatPage, chat_state: ChatState, written: str | None = None) -> None:
    if chat_state.card is None:
        chat_state.card = lowest_balance_card(chat_state)
    if chat_state.keyword is not None:
        chat_state.amount = chat_state.cards[chat_state.card]
    record_replies(chat_state, chat_page.send_message(written or chat_state.card))


def enter_small_amount(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    """Enters the small whole-dollar amount without reading the bank balance in the same chat first.

    A bank balance question earlier in the chat makes the payment form skip the amount question (CD-04), so cases
    whose rule does not involve the bank balance do not ask it. The sandbox balances are far above this amount; if a
    balance were ever lower, the assistant answers with the insufficient-funds reply and the scenario fails on it.
    """
    enter_amount(chat_page, chat_state, SMALL_AMOUNT_CAP, str(SMALL_AMOUNT_CAP))


def start_payment(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    record_replies(chat_state, chat_page.send_message(fd_texts.text("payment request")))
    name_card(chat_page, chat_state)
    require_last_message(chat_state, fd_texts, "payment amount question", {})


# ---------- Given ----------

@given("the customer has started a payment for one of their noted cards")
@given("the customer has started a payment for that card")
def started_payment(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    start_payment(chat_page, chat_state, fd_texts)


def entered_amount_below(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    amount = amount_below(chat_state.balance)
    enter_amount(chat_page, chat_state, amount, str(amount))
    require_last_message(chat_state, fd_texts, "payment date question", {})


@given("the customer has entered a small payment amount")
def entered_small_amount(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    enter_small_amount(chat_page, chat_state)
    require_last_message(chat_state, fd_texts, "payment date question", {})


@given("the customer has reached the payment confirmation for one of their noted cards")
def reached_payment_confirmation(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str]
) -> None:
    start_payment(chat_page, chat_state, fd_texts)
    entered_amount_below(chat_page, chat_state, fd_texts)
    record_replies(chat_state, chat_page.send_message(fd_testdata["Payment Date"]))
    require_last_message(chat_state, fd_texts, "payment confirmation question", template_values(chat_state, chat_page))


@given("the customer has transferred enough money to leave a bank balance below one of their card balances")
def drain_bank_balance(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    """Transfers the bank balance minus half the lowest card balance, so the remaining balance is below that card's."""
    chat_state.card = lowest_balance_card(chat_state)
    remaining = (chat_state.cards[chat_state.card] / HALF).quantize(CENTS)
    transfer = chat_state.balance - remaining
    if transfer <= 0:
        raise LookupError(f"The bank balance ${money(chat_state.balance)} is already below the card balance")
    record_replies(chat_state, chat_page.send_message(fd_texts.text("transfer request")))
    chat_state.recipient = first_known_recipient(chat_state)
    record_replies(chat_state, chat_page.send_message(chat_state.recipient))
    enter_amount(chat_page, chat_state, transfer, money(transfer))
    require_last_message(chat_state, fd_texts, "transfer confirmation question", template_values(chat_state, chat_page))
    record_replies(chat_state, chat_page.choose_reply_button("Yes"))
    require_last_message(chat_state, fd_texts, "transfer success", template_values(chat_state, chat_page))
    chat_state.balance, chat_state.amount, chat_state.recipient = remaining, None, None


# ---------- When ----------

@when("the customer names one of their noted cards")
def name_noted_card(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    name_card(chat_page, chat_state)


@when("the customer enters a small payment amount")
def enter_small_payment_amount(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    enter_small_amount(chat_page, chat_state)


@when("the customer names one of their noted cards in upper case")
def name_noted_card_upper(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_state.card = lowest_balance_card(chat_state)
    name_card(chat_page, chat_state, chat_state.card.upper())


@when(text_step('the customer enters the test data "{column}" as the amount'))
def enter_keyword_amount(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_testdata: dict[str, str], column: str
) -> None:
    chat_state.keyword = fd_testdata[column]
    enter_amount(chat_page, chat_state, chat_state.cards[chat_state.card], chat_state.keyword)


@when(text_step('the customer enters the test data "{column}" before naming a card'))
def enter_keyword_before_card(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_testdata: dict[str, str], column: str
) -> None:
    chat_state.keyword = fd_testdata[column]
    record_replies(chat_state, chat_page.send_message(chat_state.keyword))


@when(text_step('the customer sends the one-line payment request of the test data "{column}" for one of their noted cards'))
def one_line_payment(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_testdata: dict[str, str], column: str
) -> None:
    chat_state.card = lowest_balance_card(chat_state)
    chat_state.amount = amount_below(chat_state.balance)
    message = fd_testdata[column].format(card=chat_state.card, amount=chat_state.amount, date=fd_testdata["Payment Date"])
    record_replies(chat_state, chat_page.send_message(message))


# ---------- Then ----------

@then("the assistant says the funds are insufficient")
def funds_insufficient(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    values = template_values(chat_state, chat_page)
    values["amount"] = None
    replies = chat_state.replies
    assert fd_texts.matches_any("insufficient funds reply", replies) or fd_texts.matches_any(
        "specific insufficient funds reply", replies, **values
    ), f"Expected an insufficient-funds message, got {replies or 'no reply at all'}"


@then(text_step('the chat does not show the "{key}"'))
def notice_absent(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.system_notices.filter(has_text=fd_texts.pattern(key))).to_have_count(0)
