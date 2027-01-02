# django-mvp-tables

django-mvp-tables puts a [django-tables2](https://django-tables2.readthedocs.io) table on a
[django-mvp](https://github.com/django-mvp/django-mvp) page. It supplies the table view, the page
around the table (title bar, toolbar, filter panel, a scrolling region with a sticky heading row
and the pager), the template that draws the table in django-mvp's markup, and the classes that set
how each column wraps and aligns. A table is declared with django-tables2 as usual.

## Features

- A table page with django-mvp's filters, search and pagination: [The table page](developer/the-table-page.md)
- A table in a card, a dialog or any page: [The table component](developer/the-table-component.md)
- Column width, wrapping and alignment: [Width and wrapping](developer/width-and-wrapping.md)
- Icon, choice and related-item badge columns: [Showing an icon](developer/showing-an-icon.md)
- Printing: [Printing](developer/printing.md)

## Requirements

Python 3.12 or later, Django 5.2 or later, django-mvp 0.50 or later, django-tables2 3 and
django-easy-icons 0.6 or later.

## Installation

```bash
pip install django-mvp-tables
```

```python
INSTALLED_APPS = [
    # ...
    "django_tables2",
    "mvp_tables",
    "mvp",
]
```

The table rules go into the project's stylesheet with `python manage.py mvp_tailwind build`. The
[README](../README.md#installation) has the steps.

## An example

```python
import django_tables2 as tables
from mvp_tables.views import MVPTableView


class ProductTable(tables.Table):
    class Meta:
        model = Product
        fields = ("name", "category", "price", "stock")


class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    paginate_by = 25
```

Route the view and the page shows the products in a table with a title bar, a search box and a
pager.

## Next steps

- [Developer guide](developer/index.md): one page for each feature.
- [Reference](reference/index.md): views, settings, columns, template tags and components.
- [Switching from django-mvp's table page](developer/switching-from-django-mvps-table-page.md).

## About the project

- [Goals](../GOALS.md): what the package is for.
- [Domain model](../CONTEXT.md): the vocabulary it uses.
- [Changelog](../CHANGELOG.md).

## Licence

MIT. See [LICENSE](../LICENSE).
