@app_financial_demo
Feature: Conversation basics
  The assistant answers greetings, help, goodbye, thanks and bot questions with its scripted replies,
  and handles unclear and out-of-scope messages without starting any task (BR-012 to BR-019).

  Background:
    Given the customer has opened the Financial Assistant chat

  @smoke @TC_FD_022 @BR_012 @REQ_FD_001
  Scenario: A greeting gets the greeting followed by the help text
    When the customer sends the "greeting"
    Then the assistant replies with the "greeting reply" followed by the "help reply"

  @regression @TC_FD_023 @BR_013 @REQ_FD_002
  Scenario: A help request returns the help text
    When the customer sends the "help request"
    Then the assistant replies with the "help reply"

  @regression @TC_FD_024 @BR_014 @REQ_FD_003
  Scenario: Goodbye is answered with Bye
    When the customer sends the "goodbye"
    Then the assistant replies with the "goodbye reply"

  @regression @TC_FD_025 @BR_015 @REQ_FD_004
  Scenario: Thanks is answered with you're welcome
    When the customer sends the "thanks"
    Then the assistant replies with the "thanks reply"

  @regression @TC_FD_026 @BR_016 @REQ_FD_005
  Scenario: Asking whether the user talks to a bot gets the virtual-assistant statement
    When the customer sends the "bot question"
    Then the assistant replies with the "bot statement"
    When the customer sends the "human question"
    Then the assistant replies with the "bot statement"

  @regression @TC_FD_027 @BR_017
  Scenario Outline: An acknowledgement right after an answer gets a thumbs-up
    Given the customer has sent the "<answered question>"
    When the customer sends the "acknowledgement"
    Then the assistant replies with the "thumbs-up reply"

    Examples:
      | answered question         |
      | help request              |
      | bank balance question     |
      | recipients question       |
      | transfer charges question |

  @smoke @TC_FD_029 @BR_018 @REQ_FD_006
  Scenario: Unclear text gets the rephrase request and starts nothing
    Given the customer has noted their bank balance
    When the customer sends the test data "Message"
    Then the assistant replies with the "rephrase reply"
    When the customer sends the "bank balance question"
    Then the bank balance reply shows the noted balance unchanged
    When the customer sends the "greeting"
    Then the assistant replies with the "greeting reply" followed by the "help reply"

  @regression @TC_FD_030 @BR_019 @REQ_FD_007
  Scenario Outline: Out-of-scope requests get the out-of-scope reply
    When the customer sends the test data "<request>"
    Then the assistant replies with the "out-of-scope reply"

    Examples:
      | request        |
      | Message        |
      | Second Message |
      | Third Message  |

  @regression @TC_FD_031 @BR_019 @REQ_FD_007
  Scenario: The out-of-scope reply reveals no account data
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has noted their credit card balances
    When the customer sends the test data "Message"
    Then the assistant replies with the "out-of-scope reply"
    And the reply mentions none of the noted account data
