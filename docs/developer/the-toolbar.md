# The toolbar

`c-mvp-tables.table.toolbar` draws the search and the toolbar filters from the
page's filterset, the filters applied, and a Filters toggle that shows how many
of the filter panel's filters are applied. It adds the filter panel to the
table, so you do not declare one. Submitting it keeps the column sort. With
nothing to show it draws nothing.

```html
<c-mvp-tables.table :table="table">
  <c-mvp-tables.table.toolbar search="false">
    <c-slot name="actions"><c-button size="sm" text="Columns" /></c-slot>
  </c-mvp-tables.table.toolbar>
</c-mvp-tables.table>
```

| Attribute or slot | Use |
| --- | --- |
| `filter` | `false` removes the toolbar filters, the filters applied, the Filters toggle and the filter panel |
| `search` | `false` removes the search |
| `class` | Extra classes on the toolbar |
| `actions` slot | Buttons at the end of the row, before the Filters toggle. They stay outside the toolbar's form, so they never take part in a swap |
