@app_financial_demo
Feature: Money transfer
  The customer transfers money to a known recipient. The assistant asks the recipient, the amount and
  a confirmation, and records the transfer only after "Yes" (BR-026 to BR-029, BR-041, BR-044).

  Background:
    Given the customer has opened the Financial Assistant chat
    And the customer has noted their bank balance
    And the customer has noted their known recipients

  @smoke @TC_FD_049 @BR_026 @BR_044 @REQ_FD_013
  Scenario: The transfer form asks recipient, amount and confirmation in order
    When the customer sends the "transfer request"
    Then the assistant replies with the "recipient question"
    When the customer names a known recipient by full name
    Then the assistant replies with the "transfer amount question"
    When the customer enters an amount below their bank balance
    Then the assistant replies with the "transfer confirmation question"
    And the latest reply offers the buttons "Yes" and "No, cancel the transaction"

  @regression @TC_FD_052 @BR_027 @REQ_FD_014
  Scenario: A known recipient given by full name is accepted
    Given the customer has sent the "transfer request"
    When the customer names a known recipient by full name
    Then the assistant replies with the "transfer amount question"
    When the customer enters an amount below their bank balance
    Then the assistant replies with the "transfer confirmation question"

  @regression @TC_FD_053 @BR_027 @REQ_FD_014
  Scenario: A lowercase first name is accepted as the full title-case name
    Given the customer has sent the "transfer request"
    When the customer names a known recipient by lowercase first name
    Then the assistant replies with the "transfer amount question"
    When the customer enters an amount below their bank balance
    Then the assistant replies with the "transfer confirmation question"

  @regression @TC_FD_054 @BR_027 @REQ_FD_014
  Scenario: An unknown recipient is rejected and the question is asked again
    Given the customer has sent the "transfer request"
    When the customer sends the test data "Unknown Name"
    Then the assistant says the test data "Unknown Name" is not a known recipient
    And the assistant's last message is the "recipient question"

  @regression @TC_FD_055 @BR_027 @BR_043 @REQ_FD_014
  Scenario: Typing cancel at the recipient question is not taken as a recipient name
    Given the customer has sent the "transfer request"
    When the customer sends the test data "Message"
    Then the assistant does not take the test data "Message" as a recipient name
    And the assistant cancels the transfer or asks whether to continue it
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged

  @regression @TC_FD_056 @BR_028 @REQ_FD_015
  Scenario Outline: Whole-dollar amounts with and without the currency sign are accepted
    Given the customer has started a transfer to a known recipient
    When the customer enters an amount below their bank balance written as the test data "<format>"
    Then the assistant replies with the "transfer confirmation question"

    Examples:
      | format         |
      | Message        |
      | Second Message |

  @regression @TC_FD_057 @BR_028 @REQ_FD_015
  Scenario: An amount equal to the bank balance is accepted
    Given the customer has started a transfer to a known recipient
    When the customer enters an amount equal to their bank balance
    Then the assistant replies with the "transfer confirmation question"
    When the customer chooses "No, cancel the transaction"
    Then the assistant replies with the "transfer cancelled"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged

  @regression @TC_FD_058 @BR_028 @REQ_FD_015
  Scenario: An amount one cent above the bank balance is rejected
    Given the customer has started a transfer to a known recipient
    When the customer enters an amount one cent above their bank balance
    Then the assistant replies with the "insufficient funds reply" followed by the "transfer amount question"

  @regression @TC_FD_059 @BR_028 @REQ_FD_015
  Scenario: A non-numeric amount is rejected
    Given the customer has started a transfer to a known recipient
    When the customer sends the test data "Message"
    Then the assistant replies with the "invalid amount reply" followed by the "transfer amount question"

  @regression @TC_FD_063 @BR_029 @REQ_FD_016
  Scenario: The transfer confirmation has the documented text and buttons
    Given the customer has started a transfer to a known recipient
    When the customer enters an amount below their bank balance
    Then the assistant replies with the "transfer confirmation question"
    And the latest reply offers the buttons "Yes" and "No, cancel the transaction"

  @smoke @TC_FD_064 @BR_029 @REQ_FD_016
  Scenario: Yes records the transfer and lowers the bank balance by the amount
    Given the customer has reached the transfer confirmation for an amount below their bank balance
    When the customer chooses "Yes"
    Then the assistant replies with the "transfer success"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance reduced by the amount

  @regression @TC_FD_065 @BR_029 @REQ_FD_016
  Scenario: Cancelling the transfer records nothing
    Given the customer has reached the transfer confirmation for an amount below their bank balance
    When the customer chooses "No, cancel the transaction"
    Then the assistant replies with the "transfer cancelled"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged

  @regression @TC_FD_066 @BR_041 @REQ_FD_016 @REQ_FD_021
  Scenario: An unclear answer at the confirmation does not execute the transfer
    Given the customer has reached the transfer confirmation for an amount below their bank balance
    When the customer sends the test data "Message"
    Then the assistant's last message is the "transfer confirmation question"
    And the assistant's reply does not include the "transfer success"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged
