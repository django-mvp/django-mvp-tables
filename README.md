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

## Components

| Component | Takes | Draws |
| --- | --- | --- |
| `c-mvp-tables.django-table` | `table`, `class`, `label`, `role` (default `region`) | The scrollable region around a django-tables2 table, with its heading and footer rows pinned. A table with no rows draws django-mvp's empty state in its body, from `empty_state`, `refinements`, `clear_refinements_url`, `directory`, `create_form` and `model_info`, read from the page when not passed |
| `c-mvp-tables.table` | `table`, `height`, `label`, `id`, `class`; the default slot holds the parts | A table and the parts declared inside it. It draws the table's shape and no surface of its own, so a card, a dialog or the page itself gives it one |
| `c-mvp-tables.table.title-bar` | `title`, `icon`, `class`, `result_count`, `directory`, `create_form`, `create_modal_title`; slots `badges`, `actions` and the default slot | The table's title, its row count and django-mvp's Add action. Without a `title` it reads the page's. Declared inside `c-mvp-tables.table` |
| `c-mvp-tables.table.toolbar` | `filter`, `search`, `class`; slot `actions` | The search, the toolbar filters, the filters applied and the Filters toggle, from the page's filterset. It adds the filter panel. With nothing to show it draws nothing |
| `c-mvp-tables.table.filter-panel` | `as`, `breakpoint`, `title`, `class`; slot `footer` and the default slot | The filterset's other fields with Apply and Clear, as a drawer or beside the rows. With no fields it draws nothing |
| `c-mvp-tables.table.pager` | `page_obj`, `param`, `class`; the default slot | The range shown and the way to the other pages, under the rows. With one page, no page or unpaged rows it draws nothing, not even an empty row |

Give `c-mvp-tables.django-table` a distinct `label` on any page with more than
one table.

### The table component

`c-mvp-tables.table` places a table on any page, in a card or in a dialog,
without the table page's view. It takes the django-tables2 `Table` and draws the
rows in a region that scrolls on its own, with the heading and footer rows
pinned. Anything declared inside the tag is a part of the table. The component
draws the parts that belong above the rows first, then the rows, then the parts
that belong below them, whatever order they were written in. With nothing
declared inside it, it draws only the rows.

```html
<c-mvp-tables.table :table="table" label="Products" />
```

| Attribute | Use |
| --- | --- |
| `table` | The table to draw. Required |
| `height` | A fixed height, such as `32rem`. The rows scroll inside it. Left out, the table is as tall as its rows, or as tall as the card or dialog that holds it |
| `label` | The accessible name of the scrolling region. Give each table on a page its own |
| `id` | The id of the table's layout. Generated, and unique on the page, when not given |
| `class` | Extra classes on the component's root element |

#### Where it goes

The component draws no background, border or shadow of its own. Whatever holds
it gives it its surface:

- In a `<c-card>`, it is a card.
- In an empty `<c-modal>`, it is a dialog, and fills it.
- Directly on a page, it sits on the page's own ground.

The cells that stick while the rows scroll need an opaque ground, which is the
one stylesheet variable the component reads. `--mvp-table-surface` is the page's
colour by default, and the card colour inside a card or a dialog. A host that
puts the table on another surface sets the variable on the table inside it:

```css
.my-panel .mvp-table {
  --mvp-table-surface: var(--color-base-300);
}
```

#### The title bar

`c-mvp-tables.table.title-bar` draws the table's title, its row count and the
view's Add action. Bare, it reads the title, the count and the Add action from
the page. Given a `title` or a `result_count`, those win.

```html
<c-mvp-tables.table :table="table">
  <c-mvp-tables.table.title-bar title="Products" result_count="42">
    <c-slot name="badges"><span class="badge">Draft</span></c-slot>
    <c-slot name="actions"><c-button size="sm" text="Export" /></c-slot>
  </c-mvp-tables.table.title-bar>
</c-mvp-tables.table>
```

| Attribute or slot | Use |
| --- | --- |
| `title` | The heading. The page's title when not given, and empty on a page with none |
| `icon` | The icon name drawn before the title |
| `result_count` | The row count drawn beside the title. Nothing is drawn when there is none |
| `directory`, `create_form`, `create_modal_title` | What the Add action needs. Read from the page when not given |
| `class` | Extra classes on the bar |
| default slot | Markup after the title |
| `badges` slot | More badges, after the row count |
| `actions` slot | More buttons, before Add. They never replace it |

The Add action keeps the ids django-mvp gives its create dialog, so a page
supports one title bar.

#### The toolbar

`c-mvp-tables.table.toolbar` draws the search and the toolbar filters from the
page's filterset, the filters applied, and a Filters toggle that shows how many
of the filter panel's filters are applied. It adds the filter panel to the
table, so you do not declare one. Submitting it keeps the column sort. With
nothing to show it draws nothing.

