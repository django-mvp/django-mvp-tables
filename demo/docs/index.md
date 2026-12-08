# Overview

django-mvp-tables brings django-tables2 tables into django-mvp projects. It gives you two things:

- **The table layout**, a component that draws a django-tables2 table with the parts you declare inside it: a title bar, a toolbar, a filter panel and a pager. Use it anywhere a template can go: on a page, in a card, in a dialog.
- **The table view**, a class-based view that serves a whole page holding one table layout, with search, filters, sorting and pages already wired up.

Start with [](layout/index.md) to learn the parts of a table, then [](view.md) to serve a table page.

## The demo pages

The pages under **Demos** in the sidebar are the table layout and the table view at work:

- **Single table view**: one table view. Its **Configure** button, at the top right, opens a panel, in sections, that changes how the view is set up as you choose: the surface the table sits on, how it fits the screen's height, where the filters go, which parts are shown, the rows, the page size and the columns. The choices are for the demo only.
- **Multiple tables**: one view handing several tables to its template, and the table component placing each one: on its own, in a card, paged, at a fixed height, side by side and in a dialog. Each example shows its Cotton source.

```{toctree}
:hidden:

layout/index
view
```
