# Structure — QA-20261225-S2 Badge

## What changes
- After this story: the user can see a visitor's badge, with the visitor's name, host and date, on one card.
- Screens added: Visitor badge.
- Existing screens changed: none. Removed: none.
- Existing screens that only show the change: none; there are no other screens.
System type: internal -- story: "Desktop only (1280x800)"; only the internal type is a single desktop layout at 1280×800
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Visitor badge viewer**: needs the visitor's name, host and date at a glance on one card; must see clearly when a badge is no longer valid.

## User interaction
```mermaid
flowchart LR
  A[Visitor badge]
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Visitor badge | show one visitor's badge | badge card: visitor name, host name, date | default, loading, expired | new |

## Open branches
none — the story decides everything and asks for no questions.
