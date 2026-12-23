# Structure — QA-20261223-S5 Feedback form page

## What changes
- After this story: a user can send feedback (topic + message) from a standalone page.
- Screens added: Send feedback.
- Screens changed: none. Screens removed: none.
- Screens that only show the change: none. Every other screen: none (new product, no existing screens).
System type: internal -- story: "This is a new product with no existing screens; it is an internal tool."
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Internal tool user** — wants to report a bug or idea quickly; needs one short form and a clear sign it was sent.

## User interaction
```mermaid
flowchart LR
  A[Send feedback] -- "Send (message filled)" --> A
  A -- "Send another" --> A
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Send feedback | send one feedback message | Topic select (Bug, Idea, Other); Message text area (required); Send button (primary, teal); thank-you text; "Send another" link | default, sent | new |

## Open branches
- What happens on Send with an empty Message? Assumed: the browser's required-field check blocks sending, no extra state, since the story allows exactly two states.
- Default Topic value? Assumed: Bug preselected, so no empty-select case.
