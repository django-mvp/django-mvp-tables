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
(see [Choosing the layout](#choosing-the-layout)).
`MVPTableViewMixin` holds the same behaviour for composing with a view class
of your own.

## Switching from django-mvp's table page

django-mvp 0.42 and earlier ship this table page as
`mvp.integrations.django_tables`, and django-mvp 0.43 removes it. Moving to
this package takes three edits:

1. Install `django-mvp-tables` and add `"django_tables2"` and `"mvp_tables"`
   to `INSTALLED_APPS`.
2. Change the import:

   ```python
   # before
   from mvp.integrations.django_tables.views import MVPTableView, MVPTableViewMixin

   # after
   from mvp_tables.views import MVPTableView, MVPTableViewMixin
   ```

3. If a template of yours places a component or loads a tag from the table
   page, rename it:

   | Before | After |
   | --- | --- |
   | `<c-mvp.addons.django-table>` | `<c-mvp-tables.django-table>` |
   | `<c-mvp.page.table.toolbar>` | `<c-mvp-tables.table.toolbar>`, declared inside a `<c-mvp-tables.table>` |
   | `{% load mvp %}` for `table_cell_attrs`, `column_alignment_class` or `row_header_columns` | `{% load mvp_tables %}` |

Everything else keeps its name: `table_view.html`, the
`django_tables2/bootstrap5-mvp.html` template pack, the `mvp-col-*` classes and
the `MVP_CONFIG["table"]["wrap"]` setting.

django-mvp's table page drew its table in a card. This package draws it
straight on the page unless told otherwise: set `MVP_CONFIG["table"]["layout"]`
to `"card"` to keep the card (see [Choosing the layout](#choosing-the-layout)).

## The table page

The page draws one [table component](#the-table-component), straight on the
page or in a card (see [Choosing the layout](#choosing-the-layout)). The page's
title is the start of the table's title bar, with the number of rows in a badge
beside it, and the page draws no title section above the table. The table has:

1. **The title bar.** The title, the row count, and the add button at the end.
2. **The toolbar.** The filter form with the filterset fields the view names in
   `toolbar_filters`, the search and filters that are applied, and the Filters
   button that opens the filter panel with the rest.
3. **The table.** The rows scroll in a region of their own. The heading row
   stays at the top of it and the footer row, where the table declares one, at
   the bottom.
4. **The pager**, only when there is more than one page: the range shown and
   numbered pages on a wide screen, and Previous, a page picker and Next on a
   phone.

### Choosing the layout

A table page has two layouts:

| Layout | Template | The page |
| --- | --- | --- |
| `"fill"` (the default) | `table_view_fill.html` | The table sits straight on the page with no card. It meets the edges of the app shell, takes all the height under the app header and only its rows scroll. It ignores `table_fit` |
| `"card"` | `table_view.html` | The table sits in a card, which fits the screen or grows with its rows as [`table_fit`](#fitting-the-screen) says |

A project picks one layout for every table page in django-mvp's `MVP_CONFIG`:

```python
MVP_CONFIG = {
    "table": {
        "layout": "card",  # every table page draws its table in a card
    },
}
```

A view that wants the other layout for its own page sets `table_layout`:

```python
class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    table_layout = "fill"
```

The view's `table_layout` wins, then the setting, then `"fill"`. Any other value
raises `ImproperlyConfigured`, naming the setting or the view it came from. A
view that sets its own `template_name` renders that template whatever the
layout.

**A reusable app leaves `table_layout` unset**, so its table pages take the
layout of the project that installs it and match the project's own pages.

### Fitting the screen

`table_fit` on the view decides how the card meets the height of the screen, in
the `"card"` layout:

| `table_fit` | The page |
| --- | --- |
| `"screen"` (the default) | The card takes the height under the app header, so the page never scrolls and only the rows do, with the heading row and the pager in sight. The app footer is left out |
| `"content"` | The card is as tall as its rows, so the page scrolls and the table never does |

```python
class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    table_layout = "card"
    table_fit = "content"
```

### The filter panel

`table_filters_as` on the view sets where the filter panel sits: `"drawer"` (the
default) keeps it in a drawer over the table, opened from the Filters button, and
`"beside"` puts it in a column next to the rows on a wide screen.

### Surfaces and edges

The card gives the table its surface, `base-100`. The fill page gives the page
the same `base-100`, so the table looks as it does in a card, with no margin
round it. A project that wants the table on the page's own background sets the
`.mvp-table-page-fill` background and `--mvp-table-surface` back. Whatever surface the applied theme puts
the page on, the table reads its colours from the theme, so it looks right in
every theme.

The parts are told apart by hairlines, in the weight daisyUI gives the line
between two rows. The heading row also takes a small shadow while rows are
scrolled under it, as the app header does when it is stuck, and a
[pinned column](#columns-that-identify-the-row) takes one while the table is
scrolled sideways. A row under the pointer is tinted with a thin wash of the
theme's text colour.

Four classes are there for a stylesheet of your own to select on:

| Class | On | When |
| --- | --- | --- |
| `mvp-table-page` | the page | always, on a table page |
| `mvp-table-pager` | the pager's row | always |
| `mvp-table-over-top` | the scroll region | while the rows are scrolled down from the top |
| `mvp-table-over-side` | the scroll region | while the table is scrolled sideways |

### A table that does not fill the page

The footer row sits at the bottom of the region however few rows there are.
With no rows at all, the empty state is drawn between the heading row and the
footer row: the view's `empty_state_heading` and message for a table with no
records, or the nothing-matches message with a link that clears the search
and filters.

### Changing the parts

Each part of the page is a block in `table_view.html`. Empty a block to leave its
part out, or fill it to replace the part:

| Block | Holds |
| --- | --- |
| `page.table_container` | The card, round the table. Replace it to put the table somewhere other than a card |
| `page.table` | The table component, with its parts |
| `page.title_bar` | `<c-mvp-tables.table.title-bar />` |
| `page.toolbar` | `<c-mvp-tables.table.toolbar />` |
| `page.pager` | `<c-mvp-tables.table.pager />` |
| `page.content` | The region that is swapped when the table changes, holding all of the above |

```django
{% extends "table_view.html" %}
{% block page.toolbar %}
  <c-mvp-tables.table.toolbar search="false">
    <c-slot name="actions">
      <c-button icon="export" text="Export" href="{% url 'product-export' %}" />
    </c-slot>
  </c-mvp-tables.table.toolbar>
{% endblock page.toolbar %}
```

Each part fills itself from the page, so a part declared bare needs no
attributes. [The parts](#the-table-component) take attributes and slots to
customise what they draw.

### Filters and sorting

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

### Pagination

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

## Columns

### Inferred alignment

The template pack aligns a column by the kind of model field behind it, with
nothing to declare:

| Column holds | Alignment |
| --- | --- |
| Text (`CharField`, `TextField`, a date, a foreign key and so on) | Leading (`text-start`) |
| A number (`IntegerField`, `DecimalField`, `FloatField`) | Trailing (`text-end`) |
| A boolean, or a column with no model field behind it that isn't orderable, such as an action column of buttons or links | Centred (`text-center`) |

It declines rather than guesses. A table built over data that isn't a queryset
has no model to resolve a field from. A column whose accessor resolves to no
field but is orderable is a plain unresolvable column, not an action column,
so its kind can't be told either way. Both render with no alignment class.

An alignment class in a column's own `attrs` always wins, and every cell of
the column takes it, heading and footer included:

```python
class ProductTable(tables.Table):
    # Text by default, put at the trailing edge instead.
    sku = tables.Column(attrs={"td": {"class": "text-end"}})
```

### Width and wrapping

A column says how it competes for width and treats its text by naming one or
more of these classes in its `attrs`:

```python
class ProductTable(tables.Table):
    name = tables.Column(attrs={"td": {"class": "mvp-col-grow"}})
    sku = tables.Column(attrs={"td": {"class": "mvp-col-shrink"}})
    description = tables.Column(
        attrs={"td": {"class": "mvp-col-wrap mvp-col-max-md"}}
    )
```

| Class | Effect |
| --- | --- |
| `mvp-col-grow` | Claims whatever width is left over once every other column has taken the width it needs. |
| `mvp-col-shrink` | Takes no more width than the column's own content needs, so a short code or date column never stretches to match a longer neighbour. |
| `mvp-col-wrap` | Lets a cell's text wrap onto more than one line instead of stretching the column to fit it on one. |
| `mvp-col-nowrap` | Keeps a cell's text on a single line rather than wrapping the row taller. On paper the cell wraps anyway, so that the column stays on the sheet. |
| `mvp-col-max-xs` | Stops a column at an `8rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-sm` | Stops a column at a `12rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-md` | Stops a column at a `16rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-lg` | Stops a column at a `24rem` maximum width once its text is allowed to wrap. |
| `mvp-col-max-xl` | Stops a column at a `32rem` maximum width once its text is allowed to wrap. |

Grow and shrink are opposites. Naming both on one column is a contradiction
the stylesheet does not settle for you, so choose one.

A table lays out with `table-layout: auto`, which settles each column's width
across every cell in it, heading included. A heading longer than anything in
the body wins, and `mvp-col-shrink` or `mvp-col-max-md` on the `td` alone then
looks like it did nothing. Where a column's heading is the long part, name the
class on both:

```python
sku = tables.Column(
    attrs={"td": {"class": "mvp-col-shrink"}, "th": {"class": "mvp-col-shrink"}}
)
```

The wrap classes are the exception. Headings wrap whatever the project default
says, so a column is never widened by its own title. Name `mvp-col-nowrap` on
the `th` yourself if a heading must stay on one line.

### The project-wide wrap default

Whether a column wraps when it names neither `mvp-col-wrap` nor
`mvp-col-nowrap` is a project setting, in django-mvp's `MVP_CONFIG`:

```python
MVP_CONFIG = {
    "table": {
        "wrap": True,  # every column wraps unless it says mvp-col-nowrap
    },
}
```

The default is `False`, so a dense table keeps one row per record until you
say otherwise. The column's own class wins, then this setting, then the
default.

### Columns that identify the row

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

### A column with no heading

A column whose heading resolves to nothing renders an empty heading cell. The
cell stays, so the column keeps its width and its position in the row, and an
orderable column keeps the control that sorts by it. `verbose_name=""` is the
usual way to say it.

A table's `Meta.attrs` for `td` and `th` do not reach these three columns: each
sets its own `td` (and `th` when it is centred), which replaces the table's. To
put an attribute on their cells, give it in the column's own `attrs`, where it
is kept beside the column's classes.

### Showing an icon

`IconColumn` draws an icon in place of the cell's value. The icon is the same on
every row, or chosen by the row's stored value:

```python
from mvp_tables.columns import IconColumn


class SampleTable(tables.Table):
    open = IconColumn(icon="view", label="Open sample", linkify=True, verbose_name="")
    kind = IconColumn(icons={"rock": "sample.rock", "water": "sample.water"})
    access = IconColumn(
        icons={"open": "unlock", "restricted": "lock"},
        variant={"open": "success", "restricted": "error"},
    )
    has_image = IconColumn(icons={True: "image"}, label={True: "Has an image"})
```

Icons are drawn through django-easy-icons, so any name your project's icon packs
register works. A name it cannot find behaves as `EASY_ICONS_FAIL_SILENTLY` says:
an empty icon when it is set, an error when it is not.

| Argument | Meaning |
| --- | --- |
| `icon` | The icon's name, the same on every row, or a callable taking any of `value`, `record` and `table`. A column with `icon` and no `accessor` or `empty_values` draws on every row and is not sortable unless you say `orderable=True`. |
| `icons` | A mapping of stored value to icon name. A value it does not hold draws nothing, so a boolean column maps only the values you want drawn. A choice field is looked up by its stored value, not by the label the cell shows. |
| `variant` | The icon's colour, as a daisyUI colour name, a mapping of stored value to one, or a callable. Without it the icon takes the text colour. |
| `label` | What the icon means, as a string, a mapping of stored value or a callable. It is the icon's accessible name and its tooltip, and the icon itself is hidden from assistive technology. Without it the name is the cell's displayed value, and for a fixed icon the column heading. |
| `size` | `sm`, `md` (the default) or `lg`. |

A fixed icon whose heading is empty (`verbose_name=""`) needs a `label`, or its
accessible name is empty.

An icon chosen by value carries the class `mvp-<column>-<value>`, the column's
name and the stored value each lowercased and joined with hyphens, so a project
can style one value with its own CSS: `mvp-kind-rock` for `"rock"` in a column
named `kind`. A fixed icon carries none. With `linkify`, the icon is the link.
The column is centred and as narrow as its icon; a class in the column's `attrs`
is added to those, and an alignment or wrap class of yours replaces the
column's own.

In an export the column's value is its text: the label when one is given,
otherwise the displayed value, and never markup. Every value that goes into a
cell is escaped.

A table drawn without this package's template pack still draws the icons and
badges, but not the script that goes with them. Use the template pack
(`DJANGO_TABLES2_TEMPLATE` or `Meta.template_name`) to get it.

### Showing a choice as a badge

`ChoiceBadgeColumn` draws a choice field's label as a badge, coloured by the
stored value:

```python
from mvp_tables.columns import ChoiceBadgeColumn


class SampleTable(tables.Table):
    status = ChoiceBadgeColumn(
        variants={"draft": "neutral", "in_review": "info", "published": "success"},
        icons={"published": "check"},
    )
```

| Argument | Meaning |
| --- | --- |
| `variants` | A mapping of stored value to a daisyUI colour name, or a callable taking any of `value`, `record` and `table`. A value it does not hold is neutral. |
| `icons` | A mapping of stored value to an icon name, or a callable. The icon is drawn before the label and hidden from assistive technology. |
| `style` | `soft` (the default), `outline`, `dash`, `solid` or `ghost`. |
| `size` | `xs`, `sm` (the default), `md` or `lg`. |
| `align` | `center` (the default), `start` or `end`. |

Mappings are read by the stored value, not by the label the cell shows. Each
badge carries the class `mvp-<column>-<value>`, the column's name and the stored
value each lowercased and joined with hyphens, so a project can style one value
with its own CSS: `mvp-status-in-review` for `"in_review"` in a column named
`status`. A row whose value is empty shows the column's `default` and no badge.
Sorting is by the stored value, as for any field column. A class in the column's
`attrs` is added to the column's own, and an alignment or wrap class of yours
replaces the column's own.

In an export the column's value is the choice's label. Every value that goes into
a cell is escaped.

### Showing related items as badges

`BadgesColumn` draws a row's related items, from a many-to-many field or a reverse
relation, as a row of badges. The first few are badges, and a button states how
many more there are and opens a popover listing every item:

```python
from django.urls import reverse
from mvp_tables.columns import BadgesColumn


class SampleTable(tables.Table):
    keywords = BadgesColumn(
        color=lambda keyword: keyword.color or None,
        linkify_item=lambda record: f"{reverse('samples')}?keywords={record.pk}",
    )
    contributors = BadgesColumn(
        icon="person", variant="neutral", style="ghost", limit=2
    )
```

It takes every argument django-tables2's `ManyToManyColumn` takes (`transform`,
`filter`, `linkify_item`) and these:

| Argument | Meaning |
| --- | --- |
| `limit` | How many badges to draw before the rest fold into a button that opens the full list. `3` by default; `None` draws every item and no button. |
| `wrap` | `True` lets the badges wrap onto more lines. By default they stay on one line. |
| `variant` | A daisyUI colour name for every badge, or a callable taking the item and returning one. |
| `color` | A callable taking the item and returning a hex colour (`#rgb`, `#rgba`, `#rrggbb` or `#rrggbbaa`), for an item that stores its own. It wins over `variant`; when it returns nothing, or anything that is not a hex colour, `variant` applies. |
| `icon` | An icon name drawn in every badge, or a callable taking the item. The icon is hidden from assistive technology. |
| `style` | `soft` (the default), `outline`, `dash`, `solid` or `ghost`. |
| `size` | `xs`, `sm` (the default), `md` or `lg`. |

The badges are aligned to the start of the column, as text is. `linkify_item`
turns each badge into a link, in the row and in the popover. A row with no items
shows the column's `default`.

The button's accessible name states the count and names the items it holds, and
the popover lists every item under a title naming the row and the column. The
title names the row with `str()` of a model instance; a table over dictionaries
or other rows gives the column's heading alone. The popover opens under its
button, stays on the screen, and closes on scroll, Escape or a click outside it.
Its id is built from the table, the column's name and the row's position, so it
needs no primary key and stays unique with two tables on one page.

django-tables2 asks each row for its related items, so `prefetch_related` the
relation on the table's queryset to avoid a query per row. The column sets no
value class: an item is not the row's stored value.

In an export the column's value is every item as `transform` gives it,
comma-separated, and never markup. Every value that goes into a cell is escaped.

### Drawing a badge or a cell of your own

`mvp_tables.badges.Badge` is the badge the badge columns draw with. It is a
frozen dataclass; `Badge(text="Open", variant="success", href="/open/").render()`
returns the markup, a link when `href` is set and a span when it is not. Its
`color` takes a hex colour (`#rgb`, `#rgba`, `#rrggbb` or `#rrggbbaa`); any other
value is ignored and `variant` applies. `Badge.class_list(variant, style, size)`
gives the class list alone, the same string `{% badge_classes %}` prints.

`mvp_tables.columns.CellValues` holds what every column of the package uses, as
static methods, for a column you write yourself: `setting` resolves a constant,
a mapping or a callable for a cell's value, `stored` reads the value behind a
choice's label, `value_class` builds the `mvp-<column>-<value>` class, and
`merge_attrs` adds a column's classes to the `attrs` a developer gave it.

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
