# The table page

The page draws one [table component](../../README.md#the-table-component), straight on the
page or in a card (see [Choosing the layout](choosing-the-layout.md#choosing-the-layout)). The page's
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
