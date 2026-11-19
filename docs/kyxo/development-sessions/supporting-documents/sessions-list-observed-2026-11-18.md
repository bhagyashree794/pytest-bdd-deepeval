# Sessions list — observed structure (evidence of current behavior)

- Captured: 2026-11-18, private Playwright browser, test account (single user level)
- Location: Development tab, project "Kyxo Overview Bhagyashree" (route `/workspaces/:ws/projects/:p/development`; a session opens at `/…/development/sessions/:sessionId`)
- Status: **evidence only**. This records what the running application showed. It is not an approved requirement and does not define expected behavior.

## Page behavior observed

- Opening Development first shows a spinner, "Loading development tools…", then renders the page.
- The page heading is "Development" (level 1). The left panel is labelled "Sessions"; the right panel shows "New session" (composer) or the selected session.

## Sessions list structure (accessibility tree)

| Element | Accessible name / text |
|---|---|
| Panel toggle | button "Collapse sessions" |
| New session | button "New Session" |
| Search | textbox "Search..." |
| Refresh | button "Refresh session list" |
| Filter tabs | tablist "Which sessions": tab "All" (selected by default), tab "Mine", tab "Shared" |
| Groups | group "Today" (heading level 3), group "Older" (heading level 3) |
| Session row | button whose name combines status, title, sharing, repository, date and state, e.g. "Completed Build Hotel Booking Website with React bhagyashree794/kyxoAI · Nov 5 Ready" |
| Row action | button "Archive session" (one per row) |
| Footer | button "Show archived", button "Repositories" |

## Rows observed (2026-11-18)

| Group | Status prefix | Title | Sharing | Date | State |
|---|---|---|---|---|---|
| Today | Failed | Define Task Scope and Objectives | — | (today) | Failed |
| Older | Completed | Build Hotel Booking Website with React | — | Nov 5 | Ready |
| Older | Completed | Build To Do List Application | Shared with Kyxo Overview Bhagyashree | Nov 5 | Ready |
| Older | Completed | Add Comment Line to README | — | Nov 4 | Ready |
| Older | Completed | Build Employee Task Management System | — | Nov 4 | Ready |
| Older | Completed | Initialize a Shopping Website Project | — | Nov 4 | Ready |
| Older | Failed | Initialize Shopping Website Project With Tests | — | Nov 3 | Failed |
| Older | Failed | Plan Change to Main Branch | — | Nov 3 | Failed |
| Older | Completed | Review Shopping Website Code | 2 people | Nov 3 | Ready |
| Older | Completed | Build DEM Charge Trajectory Software | 2 people | Oct 30 | Ready |
| Older | Completed | Build Playwright Learning Chatbot UI | — | Oct 30 | Ready |
| Older | Completed | Create a New Branch in Github | — | Oct 29 | Ready |
| Older | Completed | Dvelop a Website | — | Oct 29 | Ready |
| Older | Completed | Design Calculator with Add, Subtract, Multiply | Shared with Kyxo Overview Bhagyashree | Oct 28 | Ready |

All rows show repository `bhagyashree794/kyxoAI`.

## Transient states observed

- While a session was running, its row showed state "Working" under "Today" (2026-11-18).
- That session ("What Can You Help Me", later renamed by the app to "Define Task Scope and Objectives") was stopped with the Stop button and then showed state "Failed". This session was created accidentally during exploration.
- The title of a new session changed automatically from the first message ("What Can You Help Me") to a generated title ("Define Task Scope and Objectives") within about 30 seconds.

## Selected session header (when a session is open)

- heading (level 2) with the session title
- button "Sharing: Private. Open sharing settings" (shows "Private")
- button "Session details", button "Refresh session", button "Session work items"
- working branch text (e.g. `kyxo/feat-what-help-795537`), "Activity N event" toggle, "Copy transcript"

## Not yet observed

Search results, Mine / Shared tab contents, Show archived view, archive / unarchive behavior and confirmation, Share dialog, "Needs input" and "Needs owner" states, empty states, error states.
