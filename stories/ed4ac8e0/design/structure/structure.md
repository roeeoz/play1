# Structure — A nickname form

## What changes
- After this story: the user can enter a nickname and save it.
- Screens added: `Nickname form`.
- Existing screens changed: none. Removed: none.
- Existing screens that only show the change: none.
- Every other screen stays as it is today; the product has no screens yet.

System type: internal -- story: "English, desktop only, internal tool, new screen (there is no existing product screen)"
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Internal developer** — uses the project's internal tools; needs to set a nickname quickly with no extra steps.

## User interaction
```mermaid
flowchart LR
  N[Nickname form] -->|types nickname, clicks Save| N
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Nickname form | enter and save a nickname | "Nickname" text field; Save button (primary, teal #0F766E, white text) | default | new |

## Open branches
- What happens after Save (confirmation, validation, redirect) is not specified. The document assumes none: the story asks for exactly one screen in one state, `default`.
