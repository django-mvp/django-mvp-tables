# FS-002 decisions

Each entry is a point the issue and the prototype left open, the reading chosen, and why it holds.
They were settled while the specification was written, with no questions put to the maintainer,
and can be overturned at review.

## D1 — The feature is the component and its four parts, nothing on the table page

**Open:** the prototype rebuilt the table view's page on the component in the same branch.
**Chosen:** this feature delivers `<c-mvp-tables.table>`, its title bar, toolbar, filter panel and
pager, the stylesheet sections that lay them out ("The table layout" to "The filter panel" in
`tables.css`), their tests and their documentation. The table page, its blocks, `table_fit`,
`table_view_fill.html`, the old toolbar's removal, the demo's guide and its `/table/` page are
[#19](https://github.com/django-mvp/django-mvp-tables/issues/19), which starts after this merges.
**Why:** #19 is a change to a way that already exists, built on this one. Splitting them lets this
one merge without breaking the table page.
**ADR:** none — the shape of this one feature, written up in its documentation page.

## D2 — A placed table filters through the page's filterset, and gets no form of its own

**Open:** the prototype wired filters only for the table page. It left open whether a table placed
in a card or a dialog gets its own filter form.
**Chosen:** no form of its own. The toolbar and the filter panel read the filterset the page's view
publishes (`filter`, `toolbar_fields`, `panel_fields`), exactly as the prototype does. On a page
with no filterset, such as a template view's, the toolbar draws only the actions a developer adds,
and the filter panel draws only fields given in its slot. One table per page filters.
**Why:** a table with a filterset of its own needs the view to build, bind and publish one
filterset per table, under each table's prefix. That is new view behaviour and a page neither the
prototype nor `main` has. The option that needs none is the page's own filterset, which is what a
table view already publishes. A placed table's own filterset is named under the spec's boundary.
**ADR:** none — scoped to this feature's parts, nothing downstream inherits it.

## D3 — Tab order follows reading order, not the order written

**Open:** in the prototype the declared parts come before the rows in the page's source, so the
pager precedes the rows for the Tab key, and the order the parts are written in changes the Tab
order.
**Chosen:** focus moves title bar, toolbar, scrolling region and rows, then pager, whatever order
the parts are written in (FR-023). The filter panel, when beside the rows, comes after the toolbar.
**Why:** WCAG 2.2 success criterion 2.4.3 (Focus Order) asks that focus order preserve meaning.
A pager reached before the rows it pages is out of order, and a component whose parts are placed
by the grid should not make a developer write them in a special order to stay accessible. How the
pager comes to follow the rows in the source is the plan's (`planning-notes.md`).
**ADR:** none — the arrangement rule is documented on the component's page, which is where a reader looks.

## D4 — `<c-mvp-tables.toolbar>` stays until #19

**Open:** the prototype replaces `cotton/mvp_tables/toolbar.html` with the new toolbar part.
**Chosen:** it stays, untouched, and the table page keeps drawing it. The new toolbar part lives at
`cotton/mvp_tables/table/toolbar.html` (`<c-mvp-tables.table.toolbar>`), a different tag, so both
exist side by side until #19 removes the old one.
**Why:** `main`'s `table_view.html` draws the old toolbar. Removing it here would break the table
page before #19 rebuilds it, and that is a public break #19 is already set to make in one place,
with its changelog entry.
**ADR:** none — a boundary for this feature that the table page's own change removes.

## D5 — The new stylesheet sections must not change the table page

**Open:** the prototype's stylesheet sections share class names with the old toolbar and the table
page (`mvp-table-toolbar`, `mvp-table-toolbar-end`, `mvp-table-pager`), and some of its rules are
not scoped to the component.
**Chosen:** the table page on `main` must look and behave as it does now (FR-025). Ported rules that
would reach it are scoped to the component when they are ported.
**Why:** D4 keeps the old toolbar on the page, so anything the ported sections change there is a
regression #19 did not ask for.
**ADR:** none — local to this feature's stylesheet.

## D6 — A part renders on any page, with or without django-mvp's page context

**Open:** the prototype's title bar falls back to the page's title, read from django-mvp's `page`
context. On a page with none, it raises an error even when given a `title` (checked, `research.md`).
**Chosen:** every part renders without an error on a page that publishes none of what it reads
(FR-007).
**Why:** "place a table on any page" is the feature. A page served by a plain Django view is a page.
**ADR:** none — a requirement on the parts already stated in their documentation.

## D7 — The pager draws nothing for a single page

**Open:** django-mvp's pager draws nothing when there is one page. The prototype's pager still draws
the row that holds it, an empty bar.
**Chosen:** no row at all (US-1 scenario 11), matching `CONTEXT.md`'s definition of the pager.
**Why:** an empty bar with a border under a short table is a stray line.
**ADR:** none — a single behaviour of the pager, documented with it.

## D8 — No goal is cited

**Open:** the spec header is meant to cite the goals it serves, and `GOALS.md` has no goals written
yet (three empty rows).
**Chosen:** the spec cites none and says so. No goal is invented for it.
**Why:** a goal written to fill a header would steer nothing. Writing the package's goals is its
own piece of work.
**ADR:** none — nothing was decided beyond leaving the field empty.

## D9 — `/table/multiple/` comes with this feature

**Open:** the prototype shows the component on `/table/multiple/` and the guide's Table layout
pages. This specification first left both to #19.
**Chosen:** `/table/multiple/` moves into this feature, ported from the prototype: the page's
template, the demo's section component, the view handing six prefixed tables to its template, its
URL and a menu entry beside the existing demo pages. The guide's pages and `/table/` stay with #19.
**Why:** a success criterion has to be measurable on this feature's own result, and the screens
are compared with the prototype before the merge. Without a page of its own the feature has no
screen to compare. The page is the prototype's, so nothing is designed for it. Its source panels
use django-mvp's `{% show_code %}`, which renders on `main`'s dependencies with no new dependency
(checked, `research.md`).
**ADR:** none — local to this feature's demo page.

## D10 — Nested markers: toggles, the toolbar's form and the panel's form

**Open:** the marker contract names the four parts and the two kinds of panel, but `table_parts`
also has to find a Filters toggle inside a part, tell whether the toolbar drew a form, and drop the
panel's form.
**Chosen:** a part nests a pair of markers inside its own: `toggle-title-bar` and `toggle-toolbar`
round each Filters toggle, `toolbar-form` round the toolbar's form, and `panel-form-open` and
`panel-form-close` round the filter panel's opening and closing form tags (so dropping the form
keeps the fields). `table_parts` returns `head` and `tail`, which the component draws either side
of the rows.
**Why:** each rule needs to find its target without reading the markup a part draws, and the
panel's fields have to survive when only its form goes.
**ADR:** none — the markers are the component's internal contract, documented with the arrangement.

