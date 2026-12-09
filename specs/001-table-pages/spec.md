# FS-001: Table pages

A developer gives a model a page that shows its records as a django-tables2 table, on a
django-mvp list page. `MVPTableView` keeps the list page's filterset, search, toolbar, add button
and pagination, and draws the results through django-tables2, with its column headings for
sorting. The page fills the screen: a toolbar above, a scrolling region holding the table, and a
pager below. A table author also gets classes that set how each column takes width and wraps, and
alignment chosen from the model field behind each column.

A user of the site reads the table without losing the column headings, sorts by a heading, searches
and filters through the toolbar, and closes the toolbar to see more rows.

## User stories

### US-1 — A developer gives a model a table page

The developer writes the table with django-tables2 as usual and points a view at it:

```python
class ProductTableView(MVPTableView):
    model = Product
    table_class = ProductTable
    filterset_class = ProductFilter
    toolbar_filters = ["q", "status"]
    paginate_by = 25
```

Search, filters and the add button appear when the view configures what they drive, as on a list
page. Ordering belongs to the table class. Columns say how they take width and wrap by naming
`mvp-col-*` classes in their `attrs`, and columns that identify the row are named in
`Meta.row_headers`. Every part of the toolbar is a template block the developer can replace on its
own.

**Acceptance scenarios**

1. **Given** a view with `model` and `table_class`, **When** the page is requested, **Then** it
   renders `table_view.html` with the table drawn by the `django_tables2/bootstrap5-mvp.html`
   template pack, inside a scroll region.
2. **Given** a view that declares `order_by`, **When** its module is imported, **Then**
   `ImproperlyConfigured` is raised naming the class and the table's `order_by` or
   `Meta.order_by` as where ordering belongs.
3. **Given** a filterset that declares a `SortFilter`, **When** the table page renders, **Then** the
   sort filter is neither drawn nor applied, raises nothing, and its name is on the view's
   `dropped_filters`.
4. **Given** `paginate_by` unset and no `table_pagination`, **When** the page renders, **Then** every
   row is drawn and there is no pager. `table_pagination = False` says the same and wins over
   `paginate_by`.
5. **Given** `paginate_by = 25`, **When** `?page=` names a page past the last or is not a number,
   **Then** the response is 404. An absent or empty `page` is page one.
6. **Given** a column over a `DecimalField` with no alignment declared, **When** the table renders,
   **Then** its cells and heading carry `text-end`. A text field gets `text-start`, a boolean
   field or a non-orderable column with no field (an action column) gets `text-center`.
7. **Given** a column declaring `text-end` on its `td` only, **When** the table renders, **Then**
   every cell of the column, heading and footer included, carries `text-end` and no inferred class.
8. **Given** a table over data that is not a queryset, **When** it renders, **Then** no alignment
   class is added.
9. **Given** `MVP_CONFIG["table"]["wrap"] = True`, **When** a column names neither `mvp-col-wrap`
   nor `mvp-col-nowrap`, **Then** its body cells get `mvp-col-wrap`. Unset, they get
   `mvp-col-nowrap`. A column's own class wins. Heading cells are never given a wrap default.
10. **Given** `Meta.row_headers = ("icon", "name")`, **When** the table renders, **Then** those
    columns' body cells are `<th scope="row">` keeping the column's `td` attributes, and the footer
    cell under each is a row header too. Naming a column the table lacks raises
    `ImproperlyConfigured` at render.
11. **Given** a template extending `table_view.html` that overrides `page.actions` with its own
    button and `{{ block.super }}`, **When** the page renders, **Then** the view's actions and the
    add button are drawn where `block.super` is placed.

### US-2 — A user works through a long table

A user opens a table page with more rows than fit the screen. The rows scroll inside the table's
own region while the toolbar, the heading row, the footer row and the pager stay put. They sort by
a column heading, search and filter without losing that order, page through, and close the
toolbar's panel to give the rows more height. A table wider than the screen scrolls sideways
inside its region, and the row-header columns can stay in view while it does.

**Acceptance scenarios**

1. **Given** a table whose rows exceed the viewport, **When** the user scrolls the rows to the end,
   **Then** the window does not scroll, the heading row stays at the top of the region and the
   footer row, where declared, at its bottom, at desktop and phone widths.
2. **Given** a table wider than the viewport, **When** the user scrolls sideways, **Then** the
   scrollbar belongs to the region and the window gains none.
3. **Given** the scroll region, **When** the user reaches it with Tab, **Then** it takes focus, is
   announced as a region with an accessible name (`label`, or "Scrollable table"), and scrolls with
   the keyboard.
4. **Given** a column sort chosen from a heading, **When** the user searches or applies a filter,
   **Then** the order is kept: the filter form carries it under the table's own sort parameter.
5. **Given** an open toolbar, **When** the user activates its close button, **Then** the filter form
   and applied filters are hidden, the rows take the height, the Filters and add buttons move into
   the bar, and the choice is remembered in the browser for the next table page.
6. **Given** a closed toolbar with a search applied, **When** the page renders, **Then** the bar
   says how many searches and filters are applied.
7. **Given** a table with no rows, **When** the page renders, **Then** the empty state is drawn
   between the heading and footer rows: the view's empty message with the create action where
   allowed, or a nothing-matches message with a link that clears the search and filters.
8. **Given** a paginated table on a phone, **When** the user reaches the pager, **Then** it offers
   Previous, a page picker and Next. On a wide screen it shows the range and numbered pages.
