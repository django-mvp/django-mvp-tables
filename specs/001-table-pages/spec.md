# FS-001: Table pages

A developer gives a model a page that shows its records as a django-tables2 table, on a
django-mvp list page. `MVPTableView` keeps the list page's filterset, search, toolbar, add button
and pagination, and draws the results through django-tables2, with its column headings for
sorting. The page draws one table component, straight on the page or in a card: a title bar with
the title and the row count, a toolbar, a scrolling region holding the table, and a pager below.
The project picks that layout once for every table page, and a view may pick the other for its
own page. The card fits the screen, or grows with its rows. A table author also gets classes that set how each column takes width and wraps, and
alignment chosen from the model field behind each column.

A user of the site reads the table without losing the column headings, sorts by a heading, searches
and filters through the toolbar and the filter panel.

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
`Meta.row_headers`. Every part of the page (title bar, toolbar, pager, the table and its card) is a
template block the developer can empty or replace on its own.

**Acceptance scenarios**

1. **Given** a view with `model` and `table_class`, **When** the page is requested, **Then** it
   renders `table_view_fill.html` with the table drawn by the `django_tables2/bootstrap5-mvp.html`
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
11. **Given** a template extending `table_view.html` that overrides `page.toolbar` with a toolbar
    whose `actions` slot holds a button, **When** the page renders, **Then** the button is drawn in
    the toolbar before the Filters button and the add button stays in the title bar.

### US-2 — A user works through a long table

A user opens a table page with more rows than fit the screen. The rows scroll inside the table's
own region while the title bar, the toolbar, the heading row, the footer row and the pager stay put.
They sort by a column heading, search and filter without losing that order, and page through. A
table wider than the screen scrolls sideways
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
5. **Given** a table page with `table_fit = "content"`, **When** the page renders, **Then** the
   card is as tall as its rows, the window scrolls and the rows do not. With the default
   `"screen"` the card takes the height under the app header.
6. **Given** a filterset with fields the toolbar does not show, **When** the user opens the Filters
   button, **Then** the filter panel opens as a drawer, or sits beside the rows when the view sets
   `table_filters_as = "beside"`, and the button shows how many filters are applied.
7. **Given** a table with no rows, **When** the page renders, **Then** the empty state is drawn
   between the heading and footer rows: the view's empty message with the create action where
   allowed, or a nothing-matches message with a link that clears the search and filters.
8. **Given** a paginated table on a phone, **When** the user reaches the pager, **Then** it offers
   Previous, a page picker and Next. On a wide screen it shows the range and numbered pages.
9. **Given** a table page, **When** the user prints it, **Then** every row of the current page is
   printed across as many sheets as needed, with the heading and footer rows repeated.

### US-3 — A developer sets the table page layout once for the project

The developer chooses how every table page in the project draws its table, straight on the page
or in a card, in one setting, and the table pages that come from installed apps follow it:

```python
MVP_CONFIG = {"table": {"layout": "card"}}
```

A single page that needs the other layout says so on its view with `table_layout = "fill"`. A
reusable app leaves `table_layout` unset, so its pages match whatever project installs it.

**Acceptance scenarios**

1. **Given** no `MVP_CONFIG["table"]["layout"]`, **When** a table page renders, **Then** the view's
   `table_layout` is `"fill"` and the page is `table_view_fill.html`.
2. **Given** `MVP_CONFIG["table"]["layout"] = "card"`, **When** a table page whose view sets no
   `table_layout` renders, **Then** the page is `table_view.html`.
3. **Given** the setting at `"fill"` and a view with `table_layout = "card"`, **When** that view's
   page renders, **Then** it is `table_view.html`, and every other table page stays `"fill"`.
4. **Given** a view that sets `template_name`, **When** its page renders, **Then** that template is
   used whatever the layout.
5. **Given** a layout other than `"fill"` or `"card"`, **When** a table page renders, **Then**
   `ImproperlyConfigured` is raised naming `MVP_CONFIG["table"]["layout"]` when the setting holds
   it, or `<View>.table_layout` when the view does.

## Behaviour

### Views

| Name | What it is |
|---|---|
| `mvp_tables.views.MVPTableViewMixin` | django-mvp's `MVPListViewMixin` with django-tables2's `SingleTableMixin`. `page_type = "table"`. `table_layout` reads `MVP_CONFIG["table"]["layout"]`, default `"fill"`, and `base_template_name` is that layout's template |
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
| `table_view.html` | | The `"card"` layout. The page: a card holding one `<c-mvp-tables.table>`. Its title is the title bar's, so `page.title` is empty. Blocks: `page.content` (the region swapped when the table changes), `page.table_container` (the card), `page.table` (the component), `page.title_bar`, `page.toolbar`, `page.pager`. Emptying a part's block leaves the part out |
| `table_view_fill.html` | | The `"fill"` layout, the default: the same table straight on the page with no card, meeting the shell's edges and filling the height |
| `django_tables2/bootstrap5-mvp.html` | | The template pack. Usable on any table via `Meta.template_name` or `DJANGO_TABLES2_TEMPLATE` |

The view attributes `table_fit` (`"screen"`, the default, or `"content"`) and `table_filters_as`
(`"drawer"`, the default, or `"beside"`) are published to the page as context values of the same
names. `table_fit` is read by the page and ignored by `table_view_fill.html`. The title, the
count, the toolbar, the filter panel and the pager are the table component's parts (FS-002), each
filling itself from the page.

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
`mvp-table-over-side` (the region, while scrolled down or sideways). The card gives the table
`base-100`; `table_view_fill.html` gives the page the same `base-100`, so the table looks as it
does in a card. The stylesheet `mvp_tables/tailwind/tables.css` is built into the project's stylesheet by
`python manage.py mvp_tailwind build`, through the `tailwind_css` the app names.

## Decisions

- **The layout is the project's, not each view's.** A reusable app cannot know which layout its
  host uses, so a page template it named would clash with the host's own pages. The layout is
  read from `MVP_CONFIG["table"]["layout"]`, and a view overrides it with a class attribute.
  `"fill"` is the default; `"card"` is one setting away.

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
- Search, filters and the shell: django-mvp's, used unchanged.
- Models, migrations and URLs: the package has none.

## Code

- `mvp_tables/views.py`, `mvp_tables/templatetags/mvp_tables.py`
- `mvp_tables/templates/table_view.html`, `mvp_tables/templates/table_view_fill.html`,
  `mvp_tables/templates/django_tables2/bootstrap5-mvp.html`,
  `mvp_tables/templates/cotton/mvp_tables/`
- `mvp_tables/tailwind/index.css`, `mvp_tables/tailwind/tables.css`
- Documentation: `README.md`
