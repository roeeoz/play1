# Structure — Guestbook empty state

## What changes
- After this story, a visitor to an empty guestbook is invited to write the first entry instead of only reading "No comments yet."
- Adds: none
- Changes: `Guestbook page`, which gets an empty-state block inviting the visitor to write the first entry (the story names this screen)
- Shows the change in its components only: none. Every other screen stays as it is today.
System type: existing -- the guestbook page already exists: `src/guestbook/templates/guestbook.html` (branch `origin/halo/feat/play-21`)
Devices: desktop, landscape, 1280×800

## Personas
- **Anonymous visitor**: no sign-in. On an empty guestbook they need a clear sign that they can be the first to write. Today they see only a grey italic "No comments yet."

## User interaction
```mermaid
flowchart LR
  A[Guestbook page] -- "Sign the first entry: page shows it" --> A
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Guestbook page | invite the first entry | empty-state block replacing "No comments yet.": invite heading, short line pointing to the form above | default, empty | play1-79db628f23/src/guestbook/templates/guestbook.html (branch `origin/halo/feat/play-21`) |

## Open branches
- Should the invitation get its own button, or only point to the form that is already on the page? Assumed: text only, because the form is already above it. The Sign button stays the one primary action (teal #0F766E, per the brand rule).
