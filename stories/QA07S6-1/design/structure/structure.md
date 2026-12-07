# QA07S6-1 — Structure: `zebra` about page

## What changes
- Can do after: see in one place the name, version, one-line description and docs link of the installed `zebra` tool.
- Screens added: `About` (one screen).
- Screens changed: none. Screens removed: none.
- Screens that only show the change: none; the `zebra` docs page it links to stays as it is today (rounded in the diagram).
- Devices: desktop, landscape, 1280×800

## Personas
- **`zebra` user (internal developer)** — has installed the tiny CLI tool and needs to confirm what it is and which version they have; today has no page that says so in one look, and needs a quick way to the docs.

## User interaction
```mermaid
flowchart LR
    About[About] -->|clicks docs link| Docs([zebra docs])
```

## Screen inventory
| screen | purpose | main elements | states | based on |
|---|---|---|---|---|
| About | show what `zebra` is and which version is installed | page title and browser-tab title `S6 About ZEBRA` (exact, per brand.md); tool name `zebra`; version number; one-line description; link to docs | default; version unavailable | new |

## Open branches
- brand.md also names an accent colour, #1d6f42, while the story asks to follow it for the title only: should the accent be used, e.g. on the docs link? Assumed: yes, on the docs link only, since the standing teal #0F766E rule covers primary actions and this page has none.
- Where the version, description and docs URL come from (the tool's package metadata or fixed text) is not stated. Assumed: read from the tool's metadata, with a `version unavailable` state showing a short "Version unknown" line in place of the number when it cannot be read.
- Devices: the product has no screens today and the story says "desktop only". Assumed: desktop only at the default 1280×800 landscape, no phone layout.
- Docs link target: assumed it opens the external docs in a new browser tab, so the about page stays open.
