# Inferred alignment

The template pack aligns a column by the kind of model field behind it, with
nothing to declare:

| Column holds | Alignment |
| --- | --- |
| Text (`CharField`, `TextField`, a date, a foreign key and so on) | Leading (`text-start`) |
| A number (`IntegerField`, `DecimalField`, `FloatField`) | Trailing (`text-end`) |
| A boolean, or a column with no model field behind it that isn't orderable, such as an action column of buttons or links | Centred (`text-center`) |

It declines rather than guesses. A table built over data that isn't a queryset
has no model to resolve a field from. A column whose accessor resolves to no
field but is orderable is a plain unresolvable column, not an action column,
so its kind can't be told either way. Both render with no alignment class.

An alignment class in a column's own `attrs` always wins, and every cell of
the column takes it, heading and footer included:

```python
class ProductTable(tables.Table):
    # Text by default, put at the trailing edge instead.
    sku = tables.Column(attrs={"td": {"class": "text-end"}})
```