9. **Given** a table page, **When** the user prints it, **Then** every row of the current page is
   printed across as many sheets as needed, with the heading and footer rows repeated.

## Behaviour

### Views

| Name | What it is |
|---|---|
| `mvp_tables.views.MVPTableViewMixin` | django-mvp's `MVPListViewMixin` with django-tables2's `SingleTableMixin`. `base_template_name = "table_view.html"`, `page_type = "table"` |
| `mvp_tables.views.MVPTableView` | The mixin on `ListView` |

- The table is the only paginator. `paginate_queryset` leaves the queryset whole, so the row query
  and its prefetches run once per page. `page_obj`, `paginator` and `is_paginated` in the context
  are the table's page. `page_obj.object_list` holds table rows (`row.record` is the instance), and
  `object_list` is the whole queryset.
- `get_result_count` counts the table's rows with one query.
- `get_context_data` publishes `table_sort`: the order the headings chose for this request, or `""`.
- Several paged tables on one page each take a `prefix`, and the pager gets
  `param="{{ table.prefixed_page_field }}"`.

### Components and templates

| Name | Takes | Draws |
|---|---|---|
| `<c-mvp-tables.django-table>` | `table`, `class`, `label`, `role` (default `region`), and the empty state's `empty_state`, `refinements`, `clear_refinements_url`, `directory`, `create_form`, `model_info` (read from the page when not passed) | The focusable scroll region around a table, rows pinned top and bottom (`table-pin-rows`). Adding `table-pin-cols` to `class` keeps row-header columns in view |
| `<c-mvp-tables.toolbar>` | slots `heading`, `title`, `actions`, `controls`, `note` and default; `heading_above`, `storage_key` (default `mvp-table-toolbar`), `class` | The bar and the panel a button opens and closes, the choice persisted under `storage_key` |
| `table_view.html` | | The page. Blocks: `page.header`, `page.toolbar`, `page.title` (with `page.eyebrow`, `page.heading`, `page.lead`, `page.info`), `page.summary`, `page.controls`, `page.actions`, `page.panel`, `page.filters`, `page.side`, `page.refinements`, `page.content`, `page.footer` |
| `django_tables2/bootstrap5-mvp.html` | | The template pack. Usable on any table via `Meta.template_name` or `DJANGO_TABLES2_TEMPLATE` |

The toolbar follows django-mvp's title layouts. In `compact`, the table page's default, the title
is the start of the bar. In any other layout it is drawn above the bar.

### Template tags (`{% load mvp_tables %}`)

| Tag | Returns |
|---|---|
| `table_cell_attrs column table cell="td" wrap=True` | The cell's attributes with the wrap default and alignment filled in |
| `column_alignment_class column table cell="td"` | `text-start`, `text-end`, `text-center` or `""` |
| `row_header_columns table` | The column names in `Meta.row_headers` |

### Column classes

| Class | Effect |
|---|---|
| `mvp-col-grow` | Takes the width left over |
| `mvp-col-shrink` | No wider than its content |
| `mvp-col-wrap` / `mvp-col-nowrap` | Text wraps / stays on one line (wraps anyway on paper) |
| `mvp-col-max-xs` … `mvp-col-max-xl` | Maximum width 8, 12, 16, 24, 32 rem once text may wrap |

Wrap resolves column class, then `MVP_CONFIG["table"]["wrap"]`, then the default `False`. Grow and
shrink together is a contradiction the stylesheet does not settle.

### Styling hooks

`mvp-table-page` (the page), `mvp-table-pager` (the pager bar), `mvp-table-over-top` and
`mvp-table-over-side` (the region, while scrolled down or sideways). The page, toolbar, rows and
pager share the page's background. A `<c-mvp-tables.django-table>` placed elsewhere takes
`base-100`. The stylesheet `mvp_tables/tables.css` is sent to the page's `<head>` by the table
template itself.

## Decisions

- **Ordering is the table's.** django-tables2 already has a whitelisted `order_by` and sortable
  headings, so a view-level ordering would be a second, competing source. The view refuses it at
  class definition and drops a filterset's `SortFilter` silently, so one filterset serves a list
  page and a table page.
- **Unset `paginate_by` means no pagination.** django-tables2 otherwise paginates at a size of its
  own that nobody chose.
- **Maximum widths are named classes, not values.** A runtime value would need an inline style, and
  the stylesheet cannot generate classes from values known only at runtime.
- **Alignment declines rather than guesses.** It comes from the model field, since django-tables2's
  column classes cannot tell a number from text, and returns nothing where no field or model can
  be resolved.
- **A wide table scrolls sideways at every width.** No card layout below a breakpoint: django-mvp's
  list page already presents records as cards.
- **The scroll region is a tab stop with a region role**, because an overflowing `div` cannot be
  scrolled by keyboard in Firefox or Safari otherwise.

## Out of scope

- Declaring columns, row data and sorting: django-tables2's own API, unchanged.
- Search, filters, the shell and the page title: django-mvp's, used unchanged.
- Models, migrations and URLs: the package has none.

## Code

- `mvp_tables/views.py`, `mvp_tables/templatetags/mvp_tables.py`
- `mvp_tables/templates/table_view.html`, `mvp_tables/templates/django_tables2/bootstrap5-mvp.html`,
  `mvp_tables/templates/cotton/mvp_tables/`
- `mvp_tables/static/mvp_tables/tables.css`
- Documentation: `README.md`
