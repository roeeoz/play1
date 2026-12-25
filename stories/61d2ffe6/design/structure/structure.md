# Structure: Opening hours page

## What changes
- New: a visitor can see the site's opening hours and whether it is open right now, and find a phone number for questions.
- Screens added: Opening hours.
- Screens changed: none. Screens removed: none.
- Screens that only show the change: none. No other screens exist; nothing else changes.
System type: internal -- designer in this step's chat: "Use "internal": desktop only, as the story says. Do not add tablet or phone." (story: "Desktop only: no tablet, no phone")
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Site visitor (customer):** needs to know quickly when the site is open and whether it is open now; today has no page that says so.

## User interaction
```mermaid
flowchart LR
  OH[Opening hours]
  OH -- "reads status line and weekly hours" --> OH
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Opening hours | show weekly hours and current open/closed status | page title "Opening hours"; status line above the hours; hours list: Sun–Thu 09:00–17:00, Fri 09:00–13:00, Sat closed; holiday note under the hours "Closed on public holidays"; contact line at the bottom "Questions? Call 03-5550100" | default (open now), closed now | new |

## Open branches
- Which clock decides "open now"? Assumed: the business's local time, since the hours are the business's.
- Does the status line say "closed now" on a public holiday? Assumed: no; the holiday note is static text only, so the status follows the weekly hours, which keeps the page static.
