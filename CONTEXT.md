# django-mvp-tables

Domain vocabulary for django-mvp-tables, which puts django-tables2 tables on
django-mvp pages: a list view that renders a table, the template that draws it
and the styling of its columns.

The terms below are the ones to use in issues, commits and tests. Words that
django-mvp already defines (toolbar, toolbar filter, filter panel, page title)
keep django-mvp's meaning here and are not redefined.

## Core concepts

**Host project**:
The Django project that installs this package. It owns the theme, the base
template, the data, and the URLs. This package renders into it and decides none
of those.
_Avoid_: consumer, client, downstream, user (a user is a person using the host
project, not the project itself).

**Component**:
A Cotton template this package ships, placed on a page with a tag. The tag name
is the file path, so renaming the file changes the public API.
_Avoid_: widget, partial, include, block.

**Table**:
A django-tables2 `Table` class the host project writes: its columns, its
ordering and its row data. This package draws a table and never defines one.
_Avoid_: grid, datatable.

**Table page**:
A page whose results are a table: django-mvp's standard page with one table
layout as its content, in a card (`table_view.html`) or filling the page
(`table_view_fill.html`). One table per page.
_Avoid_: table view (that is the class, below), grid page.

**Table view**:
The class-based view that serves a table page. It combines django-mvp's list
view behaviour (filterset, toolbar, page chrome) with django-tables2's
`SingleTableMixin`. Ordering and page size belong to the table, not the view.
_Avoid_: list view (django-mvp's view that draws rows, not a table).

**Table layout**:
The component `<c-mvp-tables.table>`: the wrapper a table is given to. The
parts are sub-components declared inside it (`.title-bar`, `.toolbar`,
`.pager`, and `.filter-panel`, which the toolbar adds), each placed on the layout grid by its class, so a
part that isn't declared isn't there. Each part fills itself from the page's
context, so a part declared with no attributes works. It draws no surface of its own. What it
is placed in gives it one: a card, a dialog, or the page.
_Avoid_: table box, table card (a card is one place it can go).

**Title bar**:
The top row of a table layout: the title, its badges (such as the row count),
then the actions (such as Add) at the far end.
_Avoid_: table header (that is the header row).

**Toolbar**:
As in django-mvp: the search and the filters kept in view, here a row under
the title bar, with the Filters button at its end.

**Header row**:
The row of column headings. It stays at the top of the body while the rows
scroll, and a heading is clicked to sort.
_Avoid_: table header used for the title bar.

**Body**:
The rows. The only part of a table layout that scrolls.

**Footer row**:
The row of totals under the rows. It stays at the bottom of the body.
_Avoid_: footer used for the pager.

**Filter panel**:
As in django-mvp: the filters not kept in view. In a table layout it is a
drawer, or a column beside the body on a wide layout. The toolbar adds it
when the filterset has fields the toolbar doesn't show.

**Template pack**:
The django-tables2 template this package supplies, which draws a table in
django-mvp's markup and theme. A host project names it in
`DJANGO_TABLES2_TEMPLATE` or on a table's `Meta.template_name`.
_Avoid_: theme (the theme is django-mvp's colours, which the template pack
reads).

**Column behaviour**:
How a column competes for width: whether its text wraps, and which way it is
aligned. A column states it with classes on its `attrs`. A column that states
none gets the project's default for wrapping and an alignment inferred from
the column's kind.
_Avoid_: column style, column format.

**Pager**:
The row under the table that moves between pages: the range shown and numbered
pages on a wide screen, and Previous, a page picker and Next on a phone. Drawn
only when there is more than one page.
_Avoid_: pagination bar, paginator (a paginator is Django's object that splits
the rows, not what draws the links).

## Terms deliberately not used

**Integration**: django-mvp uses the word for a guarded module that imports an
optional package. Here django-tables2 is a plain dependency, so calling this
package an integration suggests an optional import that does not exist.

**Datatable**: suggests client-side sorting, searching and paging in the
browser. Ordering, filtering and paging all happen on the server, through the
table and the filterset.

**Grid**: django-mvp has a `c-mvp.grid` layout component, and a data grid
suggests editable cells. A table here is read-only.
