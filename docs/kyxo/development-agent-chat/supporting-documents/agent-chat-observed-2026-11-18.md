# Agent chat — observed behavior (evidence of current behavior only)

- Captured: 2026-11-18, private Playwright browser, single test account, project "Kyxo Overview Bhagyashree".
- Status: **evidence only**. Not an approved requirement; never the source of an expected result.
- Note: this message was sent to the real repository `bhagyashree794/kyxoAI` by mistake during exploration (the intended target was the Kyxo AI assistant). Future tests must use a sandbox repository.

## Composer (before sending)

| Element | Accessible name / text |
|---|---|
| Panel heading | "New session" (level 2) |
| Empty-state text | "Start a new session below" |
| Starter chips | group "Ways to start": buttons "Plan a change", "Fix a bug", "Review code", "Investigate an issue" |
| Input | textbox "Describe a task, bug, or feature..." |
| Add context | button "Add work items" |
| Send | button "Send" — **disabled** while the input was empty |
| Repository | combobox showing "bhagyashree794/kyxoAI" |
| Branch | button "Branch: main" |
| Run mode | button "Run mode: Auto" |
| Model | button "Model: Auto, recommended" |
| Execution routing | button "Execution routing: Auto" |

## After sending "What can you help me with?" (Run mode Auto, branch main)

| Time after Send | Observation |
|---|---|
| ~5 s | URL changed to `/…/development/sessions/<sessionId>`. Header title "What Can You Help Me" (derived from the message). Sessions list: new row under "Today" with state "Working". Header showed "Private". |
| ~5 s | Working branch text shown: `kyxo/feat-what-help-795537`. "Copy transcript" control. Activity panel: "Activity 1 event", "Dev session "What Can You Help Me" created.", then "Assembling context…". |
| ~5 s | Composer replaced by follow-up input "Queue a follow-up…" with buttons "Stop" and "Queue"; Run mode / Model / Execution routing still shown (Model locked). |
| ~30 s | Title changed to "Define Task Scope and Objectives" (auto-generated). Activity: "Initialized session", still "Assembling context…". No agent output yet. |
| Stop clicked | Run stopped. List state afterwards: "Failed" (observed 2026-11-18). On 2026-11-19 the same session showed state "Ready" with a Cancelled status icon (see `docs/kyxo/development-sessions/`, TC-008/TC-010). |

## Session header controls observed

heading (title), button "Sharing: Private. Open sharing settings", button "Session details", button "Refresh session", button "Session work items".

## Not observed

Any agent output (plan, code changes, diffs, checks, review findings), the Needs input / approval dock, Completed state with Changes / Review / PR / CI chips, PR creation, acceptance verdicts, Plan only run mode, read-only execution routing, and whether the working branch was pushed to GitHub.
