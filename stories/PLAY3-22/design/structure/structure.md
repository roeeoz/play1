# Structure — PLAY3-22: dark-mode toggle on Preferences

## What changes

- New for the user: switch the product between light and dark mode from Preferences.
- Screens added: none.
- Screens changed: `Preferences` — gains a "Dark mode" toggle.
- Screens that only show the change in their components: none. Every other screen stays as it is today, drawn rounded where the journey passes through it.

Devices: desktop, landscape, 1280×800

## Personas

- **Existing user** — already knows the Preferences screen; wants dark mode where they already set their preferences, without learning a new screen.

## User interaction

```mermaid
flowchart LR
    Before([Screen the user opens Preferences from]) -- "Open Preferences" --> Prefs[Preferences]
    Prefs -- "Turn Dark mode on / off" --> Prefs
    Prefs -- "Leave Preferences" --> After([Any other screen, in the chosen mode])
```

## Screen inventory

| Screen | Purpose | Main elements | States | Based on |
|---|---|---|---|---|
| Preferences | Set personal preferences, now including dark mode | "Dark mode" toggle switch with label; rest of the screen unknown (no source) | default (toggle off, light); dark (toggle on, screen in dark mode) | not found |

## Open branches

- No checkout or attached file shows the Preferences screen (play1 holds Python utilities, a JSON-only API and earlier design records only). The document assumes `not found`; a screenshot from the designer would let the next steps rebuild the real screen.
- Does the toggle apply at once or only on a Save action? Assumed: applies at once, no Save, so the journey stays one step.
- Which devices? No product layout is known; assumed `desktop, landscape, 1280×800`, the default.
