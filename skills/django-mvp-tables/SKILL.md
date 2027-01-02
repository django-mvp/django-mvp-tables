---
name: django-mvp-tables
description: >-
  Put a django-tables2 table on a django-mvp page with django-mvp-tables: the MVPTableView table
  page, the c-mvp-tables components for a table anywhere else, and the columns and classes that
  set width, wrapping, alignment, icons and badges. Use when building a table page or placing a
  table in a card or dialog in a django-mvp project, declaring its columns, filters, search or
  pagination, or moving off django-mvp's removed mvp.integrations table page.
---

# django-mvp-tables

django-mvp-tables puts a django-tables2 table on a django-mvp page. It supplies the table view,
the page around the table (title bar, toolbar, filter panel, a scrolling region with a sticky
heading row, and the pager), the template pack that draws the table in django-mvp's markup, a few
columns of its own, and the classes that set how each column wraps and aligns. A table is still
declared with django-tables2 as usual. Search, filters and the page shell are django-mvp's.

This file is a map over the package's documentation. Open the page for the task in hand rather
than reading everything. The pages live at
`https://github.com/django-mvp/django-mvp-tables/blob/main/docs/`.

Use the `django-mvp` skill for the shell, list pages, filtersets and components the table page
sits in. This skill covers the table.

## Critical decisions

| Concern | Correct | Wrong, removed, or a trap |
|---|---|---|
| Apps | `"django_tables2"`, `"mvp_tables"` and `"mvp"` in `INSTALLED_APPS`, in that order | leaving out `django_tables2` |
| The table's template | leave it to the table page, which draws the table with `django_tables2/bootstrap5-mvp.html` unless the table's `Meta.template_name` or the `DJANGO_TABLES2_TEMPLATE` setting names another. A table drawn anywhere else names the pack in its `Meta.template_name` | naming a different template on a table page's table, which loses the row headers and the icon and badge script |
| Table page view | `MVPTableView` from `mvp_tables.views`, with `model` and `table_class`; `MVPTableViewMixin` to compose with a view of your own | `mvp.integrations.django_tables`, removed in django-mvp 0.43 |
| Ordering | on the table class, as its `order_by` or `Meta.order_by`; the column headings sort | `order_by` on the view, which raises `ImproperlyConfigured` as soon as the module is imported |
| Sort control | none on a table page: the view leaves out any `SortFilter` in its filterset, so one filterset serves a list page and a table page | expecting a sort dropdown in the toolbar |
| Search and filters | a django-filter filterset on `filterset_class`, exactly as on a django-mvp list page. Which filters sit in the toolbar is set by the layout of the filterset's form: a `ToolbarInline` or `ToolbarDropdown` from django-mvp-forms around each one, and the rest go in the filter panel (django-mvp's `views.md`, "Choosing which filters go in the toolbar") | `toolbar_filters` on the view, which django-mvp now deprecates; filtering in `get_queryset` by hand |
| Card or no card | straight on the page by default; `table_layout = "card"` on a view, or `MVP_CONFIG["table"]["layout"] = "card"` for every view | assuming a card, as django-mvp's old table page drew |
| Stylesheet | `python manage.py mvp_tailwind build`, which imports the package's table rules into the project's stylesheet | linking only django-mvp's prebuilt stylesheet, which has no table rules |
| A table outside the table page | `<c-mvp-tables.table :table="table" label="…">` with its parts declared inside | hand-writing django-tables2's `{% render_table %}` into a django-mvp page |
| Changing part of the table page | extend `table_view.html` and override a `page.*` block (`page.title_bar`, `page.toolbar`, `page.pager`, `page.table`, `page.table_container`, `page.content`) | copying the whole template |
| Column width and wrap | the `mvp-col-…` classes in a column's `attrs` (`mvp-col-grow`, `mvp-col-shrink`, `mvp-col-wrap`, `mvp-col-nowrap`, `mvp-col-max-xs` to `-xl`), on `th` as well as `td` where the heading is the long part | Tailwind width utilities on cells; naming grow and shrink on one column |
| Columns that name the row | `Meta.row_headers = ("icon", "name")`, drawn as `<th scope="row">` | a name the table does not have, which raises `ImproperlyConfigured` |
| Icons and badges in cells | `IconColumn`, `ChoiceBadgeColumn` and `BadgesColumn` from `mvp_tables.columns`; `{% badge_classes %}` for a badge in a cell of your own | writing badge classes by hand, which drift from the columns' |

## Where to look

