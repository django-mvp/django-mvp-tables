# Toolbar

`<c-mvp-tables.table.toolbar>` is the row under the title bar: the search, the filters kept in the toolbar, the filters applied, the Filters button and any buttons of your own.

```html
<c-mvp-tables.table.toolbar />
```

Declared like this it fills itself from the page:

| It shows | From the page's |
|---|---|
| The search and the toolbar filters | `filter`, `toolbar_fields` |
| The filters applied, each one removable | `refinements`, `clear_refinements_url` |
| Filters, with the number applied in the panel | `filter`, `panel_applied_count` |
| The [filter panel](filter-panel.md) Filters opens | `filter`, `panel_fields` |

If the page has a `filter`, the toolbar takes it to be this table's filterset. With no filter and no buttons of your own, the toolbar isn't drawn.

The search applies when you press Enter, and a toolbar filter when you leave it with a new value. On a table page only the table changes, and sorting by a column keeps the search and the filters.

## Attributes

| Attribute | What it does |
|---|---|
| `filter` | `filter="false"` turns off the filters, Filters and the filter panel. The search stays. |
| `search` | `search="false"` turns off the search. |
| `class` | Extra classes on the toolbar. |

## Slots

| Slot | What it holds |
|---|---|
| `actions` | Buttons at the end of the row, before Filters. |

## Examples

Columns and Export next to Filters:

```html
<c-mvp-tables.table.toolbar>
  <c-slot name="actions">
    <c-button size="sm" text="Columns" />
    <c-button size="sm" text="Export" href="?export=csv" />
  </c-slot>
</c-mvp-tables.table.toolbar>
```

The search only, with no filters:

```html
<c-mvp-tables.table.toolbar filter="false" />
```

A filter panel of your own: turn off the toolbar's, then declare yours next to it.

```html
<c-mvp-tables.table.toolbar filter="false" />
<c-mvp-tables.table.filter-panel as="beside" />
```
