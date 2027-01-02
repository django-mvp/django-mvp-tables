# Showing an icon

`IconColumn` draws an icon in place of the cell's value. The icon is the same on
every row, or chosen by the row's stored value:

```python
from mvp_tables.columns import IconColumn


class SampleTable(tables.Table):
    open = IconColumn(icon="view", label="Open sample", linkify=True, verbose_name="")
    kind = IconColumn(icons={"rock": "sample.rock", "water": "sample.water"})
    access = IconColumn(
        icons={"open": "unlock", "restricted": "lock"},
        variant={"open": "success", "restricted": "error"},
    )
    has_image = IconColumn(icons={True: "image"}, label={True: "Has an image"})
```

Icons are drawn through django-easy-icons, so any name your project's icon packs
register works. A name it cannot find behaves as `EASY_ICONS_FAIL_SILENTLY` says:
an empty icon when it is set, an error when it is not.

| Argument | Meaning |
| --- | --- |
| `icon` | The icon's name, the same on every row, or a callable taking any of `value`, `record` and `table`. A column with `icon` and no `accessor` or `empty_values` draws on every row and is not sortable unless you say `orderable=True`. |
| `icons` | A mapping of stored value to icon name. A value it does not hold draws nothing, so a boolean column maps only the values you want drawn. A choice field is looked up by its stored value, not by the label the cell shows. |
| `variant` | The icon's colour, as a daisyUI colour name, a mapping of stored value to one, or a callable. Without it the icon takes the text colour. |
| `label` | What the icon means, as a string, a mapping of stored value or a callable. It is the icon's accessible name and its tooltip, and the icon itself is hidden from assistive technology. Without it the name is the cell's displayed value, and for a fixed icon the column heading. |
| `size` | `sm`, `md` (the default) or `lg`. |

A fixed icon whose heading is empty (`verbose_name=""`) needs a `label`, or its
accessible name is empty.

An icon chosen by value carries the class `mvp-<column>-<value>`, the column's
name and the stored value each lowercased and joined with hyphens, so a project
can style one value with its own CSS: `mvp-kind-rock` for `"rock"` in a column
named `kind`. A fixed icon carries none. With `linkify`, the icon is the link.
The column is centred and as narrow as its icon; a class in the column's `attrs`
is added to those, and an alignment or wrap class of yours replaces the
column's own.

In an export the column's value is its text: the label when one is given,
otherwise the displayed value, and never markup. Every value that goes into a
cell is escaped.

A table drawn without this package's template pack still draws the icons and
badges, but not the script that goes with them. Use the template pack
(`DJANGO_TABLES2_TEMPLATE` or `Meta.template_name`) to get it.
