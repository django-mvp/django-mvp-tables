# Columns that identify the row

A column carrying the record's icon, its name or its reference does not hold
one of the row's values. It says which row this is. Name those columns on the
table's `Meta` and their body cells render as `<th scope="row">` instead of
`<td>`:

```python
class SampleTable(tables.Table):
    icon = tables.TemplateColumn(template_name="sample/icon.html", verbose_name="")
    name = tables.Column()
    depth = tables.Column()

    class Meta:
        row_headers = ("icon", "name")
```

A single name may be given on its own: `row_headers = "name"`. The cell keeps
the column's `td` attributes, so a column loses none of its width behaviour by
becoming a row header. Naming a column the table does not have raises
`ImproperlyConfigured` when it renders, rather than being ignored.

A screen reader announces the rest of the row against a row header, so
"1250 metres" is read as the depth of the sample the header names. And
daisyUI's `table-pin-cols` selects on exactly this markup, so a column
declared here can be kept in view while a wide table scrolls sideways. Add
that class to the table area to turn the pinning on:

```django
{% block page.content %}
  <c-mvp-tables.django-table :table="table" class="flex-1 min-h-0 table-pin-cols" />
{% endblock page.content %}
```

With
[Cotton's context isolation](https://github.com/django-mvp/django-mvp/blob/main/docs/components.md#switching-on-cottons-context-isolation)
switched on, pass the empty state's values on the tag as well, the way the
packaged `table_view.html` does, or a table with no rows draws an empty state
that knows nothing of the search and filters applied.

With a column pinned, the footer row's cell under it is a row header as well,
so a label such as "Total" stays at the leading edge with the column. On a
narrow screen a pinned column is held to under half the width, and a longer
value is cut with an ellipsis.
