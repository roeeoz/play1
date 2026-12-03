# PLAY3-18 — Structure: About screen

## What changes
- Users can see the CLI tool's name, a one-line tagline and its version on its web companion page, and open its README on GitHub for help.
- Adds: `About`.
- Changes: none. Removes: none.
- Show the change in their existing components: none.
- Every other screen stays as it is today; the GitHub README is drawn rounded where the journey reaches it.

Devices: desktop, landscape, 1280×800

## Personas
- **Internal developer** — runs the project's scripts, often inside shell substitutions; needs to confirm which tool and version they have and find its help quickly, without extra noise.

## User interaction
```mermaid
flowchart LR
  A[About] -->|clicks help link| H([README on GitHub])
```

## Screen inventory
| screen | purpose | main elements | states | based on |
|---|---|---|---|---|
| About | identify the tool and point to its help | tool name heading; one-line tagline under the name; version line; help link to the README on GitHub | default | new |

## Open branches
- Which device and viewport? The story says desktop only and the product has no web screens yet, so the document assumes `desktop, landscape, 1280×800`.
- What does the tagline say? No source gives its wording, so the Design step uses a short placeholder line for the designer to replace.
- Where does the version come from? The document shows it as a plain text line (e.g. `0.1.0` as in `pyproject.toml`) and leaves the data source to implementation.
