# Guestbook entry count — Structure

## What changes
- New ability: visitors see how many guestbook entries there are, above the list.
- Screens added: none.
- Screens changed: `Guestbook list` — adds an entry-count line above the list.
- Screens showing the change in existing components: none. Every other screen stays as it is today.
System type: customer -- docs/plans/play-19/play-20/spec.md §1: "מבקר אנונימי ב-play1 (ללא הרשמה/התחברות) — משתמש הקצה העתידי של הדף"
Devices: desktop, landscape, 1280×800 (m); tablet, portrait, 768×1024 (s); phone, portrait, 360×800 (xs)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| xs | 360-599 | 4 | 16 | 16 | phone |
| s | 600-1023 | 8 | 16 | 24 | tablet |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas
- **Anonymous visitor** — reads the guestbook without signing in; wants to know at a glance how many messages there are, including when there are none.

## User interaction
```mermaid
flowchart LR
    A[Guestbook list]
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Guestbook list | read all entries, newest first | entry-count line above list ("12 entries" / "1 entry" / "No entries so far"); entry list (author, message, time) | default (many), one entry, empty | not found |

## Open branches
- The guestbook page has no source yet (the repo holds only the JSON API, `play1-79db628f23/src/guestbook/app.py`); the design draws a minimal list page around the count line. The story said to ask nothing, so this is assumed rather than asked.
