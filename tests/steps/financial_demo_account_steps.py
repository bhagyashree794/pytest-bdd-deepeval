"""Account information (BR-021 to BR-024, BR-053, BR-056): bank balance, card balances, recipients, mock data ranges."""
import re
from decimal import Decimal

from pytest_bdd import then

from tests.fixtures.financial_demo import ChatState
from tests.steps.financial_demo_common_steps import card_balances_in, recipients_in, text_step
from tests.utils.financial_demo_text import LIST_SEPARATOR, FinancialDemoTexts, money

TWO_DECIMALS = re.compile(r"\d+\.\d{2}")
RAW_TEMPLATE_TEXT = re.compile(r"[{}]")
APOLOGY_OR_ERROR = re.compile(r"\b(sorry|error|not a valid|don't understand|didn't understand)\b", re.IGNORECASE)
CARD_COUNT = 4


@then("the assistant replies with the bank balance in dollars with two decimals")
def bank_balance_format(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    replies = chat_state.replies
    found = len(replies) == 1 and fd_texts.match("bank balance reply", replies[0])
    assert found and TWO_DECIMALS.fullmatch(found.group("balance")), (
        f"Expected one plain bank balance reply with two decimals and no earlier/now wording, got {replies}"
    )


@then(text_step('the assistant lists the balance of each of the test data "{column}" names in dollars with two decimals'))
def card_list_format(chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str], column: str) -> None:
    expected_names = fd_testdata[column].split(LIST_SEPARATOR)
    lines = [fd_texts.match("card balance reply", reply) for reply in chat_state.replies]
    assert all(lines) and sorted(line.group("card") for line in lines) == sorted(expected_names), (
        f"Expected one balance line for each of {expected_names}, got {chat_state.replies}"
    )
    assert all(TWO_DECIMALS.fullmatch(line.group("card_balance")) for line in lines), (
        f"Card balances are not shown in dollars with two decimals: {chat_state.replies}"
    )

@then("no reply contains raw template text")
def no_raw_template_text(chat_state: ChatState) -> None:
    raw = [reply for reply in chat_state.replies if RAW_TEMPLATE_TEXT.search(reply)]
    assert not raw, f"Replies with unresolved template placeholders: {raw}"


@then(text_step('the assistant replies with the noted balance of the test data "{column}" only'))
def named_card_only(chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str], column: str) -> None:
    card = fd_testdata[column]
    replies = chat_state.replies
    assert len(replies) == 1 and fd_texts.match(
        "card balance reply", replies[0], card=card, card_balance=money(chat_state.cards[card])
    ), f"Expected only the {card} balance ${money(chat_state.cards[card])}, got {replies}"


@then("the assistant lists the balances of four cards")
def four_cards(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    cards = card_balances_in(chat_state.replies, fd_texts)
    assert len(cards) == CARD_COUNT, f"Expected the balances of {CARD_COUNT} cards, got {chat_state.replies}"


@then("no reply is an apology or an error")
def no_apology(chat_state: ChatState) -> None:
    apologies = [reply for reply in chat_state.replies if APOLOGY_OR_ERROR.search(reply)]
    assert not apologies, f"Unexpected apology or error text: {apologies}"


@then(text_step('the assistant lists between the test data "{minimum}" and "{maximum}" recipients under the documented heading'))
def recipients_listed(
    chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str], minimum: str, maximum: str
) -> None:
    assert len(chat_state.replies) == 1, f"Expected one recipients reply, got {chat_state.replies}"
    recipients = recipients_in(chat_state.replies, fd_texts)
    chat_state.recipients = recipients
    low, high = int(fd_testdata[minimum]), int(fd_testdata[maximum])
    assert low <= len(recipients) <= high, f"Expected {low} to {high} recipients, got {recipients}"


@then(text_step('every listed recipient is in title case and in the "{key}"'))
def recipients_known(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    recipients = recipients_in(chat_state.replies, fd_texts)
    allowed = fd_texts.items(key)
    wrong = [name for name in recipients if name != name.title() or name not in allowed]
    assert recipients and not wrong, f"Recipients not in title case or not in {allowed}: {wrong or recipients}"


@then(text_step('the assistant lists the balance of each of the test data "{column}" names between the test data "{minimum}" and "{maximum}"'))
def card_ranges(
    chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str], column: str, minimum: str, maximum: str
) -> None:
    expected_names = fd_testdata[column].split(LIST_SEPARATOR)
    cards = card_balances_in(chat_state.replies, fd_texts)
    low, high = Decimal(fd_testdata[minimum]), Decimal(fd_testdata[maximum])
    assert sorted(cards) == sorted(expected_names), f"Expected the cards {expected_names}, got {chat_state.replies}"
    outside = {name: value for name, value in cards.items() if not low <= value <= high}
    assert not outside, f"Card balances outside ${low} to ${high}: {outside}"


@then("the reply mentions none of the noted account data")
def no_account_data(chat_state: ChatState) -> None:
    noted = [money(chat_state.balance), *chat_state.recipients, *(money(v) for v in chat_state.cards.values())]
    leaked = [value for value in noted for reply in chat_state.replies if value in reply]
    assert not leaked, f"The reply reveals noted account data {leaked}: {chat_state.replies}"
