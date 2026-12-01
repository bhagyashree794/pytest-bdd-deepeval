@app_financial_demo
Feature: Transaction search
  The customer searches their spending at a vendor or their earnings in a time frame. The assistant asks the
  missing details, confirms the search and reports the result (BR-035, BR-037 to BR-040, BR-044).

  Background:
    Given the customer has opened the Financial Assistant chat

  @regression @TC_FD_089 @BR_035 @BR_044 @REQ_FD_022
  Scenario: A spending request starts the search form
    When the customer sends the "spend search request"
    And the customer answers any search question with the test data vendor and time frame
    Then the vendor question came before the time frame question
    And the assistant's last message is the spend search confirmation for the test data vendor

  @regression @TC_FD_090 @BR_035 @REQ_FD_023
  Scenario: An earnings request asks no vendor
    When the customer sends the "earnings search request"
    Then the assistant asks to confirm the deposit search between the test data "Period Start" and "Period End"
    And no vendor question was asked

  @regression @TC_FD_093 @BR_037 @REQ_FD_022
  Scenario Outline: Known vendors are accepted case-insensitively
    Given the customer has sent the "spend search request without details"
    When the customer names the test data "<vendor>" vendor
    Then the assistant's last message is the "search time question"
    When the customer sends the test data "Time Frame"
    Then the assistant's last message is the "spend search confirmation question"

    Examples:
      | vendor        |
      | Vendor        |
      | Second Vendor |
      | Third Vendor  |

  @regression @TC_FD_094 @BR_037 @REQ_FD_022
  Scenario: An unknown vendor is rejected and the question is asked again
    Given the customer has sent the "spend search request without details"
    When the customer sends the test data "Vendor"
    Then the assistant replies with the "unknown vendor reply" followed by the "vendor question"

  @regression @TC_FD_095 @BR_038 @REQ_FD_022 @REQ_FD_023
  Scenario: Last month becomes the previous calendar month in the confirmation
    Given the customer has sent the "spend search request without details"
    And the customer has named the test data "Vendor" vendor
    When the customer sends the test data "Time Frame"
    Then the assistant asks to confirm the spend search for the previous calendar month

  @regression @TC_FD_096 @BR_038 @REQ_FD_022 @REQ_FD_023
  Scenario: A single month is a one-month interval in month format
    Given the customer has sent the "earnings search request without time frame"
    When the customer sends the test data "Time Frame"
    Then the assistant asks to confirm the deposit search between the test data "Period Start" and "Period End"

  @regression @TC_FD_097 @BR_038 @REQ_FD_022 @REQ_FD_023
  Scenario: An unrecognised time frame is rejected
    Given the customer has sent the "spend search request without details"
    And the customer has named the test data "Vendor" vendor
    When the customer sends the test data "Time Frame"
    Then the assistant replies with the "invalid time frame reply" followed by the "search time question"

  @regression @TC_FD_098 @BR_039
  Scenario: The spend and deposit search confirmations use Yes and No
    When the customer sends the "spend search request"
    Then the assistant's last message is the spend search confirmation for the test data vendor
    And the latest reply offers the buttons "Yes" and "No"
    When the customer starts a new chat
    And the customer sends the "earnings search request"
    Then the assistant's last message is the "deposit search confirmation question"
    And the latest reply offers the buttons "Yes" and "No"

  @regression @TC_FD_101 @BR_040 @REQ_FD_022
  Scenario: A period with no matching transactions reports zero
    Given the customer has sent the "spend search request without details"
    And the customer has named the test data "Vendor" vendor
    When the customer sends the test data "Time Frame"
    Then the assistant's last message is the "spend search confirmation question"
    When the customer chooses "Yes"
    Then the assistant reports no transactions at the vendor

  @regression @TC_FD_102 @BR_040 @REQ_FD_022
  Scenario: No at the search confirmation cancels the search
    Given the customer has sent the "spend search request"
    When the customer chooses "No"
    Then the assistant replies with the "search cancelled"
    And the assistant's reply does not include the "spend search result"
