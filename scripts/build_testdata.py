"""Create or refresh the Financial Demo sheets of docs/testdata.xlsx (Financial Demo / chat-assistant).

Sheets written (other sheets in the workbook are left untouched):
- "FinancialDemo": one row per automated standard test case, keyed by "TC ID" (TC-FD-nnn). Holds the static,
  test-case-specific inputs (phrasings, unknown names, vendors, time frames, mocked replies, documented ranges).
- "FinancialDemoText": shared texts keyed by "Key". Kind "User" = a customer phrasing, "Bot" = an approved reply
  template (business-rule.md wording; placeholders in braces are filled by the steps), "UI" = chat.html labels.

Mock account data (balances, recipients, card balances) is random per sender and is never stored here:
the steps read the sender's own data first. Run: python scripts/build_testdata.py
"""
from pathlib import Path

from openpyxl import Workbook, load_workbook

WORKBOOK = Path(__file__).resolve().parents[1] / "docs" / "testdata.xlsx"
CASE_SHEET = "FinancialDemo"
TEXT_SHEET = "FinancialDemoText"

CASE_HEADERS = [
    "TC ID", "Message", "Second Message", "Third Message", "Unknown Name", "Second Unknown Name",
    "Card", "Invalid Card", "Second Invalid Card", "Vendor", "Time Frame", "Payment Date",
    "Amount Keyword", "Mocked Reply", "Minimum", "Maximum", "Recipient Minimum", "Recipient Maximum",
    "Second Vendor", "Third Vendor", "Period Start", "Period End",
]

RECIPIENT_SEED = "Katy Parrow|Evan Oslo|William Baker|Karen Lancaster|Kyle Gardner|John Jacob|Percy Donald|Lisa Macintyre"
CARD_NAMES = "Iron Bank|Credit All|Emblem|Justice Bank"


def case(tc: int, **values: str) -> list[str]:
    columns = {header.lower().replace(" ", "_"): header for header in CASE_HEADERS[1:]}
    unknown = set(values) - set(columns)
    if unknown:
        raise KeyError(f"TC-FD-{tc:03d}: unknown columns {sorted(unknown)}")
    return [f"TC-FD-{tc:03d}"] + [values.get(key, "") for key in columns]


PAYMENT_DATE = "tomorrow"
SEARCH = {"vendor": "Target", "time_frame": "last month"}

CASES = [
    case(1), case(2), case(3), case(4), case(5),
    case(6, message="   "),
    case(7), case(8), case(9), case(11), case(12), case(13), case(14), case(15), case(16), case(18),
    case(19, mocked_reply='[{"recipient_id": "qa", "custom": {"note": "custom JSON only"}}]'),
    case(20), case(21), case(22), case(23), case(24), case(25), case(26), case(27),
    case(29, message="asdf qwer zxcv"),
    case(30, message="What's the weather like today?", second_message="Tell me a joke",
         third_message="I want to order a pizza"),
    case(31, message="Tell me a joke"),
    case(33), case(35), case(37), case(38, card=CARD_NAMES),
    case(39, message="What's my emblem card balance", card="Emblem"),
    case(40, message="What's my platinum card balance"),
    case(42, recipient_minimum="3", recipient_maximum="7"),
    case(44), case(46), case(47), case(48, **SEARCH), case(49),
    case(52), case(53), case(54, unknown_name="Zed Qa"), case(55, message="cancel"),
    case(56, message="{amount}", second_message="${amount}"),
    case(57), case(58), case(59, message="lots of money"),
    case(63), case(64), case(65), case(66, message="maybe later"),
    case(68, payment_date=PAYMENT_DATE),
    case(69, message="pay my {card} card ${amount} {date}", payment_date=PAYMENT_DATE),
    case(70, payment_date=PAYMENT_DATE),
    case(71, invalid_card="Platinum Rewards"),
    case(72, payment_date=PAYMENT_DATE),
    case(74, amount_keyword="current balance", payment_date=PAYMENT_DATE),
    case(75, amount_keyword="current balance"),
    case(76, amount_keyword="current balance"),
    case(77), case(79),
    case(80, payment_date=PAYMENT_DATE),
    case(81, payment_date="when the cows come home"),
    case(82, payment_date="from March 1st to March 5th"),
    case(84, payment_date=PAYMENT_DATE), case(87, payment_date=PAYMENT_DATE),
    case(89, **SEARCH), case(90, period_start="Jan 2019", period_end="Feb 2019"),
    case(93, vendor="TARGET", second_vendor="starbucks", third_vendor="Amazon", time_frame="last month"),
    case(94, vendor="Walmart"),
    case(95, **SEARCH), case(96, time_frame="in January 2019", period_start="Jan 2019", period_end="Feb 2019"),
    case(97, vendor="Target", time_frame="whenever"),
    case(98, **SEARCH), case(101, vendor="Target", time_frame="in January 2000"), case(102, **SEARCH),
    case(104, unknown_name="Zed Qa", second_unknown_name="Quinn Zorro"),
    case(105, unknown_name="Zed Qa", message="lots of money"),
    case(106, invalid_card="Platinum Rewards", second_invalid_card="Silver Card"),
    case(107, message="abc"),
    case(108, message="abc"),
    case(109, unknown_name="Zed Qa", second_unknown_name="Quinn Zorro"),
    case(110, invalid_card="Platinum Rewards", second_invalid_card="Silver Card"),
    case(111, vendor="Walmart", second_vendor="Costco"),
    case(112), case(113), case(114, vendor="Target"),
    case(115, **SEARCH), case(116, **SEARCH), case(117, **SEARCH),
    case(118), case(120),
    case(121, message='/trigger_handoff{"handoff_to":"helpdesk_assistant"}'),
    case(123, message='/handoff{"from_host":"helpdesk_assistant"}'),
    case(125, card=CARD_NAMES, minimum="20.00", maximum="500.00", recipient_minimum="3", recipient_maximum="7"),
    case(127), case(129, message="/restart"), case(130, recipient_minimum="3", recipient_maximum="7"),
]

