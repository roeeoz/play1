# ONEPOD-4 — Structure: one-screen greeting page

## What changes

- After this story: the user can open one page that greets them with `one pod` and shows an `Again` button (it does nothing yet).
- Screens added: `Greeting page`.
- Existing screens changed: none (play1 has no product screens today; it ships scripts, a CLI and an API).
- Existing screens that only show the change in their components: none. Every other screen: none to draw, and the page has no navigation in or out.
- Devices: desktop, landscape, 1280×800

## Personas

- **Internal developer (play1 user)** — runs the project's scripts and tools; needs a page that says one thing plainly, with no extra text or noise, as in the scripts' output rule.

## User interaction

```mermaid
flowchart LR
    GP[Greeting page] -->|"clicks Again (no effect yet)"| GP
```

## Screen inventory

| screen | purpose | main elements | states | based on |
|---|---|---|---|---|
| Greeting page | greet the user with `one pod` | text `one pod`, centered; `Again` button, below the text | default | new |

## Open branches

- **Devices:** the story and its PRD name no device. Assumed `desktop, landscape, 1280×800`, the default for a product with no screens yet; a phone layout would be added only if asked.
- **`Again` button style:** the story gives no style. Assumed it is the screen's primary action, so it follows the brand rule (teal #0F766E, white text); its width stays natural, since the full-width rule covers forms on mobile and there is no phone layout.
- **What `Again` does:** the story says nothing yet. Assumed the click changes nothing on screen, with no pressed or disabled state beyond the browser's focus and hover; the screen has `default` only, with no loading, error or empty state, because it holds no data.

## Assumptions

Questions answered in auto mode (none needed the designer):

- Which device? Desktop, landscape, 1280×800 (default; nothing names one).
- Is `Again` a primary action? Yes: teal #0F766E with white text, per the brand rule.
- Does `Again` need its own states? No: it does nothing yet, so the screen shows `default` only.
- Any existing screen to rebuild from? No: the repo has no product screens, so the page is `new`.
