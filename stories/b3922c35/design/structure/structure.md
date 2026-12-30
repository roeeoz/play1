# Visitor book — filter by name and empty state — Structure

## What changes

- The visitor book page gets a name filter above the list of entries.
- When no entry matches the filter, the page shows a friendly message and a way to clear the filter.
- Nothing else changes: entries keep what the guestbook API returns (author, message, time), newest first.
- No visitor book page exists in the checkout today: the guestbook is a JSON API only (`src/guestbook/app.py`), so the page is mapped whole.

System type: `customer` — the checkout has no screens for the guestbook, and the visitor book is read by the public (visitors), not staff.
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

### Visitor (main persona)

- **Who**: Someone reading the visitor book, often looking for their own entry or one from a person they know.
- **Needs**: Narrow the list to one name quickly, on a phone as often as on a desktop.
- **Pain points**: Today they scroll the whole list; when a name is not there, they need to be told so plainly instead of facing a blank page.

## User interaction

```mermaid
flowchart TD
    Entry([Visitor opens the visitor book]) --> VB[Visitor book]
    VB -->|"Types a name in the filter"| VB
    VB -->|"Clears the filter"| VB
```

The filter narrows the list on the same page; loading, failure, filtered results and no matches are states of the Visitor book, not separate screens.

## Screen inventory

| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Visitor book | List the visitor book's entries and let a visitor narrow them by name | Page heading "Visitor book"; name filter: a text field labelled "Filter by name" with a clear (×) control; entry count ("12 entries" / "2 of 12 entries"); list of entries, newest first, each with author name, message and date; friendly no-match message with a "Clear filter" link | **default** — all entries, empty filter. **filtered** — a name typed, only matching entries, count shows "n of N". **no matches** — a name typed, nothing matches: friendly message naming what was typed ("No entries from “Dana” yet") and "Clear filter"; filter stays as typed. **empty book** — no entries at all: friendly message, filter hidden. **loading** — list placeholder while entries load, filter disabled. **load failed** — message that entries could not be loaded, with "Try again". | not found |

## Open branches

1. **How the filter matches.** The story says "by name" only. Assumed: it matches the entry's author name, case-insensitive, anywhere in the name ("ana" finds "Dana"), and updates as the visitor types — no Search button, so no primary action on the page.
2. **The empty book.** The story asks for a message "when nothing matches". Assumed: a book with no entries at all also gets a friendly message (its own wording, filter hidden), as a separate state. If you want only the no-match message, the **empty book** state drops.
3. **Loading and failure states.** The story names neither. Assumed: the page reads entries from the guestbook API, so it draws **loading** and **load failed**; drop them if you want the page kept to the three filter states.
4. **Removing entries.** Only an administrator may remove entries, and this story does not touch removal. Assumed: the page shows no remove control.
