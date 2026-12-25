# Structure — QA-20261225-S2 Contact card

## What changes
- Users can now see one person's contact details (name, role, email, phone) on a card and start a call to them with one button.
- Screens added: Contact card.
- Existing screens changed: none. Screens removed: none.
- Existing screens that only show the change: none.
- Every other screen stays as it is today. The journey passes through no other screen.

System type: internal -- story: "Desktop only (1280x800)"; product memory: "The project's users are internal developers"
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Colleague looking someone up**: an internal user at a desktop who needs one person's name, role, email and phone at a glance and wants to call them straight away, without copying the number by hand.

## User interaction
```mermaid
flowchart LR
    A[Contact card] -->|clicks Call| B([System dialer / calling app])
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Contact card | show one person's contact details; start a call | single centred card; two-letter initials in a rounded square; name; role; email; phone; one primary "Call" button (teal #0F766E, white text) opening a tel: link | default | new |

## Open branches
- What happens after "Call" is clicked? The document assumes it opens the phone number as a `tel:` link in the device's own calling app, outside the product, so no new screen or state is needed.
- Which system type is this? The document assumes `internal` because you asked for desktop only and the project's users are internal developers. `customer` would also add tablet and phone layouts.
