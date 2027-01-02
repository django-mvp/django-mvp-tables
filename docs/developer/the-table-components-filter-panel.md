# The table component's filter panel

`c-mvp-tables.table.filter-panel` draws the filterset's fields that are not in
the toolbar, with Apply, and Clear when one of its filters is applied. Clear
removes the panel's filters only. The toolbar adds one. Declare it yourself for
a table with no toolbar, or after a toolbar with `filter="false"`. A declared
panel replaces the one the toolbar adds.

```html
<c-mvp-tables.table :table="table">
  <c-mvp-tables.table.title-bar />
  <c-mvp-tables.table.filter-panel as="beside" breakpoint="xl" />
</c-mvp-tables.table>
```

A filter panel needs a title bar or a toolbar, because the Filters toggle that
opens it is drawn by one of them. The table draws exactly one toggle: the
toolbar's when it has filters on, otherwise the title bar's. A panel declared
without a toolbar form submits through a form of its own.

| Attribute or slot | Use |
| --- | --- |
| `as` | `drawer` is a drawer over the table at every width. `beside` is a column next to the rows from `breakpoint` up and a drawer below it. Unset, the page's `table_filters_as`, else `drawer` |
| `breakpoint` | `md`, `lg`, `xl` or `2xl`. Defaults to `lg` |
| `title` | The panel's heading |
| `class` | Extra classes on the panel |
| default slot | Your own fields, in place of the filterset's. Next to a toolbar with search or filters, give each field `form="filterForm"` so Apply submits it with the toolbar's form |
| `footer` slot | Your own foot, in place of Apply and Clear |
