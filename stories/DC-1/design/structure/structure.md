# DC-1 Dark-mode toggle — Structure

## What changes
- After this story: the user can switch the app between a light and a dark theme from one labelled toggle.
- Screens added: `Settings` (a standalone page opened by its URL, with no entry point).
- Screens changed: none. Screens removed: none.
- Screens that show the change only in the components they have today: none.
- Every other screen stays as it is today. This journey passes through no other screen.
System type: internal -- designer answer: "(a) internal, desktop only. Standalone page opened by its URL, no entry point. Keep it to one screen."; product memory: "The project's users are internal developers"
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Internal developer**: one of the project's users (product memory). Needs to switch between a light and a dark theme from one obvious control. Pain point: the app has no way to change its theme today.

## User interaction

```mermaid
flowchart LR
    S[Settings] -->|"Turn dark mode on"| S
    S -->|"Turn dark mode off"| S
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Settings | switch app theme light/dark | page title "Settings"; one labelled toggle "Dark mode" | default (light theme, toggle off); dark (dark theme, toggle on) | new |

## Open branches
- Does the change apply and persist without a save button? The document assumes the theme changes as soon as the toggle is flipped, with no save button, and is kept for the next visit, because the story asks for "one labelled toggle" only.
- Which theme does a first visit show? The document assumes light with the toggle off, the simplest starting point, because the story does not mention the system's theme setting.
