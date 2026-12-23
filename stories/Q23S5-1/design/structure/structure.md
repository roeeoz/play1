# Structure — Q23S5-1 Service status

## What changes
- After this story: an internal user can see whether the service works and refresh that status.
- Screens added: Service status.
- Screens changed: none. Screens removed: none.
- Screens showing the change in their existing components: none. No other screens exist.

System type: internal -- story: "New product with no existing screens; internal tool."
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- Internal user: needs to know at a glance whether the service is up, and to re-check it on demand.

## User interaction
```mermaid
flowchart LR
  S[Service status] -- "Refresh" --> S
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Service status | show current service status | status line of text; Refresh button (primary, teal) | default (ok: "All systems work"), down ("Service is down") | new |

## Open branches
- Should Refresh show a loading or failed-check state? Assumed no: the story fixes exactly two states, so Refresh just re-shows ok or down.
