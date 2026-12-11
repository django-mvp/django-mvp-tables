# FS-003 research

## Assumptions checked

Checked on 2026-12-10 against `main` at 21acf44, with django-tables2 3.0.1 and django-easy-icons
0.6.0 as locked in `uv.lock`.

- **The template pack lets a column's own alignment class win on every cell.**
  `column_alignment_class` in `mvp_tables/templatetags/mvp_tables.py` returns nothing for a cell
  that declares `text-start`, `text-center` or `text-end`, and gives the other cells of the
  column the same class. Holds.
- **The wrap default applies only to a column naming no wrap class.** `table_cell_attrs` adds the
  project default only when neither `mvp-col-wrap` nor `mvp-col-nowrap` is present. Holds.
- **Both table templates send the stylesheet to the head portal.**
  `mvp_tables/templates/django_tables2/bootstrap5-mvp.html` and
  `mvp_tables/templates/cotton/mvp_tables/table/index.html` each have a `<c-portal to="head">`
  with `tables.css`. The script is added beside it in both. Holds.
- **django-tables2 swaps a choice value for its label before `render`.** `BoundRow` in
  `django_tables2/rows.py` calls `get_<field>_display` for a field with choices. Holds, so the
  columns must read the stored value themselves.
- **`ManyToManyColumn` takes `transform`, `filter` and `linkify_item`**, and a callable
  `linkify_item` becomes a `LinkTransform` with `compose_url` (`columns/manytomanycolumn.py`,
  `columns/base.py`). Holds.
- **Export uses a column's `value()`.** `Table.as_values` calls `BoundRow.get_cell_value`, which
  calls the column's `value`. Holds.
- **django-easy-icons renders an icon by name with extra attributes.** `easy_icons.utils.icon(name,
  renderer=None, **kwargs)`, and an unknown name returns an empty string or raises depending on
  `EASY_ICONS_FAIL_SILENTLY`. Holds. It is installed today only through django-mvp, and the demo
  already lists `easy_icons` in `INSTALLED_APPS` with an `EASY_ICONS` setting.
- **The prototype's screens respond.** `/samples/`, `/samples/1/`, `/columns/`,
  `/samples/?keywords=1` and `/samples/?contributors=1` each answer 200 on the prototype server,
  and `/samples/` carries value classes, `role="img"` icon cells, `+N` buttons and `columns.js`.

## Planning notes, answered

- **The prototype** (adopted). The three columns, the five screens and the decisions recorded on
  the prototype are the agreed design. `PROTOTYPE.md` on `prototype-table-columns` was read in
  full, with `mvp_tables/columns.py`, the stylesheet block, `columns.js` and `demo/specimens/`.
- **Shared piece 1, one badge helper** (adopted). A `Badge` class in `mvp_tables/badges.py` holds
  one badge's text, colour, style, size, icon, link and extra class, and draws it. Both badge
  columns use it, and a `badge_classes` template tag gives the template pack the class list.
- **Shared piece 2, a setting given as a constant, a mapping or a callable** (adopted). One
  method, `CellValues.setting`, used by every per-value and per-item argument.
- **Shared piece 3, the stored value behind a cell** (adopted, with the prototype's shortcut
  dropped). `CellValues.stored` resolves the accessor again. The accessor raises `ValueError` when
  the row has no such value, and only that falls back to the displayed value. Every other error
  reaches the developer (D6).
- **Drawn in Python** (adopted). Django's `format_html` does the escaping, as Article V asks for
  escaping through the template layer: no value is joined into markup by string interpolation.
- **The look is ported, not redrawn** (adopted). The plan names every ported file.
- **The demo** (adopted). `demo/specimens/` lands as `demo/samples/`, and the success criteria are
  measured on it.
- **Shortcuts not carried** (adopted). The popover id (D13), the stored-value lookup (D6) and the
  gallery's declarations (D9) are rebuilt.

## What already exists

- One badge's classes and markup: Cotton's `<c-badge>` in django-mvp draws the same classes, but a
  component render per cell is too slow on a long table (D2). New code: `Badge`, which reproduces
  the class list the component draws.
- Resolving a setting given as a constant, mapping or callable: `call_with_appropriate` in
  django-tables2 picks the arguments a callable takes. The constant and mapping cases are new
  code, in `CellValues.setting`.
- Reading the stored value: `Accessor.resolve` in django-tables2 does the traversal. The fallback
  rule is new code, in `CellValues.stored`.
- Drawing an icon: `easy_icons.utils.icon`, installed. Nothing new. With
  `EASY_ICONS_FAIL_SILENTLY` unset an unknown name follows `settings.DEBUG`
  (`easy_icons/utils.py:319`), so production raises: the tests set the setting for each arm.
- The `badge_classes` template tag: new code, one line over `Badge.class_list`.
- A column that takes every `Column` argument: `Column` and `ManyToManyColumn` in django-tables2,
  subclassed. `BadgesColumn` keeps `transform`, `filter` and `linkify_item` from it.
- The popover: the browser's popover attribute (`popover`, `popovertarget`) opens, dismisses on
  Escape and on a click outside. New code, `columns.js`, only places it under its button, keeps it
  on screen and closes it on scroll. CSS anchor positioning is not used (out of scope in the spec).
- A class carrying the value: no package offers this. New code, `CellValues.value_class`.
- Merging a column's default classes into a developer's `attrs`: nothing in django-tables2 does
  it. New code, `CellValues.merge_attrs`.
- Demo models, filters, tables and pages: the prototype's `demo/specimens/`, ported.
- Test factories: `tests/factories.py` holds one factory per model, extended with the three new
  models.
