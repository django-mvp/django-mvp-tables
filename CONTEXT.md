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
component as its content, filling the page (`table_view_fill.html`, the
default) or in a card (`table_view.html`). That choice is the page's layout:
the project sets it in `MVP_CONFIG["table"]["layout"]` and a view may override
it with `table_layout`. `table_fit` says whether the card fits the screen or
grows with its rows. One table per page.
_Avoid_: table view (that is the class, below), grid page.

**Table view**:
The class-based view that serves a table page. It combines django-mvp's list
view behaviour (filterset, toolbar, page chrome) with django-tables2's
`SingleTableMixin`. Ordering and page size belong to the table, not the view.
_Avoid_: list view (django-mvp's view that draws rows, not a table).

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

**Column**:
One of the columns this package adds to django-tables2's own, in
`mvp_tables.columns`: a subclass of django-tables2's `Column` that takes every
argument it takes. A host project declares one on a table like any other column.
_Avoid_: field (a field belongs to a model), widget.

**Badge**:
One item drawn in the theme's badge markup: its label as text, a colour, a style
and a size, and optionally an icon and a link. A choice column draws one per cell;
a badges column draws one per related item.
_Avoid_: tag, chip, pill.

**Value class**:
The class `mvp-<column>-<value>` that a column puts on a cell whose icon or
badge is chosen by the row's stored value, so the host project can style one
value with its own CSS. A cell whose content is the same on every row carries
none.
_Avoid_: state class, modifier.

**Table component**:
The component `c-mvp-tables.table`: a table placed on any page, in a card or in
a dialog, with the parts declared inside it. It draws the rows and no surface of
its own.
_Avoid_: table widget, table block.

**Part**:
One piece a table component draws round its rows, declared inside its tag: the
title bar, the toolbar, the filter panel or the pager. A part that is not
declared is not drawn.
_Avoid_: section, slot (a slot is how Cotton passes markup in, not the thing
drawn).

**Title bar**:
The part above the rows that holds the table's title and result count, and the
buttons that belong with them.
_Avoid_: header, heading (the heading row is the table's column headings).

**Toolbar**:
In django-mvp, the band of search, filters and the filters applied above a
list. As a part of the table component it is the same band, drawn inside the
component with the Filters toggle at its end.
_Avoid_: filter bar.

**Filter panel**:
In django-mvp, the sidebar holding the filterset's fields that are not in the
toolbar, with Apply and Clear. As a part of the table component it is drawn as a
drawer over the rows or beside them.
_Avoid_: filter sidebar, filter drawer.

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
