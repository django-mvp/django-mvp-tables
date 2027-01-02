# Surfaces and edges

The card gives the table its surface, `base-100`. The fill page gives the page
the same `base-100`, so the table looks as it does in a card, with no margin
round it. A project that wants the table on the page's own background sets the
`.mvp-table-page-fill` background and `--mvp-table-surface` back. Whatever surface the applied theme puts
the page on, the table reads its colours from the theme, so it looks right in
every theme.

The parts are told apart by hairlines, in the weight daisyUI gives the line
between two rows. The heading row also takes a small shadow while rows are
scrolled under it, as the app header does when it is stuck, and a
[pinned column](columns-that-identify-the-row.md#columns-that-identify-the-row) takes one while the table is
scrolled sideways. A row under the pointer is tinted with a thin wash of the
theme's text colour.

Four classes are there for a stylesheet of your own to select on:

| Class | On | When |
| --- | --- | --- |
| `mvp-table-page` | the page | always, on a table page |
| `mvp-table-pager` | the pager's row | always |
| `mvp-table-over-top` | the scroll region | while the rows are scrolled down from the top |
| `mvp-table-over-side` | the scroll region | while the table is scrolled sideways |
