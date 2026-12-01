@app_financial_demo
Feature: Human handoff
  A request for a human is answered with the handoff options. Choosing a bot hands the conversation off,
  and a conversation handed over from another bot is greeted (BR-048 to BR-051).

  @regression @TC_FD_118 @BR_048 @REQ_FD_028
  Scenario: A request for a human gets the two messages and the bot button
    Given the customer has opened the Financial Assistant chat
    When the customer sends the "human request"
    Then the assistant replies with the "handoff acknowledgement" followed by the "handoff options"
    And the latest reply offers only the button "Helpdesk Assistant"

  @regression @TC_FD_120 @BR_049 @REQ_FD_028
  Scenario: Declining the handoff options asks what else the assistant can help with
    Given the customer has opened the Financial Assistant chat
    And the customer has sent the "human request"
    When the customer sends the "denial"
    Then the assistant replies with the "what else question"
    When the customer sends the "greeting"
    Then the assistant replies with the "greeting reply" followed by the "help reply"

  @regression @TC_FD_121 @BR_050 @REQ_FD_029
  Scenario: Choosing a handoff host returns the handoff text and the host details
    Given a new API customer has sent the "human request"
    When the API customer sends the test data "Message"
    Then the API replies include the "handoff started"
    And the API replies include a custom message with the handoff host and title

  @regression @TC_FD_123 @BR_051
  Scenario: A handoff from another bot is answered with the greeting only
    Given a new API customer
    When the API customer sends the test data "Message"
    Then the API replies are only the "greeting reply"
