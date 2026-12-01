"""Transaction search (BR-035 to BR-040)."""
from datetime import date

from pytest_bdd import given, then, when

from tests.fixtures.financial_demo import ChatState
from tests.pages.financial_demo.chat_page import FinancialAssistantChatPage
from tests.steps.financial_demo_common_steps import record_replies, text_step
from tests.utils.financial_demo_text import FinancialDemoTexts

MONTH_FORMAT = "%b %Y"  # month-grain period text, for example "Jan 2019" (BR-038)
MAX_SEARCH_QUESTIONS = 2  # the search form asks at most the vendor and the time frame before confirming
NO_MATCH_COUNT, NO_MATCH_TOTAL = "0", "0.00"


def month_label(year: int, month: int) -> str:
    return date(year, month, 1).strftime(MONTH_FORMAT)


@given(text_step('the customer has named the test data "{column}" vendor'))
@when(text_step('the customer names the test data "{column}" vendor'))
def name_vendor(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_testdata: dict[str, str], column: str
) -> None:
    chat_state.vendor = fd_testdata[column].title()
    record_replies(chat_state, chat_page.send_message(fd_testdata[column]))


@when("the customer answers any search question with the test data vendor and time frame")
def answer_search_questions(
    chat_page: FinancialAssistantChatPage, chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str]
) -> None:
    answers = {"vendor question": fd_testdata["Vendor"], "search time question": fd_testdata["Time Frame"]}
    for _ in range(MAX_SEARCH_QUESTIONS):
        asked = next((key for key in answers if chat_state.replies and fd_texts.match(key, chat_state.replies[-1])), None)
        if asked is None:
            break
        chat_state.prompts.append(asked)
        record_replies(chat_state, chat_page.send_message(answers.pop(asked)))


@then("the vendor question came before the time frame question")
def vendor_before_time(chat_state: ChatState) -> None:
    asked = chat_state.prompts
    if "vendor question" in asked and "search time question" in asked:
        assert asked.index("vendor question") < asked.index("search time question"), f"Questions asked in order {asked}"


@then("the assistant's last message is the spend search confirmation for the test data vendor")
def spend_confirmation_for_vendor(chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str]) -> None:
    vendor = fd_testdata["Vendor"].title()
    assert chat_state.replies and fd_texts.match("spend search confirmation question", chat_state.replies[-1], vendor=vendor), (
        f"Expected the spend search confirmation for {vendor}, got {chat_state.replies}"
    )


@then(text_step('the assistant asks to confirm the deposit search between the test data "{start}" and "{end}"'))
def deposit_confirmation(
    chat_state: ChatState, fd_texts: FinancialDemoTexts, fd_testdata: dict[str, str], start: str, end: str
) -> None:
    values = {"start": fd_testdata[start], "end": fd_testdata[end]}
    assert chat_state.replies and fd_texts.match("deposit search confirmation question", chat_state.replies[-1], **values), (
        f"Expected the deposit search confirmation between {values['start']} and {values['end']}, got {chat_state.replies}"
    )


@then("no vendor question was asked")
def no_vendor_question(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    assert not fd_texts.matches_any("vendor question", chat_state.history), f"A vendor question was asked: {chat_state.history}"


@then("the assistant asks to confirm the spend search for the previous calendar month")
def previous_month_confirmation(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    today = date.today()
    previous_year, previous_month = (today.year - 1, 12) if today.month == 1 else (today.year, today.month - 1)
    values = {
        "vendor": chat_state.vendor,
        "start": month_label(previous_year, previous_month),
        "end": month_label(today.year, today.month),
    }
    assert chat_state.replies and fd_texts.match("spend search confirmation question", chat_state.replies[-1], **values), (
        f"Expected the {values['vendor']} search from {values['start']} to {values['end']}, got {chat_state.replies}"
    )


@then("the assistant reports no transactions at the vendor")
def no_transactions(chat_state: ChatState, fd_texts: FinancialDemoTexts) -> None:
    values = {"vendor": chat_state.vendor, "count": NO_MATCH_COUNT, "total": NO_MATCH_TOTAL}
    assert chat_state.replies and fd_texts.match("spend search result", chat_state.replies[-1], **values), (
        f"Expected 0 transactions at {chat_state.vendor} totalling $0.00, got {chat_state.replies}"
    )
