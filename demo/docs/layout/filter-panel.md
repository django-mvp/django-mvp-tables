# Filter panel

`<c-mvp-tables.table.filter-panel>` holds the filters that aren't in the toolbar, with Apply and Clear at its foot. It sits on the right of the table, opened by Filters.

The [toolbar](toolbar.md) adds it for you when the page has a filter. Declare it yourself only for a table with no toolbar, or after a toolbar with `filter="false"`. With no toolbar, the [title bar](title-bar.md) shows Filters.

```html
<c-mvp-tables.table.filter-panel />
```

Declared like this it fills itself from the page:

| It shows | From the page's |
|---|---|
| The filters not in the toolbar | `panel_fields` |
| A drawer, or a column beside the body | `table_filters_as`, the view's setting |
| Clear | `clear_panel_url` |

With no fields to show it isn't drawn.

## Drawer or beside

| `as` | The panel is |
|---|---|
| `drawer` | a drawer over the table at every width. The default. |
| `beside` | a column next to the body once the table is wide enough, and a drawer below that. |

The width is the table's own, not the window's, so a narrow table in a card stays a drawer on a wide screen.

## Attributes

| Attribute | What it does |
|---|---|
| `as` | `drawer` or `beside`. Defaults to the view's `table_filters_as`, else `drawer`. |
| `breakpoint` | With `as="beside"`, the table width from which the panel is a column: `md`, `lg` (the default), `xl` or `2xl`. |
| `title` | The panel's heading. Defaults to "Filters". |
| `class` | Extra classes on the panel. |

## Slots

| Slot | What it holds |
|---|---|
| default | Your own fields, in place of the filterset's. |
| `footer` | Your own foot, in place of Apply and Clear. |

## Examples

Beside the rows from the `xl` width:

```html
<c-mvp-tables.table.filter-panel as="beside" breakpoint="xl" />
```

Apply is a submit button for the form with the id `filterForm`, the toolbar's form. Fields of your own in the panel submit with it when they name that form:

```html
<c-mvp-tables.table.filter-panel title="More filters">
  <input type="date" name="added_after" form="filterForm" class="input input-sm" />
</c-mvp-tables.table.filter-panel>
```
