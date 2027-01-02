# Filters and sorting

The toolbar draws the same controls a list page does, and decides on them the
same way: each one appears when the view configures the thing it drives. Give
the view a filterset and its search and filters appear. Set
`show_create_action` and the add button does.

The filterset's fields are placed as on a list page. Those named in
`toolbar_filters` are drawn in the toolbar, in that order, and every other
field is in the filter panel. Name them all and there is no filter panel and no
Filters button:

```python
class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    filterset_class = ProductFilter
    toolbar_filters = ["q", "status"]
```

No sort control appears on a table page. A table view leaves out any
`SortFilter` its filterset declares: it is not drawn, a value for it in the
address is ignored, and the rows keep the table's own order. That holds when
`toolbar_filters` names the sort too, which is skipped without an error. So
one filterset, sort and all, serves a list page and a table page unchanged.

The view raises `ImproperlyConfigured` if you declare `order_by` on it. A
table already sorts through its own column headings, against the sortable
columns the table class defines, and an ordering on the view as well would
give the same table two competing sources for it. Put the ordering on the
table class, as its own `order_by` or `Meta.order_by`. The refusal happens as
the class is defined, so a view that declares an ordering fails when Django
imports the module holding it, naming the class in the message.

A search or a filter keeps the order a column heading chose. The filter form
carries it, under the table's own sort parameter (`sort`, or the table's
prefix and `sort`), and the view publishes it to the page as `table_sort`,
`""` when no heading has been chosen. The toolbar's form already carries it. A
project that replaces `page.toolbar` with a form of its own keeps the order the
same way:

```django
{% if table_sort %}
  <input type="hidden" name="{{ table.prefixed_order_by_field }}" value="{{ table_sort }}">
{% endif %}
```
