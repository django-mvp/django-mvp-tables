# The table component

`c-mvp-tables.table` places a table on any page, in a card or in a dialog,
without the table page's view. It takes the django-tables2 `Table` and draws the
rows in a region that scrolls on its own, with the heading and footer rows
pinned. Anything declared inside the tag is a part of the table. The component
draws the parts that belong above the rows first, then the rows, then the parts
that belong below them, whatever order they were written in. With nothing
declared inside it, it draws only the rows.

```html
<c-mvp-tables.table :table="table" label="Products" />
```

| Attribute | Use |
| --- | --- |
| `table` | The table to draw. Required |
| `height` | A fixed height, such as `32rem`. The rows scroll inside it. Left out, the table is as tall as its rows, or as tall as the card or dialog that holds it |
| `label` | The accessible name of the scrolling region. Give each table on a page its own |
| `id` | The id of the table's layout. Generated, and unique on the page, when not given |
| `class` | Extra classes on the component's root element |
