"""Columns that draw a value as an icon or as badges, on top of django-tables2.

Each is a django-tables2 column: it takes every argument ``Column`` takes
(``verbose_name``, ``accessor``, ``attrs``, ``linkify``, ``orderable`` ...) and
adds a few of its own. What a cell says is always in text as well as in colour
or an icon (WCAG 1.4.1, 1.1.1).
"""

from django.utils.html import format_html
from django.utils.text import slugify
from django_tables2 import columns
from django_tables2.utils import call_with_appropriate
from easy_icons.utils import icon as render_icon

from mvp_tables.badges import Badge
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


class IconColumn(columns.Column):
    """A column that shows an icon instead of its value.

    The icon is named through django-easy-icons, so any name the project's icon
    packs register works. The cell's value stays as the icon's accessible name
    and its tooltip, so the column still says what it holds. A fixed icon whose
    heading is empty needs a ``label``, or its accessible name is empty.

    The column is centred and as narrow as its icon. Both are classes in its
    ``attrs``, and a developer's alignment class replaces the column's own.

    Args:
        icon: The icon's name, the same on every row, or a callable taking any of
            ``value``, ``record`` and ``table`` and returning a name.
        icons: A mapping of stored value to icon name, for a choice or a boolean
            field. A value missing from it draws nothing.
        variant: The icon's colour: a daisyUI colour name, a mapping of stored
            value to one, or a callable. Without one the icon takes the text
            colour.
        label: What the icon means, for a screen reader and the tooltip: a string,
            a mapping of stored value, or a callable. Defaults to the cell's
            displayed value, or the column heading for a fixed icon.
        size: ``"sm"``, ``"md"`` or ``"lg"``.
        **kwargs: Anything ``django_tables2.Column`` takes, such as ``linkify``.
    """

    def __init__(
        self, icon=None, icons=None, variant=None, label=None, size="md", **kwargs
    ):
        kwargs["attrs"] = CellValues.merge_attrs(
            {"td": "text-center mvp-col-shrink", "th": "text-center mvp-col-shrink"},
            kwargs.get("attrs"),
        )
        kwargs.setdefault("default", "")
        if (
            icon is not None
            and "accessor" not in kwargs
            and "empty_values" not in kwargs
        ):
            kwargs["accessor"] = "pk"
            kwargs["empty_values"] = ()
            kwargs.setdefault("orderable", False)
        super().__init__(**kwargs)
        self.icon = icon
        self.icons = icons
        self.variant = variant
        self.label = label
        self.size = size

    def render(self, value, record, bound_column, table):
        """Draw the icon with its meaning attached.

        Args:
            value: The value as the cell displays it.
            record: The row.
            bound_column: The column the cell belongs to.
            table: The table.

        Returns:
            The cell's markup, or an empty string when the value has no icon.
        """
        stored = CellValues.stored(bound_column, record, value)
        context = {"record": record, "table": table}
        spec = self.icons if self.icon is None else self.icon
        name = CellValues.setting(spec, stored, **context)
        if not name:
            return ""
        label = CellValues.setting(self.label, stored, **context)
        if label is None:
            shown = value not in (None, "", True, False)
            label = value if shown else bound_column.header
        variant = CellValues.setting(self.variant, stored, **context)
        classes = f"mvp-icon-cell mvp-icon-cell-{self.size}"
        if self.icon is None:
            classes = f"{classes} {CellValues.value_class(bound_column, stored)}"
        if variant:
            classes = f"{classes} text-{variant}"
        return format_html(
            '<span class="{}" role="img" aria-label="{}" title="{}">{}</span>',
            classes.strip(),
            label,
            label,
            render_icon(name, **{"aria-hidden": "true"}),
        )

    def value(self, value, record, bound_column, table):
        """Return the text an export writes: what the icon means, never its markup.

        Args:
            value: The value as the cell displays it.
            record: The row.
            bound_column: The column the cell belongs to.
            table: The table.

        Returns:
            The label when one is given, otherwise the displayed value.
        """
        stored = CellValues.stored(bound_column, record, value)
        label = CellValues.setting(self.label, stored, record=record, table=table)
        return label if label is not None else value


class ChoiceBadgeColumn(columns.Column):
    """A column that shows a choice field's label as a badge.

    The badge's colour comes from the stored value, never from the label, and the
    label stays as its text, so the cell reads without the colour. A row whose
    value is empty shows the column's ``default`` and no badge. Sorting is by the
    stored value, as for any field column.

    The column is centred. Both the cell and the heading carry the alignment class
    in their ``attrs``, and a developer's alignment class replaces it.

    Args:
        variants: A mapping of stored value to a daisyUI colour name, or a callable
            taking any of ``value``, ``record`` and ``table``. A value it does not
            hold is neutral.
        icons: A mapping of stored value to an icon name, or a callable. The icon
            is drawn before the label and hidden from assistive technology.
        style: ``"soft"``, ``"outline"``, ``"dash"``, ``"solid"`` or ``"ghost"``.
        size: ``"xs"``, ``"sm"``, ``"md"`` or ``"lg"``.
        align: ``"center"``, ``"start"`` or ``"end"``.
        **kwargs: Anything ``django_tables2.Column`` takes, such as ``linkify``.
    """

    def __init__(
        self,
        variants=None,
        icons=None,
        style="soft",
        size="sm",
        align="center",
        **kwargs,
    ):
        kwargs["attrs"] = CellValues.merge_attrs(
            {"td": f"text-{align} mvp-col-shrink", "th": f"text-{align}"},
            kwargs.get("attrs"),
        )
        super().__init__(**kwargs)
        self.variants = variants
        self.icons = icons
        self.style = style
        self.size = size

    def render(self, value, record, bound_column, table):
        """Draw the label as a badge in the stored value's colour.

        Args:
            value: The value as the cell displays it: the choice's label.
            record: The row.
            bound_column: The column the cell belongs to.
            table: The table.

        Returns:
            The badge's markup.
        """
        stored = CellValues.stored(bound_column, record, value)
        context = {"record": record, "table": table}
        return Badge(
            text=value,
            variant=CellValues.setting(self.variants, stored, **context) or "neutral",
            style=self.style,
            size=self.size,
            icon=CellValues.setting(self.icons, stored, **context),
            css_class=CellValues.value_class(bound_column, stored),
        ).render()

    def value(self, value):
        """Return the text an export writes: the choice's label.

        Args:
            value: The value as the cell displays it.

        Returns:
            The label.
        """
        return value
