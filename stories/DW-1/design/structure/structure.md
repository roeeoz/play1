# DW-1 Dark-mode toggle on the settings page — Structure

## What changes

- New: the user can switch the app between a light and a dark theme with one labelled toggle.
- Screens added: `Settings`, with one labelled dark-mode toggle.
- Existing screens changed: none. Removed: none.
- Existing screens that only show the change: none. The repo has no settings page and no theme today. Every other screen stays as it is today and is drawn rounded where the journey passes through it.

System type: internal -- product memory `users-internal-devs-shell-substitution`: "The project's users are internal developers"; the story names no customers or public users ("As a user").
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas

- **Internal developer (app user)**: wants to pick a light or a dark theme. Today the app has no setting for this. Needs one obvious, labelled control and nothing more ("Keep it tiny").

## User interaction

```mermaid
flowchart LR
    A([App]) -- "Opens settings" --> B[Settings]
    B -- "Turns the dark-mode toggle on / off" --> B
    B -- "Leaves settings" --> A
```

## Screen inventory

| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Settings | Switch between the light and the dark theme | Page title "Settings"; one dark-mode toggle labelled "Dark mode" | default (toggle off, light theme); dark (toggle on, page in dark theme) | new |

## Open branches

- Does the choice stay after a reload, and does the first visit follow the OS theme? Assumed: the choice is remembered in this browser, and the first visit starts light. This is the simplest option that still makes the toggle useful.
- Where does the user open Settings from? The app has no navigation today. Assumed: Settings has its own page that the user reaches directly, and the entry point is left to the development story.
