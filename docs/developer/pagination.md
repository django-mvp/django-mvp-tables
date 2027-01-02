# Pagination

The table paginates, and the count and links below it describe the table's
page. `paginate_by` sets the page size as it does on any list view.

The view does not paginate a second time. With one page, the row query and any
`select_related` or `prefetch_related` on it run once per page rather than
twice, and the count under the table describes the rows above it. That holds
under a column sort too, which is applied when the table is built.

Two things follow for anything that reads the context:

- `page_obj` is the table's page, so its `object_list` holds table rows rather
  than model instances. Each row carries its instance as `row.record`.
- `object_list` and `<model>_list` hold the view's whole queryset rather than a
  page of it. Nothing evaluates it unless a template asks, so it costs
  nothing, but render rows from the table and not from there.

A page that shows several paged tables at once gives each pager the table's
own parameter, so moving through one table leaves the others on their page.
Build each table with a `prefix`, page it with `RequestConfig`, and pass
`table.prefixed_page_field` as the pager's `param`:

```django
<c-mvp-tables.table.pager :page_obj="table.page"
                          param="{{ table.prefixed_page_field }}" />
```

Leaving `paginate_by` unset means no pagination: the table renders every row,
and the count and links go with it. `table_pagination = False` says the same
thing explicitly, and wins where a view sets both.

A `?page=` that names no page, whether past the last one or not a number at
all, is a 404 rather than a quiet fall back to the first or last page. An
absent or empty one is page one.
