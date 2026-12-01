@app_financial_demo
Feature: Account information
  The assistant answers questions about the bank balance, the credit card balances, the known recipients,
  the transfer charges and the observable mock data of the customer (BR-021 to BR-024, BR-053, BR-056).

  Background:
    Given the customer has opened the Financial Assistant chat

  @smoke @TC_FD_033 @BR_021 @REQ_FD_009
  Scenario: The bank balance reply has the documented format
    When the customer sends the "bank balance question"
    Then the assistant replies with the bank balance in dollars with two decimals

  @regression @TC_FD_035 @BR_021 @REQ_FD_009
  Scenario: After a confirmed transfer the balance reply states the earlier and the new balance
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has completed a transfer of an amount below their bank balance to a known recipient
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance reduced by the amount

  @regression @TC_FD_037 @BR_021 @REQ_FD_009
  Scenario: After the card list was shown a balance question returns the bank balance
    Given the customer has sent the "card list request"
    When the customer sends the "bank balance question"
    Then the assistant replies with the bank balance in dollars with two decimals

  @smoke @TC_FD_038 @BR_022 @REQ_FD_010
  Scenario: The card list shows all four cards in title case with no raw template text
    When the customer sends the "card list request"
    Then the assistant lists the balance of each of the test data "Card" names in dollars with two decimals
    And no reply contains raw template text

  @regression @TC_FD_039 @BR_022 @REQ_FD_010
  Scenario: A named card shows only that card's balance
    Given the customer has noted their credit card balances
    When the customer sends the test data "Message"
    Then the assistant replies with the noted balance of the test data "Card" only

  @regression @TC_FD_040 @BR_022 @REQ_FD_010
  Scenario: An unrecognised card name lists all four cards with no error
    When the customer sends the test data "Message"
    Then the assistant lists the balances of four cards
    And no reply is an apology or an error

  @regression @TC_FD_042 @BR_023 @REQ_FD_011
  Scenario: The recipients reply has the documented heading and title-case names
    When the customer sends the "recipients question"
    Then the assistant lists between the test data "Recipient Minimum" and "Recipient Maximum" recipients under the documented heading
    And every listed recipient is in title case and in the "recipient seed names"

  @regression @TC_FD_044 @BR_024 @REQ_FD_012
  Scenario: The transfer-charge question gets the documented answer
    When the customer sends the "transfer charges question"
    Then the assistant replies with the "transfer charges reply"

  @regression @TC_FD_125 @BR_053
  Scenario: Observable mock data stays within the documented sets and ranges
    When the customer sends the "card list request"
    Then the assistant lists the balance of each of the test data "Card" names between the test data "Minimum" and "Maximum"
    When the customer sends the "recipients question"
    Then the assistant lists between the test data "Recipient Minimum" and "Recipient Maximum" recipients under the documented heading
    And every listed recipient is in title case and in the "recipient seed names"

  @regression @TC_FD_130 @BR_056 @REQ_FD_033
  Scenario: Replies are in English across the main skills
    When the customer sends the "help request"
    Then the assistant replies with the "help reply"
    When the customer sends the "bank balance question"
    Then the assistant replies with the bank balance in dollars with two decimals
    When the customer sends the "recipients question"
    Then the assistant lists between the test data "Recipient Minimum" and "Recipient Maximum" recipients under the documented heading
    When the customer sends the "transfer charges question"
    Then the assistant replies with the "transfer charges reply"
