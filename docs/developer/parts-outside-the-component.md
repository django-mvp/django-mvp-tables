# Parts outside the component

The component is what arranges the parts and gives each its place round the
rows. A part placed outside it is not supported.

The template pack is `django_tables2/bootstrap5-mvp.html`. `table_view.html`
uses it already. To draw a table of your own with it, name it on the table or
in `DJANGO_TABLES2_TEMPLATE`:

```python
class ProductTable(tables.Table):
    class Meta:
        template_name = "django_tables2/bootstrap5-mvp.html"
```
