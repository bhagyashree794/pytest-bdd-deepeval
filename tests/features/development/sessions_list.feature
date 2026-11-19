Feature: Development sessions list

  Background:
    Given the user is signed in to Kyxo with the test account
    And the user opens the Development page of the test project

  @smoke @TC_KYXO_SESS_001 @BR_KYXO_SESS_001 @REQ_KYXO_SESS_001
  Scenario: Sessions panel offers its documented controls
    Then the sessions panel offers search, new session, show archived and repositories controls

  @regression @TC_KYXO_SESS_002 @BR_KYXO_SESS_002 @REQ_KYXO_SESS_001
  Scenario: Each session is listed as its own entry
    Then more than one session is listed
    And each test data session is listed as its own entry
    And no session title is listed more than once

  @regression @TC_KYXO_SESS_003 @BR_KYXO_SESS_002 @BR_KYXO_SESS_007 @REQ_KYXO_SESS_001 @REQ_KYXO_SESS_008 @REQ_KYXO_SESS_009
  Scenario: Archiving one session does not affect another session
    Given the archive test session is in the default sessions list
    And the states of the test data sessions are noted
    When the user archives the archive test session
    Then the test data sessions are listed with their noted states
    When the user opens the archived sessions view
    And the user unarchives the archive test session
    And the user returns to the default sessions list
    Then the archive test session is in the default sessions list

  @smoke @TC_KYXO_SESS_006 @BR_KYXO_SESS_005 @REQ_KYXO_SESS_002
  Scenario: Finished sessions show the Ready state
    Then each test data session shows its expected state

  @smoke @TC_KYXO_SESS_007 @BR_KYXO_SESS_006 @REQ_KYXO_SESS_002
  Scenario: Failed sessions show the Failed state
    Then each test data session shows its expected state

  @regression @TC_KYXO_SESS_008 @BR_KYXO_SESS_007 @REQ_KYXO_SESS_008 @REQ_KYXO_SESS_009
  Scenario: Archived session is reached through Show archived and keeps its status state
    Given the archive test session is in the default sessions list
    And the archive test session shows its expected state
    When the user archives the archive test session
    And the user opens the archived sessions view
    Then the archive test session is listed in the archived sessions view
    And the archive test session shows its expected state
    When the user unarchives the archive test session
    And the user returns to the default sessions list
    Then the archive test session is in the default sessions list

  @regression @TC_KYXO_SESS_009 @BR_KYXO_SESS_007 @REQ_KYXO_SESS_008
  Scenario: Archived session is not shown in the default list
    Given the archive test session is in the default sessions list
    When the user archives the archive test session
    Then the archive test session is not in the default sessions list
    When the user opens the archived sessions view
    And the user unarchives the archive test session
    And the user returns to the default sessions list
    Then the archive test session is in the default sessions list

  @regression @TC_KYXO_SESS_010 @BR_KYXO_SESS_007 @REQ_KYXO_SESS_009
  Scenario: Archived session can be restored with its state unchanged
    Given the archive test session is in the default sessions list
    And the archive test session shows its expected state
    When the user archives the archive test session
    And the user opens the archived sessions view
    Then the archive test session is listed in the archived sessions view
    When the user unarchives the archive test session
    And the user returns to the default sessions list
    Then the archive test session is in the default sessions list
    And the archive test session shows its expected state

  @smoke @TC_KYXO_SESS_011 @BR_KYXO_SESS_008 @REQ_KYXO_SESS_003
  Scenario: Filter tabs are present and returning to All shows the sessions
    Then the filter tabs All, Mine and Shared are present
    When the user selects the "Mine" tab
    Then the "Mine" tab is selected
    When the user selects the "All" tab
    Then the "All" tab is selected
    And the sessions list shows the test data sessions

  @regression @TC_KYXO_SESS_012 @BR_KYXO_SESS_008 @REQ_KYXO_SESS_003
  Scenario: Mine tab shows sessions or an empty state
    When the user selects the "Mine" tab
    Then the "Mine" tab is selected
    And the sessions list shows sessions or an empty state without an error
    And the user is still on the Development page
    When the user selects the "All" tab
    Then the "All" tab is selected
    And the sessions list shows the test data sessions

  @regression @TC_KYXO_SESS_013 @BR_KYXO_SESS_008 @REQ_KYXO_SESS_003
  Scenario: Shared tab shows sessions or an empty state
    When the user selects the "Shared" tab
    Then the "Shared" tab is selected
    And the sessions list shows sessions or an empty state without an error
    And the user is still on the Development page
    When the user selects the "All" tab
    Then the "All" tab is selected
    And the sessions list shows the test data sessions

  @regression @TC_KYXO_SESS_014 @BR_KYXO_SESS_009 @REQ_KYXO_SESS_010
  Scenario: A session that is not shared is Private
    When the user opens the test data session
    Then the session sharing state is the test data sharing state
    And the sessions list is still displayed

  @smoke @TC_KYXO_SESS_017 @BR_KYXO_SESS_012 @REQ_KYXO_SESS_007
  Scenario: Selecting a session opens it for viewing
    When the user opens the test data session
    Then the session heading shows the test data session title
    And the sessions list is still displayed

  @smoke @TC_KYXO_SESS_018 @BR_KYXO_SESS_013 @REQ_KYXO_SESS_004
  Scenario: Searching by full title shows that session
    When the user searches the sessions list for the test data search text
    Then the sessions list shows the test data sessions
    And the test data excluded sessions are not listed

  @regression @TC_KYXO_SESS_019 @BR_KYXO_SESS_013 @REQ_KYXO_SESS_004
  Scenario: Searching by part of a title shows only matching sessions
    When the user searches the sessions list for the test data search text
    Then the sessions list shows the test data sessions
    And the test data excluded sessions are not listed
    And every listed session title contains the test data search text

  @regression @TC_KYXO_SESS_020 @BR_KYXO_SESS_013 @REQ_KYXO_SESS_004
  Scenario: Clearing the search shows the full list again
    When the user searches the sessions list for the test data search text
    And the user clears the search box
    Then the search box is empty
    And the sessions list shows the test data sessions

  @regression @TC_KYXO_SESS_021 @BR_KYXO_SESS_013 @REQ_KYXO_SESS_004
  Scenario: Search text that matches no title lists no session
    When the user searches the sessions list for the test data search text
    Then no session is listed
    And the test data excluded sessions are not listed
    When the user clears the search box
    Then the sessions list shows the test data sessions

  @smoke @TC_KYXO_SESS_022 @BR_KYXO_SESS_014 @REQ_KYXO_SESS_005
  Scenario: Refreshing the list keeps the user on the Development page
    When the user refreshes the session list
    Then the user is still on the Development page
    And the sessions list shows the test data sessions

  @regression @TC_KYXO_SESS_023 @BR_KYXO_SESS_015 @REQ_KYXO_SESS_006
  Scenario: Older sessions are listed under the Older heading
    Then the test data group heading is displayed
    And the test data sessions are listed under the test data group heading
