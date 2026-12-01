@app_financial_demo
Feature: Credit card payment
  The customer pays one of their credit cards. The assistant asks the card, the amount and the date, then
  a confirmation, and validates each answer (BR-030 to BR-034, BR-044).

  Background:
    Given the customer has opened the Financial Assistant chat

  @smoke @TC_FD_068 @BR_030 @BR_044 @REQ_FD_017
  Scenario: The payment form asks card, amount, date and confirmation in order
    Given the customer has noted their credit card balances
    When the customer sends the "payment request"
    Then the assistant replies with the "card question"
    When the customer names one of their noted cards
    Then the assistant replies with the "payment amount question"
    When the customer enters a small payment amount
    Then the assistant replies with the "payment date question"
    When the customer sends the test data "Payment Date"
    Then the assistant replies with the "payment confirmation question"

  @regression @TC_FD_069 @BR_030 @BR_034 @REQ_FD_017 @REQ_FD_021
  Scenario: A one-line payment request with card, amount and date asks for confirmation
    Given the customer has noted their bank balance
    And the customer has noted their credit card balances
    When the customer sends the one-line payment request of the test data "Message" for one of their noted cards
    Then the assistant replies with the "payment confirmation question"
    When the customer chooses "No, cancel the transaction"
    Then the assistant replies with the "payment cancelled"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged

  @regression @TC_FD_070 @BR_031 @REQ_FD_018
  Scenario: A card name is accepted case-insensitively and shown in title case
    Given the customer has noted their credit card balances
    And the customer has sent the "payment request"
    When the customer names one of their noted cards in upper case
    Then the assistant replies with the "payment amount question"
    When the customer enters a small payment amount
    And the customer sends the test data "Payment Date"
    Then the assistant replies with the "payment confirmation question"

  @regression @TC_FD_071 @BR_031 @REQ_FD_018
  Scenario: A card that is not the customer's is rejected
    Given the customer has noted their credit card balances
    And the customer has sent the "payment request"
    When the customer sends the test data "Invalid Card"
    Then the assistant replies with the "invalid card reply" followed by the "card question"

  @regression @TC_FD_072 @BR_032 @REQ_FD_019
  Scenario: A numeric payment amount is accepted with two decimals
    Given the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    When the customer enters a small payment amount
    Then the assistant replies with the "payment date question"
    When the customer sends the test data "Payment Date"
    Then the assistant replies with the "payment confirmation question"

  @regression @TC_FD_074 @BR_032 @REQ_FD_019
  Scenario: The current balance keyword resolves to the card's current balance
    Given the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    When the customer enters the test data "Amount Keyword" as the amount
    Then the assistant replies with the "payment date question"
    When the customer sends the test data "Payment Date"
    Then the assistant replies with the "keyword payment confirmation question"

  @regression @TC_FD_075 @BR_032 @REQ_FD_019
  Scenario: A keyword amount given before the card is resolved when the card arrives
    Given the customer has noted their credit card balances
    And the customer has sent the "payment request"
    When the customer enters the test data "Amount Keyword" before naming a card
    Then the assistant's reply includes the "keyword amount note"
    And the assistant's last message is the "card question"
    When the customer names one of their noted cards
    Then the assistant replies with the "payment date question"
    When the customer sends the test data "Payment Date"
    Then the assistant replies with the "keyword payment confirmation question"

  @regression @TC_FD_076 @BR_032 @REQ_FD_019
  Scenario: A keyword amount above the bank balance gets an insufficient-funds message
    Given the customer has noted their bank balance
    And the customer has noted their credit card balances
    And the customer has noted their known recipients
    And the customer has transferred enough money to leave a bank balance below one of their card balances
    And the customer has started a payment for that card
    When the customer enters the test data "Amount Keyword" as the amount
    Then the assistant says the funds are insufficient
    And the chat does not show the "empty reply notice"

  @regression @TC_FD_077 @BR_032 @REQ_FD_019
  Scenario: A numeric payment amount one cent above the bank balance is rejected
    Given the customer has noted their bank balance
    And the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    When the customer enters an amount one cent above their bank balance
    Then the assistant replies with the "insufficient funds reply" followed by the "payment amount question"

  @regression @TC_FD_079 @BR_032 @REQ_FD_019
  Scenario: A payment request without an amount asks for the amount
    Given the customer has noted their bank balance
    And the customer has noted their credit card balances
    And the customer has sent the "payment request without amount"
    When the customer names one of their noted cards
    Then the assistant replies with the "payment amount question"
    And the assistant's reply does not include the "keyword amount note"

  @regression @TC_FD_080 @BR_033 @REQ_FD_020
  Scenario: A single point in time is accepted and shown in the confirmation
    Given the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    And the customer has entered a small payment amount
    When the customer sends the test data "Payment Date"
    Then the assistant replies with the "payment confirmation question"

  @regression @TC_FD_081 @BR_033 @REQ_FD_020
  Scenario: Unrecognised date text is rejected
    Given the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    And the customer has entered a small payment amount
    When the customer sends the test data "Payment Date"
    Then the assistant replies with the "invalid time frame reply" followed by the "payment date question"

  @regression @TC_FD_082 @BR_033 @REQ_FD_020
  Scenario: A time interval is not accepted as the payment date
    Given the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    And the customer has entered a small payment amount
    When the customer sends the test data "Payment Date"
    Then the assistant replies with the "invalid time frame reply" followed by the "payment date question"

  @regression @TC_FD_084 @BR_034 @REQ_FD_021
  Scenario: The payment confirmation has the documented text and buttons
    Given the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    And the customer has entered a small payment amount
    When the customer sends the test data "Payment Date"
    Then the assistant replies with the "payment confirmation question"
    And the latest reply offers the buttons "Yes" and "No, cancel the transaction"

  @regression @TC_FD_087 @BR_034 @REQ_FD_021
  Scenario: Cancelling the payment changes nothing
    Given the customer has noted their bank balance
    And the customer has noted their credit card balances
    And the customer has reached the payment confirmation for one of their noted cards
    When the customer chooses "No, cancel the transaction"
    Then the assistant replies with the "payment cancelled"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged
    When the customer sends the "card list request"
    Then the card balances equal the noted card balances
