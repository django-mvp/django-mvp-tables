# Showing related items as badges

`BadgesColumn` draws a row's related items, from a many-to-many field or a reverse
relation, as a row of badges. The first few are badges, and a button states how
many more there are and opens a popover listing every item:

```python
from django.urls import reverse
from mvp_tables.columns import BadgesColumn


class SampleTable(tables.Table):
    keywords = BadgesColumn(
        color=lambda keyword: keyword.color or None,
        linkify_item=lambda record: f"{reverse('samples')}?keywords={record.pk}",
    )
    contributors = BadgesColumn(
        icon="person", variant="neutral", style="ghost", limit=2
    )
```

It takes every argument django-tables2's `ManyToManyColumn` takes (`transform`,
`filter`, `linkify_item`) and these:

| Argument | Meaning |
| --- | --- |
| `limit` | How many badges to draw before the rest fold into a button that opens the full list. `3` by default; `None` draws every item and no button. |
| `wrap` | `True` lets the badges wrap onto more lines. By default they stay on one line. |
| `variant` | A daisyUI colour name for every badge, or a callable taking the item and returning one. |
| `color` | A callable taking the item and returning a hex colour (`#rgb`, `#rgba`, `#rrggbb` or `#rrggbbaa`), for an item that stores its own. It wins over `variant`; when it returns nothing, or anything that is not a hex colour, `variant` applies. |
| `icon` | An icon name drawn in every badge, or a callable taking the item. The icon is hidden from assistive technology. |
| `style` | `soft` (the default), `outline`, `dash`, `solid` or `ghost`. |
| `size` | `xs`, `sm` (the default), `md` or `lg`. |

The badges are aligned to the start of the column, as text is. `linkify_item`
turns each badge into a link, in the row and in the popover. A row with no items
shows the column's `default`.

The button's accessible name states the count and names the items it holds, and
the popover lists every item under a title naming the row and the column. The
title names the row with `str()` of a model instance; a table over dictionaries
or other rows gives the column's heading alone. The popover opens under its
button, stays on the screen, and closes on scroll, Escape or a click outside it.
Its id is built from the table, the column's name and the row's position, so it
needs no primary key and stays unique with two tables on one page.

django-tables2 asks each row for its related items, so `prefetch_related` the
relation on the table's queryset to avoid a query per row. The column sets no
value class: an item is not the row's stored value.

In an export the column's value is every item as `transform` gives it,
comma-separated, and never markup. Every value that goes into a cell is escaped.
