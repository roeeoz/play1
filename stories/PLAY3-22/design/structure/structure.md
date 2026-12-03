# Structure — PLAY3-22: dark-mode toggle on Preferences

## What changes

- New for the user: switch the product between light and dark mode from Preferences.
- Screens added: none.
- Screens changed: `Preferences` — gains a "Dark mode" toggle; drawn on a minimal layout, as no source shows today's screen.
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
| Preferences | Set personal preferences, now including dark mode | minimal layout: "Preferences" heading; "Dark mode" toggle switch with its label | default (toggle off, light); dark (toggle on, screen in dark mode) | not found |

## Open branches

- Does the toggle apply at once or only on a Save action? Assumed: applies at once, no Save, so the journey stays one step.
- Which devices? No source shows the product's layout; assumed the default `desktop, landscape, 1280×800`.
