# Pager

`<c-mvp-tables.table.pager>` is the row under the table: the range of rows shown, such as "Showing 1–25 of 60", and links to the pages.

```html
<c-mvp-tables.table.pager />
```

Declared like this it fills itself from the page's `page_obj`, the page of rows a paginated list view provides. When the rows aren't paged there is no `page_obj`, and the pager isn't drawn. On a table page, changing page changes only the table.

## Attributes

| Attribute | What it does |
|---|---|
| `page_obj` | The page of rows, in place of the page's. |
| `class` | Extra classes on the row. |

## Slots

| Slot | What it holds |
|---|---|
| default | Your own pager, in place of django-mvp's. |
