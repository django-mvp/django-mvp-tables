# The pager

`c-mvp-tables.table.pager` draws django-mvp's pager under the rows: the range
shown and the numbered pages. Bare, it reads the page of rows from the page's
`page_obj`. It draws nothing at all when the rows fit on one page or aren't
paged, so a short table has no stray line under it.

```html
<c-mvp-tables.table :table="table">
  <c-mvp-tables.table.pager param="new-page" />
</c-mvp-tables.table>
```

A table built with a prefix pages with its own query parameter, such as
`new-page`. The links carry that parameter and keep every other one in the
address.

| Attribute or slot | Use |
| --- | --- |
| `page_obj` | The page of rows. The page's when not given |
| `param` | The query parameter that carries the page number. Defaults to `page` |
| `class` | Extra classes on the pager's row |
| default slot | Your own pager, in place of django-mvp's |
