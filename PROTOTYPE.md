# Prototype: one table component, laid out by a layout code

Branch `prototype-table-component`, served on the demo port 8067.

## What it is

`<c-mvp-tables.table>` is the **table layout**: a table with its parts arranged by a django-mvp-layout
layout code. It draws the parts and the lines between them and no surface round them, so what it is
placed in gives it its look: a card, an empty dialog, or the page.

The parts, top to bottom (CONTEXT.md has each term):

- **title bar**: title, badges (the row count), then actions (Add) and the Filters button
- **toolbar**: search and the toolbar filters
- **header row**: the column headings, in view while the rows scroll
- **body**: the rows, the only part that scrolls
- **footer row**: totals, in view at the bottom
- **pager**: the range and the pages
- **filter panel**: opened by the Filters button, a drawer or a column beside the body

| Prop | Default | |
|---|---|---|
| `table` | | The django-tables2 table. |
| `title` | | The title, in the title bar. |
| `height` | | Fixed height; the body scrolls inside it. |
| `filters_as` | `drawer` | `drawer`: a drawer at every width. `beside`: a column next to the body once the layout is wide enough. |
| `filters_breakpoint` | `lg` | With `beside`, the width the column starts at. |
| `filter_count` | | Badge on the Filters button. |
| `label` | | Accessible name of the body. |
| `view` | `hHh lpR fFf` | The layout code. |

Slots: `badges`, `actions`, `toolbar`, `filter_panel`, `filter_panel_footer`, `pager`.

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

`table_filters_as` on the view picks drawer or beside. The default is drawer.

## Demo pages

- `/django-tables2/`: standard page, filters in a drawer
- `/django-tables2/fill/`: the same table filling the page
- `/django-tables2/custom-toolbar/`: filters beside the table
- `/docs/`: How it works, the documentation page for the view and the component
- `/django-tables2/anywhere/`: the component in a card, in a dialog and straight on the page
- `/django-tables2/bare/`, `/django-tables2/none/`, `/django-tables2/column-behaviour/`

## Not done yet

- The old `<c-mvp-tables.toolbar>` is unused and still in the package.
- Filters inside an embedded table (card or dialog) need a form of their own. Only the page wires one up.
- Tests. The documentation is a demo page for now, not in `docs/`.
