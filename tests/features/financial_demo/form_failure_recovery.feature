@app_financial_demo
Feature: Recovery from repeated invalid answers
  After two consecutive invalid answers the assistant explains the question where an explanation exists and
  asks whether to continue. "Yes" resumes the task and the cancel button stops it without changes (BR-042, BR-043).

  Background:
    Given the customer has opened the Financial Assistant chat

  @regression @TC_FD_104 @BR_042 @REQ_FD_025
  Scenario: Two invalid recipients show the recipient list, then the continue question
    Given the customer has noted their known recipients
    And the customer has sent the "transfer request"
    And the customer has sent the test data "Unknown Name"
    When the customer sends the test data "Second Unknown Name"
    Then the assistant lists the noted known recipients followed by the "transfer continue question"
    And the latest reply offers the buttons "Yes" and "No, cancel the transfer"

  @regression @TC_FD_105 @BR_042 @REQ_FD_025
  Scenario: A valid answer resets the failure counter
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has sent the "transfer request"
    And the customer has sent the test data "Unknown Name"
    And the customer has named a known recipient by full name
    When the customer sends the test data "Message"
    Then the assistant replies with the "invalid amount reply" followed by the "transfer amount question"

  @regression @TC_FD_106 @BR_042 @REQ_FD_025
  Scenario: Two invalid cards show the card list with balances, then the continue question
    Given the customer has noted their credit card balances
    And the customer has sent the "payment request"
    And the customer has sent the test data "Invalid Card"
    When the customer sends the test data "Second Invalid Card"
    Then the assistant explains the noted card balances followed by the "payment continue question"
    And no reply contains raw template text

  @regression @TC_FD_107 @BR_042 @REQ_FD_025
  Scenario: Two invalid amounts go straight to the continue question
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has started a transfer to a known recipient
    And the customer has sent the test data "Message"
    When the customer sends the test data "Message"
    Then the assistant's last message is the "transfer continue question"
    And the latest reply offers the buttons "Yes" and "No, cancel the transfer"
    And the assistant gives no explanation of the question

  @regression @TC_FD_108 @BR_043 @REQ_FD_025
  Scenario: Yes at the continue question resumes the transfer with the recipient kept
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has started a transfer to a known recipient
    And the customer has sent the test data "Message"
    When the customer sends the test data "Message"
    Then the assistant's last message is the "transfer continue question"
    When the customer chooses "Yes"
    Then the assistant's last message is the "transfer amount question"
    When the customer enters an amount below their bank balance
    Then the assistant replies with the "transfer confirmation question"

  @regression @TC_FD_109 @BR_043 @REQ_FD_025
  Scenario: Cancelling at the transfer continue question changes nothing
    Given the customer has noted their bank balance
    And the customer has sent the "transfer request"
    And the customer has sent the test data "Unknown Name"
    When the customer sends the test data "Second Unknown Name"
    Then the assistant's last message is the "transfer continue question"
    When the customer chooses "No, cancel the transfer"
    Then the assistant replies with the "transfer cancelled"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged

  @regression @TC_FD_110 @BR_043 @REQ_FD_025
  Scenario: Cancelling at the payment continue question changes nothing
    Given the customer has noted their bank balance
    And the customer has noted their credit card balances
    And the customer has sent the "payment request"
    And the customer has sent the test data "Invalid Card"
    When the customer sends the test data "Second Invalid Card"
    Then the assistant's last message is the "payment continue question"
    When the customer chooses "No, cancel the transaction"
    Then the assistant replies with the "payment cancelled"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged
    When the customer sends the "card list request"
    Then the card balances equal the noted card balances

  @regression @TC_FD_111 @BR_043 @REQ_FD_025
  Scenario: Cancelling at the search continue question cancels the search
    Given the customer has sent the "spend search request without details"
    And the customer has sent the test data "Vendor"
    When the customer sends the test data "Second Vendor"
    Then the assistant's last message is the "search continue question"
    When the customer chooses "No, cancel the search"
    Then the assistant replies with the "search cancelled"
    And the assistant's reply does not include the "spend search result"
