# Structure — DW-1: dark-mode toggle on the settings page

## What changes
- After this story the user can switch the app between a light and a dark theme with one labelled toggle.
- Screens added: `Settings` (one labelled dark-mode toggle).
- Existing screens changed: none. Screens removed: none.
- Existing screens that only show the change in their components: none.
- Every other screen stays as it is today; the journey passes through none of them.
System type: internal -- product memory users-internal-devs-shell-substitution: "The project's users are internal developers"
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Internal developer (app user)** — wants to choose between a light and a dark theme for the app; today there is no setting for it, so the app has only one look.

## User interaction
```mermaid
flowchart LR
    Settings[Settings]
    Settings -- "Turn dark mode on" --> Settings
    Settings -- "Turn dark mode off" --> Settings
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Settings | switch the app's theme | page title "Settings"; one toggle labelled "Dark mode" | default (toggle off, light theme); dark (toggle on, dark theme) | new |

## Open branches
- How does the user reach Settings? Assumed: its own page at a direct address, with no new navigation on other screens, since the product has no app shell or menu today.
- Is the choice remembered, and what is the first-visit theme? Assumed: light by default, applied immediately when toggled and remembered on this browser. The story names no save step and no system-preference sync.
