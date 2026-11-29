# PLAY3-13 — Structure: "Create drafts for" on New Epic

## What changes

- **New for the user:** choose on New Epic whether the agent drafts the PRD only or the PRD and the stories, without asking in the chat.
- **Screens added:** none.
- **Screens changed:** `New Epic`: adds the "Create drafts for: PRD | PRD and stories" choice and one line under it that says what the agent will draft.
- **Screens that only show the change in their components:** none.
- **Every other screen stays as it is today:** `Primary navigation` (sidebar) before and `Epic conversation` after are drawn rounded.

## Personas

- **Product owner (PO)** — opens epics in Halo (`epic.create`). Needs to say up front how far the agent drafts; today that takes a chat message after the epic is created.

## User interaction

```mermaid
flowchart LR
  nav([Primary navigation]) -->|clicks New Epic| ne[New Epic]
  ne -->|keeps PRD, or picks PRD and stories; Create epic| conv([Epic conversation])
  ne -->|Cancel| nav
```

## Screen inventory

| Screen | Purpose | Main elements | States | Based on |
|---|---|---|---|---|
| New Epic | Name and create an epic; now also choose what the agent drafts | Added: "Create drafts for" two-option segmented choice (PRD / PRD and stories); one helper line under it naming what the agent drafts | default (PRD selected, line: the agent drafts the PRD); PRD and stories selected (line: the agent drafts the PRD and the stories) | `harel-pdlc-frontend-539650d6a7/src/halo/workspace/NewEpicPage.tsx` |

## Open branches

none

## Assumptions

Decided in auto mode; each is easy to change in the Design step.

- **Where does the choice sit?** Its own row under the Jira board and Confluence pills, above the local-tracker warning and the help text: the box and the pills keep their layout, so "everything else as today" holds.
- **What control?** A two-option segmented choice (single select, radio-group semantics) labelled "Create drafts for": two options read faster as a pair than as a dropdown.
- **Helper line wording?** PRD: "The agent drafts the PRD. You ask for the stories after you approve it." PRD and stories: "The agent drafts the PRD and the user stories together." Final copy is the Design step's.
- **While creating ("Creating…")?** The choice is disabled like the other fields; not a separate state to draw.
- **Does the selection survive a failed create?** Yes, like the text and files ("Your text and files are kept"); the error state itself is unchanged, so not drawn.
