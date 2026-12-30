# Plan — QA-20261230-S6: build the visitor book page

## Context
The story asks for the visitor book page from the design story "QA-20261230-S6 visitor book: a filter by name and an empty state". It should be one server-rendered page at `/guestbook` in the guestbook app, with the filter, kept as small as possible. One repository is involved: `play1`, on branch `halo/feat/cccb627f-20261230-065219`, which is at the same commit as the target branch `qa-20261230/s6-base` (`9f031f4`). The story is not on Jira and links no ticket, epic, file or web link. So the only other inputs are the design files that commit `9f031f4` merged.

The design is in `stories/b3922c35/design/`:
- `structure/structure.md`: the screen inventory and the open branches;
- `approval.json`: the approved structure and prototype;
- `screens/visitor-book.{default,filtered,no-matches,empty-book}[.tablet|.mobile].html`: the final screens;
- `screens/tokens.css`: the styles.

The page follows the screens. They add two things the structure does not have: the "Signed"/"Mentioned" labels and the order of matches. These are not prototype scaffolding. `approval.json` records the structure approved at 06:37 and the prototype approved at 06:48, both by "Ally PO & DEV". The approved prototype's "Choices made in this concept" panel (`prototype/index.html`) lists the labels and the "Signed first, then Mentioned" order as decisions. The screens repeat them (`screens/index.html`). `approval.json` has no rule for conflicts; the plan follows the later, more detailed approved step.

The guestbook today is a Flask JSON API: `src/guestbook/app.py` (`create_app`), `storage.py` (`list_entries`, newest first) and `validation.py`. It has no pages, templates or static files.

## The change (play1)
1. **`src/guestbook/page.py`** (new). It holds:
   - `PAGE_TEMPLATE`: one Jinja template string for the whole page, with the rules it uses from `screens/tokens.css` copied into an inline `<style>`. It has no static files and no JavaScript.
   - `filter_entries(entries, query) -> list[dict]`: a pure function, described under *Decisions*.
   - `format_date(created_at) -> str`, which turns `"2026-12-29T…Z"` into `"29 Dec 2026"` (`date.fromisoformat(created_at[:10])`, then `f"{d.day} {d:%b %Y}"`).
2. **`src/guestbook/app.py`**: inside `create_app`, add `@app.get("/guestbook")`. It reads `request.args.get("q", "")`, strips it (the stripped text is the `query` used everywhere: in the filter, echoed in the field, and in `Nothing matches “…”`), calls `list_entries(app.config["GUESTBOOK_DB_PATH"])` and `filter_entries`, then returns `render_template_string(PAGE_TEMPLATE, …)`. Flask autoescapes string templates, so names, messages and the query are HTML-escaped. Update the module docstring of `src/guestbook/__init__.py` ("Exposes two endpoints…") so it also mentions the page.
3. **`tests/test_guestbook_page.py`** (new): see *Tests*.

