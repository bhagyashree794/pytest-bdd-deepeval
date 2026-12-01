@app_financial_demo
Feature: Customer sessions
  Each sender has its own profile that no other sender's actions change, and a restart clears the
  conversation (BR-054, BR-055). Checked through the bot API with synthetic senders.

  @regression @TC_FD_127 @BR_054 @REQ_FD_030
  Scenario: One customer's transfer does not change another customer's data
    Given two new API customers "A" and "B" have noted their bank balances
    And API customer "A" has noted their known recipients
    When API customer "A" completes a transfer of an amount below their bank balance to a known recipient
    And both API customers ask for their bank balance again
    Then API customer "B" sees their noted bank balance unchanged
    And API customer "A" sees their noted bank balance reduced by the amount

  @regression @TC_FD_129 @BR_055 @REQ_FD_031
  Scenario: The restart command clears the transfer and starts a new session
    Given a new API customer has started a transfer to a known recipient
    When the API customer sends the test data "Message"
    And the API customer sends the "transfer request"
    Then the API customer's last reply is the "recipient question"
