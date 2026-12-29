# E2ELD-1 — Monthly budget on Monitoring › Cost: structure

## What changes
- Monitoring › Cost gets a **Monthly budget** card, above the cost tiles, for the project in the sidebar.
- The card shows this calendar month's spend against the budget, what is left, and whether the month is on pace to go over it.
- An admin sets, changes or removes the budget inline, in that card. Everyone else reads it and gets no controls.
- With no budget, the page looks as it does today. An admin also sees a small "Set a monthly budget" prompt. Others see nothing new.
- No other Monitoring page, and no other part of the Cost page, changes.

System type: existing — Halo already has the Monitoring › Cost page (`harel-pdlc-frontend-539650d6a7/src/halo/performance/PerformanceCost.tsx`). It is an internal staff tool behind sign-in.
Devices: desktop, landscape, 1440×900

## Personas
- **Delivery lead (admin)** — owns a project's spend. Sets the monthly budget, comes back to the Cost page to check pace, and changes or removes the budget when plans change. Admin is Halo's own admin (`useIsAdmin`), the same check the sidebar's Admin entry uses.
- **Project member (not admin)** — PO or developer on the project. Sees the budget and the pace so they know when to hold back on runs, but has no way to edit it.

## User interaction
```mermaid
flowchart LR
  Sidebar([Sidebar · Monitoring]) --> Cost[Monitoring › Cost]
  Tabs([Monitoring tabs: Infra, Adoption, Evaluation]) --> Cost
  Cost -->|admin · Set / Edit budget| Edit[Monthly budget card · editing]
  Edit -->|Save| Cost
  Edit -->|Cancel| Cost
  Edit -->|Remove budget| Cost
```

## Screen inventory
| screen | purpose | main elements | states | based on |
| --- | --- | --- | --- | --- |
| Monitoring › Cost | Read this month's spend against the project's budget, alongside today's cost figures | Adds the **Monthly budget** card between the filters/notices and the "Cost summary" tiles. The card shows: the project name and the month ("December 2026"); spent so far vs. budget ("$1,240 of $2,000"); a progress bar; the amount left; a projection ("On pace for $2,310 by 31 Dec") with a status chip (On track / On pace to go over / Over budget); days left in the month. An **Edit** link for admins only. The card follows the calendar month, not the page's Period filter, and says so. | default (budget set, on track); on pace to go over (warning); over budget (spent > budget); early in the month (first days: projection shown as "too early to tell"); no budget · admin (one-line prompt with **Set a monthly budget**); no budget · non-admin (no card, page as today); not admin with budget (same card, no Edit); loading (card skeleton); budget failed to load (inline error with Retry, rest of page unaffected); several projects chosen in the Project filter (see open branch 2) | harel-pdlc-frontend-539650d6a7/src/halo/performance/PerformanceCost.tsx |
| Monthly budget card · editing | Let an admin set, change or remove the budget where it is read | The card turns into a form in place: amount field in USD (whole dollars, prefilled when editing); hint "Applies from this month on"; **Save** as the primary teal button; **Cancel**; **Remove budget** text action (only when a budget exists). | default (setting, empty); changing (prefilled); invalid amount (empty, 0, negative or not a number: inline message, Save disabled); saving; save failed (inline error, the typed value is kept); removing (confirm in place: "Remove the budget? The page goes back to no budget." Remove / Keep) | new |

## Open branches
1. **What counts as "spent".** The Cost page counts only *completed* runs, at estimated list prices. A run still going, or one that failed, is not in these figures. Assumed: the budget uses the same figures the page shows (completed runs this month, estimated), and the card says "estimated". The other option is to count every run's spend, which needs a different figure than the page's.
2. **Several projects in the Project filter.** The budget belongs to one project, but the Cost page can report on several at once. Assumed: the card always shows the project in the sidebar, named on the card, whatever the filter holds. Other options are one compact row per chosen project, or hiding the card unless exactly one project is chosen.
3. **Who may set it.** Assumed: only Halo admins, not project-level roles such as PO, as the story says. If the story means a project admin role, the Edit affordance follows that role instead.
4. **Pace rule and warning threshold.** Assumed: a straight-line projection (spent ÷ days gone × days in month), with "too early to tell" for the first 3 days. The warning shows only when the projection passes 100% of the budget. There are no alerts or emails, only what the page shows.
5. **Remove needs a confirm.** Assumed yes, in place, because removing takes the card away. Say if a one-click remove is wanted instead.
