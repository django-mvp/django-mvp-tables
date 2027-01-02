### Fixed

- The table page draws its table with the `django_tables2/bootstrap5-mvp.html` template pack when neither the table's `Meta.template_name` nor the `DJANGO_TABLES2_TEMPLATE` setting names a template, as the guides describe. Before, such a table was drawn with django-tables2's default template, with no row headers and no script for the icon and badge columns.
