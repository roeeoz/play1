# Structure — Good morning greeting page

## What changes

- After this story: a user types their name, presses Greet and sees a greeting line addressed to them.
- Screens added: `Good morning`.
- Existing screens changed: none. Removed: none. Showing the change in today's components: none.
- Every other screen stays as it is today; the journey passes through none.
System type: internal -- story: "Design one new screen for a tiny internal tool, desktop only"
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas

- **Internal developer** — a staff member using a tiny in-house tool on a desktop; wants the greeting in one step (type a name, press Greet) with no extra screens or setup.

## User interaction

```mermaid
flowchart LR
    Open([Opens the tool]) -- "lands on page" --> GM[Good morning]
    GM -- "types name, presses Greet" --> GM
```

## Screen inventory

| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Good morning | greet the user by name | "Good morning" heading; name field with label; Greet primary button (teal #0F766E, white text); greeting line under the button | default; greeted | new |

## Open branches

1. **Greet with an empty name** — what happens if Greet is pressed with no name? Assumed: Greet stays enabled and the greeting line reads "Good morning!" without a name, keeping the screen to its two states as the story asks.
2. **Greeting wording** — the story does not give the line's text. Assumed: "Good morning, {name}!", echoing the heading.
3. **Greeting again** — assumed the user can edit the name and press Greet again, and the line updates in place; no reset control.