```html
<c-mvp-tables.table :table="table">
  <c-mvp-tables.table.toolbar search="false">
    <c-slot name="actions"><c-button size="sm" text="Columns" /></c-slot>
  </c-mvp-tables.table.toolbar>
</c-mvp-tables.table>
```

| Attribute or slot | Use |
| --- | --- |
| `filter` | `false` removes the toolbar filters, the filters applied, the Filters toggle and the filter panel |
| `search` | `false` removes the search |
| `class` | Extra classes on the toolbar |
| `actions` slot | Buttons at the end of the row, before the Filters toggle. They stay outside the toolbar's form, so they never take part in a swap |

#### The filter panel

`c-mvp-tables.table.filter-panel` draws the filterset's fields that are not in
the toolbar, with Apply, and Clear when one of its filters is applied. Clear
removes the panel's filters only. The toolbar adds one. Declare it yourself for
a table with no toolbar, or after a toolbar with `filter="false"`. A declared
panel replaces the one the toolbar adds.

```html
<c-mvp-tables.table :table="table">
  <c-mvp-tables.table.title-bar />
  <c-mvp-tables.table.filter-panel as="beside" breakpoint="xl" />
</c-mvp-tables.table>
```

A filter panel needs a title bar or a toolbar, because the Filters toggle that
opens it is drawn by one of them. The table draws exactly one toggle: the
toolbar's when it has filters on, otherwise the title bar's. A panel declared
without a toolbar form submits through a form of its own.

| Attribute or slot | Use |
| --- | --- |
| `as` | `drawer` is a drawer over the table at every width. `beside` is a column next to the rows from `breakpoint` up and a drawer below it. Unset, the page's `table_filters_as`, else `drawer` |
| `breakpoint` | `md`, `lg`, `xl` or `2xl`. Defaults to `lg` |
| `title` | The panel's heading |
| `class` | Extra classes on the panel |
| default slot | Your own fields, in place of the filterset's. Next to a toolbar with search or filters, give each field `form="filterForm"` so Apply submits it with the toolbar's form |
| `footer` slot | Your own foot, in place of Apply and Clear |

#### The pager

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

#### On a list page

On a django-mvp list page, put the component inside the list region and
empty the three blocks that draw the page's own toolbar, filter panel and pager, so
they are not drawn twice:

```django
{% block page.toolbar %}{% endblock page.toolbar %}
{% block page.side %}{% endblock page.side %}
{% block page.footer %}{% endblock page.footer %}
```

On a page that publishes `list_region_id`, the toolbar's form, the filters
applied, Clear and the pager replace that region only. Without it they navigate
by ordinary page loads.

#### Reading the page

A part fills itself from the values the page already carries (the title, the
filterset, the page of rows), and each value can be given on the part's own tag
instead. A part never fails because a value is missing. It draws nothing, or
less, so a part works on a page that has no django-mvp page context at all.
With Cotton's context isolation on, a part reads nothing from the page, and the
values to pass are the ones on its tag. The toolbar then draws no filter panel
of its own, because it has no filterset to read.

#### One table on a page filters

Searching and filtering act on the page's own filterset, so one table on a page
is filtered by it. A second table on the same page shows its rows and pages
without filters of its own.

#### Parts outside the component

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

## Template tags

Load them with `{% load mvp_tables %}`.

| Tag | What it gives |
| --- | --- |
| `{% badge_classes variant style size %}` | The class list of one badge, such as `badge badge-sm badge-soft badge-success`. The badge columns draw with the same list, so a cell you write by hand matches them. `style` is `soft`, `outline`, `dash`, `solid` or `ghost` (`solid` adds no style class), `size` is `xs`, `sm`, `md` or `lg`. |
| `{% table_cell_attrs column table %}` | A column's cell attributes with the wrap and alignment classes filled in. |
| `{% column_alignment_class column table %}` | The alignment class inferred for a column. |
| `{% row_header_columns table %}` | The column names a table declares as row headers. |

## Printing

A table page prints every row of the page being viewed, running across as many
sheets as it needs, with the heading and footer rows repeated on each.

A table fits the width of the paper with all of its columns. Its text and
padding get smaller, and every cell wraps, inside a word if it has to,
including a column that names `mvp-col-nowrap`. A table with many columns
reads better printed in landscape. To leave a column off the printout, name
`print:hidden` on each of its cells:

```python
class ProductTable(tables.Table):
    barcode = tables.Column(
        attrs={
            "th": {"class": "print:hidden"},
            "td": {"class": "print:hidden"},
            "tf": {"class": "print:hidden"},
        }
    )
```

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
