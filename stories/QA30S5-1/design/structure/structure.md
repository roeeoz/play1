# Newsletter sign-up page — Structure

## What changes

- After this story a visitor can subscribe to the newsletter with an email address and a consent, and sees a confirmation on the same page.
- Adds: `Newsletter sign-up` (one page; the confirmation is its `subscribed` state).
- Changes: none. Removes: none. Only shows the change in today's components: none.
- Every other screen stays as it is today; the website the visitor arrives from is drawn rounded.
- Devices: desktop, landscape, 1440×900

## Personas

- **Website visitor** — wants to hear from the product by email with just an address and a clear consent; needs to know the subscription went through.

## User interaction

```mermaid
flowchart LR
    Site([Product website]) -->|opens the sign-up page| SignUp[Newsletter sign-up]
    SignUp -->|Subscribe with a valid email and consent ticked| SignUp
    SignUp -->|leaves after the confirmation| Site
```

## Screen inventory

| Screen | Purpose | Main elements | States | Based on |
|---|---|---|---|---|
| Newsletter sign-up | collect an email and consent; confirm the subscription | page heading and short pitch; email field with label; consent checkbox with its wording; teal Subscribe button; confirmation message | default; invalid email; consent missing; loading; submission failed; subscribed (confirmation) | new |

## Open branches

1. **Confirmation: state of the page or its own page?** The story asks for "one new page", so the document shows the confirmation as the page's `subscribed` state, not a separate screen.
2. **Which look to keep?** No checkout holds the product's website: play1 has CLI scripts and a JSON-only guestbook API, so there is no stylesheet to follow. The document assumes the standing brand rule (primary action teal #0F766E with white text) on a plain system-font page; earlier newsletter records used indigo #4f46e5 but predate that rule — attach a screenshot of the site if it has its own look.
3. **Error and loading states.** The story names none; the document assumes the usual form states (invalid email, consent missing, loading, submission failed) so the page is complete — drop any you do not want drawn.
4. **Consent wording.** No source gives it; the document assumes "Send me the product newsletter. I can unsubscribe at any time.", the wording earlier newsletter records used.
