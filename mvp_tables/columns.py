"""Columns that draw a value as an icon or as badges, on top of django-tables2.

Each is a django-tables2 column: it takes every argument ``Column`` takes
(``verbose_name``, ``accessor``, ``attrs``, ``linkify``, ``orderable`` ...) and
adds a few of its own. What a cell says is always in text as well as in colour
or an icon (WCAG 1.4.1, 1.1.1).
"""

from django.utils.text import slugify
from django_tables2.utils import call_with_appropriate

from mvp_tables.templatetags.mvp_tables import ALIGNMENT_CLASSES

#: The classes that set how a cell wraps. A cell takes one of them.
WRAP_CLASSES = ("mvp-col-wrap", "mvp-col-nowrap")


class CellValues:
    """The helpers every column of this package shares, as static methods."""

    @staticmethod
    def setting(spec, stored, **context):
        """Resolve a per-value setting: a constant, a mapping or a callable.

        A mapping is read by the stored value, then by its string. A callable
        takes any of ``value``, ``record`` and ``table``, the first being the
        stored value. ``None`` is no setting.

        Args:
            spec: A constant, a mapping, a callable or ``None``.
            stored: The value stored behind the cell.
            **context: What a callable may also take, such as ``record`` and ``table``.

        Returns:
            The setting for this value.
        """
        if spec is None:
            return None
        if callable(spec):
            return call_with_appropriate(spec, {"value": stored, **context})
        if isinstance(spec, dict):
            if stored in spec:
                return spec[stored]
            return spec.get(str(stored))
        return spec

    @staticmethod
    def stored(bound_column, record, shown):
        """Return the value stored behind a cell, before a choice becomes its label.

        A ``ValueError`` from the accessor is its signal that the row has no such
        value, and gives ``shown``, the value as the cell displays it. Any other
        error reaches the developer. A property that raises ``ValueError``
        itself is read as a missing value too.

        Args:
            bound_column: The column the cell belongs to.
            record: The row.
            shown: The value as the cell displays it.

        Returns:
            The stored value, or ``shown`` when the row has none.
        """
        try:
            return bound_column.accessor.resolve(record)
        except ValueError:
            return shown

    @staticmethod
    def value_class(bound_column, stored):
        """Return a class naming the column and the stored value, for a project's CSS.

        ``mvp-status-in-review`` for the value ``"in_review"`` of a column named
        ``status``. Prefixed so it never meets a daisyUI or Tailwind class, and
        carrying the column's name so ``"open"`` in two columns stays two
        classes. Empty for an empty value.

        Args:
            bound_column: The column the cell belongs to.
            stored: The value stored behind the cell.

        Returns:
            The class, or an empty string.
        """
        if stored is None or stored == "":
            return ""
        column = slugify(bound_column.name).replace("_", "-")
        value = slugify(str(stored)).replace("_", "-")
        return f"mvp-{column}-{value}" if value else ""

    @staticmethod
    def merge_attrs(defaults, attrs):
        """Add a column's classes to the developer's ``attrs``, theirs after.

        ``defaults`` maps a cell part (``td``, ``th``) to the column's classes.
        Every class and every other attribute of the developer's is kept. When
        the developer's class names an alignment or a wrap class, the column's
        own class of that kind is dropped from that cell, so two never meet. A
        callable class is wrapped in one that puts the column's classes in front
        of its result.

        Args:
            defaults: The column's classes, by cell part.
            attrs: The ``attrs`` the developer gave the column, or ``None``.

        Returns:
            The merged ``attrs``, a new dict.
        """
        attrs = attrs or {}
        merged = {part: dict(values) for part, values in attrs.items()}
        for part, classes in defaults.items():
            values = dict(attrs.get(part, attrs.get("cell", {})))
            theirs = values.get("class")
            if callable(theirs):
                values["class"] = CellValues.callable_class(classes, theirs)
            else:
                values["class"] = CellValues.join_classes(classes, theirs)
            merged[part] = values
        return merged

    @staticmethod
    def callable_class(classes, theirs):
        """Wrap a callable class so the column's classes lead its result.

        Args:
            classes: The column's classes.
            theirs: The developer's callable.

        Returns:
            A callable taking the same keyword arguments, returning the class string.
        """

        def joined(**kwargs):
            return CellValues.join_classes(
                classes, call_with_appropriate(theirs, kwargs)
            )

        return joined

    @staticmethod
    def join_classes(classes, theirs):
        """Join the column's classes and the developer's, theirs replacing a kind.

        Args:
            classes: The column's classes, separated by spaces.
            theirs: The developer's classes, or ``None``.

        Returns:
            The classes of the cell, separated by spaces.
        """
        theirs = (theirs or "").split()
        own = classes.split()
        for kind in (ALIGNMENT_CLASSES, WRAP_CLASSES):
            if any(name in theirs for name in kind):
                own = [name for name in own if name not in kind]
        return " ".join([*own, *theirs])
