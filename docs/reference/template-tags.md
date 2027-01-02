# Template tags

Load them with `{% load mvp_tables %}`.

## For your own cells

| Tag | Arguments | What it gives |
| --- | --- | --- |
| `{% badge_classes %}` | `variant=None`, `style="soft"`, `size="sm"` | The class list of one badge, such as `badge badge-sm badge-soft badge-success`. The badge columns draw with the same list, so a cell you write by hand matches them. `style` is `soft`, `outline`, `dash`, `solid` or `ghost`. |
| `{% table_cell_attrs %}` | `column`, `table`, `cell="td"`, `wrap=True` | A column's cell attributes with the wrap and alignment classes filled in. |
| `{% column_alignment_class %}` | `column`, `table`, `cell="td"`, `declared=None` | The alignment class inferred for a column. |
| `{% row_header_columns %}` | `table` | The column names a table declares as row headers. |

## Used by the table components

The component templates call these two. Any release may change them.

| Tag | Arguments | What it does |
| --- | --- | --- |
| `table_parts` (filter) | `slot` | Arranges a table component's rendered parts round the rows: the title bar, then the toolbar, then the rows, then the filter panel and the pager, whatever order the parts were written in. |
| `{% region_swap %}` | `region_id` | Returns the `hx-*` attributes that make a search, a sort or a page change replace the region `region_id` names and nothing else. Returns nothing when `region_id` is empty. |
