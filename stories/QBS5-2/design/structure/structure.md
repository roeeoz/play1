# Structure — QBS5-2: Reference code screen

## What changes
- After this story: an internal user opens one desktop screen and reads the reference code in a prominent banner, without searching for it.
- Screens added: `Reference code` (new).
- Existing screens changed: none. Removed: none.
- Existing screens that only show the change in their components: none.
- Every other screen: none in this journey; the product has no screens today (play1 holds scripts and a JSON API only).

System type: internal -- PRD §1.2: "המשתמשים הם עובדים פנימיים, דוברי אנגלית, שעובדים במחשב שולחני"; story: "בתור עובד פנימי שעובד במחשב שולחני"
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Internal employee (desktop, English)** — needs the exact reference code at a glance; pain point: hunting for it and reading a wrong code (risk RK1).

## User interaction
```mermaid
flowchart LR
    A([Open the internal tool]) -->|opens the reference code screen| B[Reference code]
    B -->|reads the code| C([Done — no further actions])
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Reference code | show the reference code prominently | top banner; reference code, verbatim from attached notes.md; banner background in the colour notes.md sets; short label "Reference code" | default | new |

## Open branches
- **Label beside the code:** should the banner carry a short label (e.g. "Reference code") or the code alone? Assumed a short English label, so the user knows what the code is; the code itself stays exactly as in notes.md.
- **Banner colour vs. brand teal:** notes.md sets a green background, not the brand teal #0F766E. Assumed notes.md wins, as the PRD (§7) assumes: the teal rule covers primary action buttons only, and this screen has none.
- **Loading / error states:** the screen shows a fixed code and no data load. Assumed `default` only; no loading, empty or error state.
