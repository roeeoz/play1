# PLAY3-20 — Version screen: structure

## What changes
- After this story: a user can open the CLI tool's web companion page and see the tool's name and version number.
- Screens added: `Version`.
- Screens changed: none. Screens removed: none.
- Screens showing the change in their existing components: none.
- Every other screen stays as it is today; the journey passes through none of them.

Devices: desktop, landscape, 1280×800

## Personas
- **Internal developer** — runs the project's CLI scripts (often inside `$(…)` substitutions); needs a quick, unambiguous way to check which tool and version they have, with nothing extra to read.

## User interaction
```mermaid
flowchart LR
    Version[Version]
```

## Screen inventory
| Screen | Purpose | Main elements | States | Based on |
|---|---|---|---|---|
| Version | show the tool's name and version | tool name heading; version number text | default | new |

## Open branches
- Viewport: the story says desktop only and names no size, and the repo has no web companion page today. The document assumes the default desktop viewport, 1280×800 landscape.
- Tool name and version source: the story does not name the tool or where its version comes from. The design shows placeholder name and version text; no loading or error state, since the story asks for one state.
