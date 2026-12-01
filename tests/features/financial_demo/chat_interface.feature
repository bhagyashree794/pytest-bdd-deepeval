@app_financial_demo
Feature: Financial Assistant chat interface
  The chat page shows its start-up elements, sends messages to the bot, shows the replies and
  reports the connection state (BR-001 to BR-011).

  @smoke @TC_FD_001 @BR_001 @REQ_FD_032
  Scenario: The chat shows all start-up elements
    When the customer opens the Financial Assistant chat
    Then the chat shows the header, the connection status, the New chat button and the day label
    And the chat shows the opening message and the six suggestions
    And the message box shows its placeholder next to the Send button and has the focus

  @regression @TC_FD_002 @BR_001 @REQ_FD_032
  Scenario: The status shows connecting until the first status check completes
    Given the bot status check is held back
    When the customer opens the Financial Assistant chat
    Then the connection status reads the "connecting status"
    When the held status check is released
    Then the connection status reads the "online status" with the online indicator

  @smoke @TC_FD_003 @BR_002 @REQ_FD_032
  Scenario: A sent message appears as a user message and the bot replies follow
    Given the customer has opened the Financial Assistant chat
    And the messages sent to the bot are being recorded
    When the customer sends the "greeting"
    Then the latest user message is the "greeting" and the message box is empty
    And the recorded message carries the sender and the "greeting"
    And the bot replies are shown in the order the bot returned them
    And the chat is ready for the next message

  @regression @TC_FD_004 @BR_002 @REQ_FD_032
  Scenario: While a request is pending Send is disabled and the typing indicator shows
    Given the customer has opened the Financial Assistant chat
    And the bot replies are held back
    When the customer submits the "greeting" without waiting for the reply
    Then the Send button is disabled and the typing indicator is shown
    When the held bot reply is released
    Then the chat is ready for the next message

  @regression @TC_FD_005 @BR_003
  Scenario: An empty message is not sent
    Given the customer has opened the Financial Assistant chat
    And the messages sent to the bot are being recorded
    When the customer submits an empty message
    Then no user message is shown
    And no message was sent to the bot

  @regression @TC_FD_006 @BR_003
  Scenario: A whitespace-only message is not sent and the message box is cleared
    Given the customer has opened the Financial Assistant chat
    And the messages sent to the bot are being recorded
    When the customer submits the test data "Message" with the Enter key
    Then no user message is shown
    And the message box is empty
    And no message was sent to the bot

  @regression @TC_FD_007 @BR_003
  Scenario: A message cannot be sent while a previous request is pending
    Given the customer has opened the Financial Assistant chat
    And the messages sent to the bot are being recorded
    And the bot replies are held back
    When the customer submits the "greeting" without waiting for the reply
    And the customer submits the "help request" with the Enter key while the reply is pending
    And the held bot reply is released
    Then exactly one message was sent to the bot
    And the only user message is the "greeting"

  @regression @TC_FD_008 @BR_004 @REQ_FD_032
  Scenario: Six suggestions show the documented labels
    When the customer opens the Financial Assistant chat
    Then the chat shows the opening message and the six suggestions

  @regression @TC_FD_009 @BR_004 @REQ_FD_032
  Scenario: A suggestion sends its label and the suggestions remain after a new chat
    Given the customer has opened the Financial Assistant chat
    When the customer chooses the "transfer charges question" suggestion
    Then the latest user message is the "transfer charges question"
    And the assistant replies with the "transfer charges reply"
    When the customer starts a new chat
    Then the chat shows only the opening message
    And the chat shows the opening message and the six suggestions

  @regression @TC_FD_011 @BR_005 @REQ_FD_032
  Scenario: A bot button shows its title, sends its payload and disables its group
    Given the customer has opened the Financial Assistant chat
    And the messages sent to the bot are being recorded
    And the customer has sent the "human request"
    When the customer chooses "Helpdesk Assistant"
    Then the latest user message is the button title "Helpdesk Assistant"
    And the recorded message carries the payload of the "Helpdesk Assistant" button
    And every button of that group is disabled

  @regression @TC_FD_012 @BR_006
  Scenario: Several replies show in order and Send is enabled only after the last one
    Given the customer has opened the Financial Assistant chat
    When the customer submits the "greeting" without waiting for the reply
    Then the Send button stays disabled while the first reply is shown
    And the replies shown are the "greeting reply" followed by the "help reply"
    And the chat is ready for the next message

  @regression @TC_FD_013 @BR_007 @REQ_FD_032
  Scenario: The status shows offline when the bot server cannot be reached at load
    Given the bot status check cannot reach the bot server
    When the customer opens the Financial Assistant chat
    Then the connection status reads the "offline status" with the offline indicator
    And the chat shows the opening message and the six suggestions

  @regression @TC_FD_014 @BR_007 @REQ_FD_032
  Scenario: The status recovers to online at the next periodic check
    Given the bot status check cannot reach the bot server
    When the customer opens the Financial Assistant chat
    Then the connection status reads the "offline status" with the offline indicator
    When the bot server becomes reachable for status checks again
    Then the connection status reads the "online status" by the next periodic check

  @regression @TC_FD_015 @BR_008 @REQ_FD_032
  Scenario: A network failure on send shows the notice and the offline status
    Given the customer has opened the Financial Assistant chat
    And the bot cannot be reached for messages
    When the customer submits the "greeting" and the chat settles
    Then the chat shows the "network error notice"
    And the connection status reads the "offline status" with the offline indicator
    And the latest user message is the "greeting"
    And the chat is ready for the next message
    When the bot can be reached for messages again
    And the customer sends the "greeting"
    Then the assistant replies with the "greeting reply" followed by the "help reply"
    And the connection status reads the "online status" with the online indicator

  @regression @TC_FD_016 @BR_008 @REQ_FD_032
  Scenario: A server error answer is treated like a failure
    Given the customer has opened the Financial Assistant chat
    And the bot answers messages with a server error
    When the customer submits the "greeting" and the chat settles
    Then the chat shows the "network error notice"
    And the connection status reads the "offline status" with the offline indicator
    And the chat is ready for the next message

  @regression @TC_FD_018 @BR_009
  Scenario: An empty reply list shows the no-reply notice
    Given the customer has opened the Financial Assistant chat
    And the bot answers messages with an empty reply list
    When the customer submits the "greeting" and the chat settles
    Then the chat shows the "empty reply notice"
    And the connection status reads the "online status" with the online indicator
    And the chat is ready for the next message

  @regression @TC_FD_019 @BR_010
  Scenario: A reply with neither text nor image shows no bot message
    Given the customer has opened the Financial Assistant chat
    And the bot answers messages with the test data "Mocked Reply"
    When the customer submits the "greeting" and the chat settles
    Then no bot message is added
    And the connection status reads the "online status" with the online indicator
    And the chat is ready for the next message

  @regression @TC_FD_020 @BR_011 @REQ_FD_032
  Scenario: New chat clears the log and starts a new customer
    Given the customer has opened the Financial Assistant chat
    And the customer has noted their bank balance
    And the customer has noted their credit card balances
    When the customer starts a new chat
    Then the chat shows only the opening message
    And the message box is empty
    When the customer reads their bank balance and credit card balances again
    Then the new customer's data differs from the noted data

  @regression @TC_FD_021 @BR_011 @REQ_FD_032
  Scenario: The sender ID has the documented format and changes on every new chat
    Given the customer has opened the Financial Assistant chat
    And the messages sent to the bot are being recorded
    When the customer sends the "greeting"
    And the customer starts a new chat
    And the customer sends the "greeting"
    Then every recorded sender ID has the documented format
    And the two recorded sender IDs differ
