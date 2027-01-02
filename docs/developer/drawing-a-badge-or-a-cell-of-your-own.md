# Drawing a badge or a cell of your own

`mvp_tables.badges.Badge` is the badge the badge columns draw with. It is a
frozen dataclass; `Badge(text="Open", variant="success", href="/open/").render()`
returns the markup, a link when `href` is set and a span when it is not. Its
`color` takes a hex colour (`#rgb`, `#rgba`, `#rrggbb` or `#rrggbbaa`); any other
value is ignored and `variant` applies. `Badge.class_list(variant, style, size)`
gives the class list alone, the same string `{% badge_classes %}` prints.

`mvp_tables.columns.CellValues` holds what every column of the package uses, as
static methods, for a column you write yourself: `setting` resolves a constant,
a mapping or a callable for a cell's value, `stored` reads the value behind a
choice's label, `value_class` builds the `mvp-<column>-<value>` class, and
`merge_attrs` adds a column's classes to the `attrs` a developer gave it.
