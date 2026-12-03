# Prototype: one table component, laid out by a layout code

Branch `prototype-table-component`, served on the demo port 8067.

## What it is

`<c-mvp-tables.table :table="table">` is the **table layout**, the wrapper the table is given to. The
parts are sub-components declared inside it, the way a django-mvp card has a header because a
`c-card.header` is in it. Each part carries a layout class that places it on the grid, so a part that
isn't declared isn't there and the order written changes only the Tab order.

Each part works declared bare, `<c-mvp-tables.table.toolbar />`: it fills itself from the page's
context (cotton passes the page's context to a component, and a variable declared in `c-vars` with
no default falls back to it). Attributes and slots only customise; an `actions` slot adds buttons
next to the part's own. A part with nothing to show isn't drawn.

| Part | Sub-component | Fills itself from | Customise with |
|---|---|---|---|
| title bar | `c-mvp-tables.table.title-bar` | page title, `result_count`, create action | `title`, `icon`; slots: default (in the heading), `badges`, `actions` |
| toolbar | `c-mvp-tables.table.toolbar` | `filter`, `toolbar_fields`, `refinements`, `panel_applied_count`; Filters button | `filter="false"` (no filters, Filters button or panel), `search="false"` (no search), `class`; slot: `actions` |
| filter panel (added by the toolbar) | `c-mvp-tables.table.filter-panel` | `panel_fields`, `table_filters_as`, `clear_panel_url` | `as`, `breakpoint`, `title`; slots: default (fields), `footer` |
| pager | `c-mvp-tables.table.pager` | `page_obj` | `page_obj`; default slot |

The wrapper takes `table` (from the page by default), `height`, `label`, `id` and `class`. Its grid
has four rows (title bar, toolbar, body with the filter panel beside it, pager); the layout code is
fixed at `hHh lpR fFf`. The toolbar renders the filter panel after itself when there is a filterset, so the panel is a
grid child (the layout's right sidebar) and not nested in the toolbar. The Filters button is a layout toggle in the toolbar, which hides itself
when there is no filter panel; the title bar has one too, shown only when there is no toolbar.

## Styling is additive

The component has no background, border, radius or shadow. Its sticky cells (header row, footer row,
pinned column) take `--mvp-table-surface`: the page colour by default, base-100 inside `.card` or
`.modal-box`. A card or dialog whose only content is the table lays it out as a column, so the body
scrolls inside the card's or dialog's height.

## The two page templates

- `table_view.html` (the default) is django-mvp's standard page with the table layout in a `<c-card>`.
  `page.title` is emptied: the page title is the table's title. The card is at most as tall as the
  screen under the app header.
- `table_view_fill.html` puts the table layout straight on the page, filling it. Choose it with
  `template_name = "table_view_fill.html"`. It overrides `page.table_container`, the block that holds
  the card.

Each part on the table page has a block (`page.title_bar`, `page.toolbar`, `page.pager`); emptying one
removes the part. The toolbar brings the filter panel, so the page declares no panel of its own.

`table_filters_as` on the view picks drawer or beside. The default is drawer.

## Demo pages

- `/django-tables2/`: standard page, filters in a drawer
- `/django-tables2/fill/`: the same table filling the page
- `/django-tables2/custom-toolbar/`: filters beside the table
- `/`: the documentation, written in MyST under `demo/docs/` and built with
  `uv run python manage.py build_docs`. It is the site's main app, as in the other django-mvp
  packages' demos, so its contents are the sidebar on every page: Overview, Table layout with a
  page for each part (title bar, toolbar, filter panel, pager), Table view, then the demo's Table
  pages, appended to its menu in `demo/menus.py`.
- `/django-tables2/anywhere/`: the component in a card, in a dialog and straight on the page
- `/django-tables2/bare/`, `/django-tables2/none/`, `/django-tables2/column-behaviour/`

## Not done yet

- The tab order puts the declared parts before the body (the pager before the rows).
- tests/test_templates/test_table_page.py still tests the old toolbar markup.
- Filters inside an embedded table (card or dialog) need a form of their own. Only the page wires one up.
- Tests. The documentation is the demo's guide for now, not in `docs/`.
