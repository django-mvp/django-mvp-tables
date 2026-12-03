# Prototype: one table component, laid out by a layout code

Branch `prototype-table-component`, served on the demo port 8067.

## What it is

`<c-mvp-tables.table>` is a table in a box laid out by django-mvp-layout, the same way django-mvp's
card and dialog take a `view`. The box holds:

- **header**: the title, anything beside it (the result count), the actions (Add) and the Filters button,
  with the toolbar (search and the toolbar filters) on a row under them
- **page**: the scroll region with the django-tables2 table, heading and footer rows pinned
- **right sidebar**: the remaining filters, with Apply and Clear at its foot
- **footer**: the pager

Only the rows scroll. A box with no height grows with its rows.

| Prop | Default | |
|---|---|---|
| `table` | | The django-tables2 table. |
| `view` | `hHh lpR fFf` | The layout code. |
| `filters_as` | `drawer` | `drawer`: a drawer over the table at every width. `beside`: a column next to the table once the box is wide enough. |
| `filters_breakpoint` | `lg` | With `beside`, the box width the column starts at. |
| `filter_count` | | Badge on the Filters button. |
| `title` | | Heading in the box's header. |
| `height` | | Fixed height; the rows scroll inside it. |
| `fill` | | Fill the parent's height (a whole-page table). |
| `flush` | | No border, radius or shadow, for a table inside a card or dialog. |

Slots: `meta`, `actions`, `toolbar`, `filters`, `filters_footer`, `footer`.

## The two page templates

The box's structure is the same wherever it goes. Only the wrapper around it changes.

- `table_view.html` (the default) is django-mvp's standard page, full width, with the box as the page's
  content. `page.title` is emptied: the page title is at the top left of the box with the row count in
  a badge beside it. The box is at most as tall as the screen under the app header.
- `table_view_fill.html` draws the box filling the whole page: it meets the shell's edges, takes all
  the height under the app header and draws no border or radius of its own. Choose it with
  `template_name = "table_view_fill.html"` on the view.

`table_filters_as` on the view picks drawer or beside. The default is drawer.

## Look

The table is a raised surface (base-100) on the page (base-200), as django-mvp's surface rules give
cards and dialogs: a line, the theme's box radius and a light shadow. The heading and footer rows sit a
step down (base-300 mixed into base-100), with small upper-case headings. Every colour is a theme
variable.

## Demo pages

- `/django-tables2/`: standard page, filters in a drawer
- `/django-tables2/fill/`: the same table filling the page
- `/django-tables2/custom-toolbar/`: filters beside the table
- `/django-tables2/anywhere/`: the component in a card, in a dialog and as a fixed-height box
- `/django-tables2/bare/`, `/django-tables2/none/`, `/django-tables2/column-behaviour/`

## Not done yet

- The old `<c-mvp-tables.toolbar>` is unused and still in the package.
- Filters inside an embedded table (card or dialog) need a form of their own. Only the page wires one up.
- Tests and docs.
