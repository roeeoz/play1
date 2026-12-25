# Structure — QA-20261225-S2 Ticket

## What changes
- The user can open one event ticket and read its event name, seat and date.
- Adds: `Event ticket`. Changes: none. Removes: none.
- Show the change in their components today: none. Every other screen: none; the product has no screens yet.
System type: internal -- story: "Desktop only (1280x800)" (the only catalog type that is desktop-only at 1280×800)
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Ticket holder** — needs the event name, seat and date at a glance; pain point: not knowing whether the ticket is still valid (expired).

## User interaction
```mermaid
flowchart LR
  T[Event ticket]
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Event ticket | show one ticket | ticket card: event name, seat, date | default, loading, expired | new |

## Open branches
- How the user reaches the ticket? The document assumes nothing before it: the story names one screen only.
- Which system type? The document assumes `internal`, because the story fixes desktop only at 1280×800 and says to ask no questions; `customer` would add tablet and phone layouts.
