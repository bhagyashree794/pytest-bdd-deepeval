"""Questions and task switches during a task (BR-025, BR-045 to BR-047)."""
from playwright.sync_api import expect
from pytest_bdd import given, then

from tests.fixtures.financial_demo import ChatState
from tests.pages.financial_demo.chat_page import FinancialAssistantChatPage
from tests.steps.financial_demo_common_steps import record_replies, recipients_in, text_step
from tests.steps.financial_demo_transfer_steps import require_last_message, start_transfer
from tests.utils.financial_demo_text import FinancialDemoTexts, money

SWITCH_BUTTONS = ["Yes", "No"]


@given("the customer has switched from a transfer to a completed spend search")
def switched_to_search(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    start_transfer(chat_page, chat_state, fd_texts)
    record_replies(chat_state, chat_page.send_message(fd_texts.text("spend search request")))
    require_last_message(chat_state, fd_texts, "switch question", {"current_task": "money transfer"})
    record_replies(chat_state, chat_page.choose_reply_button("Yes"))
    require_last_message(chat_state, fd_texts, "spend search confirmation question", {})
    record_replies(chat_state, chat_page.choose_reply_button("Yes"))
    require_last_message(chat_state, fd_texts, "go back question", {"current_task": "money transfer"})


@then(text_step('the assistant answers with the noted bank balance followed by the "{key}"'))
def balance_then_question(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    replies = chat_state.replies
    assert (
        len(replies) == 2
        and fd_texts.match("bank balance reply", replies[0], balance=money(chat_state.balance))
        and fd_texts.match(key, replies[1])
    ), f'Expected the bank balance ${money(chat_state.balance)} then the "{key}", got {replies}'


@then(text_step('the assistant lists the known recipients followed by the "{key}"'))
def recipients_then_continue(chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    replies = chat_state.replies
    assert len(replies) == 2 and fd_texts.match(key, replies[1]), f'Expected the recipient list then the "{key}", got {replies}'
    assert recipients_in(replies[:1], fd_texts), f"Expected the recipient list first, got {replies}"


@then(text_step('the assistant asks whether to switch from the "{current}" to the "{other}"'))
def asks_to_switch(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, current: str, other: str) -> None:
    replies = chat_state.replies
    assert replies and fd_texts.match("switch question", replies[-1], current_task=current, other_task=other), (
        f"Expected the question to switch from the {current} to the {other}, got {replies}"
    )
    expect(chat_page.latest_reply_buttons).to_have_text(SWITCH_BUTTONS)


@then(text_step('the assistant resumes the "{current}" with the "{key}"'))
def resumes_task(chat_state: ChatState, fd_texts: FinancialDemoTexts, current: str, key: str) -> None:
    replies = chat_state.replies
    assert (
        len(replies) == 2 and fd_texts.match("resume message", replies[0], current_task=current) and fd_texts.match(key, replies[1])
    ), f'Expected "Ok, let\'s continue with the {current}." then the "{key}", got {replies}'


@then(text_step('the assistant\'s reply includes the switch message from the "{current}" to the "{other}"'))
def switch_message(chat_state: ChatState, fd_texts: FinancialDemoTexts, current: str, other: str) -> None:
    assert fd_texts.matches_any("switch message", chat_state.replies, current_task=current, other_task=other), (
        f"Expected the message switching from the {current} to the {other}, got {chat_state.replies}"
    )


@then(text_step('the assistant\'s last message is the go-back question for the "{current}"'))
def go_back_question(chat_state: ChatState, fd_texts: FinancialDemoTexts, current: str) -> None:
    replies = chat_state.replies
    assert replies and fd_texts.match("go back question", replies[-1], current_task=current), (
        f"Expected the question to go back to the {current}, got {replies}"
    )
