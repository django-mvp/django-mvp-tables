# A column with no heading

A column whose heading resolves to nothing renders an empty heading cell. The
cell stays, so the column keeps its width and its position in the row, and an
orderable column keeps the control that sorts by it. `verbose_name=""` is the
usual way to say it.

A table's `Meta.attrs` for `td` and `th` do not reach these three columns: each
sets its own `td` (and `th` when it is centred), which replaces the table's. To
put an attribute on their cells, give it in the column's own `attrs`, where it
is kept beside the column's classes.