| Open | When you are |
|---|---|
| [`developer/the-table-page.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/the-table-page.md) | Building a table page |
| [`developer/choosing-the-layout.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/choosing-the-layout.md), [`developer/fitting-the-screen.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/fitting-the-screen.md), [`developer/a-table-that-does-not-fill-the-page.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/a-table-that-does-not-fill-the-page.md), [`developer/surfaces-and-edges.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/surfaces-and-edges.md) | Card or no card, how tall the table is, and what it sits on |
| [`developer/filters-and-sorting.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/filters-and-sorting.md), [`developer/the-filter-panel.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/the-filter-panel.md), [`developer/pagination.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/pagination.md) | Search, filters, sort order and page size on a table page |
| [`developer/changing-the-parts.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/changing-the-parts.md) | Replacing or leaving out the title bar, toolbar or pager |
| [`developer/the-table-component.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/the-table-component.md), [`developer/where-the-table-component-goes.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/where-the-table-component-goes.md), [`developer/components.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/components.md) | A table in a card, a dialog or any other page, and every component's attributes |
| [`developer/the-title-bar.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/the-title-bar.md), [`developer/the-toolbar.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/the-toolbar.md), [`developer/the-table-components-filter-panel.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/the-table-components-filter-panel.md), [`developer/the-pager.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/the-pager.md) | One part of the table component |
| [`developer/on-a-list-page.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/on-a-list-page.md), [`developer/reading-the-page.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/reading-the-page.md), [`developer/one-table-on-a-page-filters.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/one-table-on-a-page-filters.md), [`developer/parts-outside-the-component.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/parts-outside-the-component.md) | Several tables on a page, or a table driven by the page's own search and filters |
| [`developer/width-and-wrapping.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/width-and-wrapping.md), [`developer/the-project-wide-wrap-default.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/the-project-wide-wrap-default.md), [`developer/inferred-alignment.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/inferred-alignment.md) | How a column takes width, wraps and aligns |
| [`developer/columns-that-identify-the-row.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/columns-that-identify-the-row.md), [`developer/a-column-with-no-heading.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/a-column-with-no-heading.md) | Row headers and columns pinned while scrolling sideways, or a column with no heading |
| [`developer/showing-an-icon.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/showing-an-icon.md), [`developer/showing-a-choice-as-a-badge.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/showing-a-choice-as-a-badge.md), [`developer/showing-related-items-as-badges.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/showing-related-items-as-badges.md), [`developer/drawing-a-badge-or-a-cell-of-your-own.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/drawing-a-badge-or-a-cell-of-your-own.md) | Icons and badges in cells |
| [`developer/printing.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/printing.md) | How a table prints |
| [`developer/switching-from-django-mvps-table-page.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/developer/switching-from-django-mvps-table-page.md) | Moving off `mvp.integrations.django_tables` |
| [`reference/index.md`](https://github.com/django-mvp/django-mvp-tables/blob/main/docs/reference/index.md) | Checking a view attribute, a setting, a column argument or a template tag |

## Quickstart

```python
# settings.py
INSTALLED_APPS = [
    # ...
    "django_tables2",
    "mvp_tables",
    "mvp",
    # ...the rest of django-mvp's apps
]
```

```python
# views.py
import django_tables2 as tables
from mvp_tables.columns import ChoiceBadgeColumn
from mvp_tables.views import MVPTableView

from .filters import ProductFilter
from .models import Product


class ProductTable(tables.Table):
    status = ChoiceBadgeColumn(variants={"active": "success", "retired": "neutral"})
    description = tables.Column(attrs={"td": {"class": "mvp-col-wrap mvp-col-max-md"}})

    class Meta:
        model = Product
        fields = ("name", "status", "price", "description")
        order_by = ("name",)
        row_headers = "name"


class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    filterset_class = ProductFilter
    paginate_by = 25
```

Then run `python manage.py mvp_tailwind build` so the project's stylesheet carries the table
rules.

## Rules that are easy to get wrong

- **`paginate_by` left unset means no pagination.** Every row is drawn.
- **A page number that is not a number, or past the last page, is a 404.**
- **`table_layout` accepts only `"fill"` and `"card"`.** Anything else raises
  `ImproperlyConfigured` when the page is drawn.
- **Give each table on a page its own `label`.** It names the scrolling region for assistive
  technology.
- **With Cotton's context isolation on**, pass the empty state's values on
  `<c-mvp-tables.django-table>` as the packaged `table_view.html` does, or an empty table's
  message knows nothing of the search and filters applied.
- **Only `badge_classes`, `table_cell_attrs`, `column_alignment_class` and `row_header_columns`
  are public tags** in `{% load mvp_tables %}`. `table_parts` and `region_swap` can change in any
  release.
