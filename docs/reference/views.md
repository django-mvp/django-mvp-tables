# Views

Both classes are in `mvp_tables.views`.

## `MVPTableView`

django-mvp's list page with the results drawn as a django-tables2 table. Subclass it with `model`
and `table_class`. It is `MVPTableViewMixin` with Django's `ListView`.

## `MVPTableViewMixin`

The same behaviour, for composing with a view class of your own. It combines django-mvp's list
view mixin (filterset, page chrome) with django-tables2's `SingleTableMixin`.

| Attribute | Default | What it does |
| --- | --- | --- |
| `table_class` | none | The django-tables2 table class. |
| `filterset_class` | none | The filterset. Its sort filters are dropped, because the column headings sort the rows. |
| `paginate_by` | none | The page size. Left unset, the table is not paginated. |
| `table_layout` | `MVP_CONFIG["table"]["layout"]`, else `"fill"` | `"fill"` draws the table straight on the page and `"card"` puts it in a card. Any other value raises `ImproperlyConfigured` when the page is drawn. |
| `table_fit` | `"screen"` | `"screen"` fits the page inside the screen so only the rows scroll. `"content"` lets the card be as tall as its rows. |
| `table_filters_as` | `"drawer"` | Where the filters that are not in the toolbar sit: `"drawer"` over the table, or `"beside"` it in a column on a wide screen. |
| `page_class` | `"mvp-table-page"` | The class on the page. |
| `page_width` | `"full"` | The page width the table gets: a table is as wide as the page allows, because its columns need the room. |

A view that declares `order_by` is refused when the class is defined, because ordering belongs to
the table class. The guides describe each attribute:
[Choosing the layout](../developer/choosing-the-layout.md),
[Fitting the screen](../developer/fitting-the-screen.md),
[The filter panel](../developer/the-filter-panel.md) and
[Pagination](../developer/pagination.md).

The view answers a page number that is not a number, or is past the last page, with a 404.

## Templates

| Template | What it draws |
| --- | --- |
| `table_view_fill.html` | The table straight on the page. |
| `table_view.html` | The table in a card. |
| `django_tables2/bootstrap5-mvp.html` | The django-tables2 template pack that draws the table in django-mvp's markup. |
