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
table view, the page around the table (toolbar, filter panel, a scrolling
region with a sticky heading row, and the pager), the template that draws the
table in django-mvp's markup, and the classes that set how each column wraps
and aligns.

It stays out of everything django-tables2 and django-mvp already do. Columns,
ordering and row data are the table's, written with django-tables2 as usual.
Search, filters, the toolbar and the page shell are django-mvp's, and a table
page uses them unchanged. There are no models, no migrations and no URLs here.

When two designs conflict, the one that leaves django-tables2's own API
working as its documentation describes wins. A host project that knows
django-tables2 should not have to learn a second way to declare a table.

## Installation

```bash
pip install django-mvp-tables
```

Then add it to `INSTALLED_APPS`, after `mvp`:

```python
INSTALLED_APPS = [
    # ...
    "mvp",
    "mvp_tables",
]
```

This package requires [django-mvp](https://github.com/django-mvp/django-mvp).
It renders inside django-mvp's layout and reads its colours from the theme
django-mvp supplies, so it does nothing useful on its own.

## Quickstart

Not released yet. The first release moves the table page out of django-mvp,
where it lives today as `mvp.integrations.django_tables`. The quickstart and
the full public surface arrive with it.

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
uv run python manage.py runserver
```

## License

MIT. See [LICENSE](https://github.com/django-mvp/django-mvp-tables/blob/main/LICENSE).