## D11 — The test urlconf gains one route for the placed-table page

**Open:** the page that filters, which the specification's search and panel scenarios need, exists
nowhere in the demo, and the demo pages are left alone.
**Chosen:** `tests/urls.py` keeps the demo's routes and adds `tests/placed-table/`, served by a
test-only view and template. The existing test urlconf's contents are unchanged.
**Why:** the scenarios need a page that filters and a Tab-order check needs an action in the title
bar. Neither belongs on a demo page.
**ADR:** none — local to the test suite.

## D12 — The low-stock example names no icon

**Open:** the prototype's low-stock example names `exclamation-triangle`, which this repository's
icon set does not have. With `DEBUG` on, the icon library draws nothing for an unknown name, so the
prototype's page shows no icon. With `DEBUG` off it raises, and the page answered 500.
**Chosen:** the example names no icon, which is what a reader of the prototype sees.
**Why:** the page has to render with `DEBUG` off, and drawing a different icon would change what
a reader sees.
**ADR:** none — a single attribute on one demo page.

## D13 — The multiple-tables page builds six tables and draws eight

**Open:** three examples on the page reuse the low-stock table.
**Chosen:** the view hands six distinct tables to the template, and the test asserts those six.
**Why:** the prototype draws the same table in several arrangements, and each table needs its own
prefix.
**ADR:** none — local to the demo page.
