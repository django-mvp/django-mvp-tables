"""Template tags the table template pack draws each cell with.

Loaded as ``{% load mvp_tables %}``.
"""

from django import template
from django.core.exceptions import ImproperlyConfigured
from django.db import models
from django_tables2.utils import Accessor
from mvp.config import MVP_CONFIG

register = template.Library()

#: The alignment classes the inference emits, and the ones an author declares
#: to override it. They are Tailwind's text-align utilities, which django-mvp's
#: stylesheet carries for its own templates.
ALIGNMENT_CLASSES = ("text-start", "text-center", "text-end")

#: The three cell kinds django-tables2 gives every bound column.
CELL_KINDS = ("th", "td", "tf")


@register.simple_tag
def table_cell_attrs(column, table, cell="td", wrap=True):
    """Return a django-tables2 column's cell attributes, wrap and alignment filled in.

    Fills in the project's wrap default when the column names neither
    "mvp-col-wrap" nor "mvp-col-nowrap" of its own, and the inferred
    alignment class when the column declares none of its own.

    Resolution order for wrap: the column's own class (already present in
    ``column.attrs[cell]``), then ``MVP_CONFIG["table"]["wrap"]``, then the
    package default (no wrap). Pass ``wrap=False`` for a heading cell: a
    heading is a short label the author chose, and letting it wrap keeps a
    column from being widened by its own title, where cell data is
    arbitrary-length and holding it to one line is what keeps rows scannable.
    """
    declared = column.attrs
    attrs = declared[cell]
    classes = (attrs.get("class") or "").split()

    if wrap and "mvp-col-wrap" not in classes and "mvp-col-nowrap" not in classes:
        wraps = MVP_CONFIG.get("table", {}).get("wrap", False)
        classes.append("mvp-col-wrap" if wraps else "mvp-col-nowrap")

    align = column_alignment_class(column, table, cell=cell, declared=declared)
    if align:
        classes.append(align)

    if classes:
        attrs["class"] = " ".join(classes)
    return attrs.as_html()


@register.simple_tag
def column_alignment_class(column, table, cell="td", declared=None):
    """Return the alignment class for a column's cell, inferred from its model field.

    "text-start" for a text field, "text-end" for a numeric one (integer,
    decimal or float), "text-center" for a boolean field or for a column
    with no resolvable field that is not orderable (an action column, such
    as buttons). Returns "" — no alignment imposed — when the table's data
    has no model to resolve a field from, or when a column is unresolvable
    but still orderable, since its kind cannot be determined.

    Takes the table as well as the column because ``BoundColumn._table`` is
    private and unreachable from a template.

    An alignment class the author declared wins over the inference, and
    every cell of the column takes the same one, so a heading always sits
    over cells aligned the way it is. Declaring ``text-end`` on the ``td``
    alone is the usual way it is written, and it must not leave the heading
    on the inferred alignment or, worse, on none at all. So: a cell that
    already carries the declared class gets "" back and is left alone, and
    every other cell of that column is given the same class rather than an
    inferred one.

    ``declared`` is ``column.attrs`` when the caller has already resolved it.
    That property rebuilds all three cell dicts on every access and runs any
    callable a project put in ``attrs``, so passing it keeps a render to one
    evaluation per cell rather than two.
    """
    if declared is None:
        declared = column.attrs

    own = (declared[cell].get("class") or "").split()
    if any(c in own for c in ALIGNMENT_CLASSES):
        return ""

    for other in CELL_KINDS:
        if other == cell:
            continue
        for klass in (declared[other].get("class") or "").split():
            if klass in ALIGNMENT_CLASSES:
                return klass

    model = table.data.model
    if model is None:
        return ""

    field = Accessor(column.accessor).get_field(model)
    if field is None:
        return "text-center" if not column.orderable else ""
    if isinstance(field, models.BooleanField):
        return "text-center"
    if isinstance(field, (models.IntegerField, models.DecimalField, models.FloatField)):
        return "text-end"
    return "text-start"


@register.simple_tag
def row_header_columns(table):
    """Return the column names a table declares as row headers.

    Declared as::

        class SampleTable(tables.Table):
            class Meta:
                row_headers = ("dataset", "location")

    A column named here has its body cells rendered as ``<th scope="row">``
    rather than ``<td>``. A column that identifies the row — an icon linking
    to the record, a name, a reference — is a row header, and that is the
    markup a screen reader announces the rest of the row against. It is also
    what daisyUI's ``table-pin-cols`` selects on, so a column declared here
    is one that can be kept in view while a wide table scrolls sideways.

    Declared on the table rather than on the column, because whether a column
    identifies a row is a fact about the table: the same column class is
    reused across tables where it identifies in one and not in the other.
    Naming columns on ``Meta`` is also how django-tables2 already spells
    ``fields``, ``sequence`` and ``exclude``, and it works for every column
    class without asking a project to subclass one.

    A single name may be given as a plain string, because a string is itself
    a sequence and taking one at face value would test every column against
    its characters. A name that is no column of this table raises, rather
    than being dropped the way django-tables2 drops any ``Meta`` option it
    does not recognise — a declaration that quietly does nothing is the
    failure this exists to remove.
    """
    declared = getattr(getattr(table, "Meta", None), "row_headers", ())
    names = (declared,) if isinstance(declared, str) else tuple(declared)

    unknown = [name for name in names if name not in table.base_columns]
    if unknown:
        named = ", ".join(repr(name) for name in unknown)
        verb = "name" if len(unknown) > 1 else "names"
        columns = ", ".join(table.base_columns)
        raise ImproperlyConfigured(
            f"{type(table).__name__} declares row_headers {named}, which "
            f"{verb} no column of the table. Its columns are: {columns}."
        )
    return names
