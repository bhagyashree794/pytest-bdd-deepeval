@app_financial_demo
Feature: Questions and task switches during a task
  A question asked in the middle of a task is answered and the task resumes. Starting another task asks
  whether to switch, and after a switch the customer can go back to the first task (BR-025, BR-045 to BR-047).

  Background:
    Given the customer has opened the Financial Assistant chat

  @regression @TC_FD_046 @BR_025 @REQ_FD_027
  Scenario: A balance question inside the transfer form is answered and the transfer resumes
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has started a transfer to a known recipient
    When the customer sends the "bank balance question"
    Then the assistant answers with the noted bank balance followed by the "transfer continue question"
    And the latest reply offers the buttons "Yes" and "No, cancel the transfer"
    And the assistant's reply does not include the "invalid amount reply"
    When the customer chooses "Yes"
    Then the assistant's last message is the "transfer amount question"

  @regression @TC_FD_047 @BR_025 @REQ_FD_027
  Scenario: A recipients question inside the payment form is answered and the payment resumes
    Given the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    When the customer sends the "recipients question"
    Then the assistant lists the known recipients followed by the "payment continue question"
    And the latest reply offers the buttons "Yes" and "No, cancel the transaction"
    When the customer chooses "Yes"
    Then the assistant's last message is the "payment amount question"

  @regression @TC_FD_048 @BR_025 @REQ_FD_027
  Scenario: A transfer-charge question inside the search form is answered and the search resumes
    Given the customer has sent the "spend search request"
    When the customer sends the "transfer charges question"
    Then the assistant replies with the "transfer charges reply" followed by the "search continue question"
    And the latest reply offers the buttons "Yes" and "No, cancel the search"
    When the customer chooses "Yes"
    Then the assistant's last message is the spend search confirmation for the test data vendor

  @regression @TC_FD_112 @BR_045 @REQ_FD_026
  Scenario Outline: Starting another task during a transfer asks to switch and No resumes the transfer
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has started a transfer to a known recipient
    When the customer sends the "<other request>"
    Then the assistant asks whether to switch from the "money transfer" to the "<other task>"
    When the customer chooses "No"
    Then the assistant resumes the "money transfer" with the "transfer amount question"

    Examples:
      | other request                         | other task          |
      | payment request                       | credit card payment |
      | spend search request without details  | transaction search  |

  @regression @TC_FD_113 @BR_045 @REQ_FD_026
  Scenario Outline: Starting another task during a card payment asks to switch and No resumes the payment
    Given the customer has noted their credit card balances
    And the customer has started a payment for one of their noted cards
    When the customer sends the "<other request>"
    Then the assistant asks whether to switch from the "credit card payment" to the "<other task>"
    When the customer chooses "No"
    Then the assistant resumes the "credit card payment" with the "payment amount question"

    Examples:
      | other request                         | other task         |
      | transfer request                      | money transfer     |
      | spend search request without details  | transaction search |

  @regression @TC_FD_114 @BR_045 @REQ_FD_026
  Scenario Outline: Starting another task during a search asks to switch and No resumes the search
    Given the customer has sent the "spend search request without details"
    And the customer has named the test data "Vendor" vendor
    When the customer sends the "<other request>"
    Then the assistant asks whether to switch from the "transaction search" to the "<other task>"
    When the customer chooses "No"
    Then the assistant resumes the "transaction search" with the "search time question"

    Examples:
      | other request    | other task          |
      | transfer request | money transfer      |
      | payment request  | credit card payment |

  @regression @TC_FD_115 @BR_046 @REQ_FD_026
  Scenario: Yes to the switch runs the new task, then offers to go back
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has started a transfer to a known recipient
    And the customer has sent the "spend search request"
    When the customer chooses "Yes"
    Then the assistant's reply includes the switch message from the "money transfer" to the "transaction search"
    And the assistant's last message is the spend search confirmation for the test data vendor
    When the customer chooses "Yes"
    Then the assistant's reply includes the "spend search result"
    And the assistant's last message is the go-back question for the "money transfer"
    And the latest reply offers the buttons "Yes" and "No"

  @regression @TC_FD_116 @BR_047 @REQ_FD_026
  Scenario: Yes to the go-back question resumes the first task with its details
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has switched from a transfer to a completed spend search
    When the customer chooses "Yes"
    Then the assistant's last message is the "transfer amount question"
    When the customer enters an amount below their bank balance
    Then the assistant replies with the "transfer confirmation question"

  @regression @TC_FD_117 @BR_047 @REQ_FD_026
  Scenario: No to the go-back question ends the flow
    Given the customer has noted their bank balance
    And the customer has noted their known recipients
    And the customer has switched from a transfer to a completed spend search
    When the customer chooses "No"
    Then the assistant replies with the "what else question"
    When the customer sends the "greeting"
    Then the assistant replies with the "greeting reply" followed by the "help reply"
