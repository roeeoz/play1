# Greeting settings screen — Structure

## What changes

- After this story a person can set their display name and greeting language (English or Hebrew) on a screen and save them; today the greeting tool is command-line only.
- Adds: `Greeting settings`.
- Changes: none. Removes: none.
- Shows the change in existing components: none. Every other part of play1 stays as it is today (no screens exist to draw rounded).

System type: internal -- product memory users-internal-devs-shell-substitution: "The project's users are internal developers"; story: "Desktop only."
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas

- **Internal developer** — uses play1's greeting tool; needs to set the name and language the greeting uses once, without editing anything by hand. Pain point: today there is no screen for this, only the command line.

## User interaction

```mermaid
flowchart LR
    GS[Greeting settings]
    GS -->|types display name, picks English or Hebrew, presses Save| GS
```

## Screen inventory

| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Greeting settings | set display name and greeting language | page title; display name text field; language choice (English / Hebrew); Save button (primary, teal #0F766E, white text); saved confirmation message | default (name typed, not saved); empty (nothing set yet); saved (confirmation shown) | new |

## Open branches

1. Does Save need a "name is blank" error or a saving/failed state? The document assumes neither, since the story names only two states (empty, saved); a blank name would leave Save disabled.
2. Does the screen itself switch to Hebrew (right-to-left) when Hebrew is picked? The document assumes no: the screen stays in English, left-to-right, and only the greeting's language changes.
3. Is the language choice two radio buttons or a dropdown? The document assumes two radio buttons, since there are only two options and both stay visible.
