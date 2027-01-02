# Switching from django-mvp's table page

django-mvp 0.42 and earlier ship this table page as
`mvp.integrations.django_tables`, and django-mvp 0.43 removes it. Moving to
this package takes three edits:

1. Install `django-mvp-tables` and add `"django_tables2"` and `"mvp_tables"`
   to `INSTALLED_APPS`.
2. Change the import:

   ```python
   # before
   from mvp.integrations.django_tables.views import MVPTableView, MVPTableViewMixin

   # after
   from mvp_tables.views import MVPTableView, MVPTableViewMixin
   ```

3. If a template of yours places a component or loads a tag from the table
   page, rename it:

   | Before | After |
   | --- | --- |
   | `<c-mvp.addons.django-table>` | `<c-mvp-tables.django-table>` |
   | `<c-mvp.page.table.toolbar>` | `<c-mvp-tables.table.toolbar>`, declared inside a `<c-mvp-tables.table>` |
   | `{% load mvp %}` for `table_cell_attrs`, `column_alignment_class` or `row_header_columns` | `{% load mvp_tables %}` |

Everything else keeps its name: `table_view.html`, the
`django_tables2/bootstrap5-mvp.html` template pack, the `mvp-col-*` classes and
the `MVP_CONFIG["table"]["wrap"]` setting.

django-mvp's table page drew its table in a card. This package draws it
straight on the page unless told otherwise: set `MVP_CONFIG["table"]["layout"]`
to `"card"` to keep the card (see [Choosing the layout](choosing-the-layout.md#choosing-the-layout)).
