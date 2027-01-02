# django-mvp-tables

[![Tests](https://github.com/django-mvp/django-mvp-tables/actions/workflows/tests.yml/badge.svg)](https://github.com/django-mvp/django-mvp-tables/actions/workflows/tests.yml)
[![Build](https://github.com/django-mvp/django-mvp-tables/actions/workflows/build.yml/badge.svg)](https://github.com/django-mvp/django-mvp-tables/actions/workflows/build.yml)
[![Publish](https://github.com/django-mvp/django-mvp-tables/actions/workflows/publish.yml/badge.svg)](https://github.com/django-mvp/django-mvp-tables/actions/workflows/publish.yml)
[![codecov](https://codecov.io/gh/django-mvp/django-mvp-tables/branch/main/graph/badge.svg)](https://codecov.io/gh/django-mvp/django-mvp-tables)
[![PyPI](https://img.shields.io/pypi/v/django-mvp-tables)](https://pypi.org/project/django-mvp-tables/)
[![Development status](https://img.shields.io/pypi/status/django-mvp-tables)](https://pypi.org/project/django-mvp-tables/)
[![Python](https://img.shields.io/pypi/pyversions/django-mvp-tables)](https://pypi.org/project/django-mvp-tables/)
[![Django](https://img.shields.io/pypi/djversions/django-mvp-tables)](https://pypi.org/project/django-mvp-tables/)
[![License](https://img.shields.io/github/license/django-mvp/django-mvp-tables)](https://github.com/django-mvp/django-mvp-tables/blob/main/LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Table pages for [django-mvp](https://github.com/django-mvp/django-mvp) projects,
built on [django-tables2](https://github.com/jieter/django-tables2): a list
view that renders a table, the template that draws it in django-mvp's theme,
and the styling of its columns.

## Scope & philosophy

This package puts a django-tables2 table on a django-mvp page. It supplies the
table view, the page around the table (title bar, toolbar, filter panel, a
scrolling region with a sticky heading row, and the pager), the template that draws the
table in django-mvp's markup, and the classes that set how each column wraps
and aligns.

It stays out of everything django-tables2 and django-mvp already do. Ordering
and row data are the table's, and a table is declared with django-tables2 as
usual. The package adds a few columns of its own alongside django-tables2's,
subclasses of its `Column` that take every argument it takes.
Search, filters, the toolbar and the page shell are django-mvp's, and a table
page uses them unchanged. There are no models, no migrations and no URLs here.

When two designs conflict, the one that leaves django-tables2's own API
working as its documentation describes wins. A host project that knows
django-tables2 should not have to learn a second way to declare a table.

## Installation

```bash
pip install django-mvp-tables
```

This brings in django-tables2 and django-mvp. Add both apps to
`INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "django_tables2",
    "mvp_tables",
    "mvp",
]
```

The package renders inside django-mvp's layout and reads its colours from the
theme django-mvp supplies, so it does nothing useful on its own.

Its table rules go into your project's stylesheet. `mvp_tables` names a
Tailwind stylesheet on its app configuration, and
`python manage.py mvp_tailwind build` imports it, with that of every other
installed app that names one, into the stylesheet your project builds. Your
project's entry stylesheet imports `./_apps.css`, which the command writes, and
the page loads the one file it builds. See django-mvp's styling guide for the
entry stylesheet and the `MVP_TAILWIND` setting. A project that links only
django-mvp's prebuilt stylesheet has no table rules, so it needs this build.
The script a table needs is still sent to the page by the table template.

## Quickstart

Write the table with django-tables2 as usual, then give it a view:

```python
import django_tables2 as tables
from mvp_tables.views import MVPTableView

from .filters import ProductFilter
from .models import Product


class ProductTable(tables.Table):
    class Meta:
        model = Product
        fields = ("name", "category", "price", "stock")


class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    filterset_class = ProductFilter
    paginate_by = 25
```

`MVPTableView` is django-mvp's list page with the results drawn as a
django-tables2 table. It keeps the list page's filterset, pagination and page
chrome, and draws the table straight on the page through the
`table_view_fill.html` template, or in a card through `table_view.html`
(see [Choosing the layout](docs/developer/choosing-the-layout.md#choosing-the-layout)).
`MVPTableViewMixin` holds the same behaviour for composing with a view class
of your own.

## Guides

Each guide is under [docs/developer](docs/developer):

- [Switching from django-mvp's table page](docs/developer/switching-from-django-mvps-table-page.md)
- [The table page](docs/developer/the-table-page.md), with [choosing the layout](docs/developer/choosing-the-layout.md), [fitting the screen](docs/developer/fitting-the-screen.md), [the filter panel](docs/developer/the-filter-panel.md), [surfaces and edges](docs/developer/surfaces-and-edges.md), [a table that does not fill the page](docs/developer/a-table-that-does-not-fill-the-page.md), [changing the parts](docs/developer/changing-the-parts.md), [filters and sorting](docs/developer/filters-and-sorting.md) and [pagination](docs/developer/pagination.md)
- Columns: [inferred alignment](docs/developer/inferred-alignment.md), [width and wrapping](docs/developer/width-and-wrapping.md), [the project-wide wrap default](docs/developer/the-project-wide-wrap-default.md), [columns that identify the row](docs/developer/columns-that-identify-the-row.md), [a column with no heading](docs/developer/a-column-with-no-heading.md), [showing an icon](docs/developer/showing-an-icon.md), [showing a choice as a badge](docs/developer/showing-a-choice-as-a-badge.md), [showing related items as badges](docs/developer/showing-related-items-as-badges.md) and [drawing a badge or a cell of your own](docs/developer/drawing-a-badge-or-a-cell-of-your-own.md)
- [Components](docs/developer/components.md), [the table component](docs/developer/the-table-component.md) and its parts: [where it goes](docs/developer/where-the-table-component-goes.md), [the title bar](docs/developer/the-title-bar.md), [the toolbar](docs/developer/the-toolbar.md), [the filter panel](docs/developer/the-table-components-filter-panel.md), [the pager](docs/developer/the-pager.md), [on a list page](docs/developer/on-a-list-page.md), [reading the page](docs/developer/reading-the-page.md), [one table on a page filters](docs/developer/one-table-on-a-page-filters.md) and [parts outside the component](docs/developer/parts-outside-the-component.md)
- [Printing](docs/developer/printing.md)
- [Template tags](docs/reference/template-tags.md), and the [reference](docs/reference/index.md) for views, settings, columns and badges

## Contributing

Standards for this repository live in
[CONSTITUTION.md](https://github.com/django-mvp/django-mvp-tables/blob/main/CONSTITUTION.md),
and the vocabulary to use in issues and commits lives in
[CONTEXT.md](https://github.com/django-mvp/django-mvp-tables/blob/main/CONTEXT.md).

```bash
uv sync
uv run pytest
uv run pre-commit install
```

`demo/` is a Django project on django-mvp's application shell, for looking at
this package in a browser while working on it:

```bash
uv run python manage.py migrate
uv run python manage.py seed_demo
uv run python manage.py seed_samples
uv run python manage.py runserver
```

`seed_samples` fills the samples table at `/samples/` and the column options page at
`/columns/`. It replaces any samples already there and runs only with `DEBUG` on.

## License

MIT. See [LICENSE](https://github.com/django-mvp/django-mvp-tables/blob/main/LICENSE).
