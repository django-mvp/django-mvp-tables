# Showing a choice as a badge

`ChoiceBadgeColumn` draws a choice field's label as a badge, coloured by the
stored value:

```python
from mvp_tables.columns import ChoiceBadgeColumn


class SampleTable(tables.Table):
    status = ChoiceBadgeColumn(
        variants={"draft": "neutral", "in_review": "info", "published": "success"},
        icons={"published": "check"},
    )
```

| Argument | Meaning |
| --- | --- |
| `variants` | A mapping of stored value to a daisyUI colour name, or a callable taking any of `value`, `record` and `table`. A value it does not hold is neutral. |
| `icons` | A mapping of stored value to an icon name, or a callable. The icon is drawn before the label and hidden from assistive technology. |
| `style` | `soft` (the default), `outline`, `dash`, `solid` or `ghost`. |
| `size` | `xs`, `sm` (the default), `md` or `lg`. |
| `align` | `center` (the default), `start` or `end`. |

Mappings are read by the stored value, not by the label the cell shows. Each
badge carries the class `mvp-<column>-<value>`, the column's name and the stored
value each lowercased and joined with hyphens, so a project can style one value
with its own CSS: `mvp-status-in-review` for `"in_review"` in a column named
`status`. A row whose value is empty shows the column's `default` and no badge.
Sorting is by the stored value, as for any field column. A class in the column's
`attrs` is added to the column's own, and an alignment or wrap class of yours
replaces the column's own.

In an export the column's value is the choice's label. Every value that goes into
a cell is escaped.
