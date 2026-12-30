# Structure — QA-20261223B-S5 B status banner

## What changes
- After this story: the user opens one page and sees at a glance that all systems are operational.
- Adds: `Status page` (a page holding only a green status banner, "All systems operational").
- Changes: none. Removes: none.
- Shows the change in existing components: none.
- Every other screen: none in the journey; the product has no screens yet.

System type: internal -- story: "English, desktop only, internal tool, new screen (there is no existing product screen)"

Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Internal developer** — needs a quick, unambiguous read of system status; any extra clutter slows the glance.

## User interaction
```mermaid
flowchart LR
  A[Status page]
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Status page | show overall system status | green status banner with text "All systems operational" | default | new |

## Open branches
none