## Decisions
- **The filter is a GET form:** `<form method="get" action="/guestbook">` with `<label for="q">Find in the visitor book</label>`, `<input id="q" name="q" type="search" placeholder="Type a name or a word" value="{{ query }}">` and no submit button. Enter submits the form. The URL `/guestbook?q=Dana` is the filtered state, so it can be bookmarked and needs no JavaScript.
- **Matching** follows the structure's open branch 1 and the prototype. It is case-insensitive (`casefold()`) and matches anywhere in the author or the message, with no highlighting. A query that is empty or only whitespace counts as no filter.
- **Labels and order while filtering** follow the approved prototype. An entry whose author matches is labelled "Signed"; one that matches only in the message is labelled "Mentioned". All "Signed" entries come first, then the "Mentioned" ones, each group newest first as `list_entries` returns it. `filter_entries` returns entry dicts with a `label` key added (`"Signed"`/`"Mentioned"`). Without a filter, entries carry no label.
- **Empty book (the structure's open branch 2):** the structure assumes an empty book gets its own friendly message with the filter hidden, and the `empty-book` screens draw exactly that: no label and no field. The plan builds it. The screen does not show `?q=` on an empty book; the plan's choice is to show the same empty-book state and ignore `q`, since there is nothing to filter.
- **States:** the template picks one of these (the markup and class names are those of the screens: `.page`, `.head`, `.count`, `.field`, `.clr`, `ul.entries`, `li.entry`, `.who`, `.tag`, `time`, `.empty`):
  - **empty book** (the book has no entries, whatever `q` is): the count reads "0 entries" and the filter is hidden. It shows "The visitor book is empty" and "No one has signed it yet."
  - **default**: the count reads "N entries" and all entries are listed newest first.
  - **filtered**: the count reads "n of N entries", the field keeps the text, and a × link (`.clr`, `aria-label="Clear"`) goes to `/guestbook`.
  - **no matches**: the count reads "0 of N entries" and the field keeps the text. It shows `Nothing matches “{query}”`, "Check the spelling, or try part of a name or a word." and a "Clear filter" link to `/guestbook`.
- **Count wording:** the noun agrees with the total N: "1 entry", "0 of 1 entry", "1 of 3 entries", "12 entries". The screens only show totals above 1. This is new copy (see *Departures*).
- **Date:** each entry shows `<time datetime="{created_at}">29 Dec 2026</time>`. The day has no leading zero, as on the default screen ("9 Dec 2026", "2 Dec 2026"). The date is the UTC calendar date of `created_at`: the stored time is UTC, the page knows no visitor time zone, and the screens show no time of day. This is a decision, not an oversight; an entry signed at 01:00 Israel time shows the previous day.
- **Responsive:** the `@media (max-width:599px)` rule from `tokens.css` is copied too. Tablet and phone need no other rules (`.page` is `max-width:760px`).
- **No new dependency:** Flask's Jinja is already installed (`flask>=3`). The template is a string, so `pyproject.toml` needs no package data.

## Tests
`tests/test_guestbook_page.py`. It uses the `create_app(db_path=tmp_path…)` and `test_client()` fixtures as in `tests/test_guestbook_api.py`. It seeds entries with `guestbook.storage.insert_entry(path, author, message, created_at)`, giving fixed timestamps so the order and dates are deterministic. It checks the HTML with substring and order checks:
- GET `/guestbook` returns 200 `text/html`, with "Visitor book", "3 entries" and every author, newest first, dated like "29 Dec 2026".
- `?q=dana` (lower case) finds "Dana Levi" (Signed) and an entry that only mentions "Dana" in its message (Mentioned). It checks that the Signed entries come before the Mentioned one, that an entry matching neither is missing, that the count reads "2 of 3 entries" (or as seeded), and that the field keeps the value.
- `?q=Yoav` shows `Nothing matches “Yoav”`, "Clear filter" linking to `/guestbook`, and "0 of 3 entries".
- An empty book shows "The visitor book is empty" and "0 entries" and has no `name="q"` input, with and without `?q=`.
- `?q=%20%20` is treated as no filter: all entries are shown and there are no labels.
- `?q=%20Yoav%20` shows `value="Yoav"` in the field and `Nothing matches “Yoav”` (the stripped text).
- Count wording: one entry shows "1 entry"; `?q=` matching it shows "1 of 1 entry".
- Escaping: an author `<b>x</b>` and a query `<script>` show up escaped (`&lt;`), never raw.
- Unit checks of `filter_entries` (the labels and the order) and of `format_date` ("2 Dec 2026", no leading zero).

The `pytest` suite named in `.factory/testing.md` runs after the build. It is not a step of this plan.

## Verification (manual)
Run `GUESTBOOK_DB_PATH=/tmp/gb.sqlite3 guestbook`, then seed a few entries with `curl -X POST …/api/guestbook/entries`. Open `/guestbook`, `/guestbook?q=Dana` and `/guestbook?q=Yoav`, and repeat with an empty database file. Take screenshots with the Chromium in `/ms-playwright` (`--no-sandbox`) at 1280×800, 768×1024 and 360×800 for each of the four states and compare them with the matching `stories/b3922c35/design/screens/*` file (each state has a desktop, tablet and phone screen). Record the outcome, and any difference, in the implementation log.

## Departures from the story and the design
- **The list does not update as you type:** the design (open branch 1 and the prototype) says the list updates as the visitor types. Here the visitor presses Enter, because the story asks for a server-rendered page kept as small as possible. Approving this plan accepts that. The alternative costs about six lines: an inline script on the same form that submits it 300 ms after the last `input` event (the page reloads with `?q=`, the field keeps focus via `autofocus` when `q` is set). Say so if you want it; the tests do not change.
- **New copy "1 entry" / "n of 1 entry":** the screens never show a total of one; "1 entries" would read as a mistake.
- **The prototype's `.go` overlay link is left out:** in the design it only moved the prototype between screens.

## Left out
- No JSON API changes and no new API parameter: the page filters in Python over `list_entries`.
- No form to sign the book, no removal of entries (the structure's open branch 4), and no load-failed state (open branch 3).
- No highlighting of the matched text, no pagination, no navigation or header.
- No README or CI changes.
