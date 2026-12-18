# Greeting history list — Structure

## What changes

- The user can see the last 5 greetings that were shown, newest first. Today no screen lists them.
- Adds: `Greeting history`.
- Changes: none. Removes: none.
- Only show the change in their current components: none. play1 has no screens today: its greetings print from CLI scripts (`src/testbed_utils/hello.py`, `src/testbed_utils/s3_greeting.py`, `qa/*.sh`).

System type: internal -- story: "One small new screen listing the last 5 greetings shown, with an empty state; desktop only."; product memory: "The project's users are internal developers"
Devices: desktop, landscape, 1280×800 (m)

## Breakpoints
| breakpoint | range | columns | gutter | margin | drawn as |
| --- | --- | --- | --- | --- | --- |
| m | 1024-1439 | 12 | 24 | 32 | desktop |
| l | 1440-1919 | 12 | 24 | 48 | none |
| xl | 1920+ | 12 | 32 | 64 | none |

## Personas

- **Internal developer.** Runs the project's greeting scripts, often inside shell substitutions. Needs to check which greetings were shown recently. Today the only way is to re-run the scripts or scroll back through the terminal.

## User interaction

```mermaid
flowchart LR
    Entry([Developer opens the greeting history]) -->|Open| H[Greeting history]
```

## Screen inventory

| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Greeting history | see the last 5 greetings shown | page title; list of up to 5 greetings, newest first; each row: greeting text, time shown | default; loading; empty (no greeting shown yet); error (history could not be read) | new |

## Open branches

- **Where the history comes from.** Today nothing records a shown greeting, because the scripts only print to stdout. The document assumes the build adds a record of shown greetings without changing what the scripts print, as the standing qa/ rule requires.
- **How the user reaches the screen.** play1 has no app shell or navigation. The document assumes a standalone page opened directly, with no link from another screen.
- **What each row shows.** The story names only "greetings". The document assumes the greeting text plus the time it was shown, newest first, because "last 5" implies an order in time.
