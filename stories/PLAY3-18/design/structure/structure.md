# PLAY3-18 — Structure: About screen

## What changes
- Users can see the CLI tool's name and version on its web companion page and follow a link to its help page.
- Adds: `About`.
- Changes: none. Removes: none.
- Show the change in their existing components: none.
- Every other screen stays as it is today; the help page is drawn rounded where the journey reaches it.

Devices: desktop, landscape, 1280×800

## Personas
- **Internal developer** — runs the project's scripts, often inside shell substitutions; needs to confirm which tool and version they have and find its help quickly, without extra noise.

## User interaction
```mermaid
flowchart LR
  A[About] -->|clicks help link| H([Help page])
```

## Screen inventory
| screen | purpose | main elements | states | based on |
|---|---|---|---|---|
| About | identify the tool and point to its help | tool name heading; version line; help page link | default | new |

## Open branches
- Which device and viewport? The story says desktop only and the product has no web screens yet, so the document assumes `desktop, landscape, 1280×800`.
- Where does the help link go, and does that page exist? No checkout has a web help page, so the document treats it as an external page that stays as it is, and the About screen only links to it.
- Where does the version come from? The document shows it as a plain text line (e.g. `0.1.0` as in `pyproject.toml`) and leaves the data source to implementation.