USER, BOT, UI = "User", "Bot", "UI"
TEXTS = [
    # Customer phrasings (documented in the test case steps).
    ("greeting", USER, "hi"),
    ("help request", USER, "help"),
    ("goodbye", USER, "bye"),
    ("thanks", USER, "Thanks!"),
    ("bot question", USER, "are you a bot?"),
    ("human question", USER, "are you a human?"),
    ("acknowledgement", USER, "Ok"),
    ("bank balance question", USER, "What's my account balance?"),
    ("recipients question", USER, "Who can I send money to?"),
    ("card list request", USER, "Show my credit card accounts"),
    ("transfer charges question", USER, "What are the transfer charges?"),
    ("transfer request", USER, "I want to transfer money"),
    ("payment request", USER, "Pay off my credit card"),
    ("payment request without amount", USER, "I want to pay my credit card"),
    ("spend search request", USER, "What did I spend at Target last month?"),
    ("spend search request without details", USER, "How much did I spend?"),
    ("earnings search request", USER, "How much did I earn in January 2019"),
    ("earnings search request without time frame", USER, "How much did I earn"),
    ("human request", USER, "I want to talk to a human"),
    ("denial", USER, "No"),
    # Approved reply templates (domain.yml / actions.py wording as approved in business-rule.md).
    ("greeting reply", BOT, "Hi! I'm your Financial Assistant!"),
    ("help reply", BOT, "I can help you with your financial accounts.\nYou can ask me things like:\n"
                        "- What's my account balance?\n- Pay off my credit card\n"
                        "- What did I spend at Target last month?\n- I need to transfer money"),
    ("goodbye reply", BOT, "Bye"),
    ("thanks reply", BOT, "You're welcome :)"),
    ("bot statement", BOT, "I'm a virtual assistant made with Rasa."),
    ("thumbs-up reply", BOT, "\U0001F44D"),
    ("rephrase reply", BOT, "I didn't quite understand that. Could you rephrase?"),
    ("out-of-scope reply", BOT, 'Sorry, I\'m not sure how to respond to that. Type "help" for assistance.'),
    ("bank balance reply", BOT, "Your bank account balance is ${balance}."),
    ("changed bank balance reply", BOT,
     "Your bank account balance was ${earlier} and is now ${current} after transfers and payments."),
    ("card balance reply", BOT, "The current balance for your {card} account is ${card_balance}."),
    ("card list explanation", BOT, "You have the following credits cards:"),
    ("recipients heading", BOT, "These are your known recpients to whom you can send money:"),
    ("transfer charges reply", BOT,
     "You are entitled to six transfers within a statement cycle before being charged. "
     "For subsequent transfers you will be charged $10 per transaction."),
    ("recipient question", BOT, "Who do you want to transfer money to?"),
    ("transfer amount question", BOT, "How much money do you want to transfer?"),
    ("transfer confirmation question", BOT, "Would you like to transfer ${amount} to {name}?"),
    ("transfer success", BOT, "Successfully transferred ${amount} to {name}."),
    ("transfer cancelled", BOT, "Transfer cancelled."),
    ("unknown recipient reply", BOT, "Sorry, {name} is not in your list of known recipients."),
    ("insufficient funds reply", BOT, "Sorry, you don't have enough money to do that!"),
    ("invalid amount reply", BOT, "Sorry, I don't understand that payment amount."),
    ("card question", BOT, "Towards which credit card account do you want to make a payment?"),
    ("payment amount question", BOT, "How much do you want to pay?"),
    ("payment date question", BOT, "For which date would you like to schedule the payment?"),
    ("invalid card reply", BOT, "Sorry, that is not a valid credit card account to make payments towards."),
    ("invalid time frame reply", BOT, "Sorry, that's not a recognized time frame."),
    ("payment confirmation question", BOT,
     "Would you like to schedule a payment of ${amount} towards your {card} account for {date}?"),
    ("keyword payment confirmation question", BOT,
     "Would you like to schedule a payment of ${amount} (your {keyword}) towards your {card} account for {date}?"),
    ("specific insufficient funds reply", BOT,
     "The {keyword} on your {card} credit card is {amount}, so you have insufficient funds to pay it off."),
    ("keyword amount note", BOT, "I see you'd like to pay the {keyword}."),
    ("payment cancelled", BOT, "Credit card account payment cancelled."),
    ("vendor question", BOT, "For which vendor do you want to see transactions?  e.g Starbucks, Target, Amazon"),
    ("search time question", BOT, "In which timeframe would you like to search for transactions?"),
    ("unknown vendor reply", BOT, "Sorry, that's not a recognized vendor."),
    ("spend search confirmation question", BOT,
     "Do you want to search for transactions with {vendor} between {start} and {end}?"),
    ("deposit search confirmation question", BOT,
     "Do you want to search deposits made to your account between {start} and {end}?"),
    ("spend search result", BOT, "I found {count} transactions at {vendor} totalling ${total}."),
    ("search cancelled", BOT, "Transaction search cancelled."),
    ("transfer continue question", BOT, "Would you like to continue scheduling the money transfer?"),
    ("payment continue question", BOT, "Would you like to continue scheduling the credit card payment?"),
    ("search continue question", BOT, "Would you like to continue the transaction search?"),
    ("switch question", BOT,
     "We haven't completed the {current_task} yet. Are you sure you want to switch to {other_task}?"),
    ("resume message", BOT, "Ok, let's continue with the {current_task}."),
    ("switch message", BOT,
     "Great. Let's switch from the {current_task} to {other_task}. "
     "Once completed, you will have the option to switch back."),
    ("go back question", BOT, "Would you like to go back to the {current_task} now?."),
    ("what else question", BOT, "What else can I help you with?"),
    ("handoff acknowledgement", BOT, "It looks like you want to be transferred to a human agent."),
    ("handoff options", BOT, "I can't transfer you to a human, but I can transfer you to one of these bots"),
    ("handoff started", BOT, "Alright, I'll try to transfer you."),
    ("network error notice", BOT, "Can't reach the bot at {server}. Is the Rasa server running?"),
    ("empty reply notice", BOT, "(The bot didn't reply to that.)"),
    # chat.html labels (BR-001, BR-004, BR-007). "..." also matches the single ellipsis character.
    ("header", UI, "Financial Assistant"),
    ("connecting status", UI, "Connecting..."),
    ("online status", UI, "Online"),
    ("offline status", UI, "Offline"),
    ("day label", UI, "Today"),
    ("opening message", UI,
     "Hi! I'm your Financial Assistant. Ask me about your balance, payments, transfers or spending."),
    ("message placeholder", UI, "Type a message..."),
    ("suggestions", UI, "What's my account balance?|Who can I send money to?|I want to transfer money|"
                        "Pay my Emblem credit card|What are the transfer charges?|Show my credit card accounts"),
    ("sender id pattern", UI, "web-[a-z0-9]{8}"),
    ("card names", UI, CARD_NAMES),
    ("recipient seed names", UI, RECIPIENT_SEED),
]


def replace_sheet(workbook: Workbook, name: str, headers: list[str], rows: list[list[str]]) -> None:
    if name in workbook.sheetnames:
        del workbook[name]
    sheet = workbook.create_sheet(name)
    sheet.append(headers)
    for row in rows:
        sheet.append(row)


def main() -> None:
    workbook = load_workbook(WORKBOOK) if WORKBOOK.exists() else Workbook()
    if workbook.sheetnames == ["Sheet"]:
        del workbook["Sheet"]
    replace_sheet(workbook, CASE_SHEET, CASE_HEADERS, CASES)
    replace_sheet(workbook, TEXT_SHEET, ["Key", "Kind", "Text"], [list(t) for t in TEXTS])
    workbook.save(WORKBOOK)


if __name__ == "__main__":
    main()
