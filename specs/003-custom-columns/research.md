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
