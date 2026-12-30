# Guestbook — thank-you page after signing — Structure

## What changes

- A visitor signs the guestbook on a sign form (name and message) and, once the entry is saved, lands on a short thank-you page.
- The thank-you page thanks the visitor by the name they signed with and has one way back: a button to the visitor book.
- Only the sign form and the thank-you page are designed, in Hebrew, right to left; the visitor book itself stays as story b3922c35 designed it.
- No guestbook screens exist in the checkout: the guestbook is a JSON API only (`src/guestbook/app.py`), so both screens are mapped whole.

System type: `customer` — the checkout has no guestbook screens, and the guestbook is open to anyone (the public), not staff.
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

- **Who**: Anyone who wants to leave a few words in the guestbook; no sign-in, often on a phone.
- **Needs**: Write a name and a message quickly, and know for sure the entry was saved.
- **Pain points**: Without a clear confirmation they are not sure the entry went in, and may sign twice.

## User interaction

```mermaid
flowchart TD
    VB([Visitor book]) -->|"Taps 'חתימה בספר'"| SF[Sign form]
    SF -->|"Sends a valid entry, saved"| TY[Thank-you page]
    SF -->|"Name or message missing or too long"| SF
    TY -->|"Taps 'חזרה לספר המבקרים'"| VB
```

Field errors, sending and a failed save are states of the Sign form, not separate screens.

## Screen inventory

| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Sign form | Let a visitor write a name and a message and sign the guestbook | Heading "חתימה בספר המבקרים"; field "שם" (1–50 characters); field "הודעה", multi-line (1–300 characters) with a character count; primary button "חתימה" — teal #0F766E, white text, full width on phone; link "חזרה לספר המבקרים" | **default** — empty fields. **field errors** — sent with a name or message empty or too long: a message under each failing field ("נא למלא שם", "ההודעה ארוכה מ-300 תווים"), what was typed stays. **sending** — button disabled with "שולח…". **save failed** — the entry was not saved: a message above the button ("החתימה לא נשמרה, נסו שוב"), what was typed stays. | not found |
| Thank-you page | Confirm the entry was saved and thank the visitor by name | Heading "תודה, ‹name›!" with the name as signed (trimmed); one short line ("החתימה שלך נוספה לספר המבקרים"); primary button "חזרה לספר המבקרים" — teal, white text, full width on phone | **default** — a short name. **long name** — a 50-character name wraps without breaking the layout. | new |

## Open branches

1. **Where the sign form lives.** Assumed: its own page, opened from a "חתימה בספר" button on the visitor book. If you'd rather it sit on the visitor book page, the Sign form becomes a section of that page and the flow keeps the same thank-you page.
2. **What the thank-you page shows.** The story asks for thanks with the name and a back button. Assumed: no copy of the message and no second action (such as "sign again"), to keep it small.
3. **Failure states on the form.** Assumed: **field errors** and **save failed** are drawn, since the API rejects names over 50 and messages over 300 characters. If you want it smaller still, **save failed** and **sending** can drop.
4. **Returning to the visitor book.** Assumed: the back button opens the visitor book as it is, with no highlight of the new entry (it already shows first, newest first).
