"""Template tags the table template pack draws each cell with.

Loaded as ``{% load mvp_tables %}``.
"""

import re
from typing import NamedTuple

from django import template
from django.core.exceptions import ImproperlyConfigured
from django.db import models
from django.utils.html import conditional_escape, format_html
from django.utils.safestring import SafeString
from django_tables2.utils import Accessor
from mvp.config import MVP_CONFIG

from mvp_tables.badges import Badge

register = template.Library()

#: The alignment classes the inference emits, and the ones an author declares
#: to override it. They are Tailwind's text-align utilities, which this package's
#: Tailwind stylesheet lists for the project's build.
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


#: Each part of a table component wraps what it draws between a pair of
#: comments, ``<!--mvp-table:NAME-->`` and ``<!--/mvp-table-->``. A part
#: nested inside another (a Filters toggle, a form) is a pair inside the pair.
MARKER = re.compile(r"<!--mvp-table:([a-z-]+)-->|<!--/mvp-table-->")

#: The parts drawn before the rows, in the order they are drawn.
HEAD_PARTS = ("title-bar", "toolbar")

#: The parts drawn after the rows, in the order they are drawn.
TAIL_PARTS = ("filter-panel", "pager")

TOGGLE = re.compile(
    r"<!--mvp-table:toggle-(?:title-bar|toolbar)-->.*?<!--/mvp-table-->", re.DOTALL
)
PANEL_FORM = re.compile(
    r"<!--mvp-table:panel-form-(?:open|close)-->.*?<!--/mvp-table-->", re.DOTALL
)


class TableParts(NamedTuple):
    """The markup that goes before a table's rows and the markup after them."""

    head: SafeString
    tail: SafeString


def split_parts(text):
    """Return ``(name, markup)`` pairs for the top level of ``text``.

    Markup outside any marker is named ``""``. A part keeps the markers of
    the parts nested inside it. A closing marker with nothing open is text.
    """
    pieces = []
    depth = 0
    start = 0
    name = ""
    cursor = 0
    for found in MARKER.finditer(text):
        opening = found.group(1)
        if opening is None and depth == 0:
            continue
        if depth == 0 and opening:
            if text[cursor : found.start()]:
                pieces.append(("", text[cursor : found.start()]))
            name = opening
            start = found.end()
            depth = 1
        elif opening:
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                pieces.append((name, text[start : found.start()]))
                cursor = found.end()
    if text[cursor:]:
        pieces.append(("", text[cursor:]))
    return pieces


@register.filter
def table_parts(slot):
    """Arrange a table component's rendered slot round the rows.

    Returns ``head`` (stray markup in the order written, then the title bar,
    then the toolbar) and ``tail`` (the filter panel, then the pager), whatever
    order the parts were written in, so the document order, and with it the
    Tab order, never depends on it.

    A declared filter panel replaces the one the toolbar adds. One Filters
    toggle survives: the toolbar's, else the title bar's, and none when there
    is no filter panel. A filter panel's own form is dropped when the toolbar
    drew one. The input is escaped unless it is already safe, and the result
    is safe markup with every marker removed.
    """
    pieces = split_parts(str(conditional_escape(slot)))
    named = {}
    stray = []
    for name, markup in pieces:
        if name:
            named.setdefault(name, []).append(markup)
        else:
            stray.append(markup)

    if "filter-panel" in named:
        named.pop("filter-panel-auto", None)
    else:
        named["filter-panel"] = named.pop("filter-panel-auto", [])

    toolbar = "".join(named.get("toolbar", []))
    has_panel = bool(named["filter-panel"])
    drops_toggle = None
    if not has_panel:
        drops_toggle = TOGGLE
    elif "<!--mvp-table:toggle-toolbar-->" in toolbar:
        drops_toggle = re.compile(
            r"<!--mvp-table:toggle-title-bar-->.*?<!--/mvp-table-->", re.DOTALL
        )
    if "<!--mvp-table:toolbar-form-->" in toolbar:
        named["filter-panel"] = [PANEL_FORM.sub("", m) for m in named["filter-panel"]]

    def assemble(order):
        markup = "".join("".join(named.get(name, [])) for name in order)
        if drops_toggle:
            markup = drops_toggle.sub("", markup)
        return MARKER.sub("", markup)

    head = MARKER.sub("", "".join(stray)) + assemble(HEAD_PARTS)
    return TableParts(SafeString(head), SafeString(assemble(TAIL_PARTS)))


@register.simple_tag
def region_swap(region_id):
    """Return the attributes that swap one region of the page, or nothing.

    A part that updates the table in place carries these, so a search, a sort
    or a page change replaces the region ``region_id`` names and nothing else.
    """
    if not region_id:
        return ""
    return format_html(
        'hx-boost="true" hx-target="#{0}" hx-select="#{0}" hx-swap="outerHTML"',
        region_id,
    )


@register.simple_tag
def badge_classes(variant=None, style="soft", size="sm"):
    """Return the classes of one badge, the same string ``Badge.class_list`` gives.

    ``{% badge_classes "success" "outline" "md" %}``. A template that draws its
    own badge uses this so it and the badge columns share one definition.

    Args:
        variant: A daisyUI colour name, or ``None`` for no colour class.
        style: The badge style.
        size: The badge size.

    Returns:
        The classes, separated by spaces.
    """
    return Badge.class_list(variant, style, size)
