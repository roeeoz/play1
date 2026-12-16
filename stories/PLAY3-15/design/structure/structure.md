# PLAY3-15 — Confirm before deleting a ledger entry — Structure

## What changes
- After this story: a bookkeeper confirms or cancels before a ledger entry is deleted; today Delete removes it at once.
- Screens added: none (the confirmation dialog is a state of `Ledger entry list`, shown on the spot).
- Screens changed: `Ledger entry list` — Delete opens a confirmation dialog naming the entry, with Cancel and Delete.
- Screens that only show the change in their components: none. Every other screen stays as it is today.
- Devices: desktop, landscape, 1280×800

## Personas
- **Bookkeeper** — keeps the ledger's entries up to date and removes wrong ones; needs deletion to be deliberate, since one stray click on Delete removes an entry by accident today.

## User interaction
```mermaid
flowchart LR
    L[Ledger entry list] -->|Click Delete on an entry| L
    L -->|Cancel: dialog closes, entry kept| L
    L -->|Delete: entry removed, dialog closes| L
```

## Screen inventory
| screen | purpose | main elements | states | based on |
|---|---|---|---|---|
| Ledger entry list | browse ledger entries, delete one | entry rows, Delete per entry; confirmation dialog: title, entry named (e.g. date, description, amount), Cancel, Delete | default, confirm-delete (dialog open over the list) | not found |

## Open branches
- **Where is today's ledger entry list?** No checkout or attached file holds a ledger screen (the only ledger code, on branch `halo/feat/40addfac-20261107-155949`, is a `python -m ledger report` CLI with no delete); the document assumes a plain desktop list of entries with a Delete per row, so the row is `not found` and the next steps draw it whole — attach a screenshot to have it rebuilt instead.
- **Devices.** Neither the story nor its context names a device; the document assumes the default `desktop, landscape, 1280×800`, the simplest complete option.
- **How is the entry named in the dialog?** The story says only "naming the entry"; the document assumes its date, description and amount, the fields that tell one entry from another.
- **Colour of the dialog's Delete.** The standing brand rule makes every primary action teal #0F766E with white text; the document assumes Delete is the dialog's primary action and keeps it teal, Cancel secondary, rather than introduce a red destructive style the rule does not provide.
- **Dialog dismissal and failure.** The story names only Cancel and Delete; the document assumes Esc and a click outside act as Cancel, and adds no error state, since the story does not describe a failed delete.
