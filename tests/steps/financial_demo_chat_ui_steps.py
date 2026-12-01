"""Chat page behaviour (BR-001 to BR-011): start-up elements, sending, pending state, connection status, notices."""
import re

from playwright.sync_api import expect
from pytest_bdd import given, then, when

from tests.fixtures.financial_demo import ChatState
from tests.pages.financial_demo.chat_page import FinancialAssistantChatPage
from tests.steps.financial_demo_common_steps import (
    read_bank_balance,
    read_card_balances,
    record_replies,
    template_values,
    text_step,
)
from tests.utils.financial_demo_text import FinancialDemoTexts, normalise

# The page checks the bot server every 15 seconds (BR-007). The wait covers one full period plus the check itself.
NEXT_STATUS_CHECK_TIMEOUT_MS = 20_000
ONLINE_INDICATOR = re.compile(r"\bon\b")
OFFLINE_INDICATOR = re.compile(r"\boff\b")
HTTP_SERVER_ERROR = 500
EMPTY_REPLY_LIST = "[]"


# ---------- Given: network conditions (route mocking, registered before the page talks to the bot) ----------

@given("the bot status check is held back")
def hold_status_check(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_state.held = chat_page.hold_status_check()


@given("the bot status check cannot reach the bot server")
def fail_status_check(chat_page: FinancialAssistantChatPage) -> None:
    chat_page.fail_status_check()


@given("the bot replies are held back")
def hold_bot_replies(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_state.held = chat_page.hold_bot_replies()


@given("the bot cannot be reached for messages")
def fail_bot_replies(chat_page: FinancialAssistantChatPage) -> None:
    chat_page.fail_bot_replies()


@given("the bot answers messages with a server error")
def bot_answers_server_error(chat_page: FinancialAssistantChatPage) -> None:
    chat_page.answer_bot_replies_with(HTTP_SERVER_ERROR, "")


@given("the bot answers messages with an empty reply list")
def bot_answers_empty_list(chat_page: FinancialAssistantChatPage) -> None:
    chat_page.answer_bot_replies_with(200, EMPTY_REPLY_LIST)


@given(text_step('the bot answers messages with the test data "{column}"'))
def bot_answers_test_data(chat_page: FinancialAssistantChatPage, fd_testdata: dict[str, str], column: str) -> None:
    chat_page.answer_bot_replies_with(200, fd_testdata[column])


@given("the messages sent to the bot are being recorded")
def record_messages(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_state.recorded_requests = chat_page.record_webhook_requests()


# ---------- When ----------

@when("the held status check is released")
def release_status_check(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_page.release(chat_state.held)


@when("the held bot reply is released")
def release_bot_reply(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    """Lets the message reach the real bot and waits until every reply is shown (the bot can take several seconds)."""
    chat_page.release(chat_state.held)
    chat_page.wait_until_ready()


@when("the bot server becomes reachable for status checks again")
def restore_status_check(chat_page: FinancialAssistantChatPage) -> None:
    chat_page.restore_status_check()


@when("the bot can be reached for messages again")
def restore_bot_replies(chat_page: FinancialAssistantChatPage) -> None:
    chat_page.restore_bot_replies()


@when(text_step('the customer submits the "{key}" without waiting for the reply'))
def submit_without_waiting(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str
) -> None:
    chat_state.earlier_values["bot messages before"] = chat_page.bot_messages.count()
    chat_page.submit(fd_texts.text(key))


@when(text_step('the customer submits the "{key}" and the chat settles'))
def submit_and_settle(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    chat_state.earlier_values["bot messages before"] = chat_page.bot_messages.count()
    chat_page.submit(fd_texts.text(key))
    chat_page.wait_until_ready()


@when(text_step('the customer submits the "{key}" with the Enter key while the reply is pending'))
def submit_while_pending(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    chat_page.submit_with_enter(fd_texts.text(key))


@when("the customer submits an empty message")
def submit_empty(chat_page: FinancialAssistantChatPage) -> None:
    chat_page.submit("")


@when(text_step('the customer submits the test data "{column}" with the Enter key'))
def submit_test_data_with_enter(chat_page: FinancialAssistantChatPage, fd_testdata: dict[str, str], column: str) -> None:
    chat_page.submit_with_enter(fd_testdata[column])


@when("the customer reads their bank balance and credit card balances again")
def read_new_customer_data(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    chat_state.earlier_values["new balance"] = read_bank_balance(chat_page, fd_texts)
    chat_state.earlier_values["new cards"] = read_card_balances(chat_page, fd_texts)


# ---------- Then ----------

@then("the chat shows the header, the connection status, the New chat button and the day label")
def startup_header(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts) -> None:
    expect(chat_page.heading).to_have_text(fd_texts.ui_pattern("header"))
    expect(chat_page.connection_status).to_be_visible()
    expect(chat_page.new_chat_button).to_be_visible()
    expect(chat_page.day_label).to_have_text(fd_texts.ui_pattern("day label"))


@then("the chat shows the opening message and the six suggestions")
def startup_opening_and_suggestions(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts) -> None:
    expect(chat_page.bot_messages.first).to_have_text(fd_texts.ui_pattern("opening message"))
    expect(chat_page.suggestions).to_have_text(fd_texts.items("suggestions"))


@then("the message box shows its placeholder next to the Send button and has the focus")
def startup_message_box(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts) -> None:
    expect(chat_page.message_input).to_have_attribute("placeholder", fd_texts.ui_pattern("message placeholder"))
    expect(chat_page.send_button).to_be_visible()
    expect(chat_page.message_input).to_be_focused()


@then(text_step('the connection status reads the "{key}"'))
def status_reads(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.connection_status).to_have_text(fd_texts.ui_pattern(key))


@then(text_step('the connection status reads the "{key}" with the online indicator'))
def status_online(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.connection_status).to_have_text(fd_texts.ui_pattern(key))
    expect(chat_page.status_indicator).to_have_class(ONLINE_INDICATOR)


@then(text_step('the connection status reads the "{key}" with the offline indicator'))
def status_offline(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.connection_status).to_have_text(fd_texts.ui_pattern(key))
    expect(chat_page.status_indicator).to_have_class(OFFLINE_INDICATOR)


@then(text_step('the connection status reads the "{key}" by the next periodic check'))
def status_by_next_check(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.connection_status).to_have_text(fd_texts.ui_pattern(key), timeout=NEXT_STATUS_CHECK_TIMEOUT_MS)


@then(text_step('the latest user message is the "{key}" and the message box is empty'))
def latest_user_message_and_empty_box(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.user_messages.last).to_have_text(fd_texts.text(key))
    expect(chat_page.message_input).to_have_value("")


@then(text_step('the latest user message is the "{key}"'))
def latest_user_message(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.user_messages.last).to_have_text(fd_texts.text(key))


@then(text_step('the latest user message is the button title "{title}"'))
def latest_user_message_title(chat_page: FinancialAssistantChatPage, title: str) -> None:
    expect(chat_page.user_messages.last).to_have_text(title)


@then(text_step('the only user message is the "{key}"'))
def only_user_message(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.user_messages).to_have_text([fd_texts.text(key)])


@then(text_step('the recorded message carries the sender and the "{key}"'))
def recorded_sender_and_message(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str
) -> None:
    body = chat_page.webhook_request_body(chat_state.recorded_requests[-1])
    assert set(body) == {"sender", "message"} and body["sender"], f"Unexpected request body fields: {body}"
    assert body["message"] == fd_texts.text(key), f"Unexpected message in the request body: {body}"


@then(text_step('the recorded message carries the payload of the "{title}" button'))
def recorded_payload(chat_page: FinancialAssistantChatPage, chat_state: ChatState, title: str) -> None:
    offered = chat_page.webhook_response_body(chat_state.recorded_requests[-2])
    payloads = [b["payload"] for r in offered for b in r.get("buttons", []) if b["title"] == title]
    assert payloads, f'The bot offered no "{title}" button: {offered}'
    sent = chat_page.webhook_request_body(chat_state.recorded_requests[-1])["message"]
    assert sent == payloads[0] and sent != title, f'Expected the payload {payloads[0]!r} to be sent, got {sent!r}'


@then("the bot replies are shown in the order the bot returned them")
def replies_in_order(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    returned = chat_page.webhook_response_body(chat_state.recorded_requests[-1])
    expected = [normalise(r["text"]) for r in returned if r.get("text")]
    shown = [normalise(text) for text in chat_state.replies]
    assert shown == expected, f"Shown {shown}, returned {expected}"


@then("the chat is ready for the next message")
def chat_ready(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts) -> None:
    expect(chat_page.typing_indicator).to_have_count(0)
    expect(chat_page.send_button).to_be_enabled()
    expect(chat_page.message_input).to_be_focused()


@then("the Send button is disabled and the typing indicator is shown")
def pending_state(chat_page: FinancialAssistantChatPage) -> None:
    expect(chat_page.send_button).to_be_disabled()
    expect(chat_page.typing_indicator).to_be_visible()


@then("the Send button stays disabled while the first reply is shown")
def disabled_during_display(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    before = chat_state.earlier_values["bot messages before"]
    expect(chat_page.bot_messages.nth(before)).to_be_visible()
    expect(chat_page.send_button).to_be_disabled()


@then(text_step('the replies shown are the "{first}" followed by the "{second}"'))
def replies_shown(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, first: str, second: str
) -> None:
    chat_page.wait_until_ready()
    before = chat_state.earlier_values["bot messages before"]
    shown = record_replies(chat_state, chat_page.bot_message_texts()[before:])
    values = template_values(chat_state, chat_page)
    assert len(shown) == 2 and fd_texts.match(first, shown[0], **values) and fd_texts.match(second, shown[1], **values), (
        f'Expected the "{first}" then the "{second}", got {shown}'
    )


@then("no user message is shown")
def no_user_message(chat_page: FinancialAssistantChatPage) -> None:
    expect(chat_page.user_messages).to_have_count(0)


@then("the message box is empty")
def message_box_empty(chat_page: FinancialAssistantChatPage) -> None:
    expect(chat_page.message_input).to_have_value("")


@then("no message was sent to the bot")
def nothing_sent(chat_state: ChatState) -> None:
    assert not chat_state.recorded_requests, f"{len(chat_state.recorded_requests)} message(s) were sent to the bot"


@then("exactly one message was sent to the bot")
def one_sent(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    chat_page.wait_until_ready()
    assert len(chat_state.recorded_requests) == 1, f"{len(chat_state.recorded_requests)} messages were sent to the bot"


@then("every button of that group is disabled")
def group_disabled(chat_page: FinancialAssistantChatPage) -> None:
    buttons = chat_page.latest_reply_buttons
    expect(buttons).not_to_have_count(0)
    for index in range(buttons.count()):
        expect(buttons.nth(index)).to_be_disabled()


@then(text_step('the chat shows the "{key}"'))
def notice_shown(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, key: str) -> None:
    expect(chat_page.system_notices.last).to_have_text(fd_texts.pattern(key, **template_values(chat_state, chat_page)))


@then("no bot message is added")
def no_bot_message_added(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    expect(chat_page.bot_messages).to_have_count(chat_state.earlier_values["bot messages before"])


@then("the chat shows only the opening message")
def only_opening_message(chat_page: FinancialAssistantChatPage, fd_texts: FinancialDemoTexts) -> None:
    expect(chat_page.bot_messages).to_have_text([fd_texts.ui_pattern("opening message")])
    expect(chat_page.user_messages).to_have_count(0)
    expect(chat_page.day_label).to_have_text(fd_texts.ui_pattern("day label"))


@then("the new customer's data differs from the noted data")
def new_customer_data_differs(chat_state: ChatState) -> None:
    new_balance = chat_state.earlier_values["new balance"]
    new_cards = chat_state.earlier_values["new cards"]
    assert (new_balance, new_cards) != (chat_state.balance, chat_state.cards), (
        f"The new chat shows the same data as before: balance {new_balance}, cards {new_cards}"
    )


@then("every recorded sender ID has the documented format")
def sender_format(chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    pattern = re.compile(fd_texts.text("sender id pattern"))
    senders = [chat_page.webhook_request_body(r)["sender"] for r in chat_state.recorded_requests]
    assert senders and all(pattern.fullmatch(s) for s in senders), f"Sender IDs {senders} do not match {pattern.pattern}"


@then("the two recorded sender IDs differ")
def senders_differ(chat_page: FinancialAssistantChatPage, chat_state: ChatState) -> None:
    senders = [chat_page.webhook_request_body(r)["sender"] for r in chat_state.recorded_requests]
    assert len(senders) == 2 and senders[0] != senders[1], f"Expected two different sender IDs, got {senders}"
