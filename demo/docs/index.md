# Overview

django-mvp-tables brings django-tables2 tables into django-mvp projects. It gives you two things:

- **The table layout**, a component that draws a django-tables2 table with the parts you declare inside it: a title bar, a toolbar, a filter panel and a pager. Use it anywhere a template can go: on a page, in a card, in a dialog.
- **The table view**, a class-based view that serves a whole page holding one table layout, with search, filters, sorting and pages already wired up.

Start with [](layout/index.md) to learn the parts of a table, then [](view.md) to serve a table page.

## The demo pages

The pages under **Table pages** in the sidebar are the table layout and the table view at work. Each shows one state:

- **Full-page table**: the table view with search, filters, sortable columns, a footer row and pages.
- **Filling the page**: the same table filling the page edge to edge.
- **Custom toolbar**: a toolbar with buttons of its own and the filter panel beside the rows.
- **Column behaviour**: one column for each column behaviour class.
- **No results** and **Bare table**: a table with no rows, and a table with nothing round it.
- **Tables anywhere**: the table layout in a card, in a dialog and straight on a page.

```{toctree}
:hidden:

layout/index
view
```
